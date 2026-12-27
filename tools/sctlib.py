import struct
# operands of every script command: b byte, s 16-bit number, A 16-bit position in this file, t text, L list of texts ended by an empty one, r raw bytes ended by 0
OPS={0:'',1:'s',2:'s',3:'sA',4:'',5:'ss',6:'ss',7:'',8:'',9:'b',0xa:'',0xb:'t',0xc:'t',0xd:'',0xe:'',0xf:'bsA',0x10:'bssbsA',0x11:'bssA',0x12:'bssA',0x13:'bsbsA',0x14:'bssbsA',0x15:'bsA',0x16:'bsA',0x17:'bssA',0x18:'sA',0x19:'bssbA',0x1a:'sbA',0x1b:'bsssssA',0x1c:'ssssA',0x1d:'bsA',0x1e:'A',0x1f:'s',0x20:'',0x21:'s',0x22:'',0x23:'t',0x24:'t',0x25:'bss',0x26:'L',0x27:'bsA',0x28:'r',0x29:'s',0x2a:'',0x2b:'bssbs',0x2c:'',0x2d:'s',0x2e:'',0x2f:'',0x30:'s'}
def step(d,p):
    c=parse(d,p,1)[0]; return c,c[3]
def parse(d,p=0,limit=None):
    """Commands from the start to the last one the game can reach. Some files end in left-over bytes of an older version; those are dropped."""
    if limit is None:
        todo=[0]; seen={}
        while todo:
            q=todo.pop()
            while q not in seen and q<len(d):
                c,n=step(d,q); seen[q]=n; todo+=[x for k,x in zip(OPS[c[1]],c[2]) if k=='A']
                if c[1] in (4,0x1e): break
                q=n
        end=max(seen.values()); out=parse(d,0,end); st={c[0] for c in out}
        assert set(seen)<=st,'jump into the middle of a command'
        return [c[:3] for c in out],end
    out=[]
    while p<len(d) and (limit!=1 or not out) and (limit==1 or p<limit):
        a=p; op=d[p]; p+=1; args=[]
        if op not in OPS: raise ValueError(f'bad op {op:x} at {a:x}')
        for k in OPS[op]:
            if k=='b': args.append(d[p]); p+=1
            elif k in 'sA': args.append(struct.unpack_from('<H',d,p)[0]); p+=2
            elif k in 'tr': e=d.index(0,p); args.append(d[p:e]); p=e+1
            elif k=='L':
                l=[]
                while d[p]: e=d.index(0,p); l.append(d[p:e]); p=e+1
                p+=1; args.append(l)
        out.append((a,op,args,p))
    return out
def build(cmds):
    pos={}; p=0
    def size(op,args):
        n=1
        for k,x in zip(OPS[op],args): n+=1 if k=='b' else 2 if k in 'sA' else len(x)+1 if k in 'tr' else sum(len(y)+1 for y in x)+1
        return n
    for a,op,args in cmds: pos[a]=p; p+=size(op,args)
    out=bytearray()
    for a,op,args in cmds:
        out.append(op)
        for k,x in zip(OPS[op],args):
            if k=='b': out.append(x)
            elif k=='s': out+=struct.pack('<H',x)
            elif k=='A': out+=struct.pack('<H',pos[x])
            elif k in 'tr': out+=x+b'\0'
            else: out+=b''.join(y+b'\0' for y in x)+b'\0'
    return bytes(out)
