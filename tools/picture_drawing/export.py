exec(open('/root/v8/pic/mk.py').read())
O=[]
for f,q in D.items():
    d=q.a!=q.o
    if not d.any(): print('unchanged',f); continue
    ys,xs=np.where(d); x0,y0,x1,y1=xs.min(),ys.min(),xs.max()+1,ys.max()+1
    # store only the changed pixels' box; unchanged pixels in it are marked with 1 in the mask plane
    m=d[y0:y1,x0:x1]; pix=np.where(m,q.a[y0:y1,x0:x1],0).astype(np.uint8)
    O.append(dict(file='BMP/'+f,x=int(x0),y=int(y0),w=int(x1-x0),h=int(y1-y0),pixels=base64.b64encode(zlib.compress(pix.tobytes()+np.packbits(m).tobytes(),9)).decode()))
json.dump(O,open('/mnt/user-data/outputs/pictures83.json','w'),indent=0); print(len(O),sum(len(o['pixels']) for o in O))
