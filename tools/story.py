"""Story text of Macross: Since 1983 (SCRIPT\\*.SCT).
  python tools\\story.py extract            make/refresh text\\story.tsv and text\\names.tsv (English already typed in is kept)
  python tools\\story.py show 1 200         print texts 1-200: number, speaker, Japanese
  python tools\\story.py apply lines.txt    read 'number|English' lines
Each different text is translated once. Numbers follow the order of the game."""
import os,re,sys,glob
from sctlib import *
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); ORIG=os.path.join(ROOT,'work','original'); TEXT=os.path.join(ROOT,'text')
ST=os.path.join(TEXT,'story.tsv'); NM=os.path.join(TEXT,'names.tsv')
esc=lambda s:s.replace('\n','\\n')
def load(p):
    L=open(p,encoding='utf-8-sig').read().splitlines(); h=L[0].split('\t'); return [dict(zip(h,l.split('\t')+['']*9)) for l in L[1:] if l]
def save(p,h,rows): open(p,'w',encoding='utf-8-sig',newline='').write('\r\n'.join(['\t'.join(h)]+['\t'.join(str(r.get(k,'')) for k in h) for r in rows])+'\r\n')
def split(t):
    """(speaker line or '', words)"""
    L=t.split('\n',1)
    if len(L)==2 and L[0] and L[0][0] not in '「（『　 ' and L[1][:1] in ('「','（','『'): return L[0],L[1]
    return '',t
def files(): return sorted(glob.glob(os.path.join(ORIG,'SCRIPT','*.SCT')))
def texts():
    """(file, speaker, words) in game order"""
    for f in files():
        for a,op,ar in parse(open(f,'rb').read())[0]:
            if op==0xb: yield (os.path.basename(f)[3:7],)+split(ar[0].decode('cp932'))
            if op==0x26:
                for i,x in enumerate(ar[0]):
                    x=x.decode('cp932'); yield (os.path.basename(f)[3:7],'*choice',x) if i or x[0]=='「' else (os.path.basename(f)[3:7],x,None)
if __name__=='__main__':
    sys.stdout.reconfigure(encoding='utf-8'); c=sys.argv[1]
    if c=='extract':
        old={r['jp']:r['en'] for r in load(ST)} if os.path.exists(ST) else {}; on={r['jp']:r['en'] for r in load(NM)} if os.path.exists(NM) else {}
        S={};N={}
        for f,n,w in texts():
            if n and n!='*choice': N[n]=N.get(n,0)+1
            if w is not None and w not in S: S[w]=dict(n=len(S)+1,where=f,speaker=n,jp=esc(w),en=old.get(esc(w),''))
        save(ST,['n','where','speaker','jp','en'],S.values()); save(NM,['jp','count','en'],[dict(jp=k,count=v,en=on.get(k,'')) for k,v in N.items()]); print(len(S),'texts',len(N),'names')
    elif c=='show':
        w=''
        for r in load(ST)[int(sys.argv[2])-1:int(sys.argv[3])]:
            if r['where']!=w: w=r['where']; print('##',w)
            s=re.sub(r'[ｱ-ﾟ･]+[^　 ]*[　 ]+','',r['speaker'])[:3]; print(r['n']+('*' if r['en'] else ''),s,re.sub(r'\\n[　 ]*','/',r['jp']).lstrip('「'))
    elif c=='check':
        import unicodedata as U; bad=0
        for r in load(ST):
            if not r['en']: continue
            j=U.normalize('NFKC',r['jp'].replace('\\n',' ')); e=r['en'].replace('\\n',' '); w=[]
            if bool(re.match(r'\s*\d:',j))!=bool(re.match(r'\s*\d:',e)): w.append('choice')
            if j.count('$1')!=e.count('$1') or e.count('$1')!=e.count('$0'): w.append('colour')
            if (r['jp'][0] in '『（')!=(e[0]=='('): w.append('bracket')
            dj=sorted(re.findall(r'\d+',re.sub(r'\$\d','',j))); de=sorted(re.findall(r'\d+',re.sub(r'\$\d','',e)))
            if dj!=de: w.append('numbers')
            if ('？' in r['jp'])!=('?' in e) and len(sys.argv)>2: w.append('?')
            if w: bad+=1; print(r['n'],w,r['jp'][:50],'=>',e[:60])
        print(bad,'to look at')
    elif c=='apply':
        R=load(ST); n=0
        for l in open(sys.argv[2],encoding='utf-8'):
            if '|' not in l: continue
            k,e=l.rstrip('\r\n').split('|',1); e=e.strip().replace('"',"'"); R[int(k)-1]['en']=e; n+=1
        save(ST,['n','where','speaker','jp','en'],R); print(n,'filled in;',sum(not r['en'] for r in R),'left')
