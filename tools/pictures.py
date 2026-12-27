"""Puts the redrawn English labels (text\\pictures.json) onto the original pictures: same size, same colours, only the changed dots."""
import json,zlib,base64,os
from story import ROOT,TEXT
def make(err):
    out={}
    for p in json.load(open(os.path.join(TEXT,'pictures.json'),encoding='utf-8')):
        d=bytearray(open(os.path.join(ROOT,'Game (ready to run)',*p['file'].split('/')),'rb').read()); g=lambda o,s=False:int.from_bytes(d[o:o+4],'little',signed=s)
        off,W,H=g(10),g(18),g(22,True); assert d[28]==8 and g(30)==0; S=(W+3)//4*4; b=zlib.decompress(base64.b64decode(p['pixels'])); w,h=p['w'],p['h']; m=b[w*h:]
        for i in range(w*h):
            if m[i>>3]>>(7-(i&7))&1:
                y=p['y']+i//w; y=H-1-y if H>0 else y; d[off+y*S+p['x']+i%w]=b[i]
        out[p['file']]=bytes(d)
    return out,len(out)
