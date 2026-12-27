"""Builds the English game into 'English test build'.   python tools\\build.py
Always starts from work\\original and 'Game (ready to run)' (never changed). Stops without writing anything if a text breaks a rule."""
import os,re,sys,glob,shutil,struct
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from sctlib import *
from story import load,split,ORIG,TEXT,ROOT,ST,NM,esc
CLEAN=os.path.join(ROOT,'Game (ready to run)'); OUT=os.path.join(ROOT,'English test build')
WIDTH=46; LINES=6          # letters per line and lines per message box (the speaker's name takes one)
vis=lambda s:len(re.sub(r'\$[01]','',s))
def wrap(t):
    out=[]
    for p in t.split('\\n'):
        cur=''; lead=re.match(' *',p).group()
        for x in p.strip(' ').split(' '):
            c=cur+' '+x if cur else lead+x
            if cur and vis(c)>WIDTH: out.append(cur); cur=x
            else: cur=c
        out.append(cur)
    return out
def scripts(err):
    T={r['jp']:r for r in load(ST)}; N={r['jp']:r['en'] for r in load(NM)}; out={}; n=0
    def say(jp,where,name,choice=False):
        r=T.get(esc(jp)); en=r and r['en']
        if not en: err.append(f'{where}: no English for {jp[:30]!r}'); return ['?']
        if not en.isascii(): err.append(f"story {r['n']}: only plain ASCII allowed: {en}")
        L=[(' ' if choice else '')+en.strip(' ')] if choice else wrap(en)
        if en.count('$1')!=jp.count('$1') or en.count('$0')!=jp.count('$0'): err.append(f"story {r['n']}: $1/$0 colour codes must match the Japanese")
        if max(map(vis,L))>(44 if choice else WIDTH): err.append(f"story {r['n']}: a line is too long: {max(L,key=vis)}")
        if len(L)+bool(name)>LINES: err.append(f"story {r['n']}: {len(L)} lines do not fit in the box")
        return L
    for f in sorted(glob.glob(os.path.join(ORIG,'SCRIPT','*.SCT'))):
        b=os.path.basename(f); C=parse(open(f,'rb').read())[0]
        for i,(a,op,ar) in enumerate(C):
            if op==0xb:
                name,words=split(ar[0].decode('cp932')); L=say(words,b,name); n+=1
                if name: L=[N[name]]+L
                if any(vis(x)>WIDTH for x in L): err.append(f'{b}: name too long {L[0]}')
                C[i]=(a,op,['\n'.join(L).encode('ascii','replace')])
            elif op==0x26:
                X=[]
                for k,x in enumerate(ar[0]):
                    x=x.decode('cp932')
                    if k or x[0]=='「': X.append(say(x,b,'',True)[0] if re.match(r'[　 ]*[０-９0-9]',x) else '\n'.join(say(x,b,'')))
                    else: X.append(N[x])
                    n+=1
                C[i]=(a,op,[[x.encode('ascii','replace') for x in X]])
        d=build(C); out['SCRIPT/'+b]=d
        if len(d)>32767: print('  note:',b,'is',len(d),'bytes (needs the exe patch for long scripts, which is included)')
        if len(d)>65535: err.append(f'{b}: too big ({len(d)} bytes)')
    return out,n
def data(err):
    R=load(os.path.join(TEXT,'data.tsv')); out={}; n=0; by={}; line={}
    for r in R:
        if not r['en'] or not r['en'].isascii() or len(r['en'])>int(r['max']): err.append(f"data {r['group']} {r['jp']}: missing, not ASCII or longer than {r['max']}: {r['en']}")
        if r['line']!='': line[r['group'],int(r['line'])]=r
        else: by[r['group'],r['jp']]=r['en']
    F={g:g for g in ('ITEM/ITEM','ITEM/ITEM2','ITEM/ITEM3','ITEM/SKILL','ITEM/SKILL2','ITEM/SKILL3','VICTORY/VICTORY')}
    F.update({'UNIT/CHARA1':'CHARA1','UNIT/CHARA2':'CHARA2','UNIT/MACHINE1':'MACHINE','UNIT/MACHINE2':'MACHINE','UNIT/WEAPON':'WEAPON'})
    F.update({f'UNIT/{i}/UNIT_{k}':'TEAM' for i in range(1,21) for k in 'EP'})
    for f,g in F.items():
        L=open(os.path.join(ORIG,'STR',f),'rb').read().decode('cp932').split('\r\n')
        for i,j in enumerate(L):
            if (g,i) in line:
                assert line[g,i]['jp']==j,(f,i); L[i]=line[g,i]['en'] or j; n+=1
            elif (g,j) in by: L[i]=by[g,j]; n+=1
            elif not j.isascii(): err.append(f'{f} line {i}: no English for {j}')
        out['STR/'+f]='\r\n'.join(L).encode('ascii','replace')
    return out,n
def exe(err):
    o=open(os.path.join(ORIG,'MACROSS.EXE'),'rb').read(); d=bytearray(o); R=load(os.path.join(TEXT,'exe.tsv'))
    va=lambda p:0x47e000+p-0x7c400                       # .data
    free=[0x7af0b+0x10,0x7b000]                            # unused end of the program section: longer words go here
    for r in R:
        p=int(r['at'],16); j=r['jp'].replace('\\n','\n').encode('cp932'); en=r['en'].replace('\\n','\n').encode('ascii')
        assert o[p:p+len(j)+1]==j+b'\0',r
        if len(en)<=int(r['max']): d[p:p+max(len(j),len(en))+1]=en.ljust(max(len(j),len(en))+1,b'\0'); continue
        q=free[0]; free[0]+=len(en)+1
        if free[0]>free[1]: err.append('exe: no room left for longer words'); break
        d[q:q+len(en)+1]=en+b'\0'; ref=struct.pack('<I',va(p)); hits=[i for i in range(0x400,0x7ae00) if o[i:i+5]==ref+o[i+4:i+5] and o[i-1]==0x68]
        if not hits: err.append(f"exe {r['at']}: cannot be moved")
        for i in hits: d[i:i+4]=struct.pack('<I',0x401000+q-0x400)
    struct.pack_into('<I',d,struct.unpack_from('<I',o,60)[0]+0xf8+8,0x7ac00)   # let the program section cover its unused end
    s=0x414c3a-0x401000+0x400
    assert o[s:s+2]==b'\x0f\xbf',o[s:s+4]; d[s+1]=0xb7      # scripts over 32,767 bytes: read the start position as unsigned
    for a in (0x414be3,0x416693,0x4166ea,0x465170,0x4651e0):   # 'unlock memory until Windows says it is unlocked': since Windows NT that never ends, so the game froze on a black screen after each story part
        s=a-0x401000+0x400; assert o[s:s+2]==b'\xff\x15' and o[s+6:s+11]==b'\x85\xc0\x74\x02\xeb'; d[s+10:s+12]=b'\x90\x90'
    # movies: play through the optional MacrossMovies.dll if it is beside the game, otherwise skip them all
    from hook import movie_hook
    c,open_,_=movie_hook(0x47bb80,0x4bc628,0x4bc62c); assert free[0]<=0x7af80; assert not any(o[0x7af80:0x7b000]) and len(c)<=0x80; d[0x7af80:0x7af80+len(c)]=c
    s=0x413f3c-0x401000+0x400; assert o[s:s+6]==bytes.fromhex('ff2534c74b00'); d[s:s+6]=b'\xe9'+(open_-0x413f41).to_bytes(4,'little',signed=True)+b'\x90'
    from switch_back import add; d=add(bytes(d))   # come back safely after the Windows key or Alt+Tab (see tools\\switch_back.c)
    dll=open(os.path.join(ROOT,'..','Movie player (optional DLL)','MacrossMovies.dll'),'rb').read()   # optional file, included in the test build so the movies can be tried
    txt=open(os.path.join(TEXT,'readme.txt'),encoding='ascii').read().replace('\n','\r\n').encode()
    return {'MACROSS.EXE':bytes(d),'MacrossMovies.dll':dll,'Readme (English).txt':txt},len(R)
def main():
    err=[]; files={}
    for t,f in (('story texts',scripts),('names and descriptions',data),('program messages',exe)):
        o,n=f(err); files.update(o); print(f'{n:6} {t}')
    try:
        import pictures; o,n=pictures.make(err); files.update(o); print(f'{n:6} pictures')
    except ImportError: pass
    if err: print('\n'.join(err[:60])); print(len(err),'problems - nothing written'); return 1
    first=os.path.join(OUT,'copy finished.txt')
    if not os.path.exists(first):                         # first time: copy the whole game (carries on where it stopped)
        for p,_,F in os.walk(CLEAN):
            q=os.path.join(OUT,os.path.relpath(p,CLEAN)); os.makedirs(q,exist_ok=True); have={e.name:e.stat().st_size for e in os.scandir(q)}
            for x in F:
                if have.get(x)!=os.path.getsize(os.path.join(p,x)): shutil.copyfile(os.path.join(p,x),os.path.join(q,x))
        open(first,'w').write('The game was copied here from: Game (ready to run)\n'); print('made English test build')
    for k,b in files.items():
        p=os.path.join(OUT,*k.split('/'))
        assert os.path.exists(p) or k in ('MacrossMovies.dll','Readme (English).txt'),p
        if not os.path.exists(p) or open(p,'rb').read()!=b: open(p,'wb').write(b)
    print(len(files),'files built'); return 0
if __name__=='__main__': sys.stdout.reconfigure(encoding='utf-8'); sys.exit(main())
