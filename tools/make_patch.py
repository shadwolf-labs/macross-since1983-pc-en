"""Makes the translation patch for a game folder with many changed files, using HDiffPatch (https://github.com/sisong/HDiffPatch).
Players put hpatchz.exe and our one .hdiff file in the game folder and paste one line. The patch holds differences only.
It checks every file it needs first, and changes nothing if one is missing or different.

Usage: python make_patch.py "name" "untouched originals folder" "English test build folder" "output folder" [extra new file ...] [-file to leave out ...]
       [--packed "unpacked folder" sub=destination ...]   files players unpack beside the game; the patch puts them in place
The originals MUST be the files exactly as the disc installs them, not a copy that has been played or repaired.
Needs hdiffz and hpatchz: set HDIFFPATCH to the folder that holds them (from the official download, windows64 or windows32)."""
import os,sys,shutil,subprocess,tempfile
name,old,new,out,*extra=sys.argv[1:]; i=extra.index('--packed') if '--packed' in extra else None; packed=[] if i is None else extra[i+1:]; extra=extra if i is None else extra[:i]; skip={k[1:].lower() for k in extra if k[0]=='-'}; extra=[k for k in extra if k[0]!='-']
H=os.environ.get('HDIFFPATCH') or sys.exit('Set HDIFFPATCH to the folder with hdiffz.exe and hpatchz.exe'); pre=[] if os.name=='nt' else ['wine']
rd=lambda *p:open(os.path.join(*p),'rb').read()
def put(s,d,k): q=os.path.join(d,k); os.makedirs(os.path.dirname(q),exist_ok=True); shutil.copyfile(os.path.join(s,k),q)
def run(exe,*a,ok=True):
    r=subprocess.run(pre+[os.path.join(H,exe)]+list(a),cwd=t,capture_output=True); assert (r.returncode==0)==ok,(r.stdout+r.stderr).decode('utf-8','replace')
t=tempfile.mkdtemp(); L=[]
for r,_,f in os.walk(old):
    for n in f:
        k=os.path.relpath(os.path.join(r,n),old)
        if k.replace(os.sep,'/').lower() not in skip and os.path.exists(os.path.join(new,k)) and rd(old,k)!=rd(new,k): L.append(k)
assert L
have={}                                                                     # game path (lower case) -> (where players have it, file)
if packed:
    P=packed[0].rstrip('/\\'); 
    for m in packed[1:]:
        a,b=m.split('=')
        for r,_,f in os.walk(os.path.join(P,a)):
            for n in f:
                q=os.path.join(r,n); rel=os.path.relpath(q,os.path.join(P,a)); k=os.path.normpath(os.path.join(b,rel)); have[k.lower()]=(os.path.join(os.path.basename(P),a,rel),q,k)
def give(d):
    for k in L:
        if k.lower() not in have: put(old,d,k)
    for w,q,k in have.values(): x=os.path.join(d,w); os.makedirs(os.path.dirname(x),exist_ok=True); shutil.copyfile(q,x)
give(t+'/old'); give(t+'/game')
for w,q,k in have.values():
    assert rd(q)==rd(old,k),k                                                # the unpacked file must be the same as in a full install
    if k not in L: put(old,t+'/new',k)
for k in L+extra: put(new,t+'/new',k)
run('hdiffz.exe','-m-4','-c-lzma2-9-16m','-C-md5','old','new','p.hdiff')
run('hpatchz.exe','-f','-C-all','game','p.hdiff','game')                     # try it the way a player does
assert all(rd(new,k)==rd(t,'game',k) for k in L+extra)
run('hpatchz.exe','-f','-C-all','game','p.hdiff','game',ok=False)            # a second run must refuse and leave everything as it is
assert all(rd(new,k)==rd(t,'game',k) for k in L+extra)
os.makedirs(out,exist_ok=True); fn=name+' English.hdiff'; shutil.copyfile(t+'/p.hdiff',os.path.join(out,fn))
open(os.path.join(out,'Line to paste.txt'),'w',newline='').write('.\\hpatchz.exe -f -C-all . "'+fn+'" .\r\n')
print(name,len(L),'files changed,',len(extra),'new,',len(have),'unpacked files put in place; patch',os.path.getsize(os.path.join(out,fn)),'bytes'); shutil.rmtree(t)
