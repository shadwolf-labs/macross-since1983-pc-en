import numpy as np,cv2,json,zlib,base64,sys,os
from PIL import Image,ImageDraw,ImageFont
B='/root/wp/drive_c/S83/BMP/'; F='/usr/share/fonts/truetype/'
FN=dict(sans=F+'dejavu/DejaVuSansCondensed-Bold.ttf',nar=F+'liberation/LiberationSansNarrow-Bold.ttf',reg=F+'dejavu/DejaVuSansCondensed.ttf',ser=F+'liberation/LiberationSerif-Bold.ttf',nrg=F+'liberation/LiberationSansNarrow-Regular.ttf',lib=F+'liberation/LiberationSans-Bold.ttf',ital=F+'liberation/LiberationSans-BoldItalic.ttf')
class P:
    def __init__(s,f):
        s.f=f; im=Image.open(B+f); assert im.mode=='P',(f,im.mode); s.a=np.array(im); s.o=s.a.copy()
        s.p=np.array(im.getpalette()+[0]*768,dtype=int)[:768].reshape(256,3); s.used=np.unique(s.a); s.rects=[]
    def rgb(s): return s.p[s.a].astype(np.uint8)
    def near(s,c,key=False):   # nearest existing colours; never the see-through cyan
        u=[i for i in s.used if key or tuple(s.p[i])!=(0,255,255)]; c=np.asarray(c,int).reshape(-1,3)
        return np.array(u)[((c[:,None,:]-s.p[u][None])**2*[3,4,2]).sum(2).argmin(1)]
    def cols(s,x0,y0,x1,y1,src,n=2,ys=None):   # refill each row with n clean columns starting at src
        for x in range(x0,x1): s.a[y0:y1,x]=s.a[(ys if ys is not None else y0):(ys if ys is not None else y0)+y1-y0,src+(x-src)%n]
        s.rects.append((x0,y0,x1,y1))
    def rows(s,x0,y0,x1,y1,pred,d=1,keep=None):       # text pixels -> nearest clean pixel in the same row
        r=s.rgb()[y0:y1,x0:x1].astype(int); m=pred(r[...,0],r[...,1],r[...,2]).astype(np.uint8)
        if d: m=cv2.dilate(m,np.ones((2*d+1,2*d+1),np.uint8))
        A=s.a[y0:y1,x0:x1]
        for y in range(A.shape[0]):
            g=np.where(m[y]==0)[0]
            if len(g)==0: continue
            for x in np.where(m[y])[0]: A[y,x]=A[y,g[abs(g-x).argmin()]]
        s.rects.append((x0,y0,x1,y1))
    def inp(s,x0,y0,x1,y1,pred,d=1,rad=3):
        r=s.rgb(); m=np.zeros(s.a.shape,np.uint8); q=r[y0:y1,x0:x1].astype(int); m[y0:y1,x0:x1]=pred(q[...,0],q[...,1],q[...,2])
        k=cv2.dilate(m,np.ones((2*d+1,2*d+1),np.uint8)); z=np.zeros_like(k); z[y0:y1,x0:x1]=k[y0:y1,x0:x1]
        o=cv2.inpaint(r[...,::-1].copy(),z,rad,cv2.INPAINT_TELEA)[...,::-1]; w=z>0; s.a[w]=s.near(o[w]); s.rects.append((x0,y0,x1,y1))
    def text(s,x0,y0,x1,y1,t,font,size,fg,out=None,sh=None,al='c',aa=False,clip=None,ow=1,dy=0,gx=False):
        """draw t inside the box; fg one colour or (from,to) blend; out = outline colour, sh = shadow colour"""
        f=ImageFont.truetype(FN[font],size); W,H=s.a.shape[1],s.a.shape[0]
        while f.getlength(t)>x1-x0 and size>6: size-=1; f=ImageFont.truetype(FN[font],size)
        im=Image.new('L',(W,H)); d=ImageDraw.Draw(im); d.fontmode='L' if aa else '1'; w=f.getlength(t); a,b=f.getbbox('HA')[1],f.getbbox('HA')[3]
        x=x0 if al=='l' else x0+(x1-x0-w)//2 if al=='c' else x1-w; y=y0+(y1-y0-(b-a))//2-a+dy; d.text((int(x),int(y)),t,font=f,fill=255); g=np.array(im)
        c=np.zeros((H,W),bool); c0=clip or (0,0,W,H); c[c0[1]:c0[3],c0[0]:c0[2]]=1
        def put(m,col):
            m=np.where(c,m,0); ys,xs=np.where(m>0)
            if not len(ys): return
            al_=m[ys,xs][:,None]/255.; bg=s.p[s.a[ys,xs]]; col=col(ys,xs) if callable(col) else np.array(col,int)[None]
            v=bg*(1-al_)+col*al_
            if not aa: v=np.broadcast_to(col,v.shape)
            s.a[ys,xs]=s.near(v); s.rects.append((xs.min(),ys.min(),xs.max()+1,ys.max()+1))
        if sh: put(np.roll(np.roll(g,1,0),1,1),sh)
        if out: put(cv2.dilate(g,np.ones((2*ow+1,2*ow+1),np.uint8)),out)
        if isinstance(fg[0],tuple):
            u,v=np.array(fg[0]),np.array(fg[1])
            fun=(lambda ys,xs:u+(v-u)*((xs-x)/max(1,w)).clip(0,1)[:,None]) if gx else (lambda ys,xs:u+(v-u)*((ys-y-a)/max(1,b-a)).clip(0,1)[:,None])
            put(g,fun)
        else: put(g,fg)
    def find(s,patch,th=.999):
        """places in the ORIGINAL picture that look exactly like patch (rgb)"""
        r=cv2.matchTemplate(s.p[s.o].astype(np.uint8),patch.astype(np.uint8),cv2.TM_SQDIFF); return [(x,y) for y,x in zip(*np.where(r<=patch.size*th))]
    def paste(s,x,y,q,x0,y0,x1,y1):
        src=q.p[q.a[y0:y1,x0:x1]]; s.a[y:y+y1-y0,x:x+x1-x0]=s.near(src,True).reshape(y1-y0,x1-x0); s.rects.append((x,y,x+x1-x0,y+y1-y0))
def orig(q,x0,y0,x1,y1): return q.p[q.o[y0:y1,x0:x1]]
D={}
def pic(f): return D.setdefault(f,P(f))
# ---- battle commands
c=pic('MAP/TACTICS/COMMAND.BMP')
L=['Move','Attack','Defend','Transform','Eject Armor','Skill','Item','Info','Normal Attack','Aimed Attack'],['Info','Mini Map','Objective','Strategy Map','System','End Turn','Unit List','Squad List']
for k in (0,1):
    for i,t in enumerate(L[k]):
        x,y=112*k,26*i; clean=c.o[3:23,50:52]
        if i==k==0:
            for z in range(8,104): c.a[3:23,z]=clean[:,z%2]
            base=c.a[:26,:112].copy()
        c.a[y:y+26,x:x+112]=base; c.rects.append((x,y,x+112,y+26)); c.text(x+6,y+3,x+106,y+22,t,'sans',13,(56,60,56),sh=(248,248,248))
# ---- team buttons and tags
o=pic('ORGANIZE/ORGANI00.BMP'); GOLD=((90,130,255),(255,200,60))
light=lambda r,g,b:(r+g+b>330)
def tag(q,x0,y0,x1,y1,t,sz=10,font='sans'):
    # purple tags: keep the frame, rebuild the rows from the two columns next to it
    q.cols(x0+2,y0+1,x1-2,y1-1,x0+1,1); q.text(x0,y0,x1+1,y1,t,font,sz,((150,190,255),(255,210,70)),out=(40,0,60))

for x0,x1,t in ((237,257,'HP'),(312,332,'AP'),(385,405,'EV'),(461,482,'DF')): tag(o,x0,1,x1,20,t)
tag(o,1,22,46,41,'Unit',11); tag(o,236,22,280,41,'Skill',11)
dark=lambda r,g,b:(r+g+b<330)
def button(q,x0,y0,x1,y1,t):
    q.inp(x0+3,y0+2,x1-3,y1-2,lambda r,g,b:(r+g+b<390),1,5); q.text(x0+2,y0,x1-2,y1,t,'sans',11,(40,40,90),sh=(250,250,250))
for y,t in ((44,'Machine'),(62,'Mode'),(81,'OK')): button(o,252,y,320,y+17,t)
o.cols(15,56,237,74,14,1); o.text(14,56,238,74,'Ready to launch?','sans',15,(255,255,255))
for i,t in enumerate((['It cannot be used in this mission.'],["Its level is higher than the","pilot's level."],["This pilot is not cleared","to use it."])):
    y=101*i; o.cols(358,62+y,630,124+y,355,1); o.text(355,64+y,630,81+y,"This machine can't be used",'sans',15,(255,0,0))
    for k,u in enumerate(t): o.text(362,(94 if len(t)>1 else 100)+y+15*k,628,(108 if len(t)>1 else 114)+y+15*k,u,'sans',13,(255,255,255),al='l',aa=True)
# weapon line, also used in battle
W=pic('MAP/TACTICS/INFO_WP.BMP')
def wtag(q,x0,x1,t,y0=26,y1=42,sz=10):
    q.rows(x0+1,y0,x1-1,y1,lambda r,g,b:(g>110)&(b>150),1); q.text(x0,y0-1,x1+2,y1+1,t,'nrg',sz,(235,240,255))
for x0,x1,t in ((20,38,'Rng'),(97,115,'Area'),(138,188,'Pwr x Hit'),(247,265,'Acc'),(293,313,'Left')): wtag(W,x0,x1,t)
for x0,x1,t in ((20,38,'Rng'),(97,115,'Area'),(138,188,'Pwr x Hit'),(251,269,'Acc'),(299,317,'Left')): wtag(o,x0,x1,t,188,204)
WQ=[(20,38),(97,115),(138,188),(247,265),(293,311)]
# ---- unit info box
u=pic('MAP/TACTICS/UINFO.BMP')
for y0,y1,t in ((8,21,'Lv'),(23,36,'HP'),(38,51,'AP')): u.cols(12,y0,28,y1,60,2); u.text(11,y0,29,y1,t,'sans',11,(255,255,255),out=(230,0,0),al='l')
# ---- mode change box
h=pic('MAP/TACTICS/HENKEI.BMP'); FIRE=((255,240,60),(240,30,30))
for y,t in ((137,'Move Cost'),(157,'Defense')): h.cols(8,y,60,y+15,60,2); h.text(8,y,62,y+15,t,'nar',12,FIRE,sh=(60,60,60),gx=True,al='l')
# ---- machine and pilot pages: red words with a white edge
q=pic('ORGANIZE/ORGANI02.BMP')
LB=[(31,57,100,'Unit Lv')]+[(31,57+38*(i+1),100,t) for i,t in enumerate(('HP','Action','Evasion','Defense','Barrier','Move Cost'))]+[(31,323,164,'Weapons')]
LB+=[(415,119,568,'First Name'),(467,156,620,'Last Name'),(453,199,522,'Level'),(453,237,522,'Command'),(453,275,522,'Action'),(453,313,522,'Accuracy'),(453,351,522,'Evasion'),(535,199,604,'EXP'),(535,249,620,'Skill Levels')]
RED=((250,0,0),(110,0,0))
for x,y,xr,t in LB:
    w=62 if xr-x<80 else 70; src=xr-12
    P0=orig(q,x+1,y+1,x+18,y+10)
    q.cols(x,y,min(x+w,src),y+14,src,2); q.text(x+1,y-1,xr-2,y+13,t,'sans',11,RED,out=(230,220,225),al='l')
m2=pic('ORGANIZE/INFO_UM2.BMP')
for x,y,t in ((300,169,'HP'),(259,211,'Action Points'),(217,253,'Evasion'),(175,295,'Defense')):
    m2.rows(x,y,x+72,y+15,lambda r,g,b:b>110,0); m2.text(x+1,y-1,x+80,y+14,t,'sans',11,(20,30,170),out=(170,180,230),al='l')
for f in ('ORGANIZE/ORGANIL.BMP','ORGANIZE/ORGANIR.BMP'):
    v=pic(f)
    for y,t in ((44,'Machine'),(62,'Mode'),(81,'OK')):
        z=v.find(orig(o,254,y+2,318,y+15),1)
        if z: X,Y=z[0]; v.paste(X,Y,o,254,y+2,318,y+15); print(f,t,z)
# ---- lists
CY=lambda r,g,b:(g>200)&(b>200)&(r<190)
G=pic('INFO/GRP_PRT.BMP'); U=pic('INFO/UNI_PRT.BMP'); ig=pic('INFO/INFO_GRP.BMP'); iu=pic('INFO/INFO_UNI.BMP')
CY=lambda r,g,b:(g>185)&(b>200)&(r<215)
def head(q,big,L):
    # the big list page holds a dimmed copy of the same headings: find each, learn its colours, then redo it the same way
    y=[k for k in range(60,100) if 1]
    for x0,y0,x1,y1,t in L:
        w,h=x1-x0-3,y1-y0-4; P0=orig(q,x0+2,y0+2,x0+2+w,y0+2+h).astype(np.float32).sum(2); H=big.p[big.o[60:110]].astype(np.float32).sum(2)
        r=cv2.matchTemplate(H,P0,cv2.TM_CCOEFF_NORMED); _,v,_,(X,Y)=cv2.minMaxLoc(r); Y+=60
        q.rows(x0+2,y0+2,x1-2,y1-2,CY,0); q.text(x0+1,y0,x1-1,y1-1,t,'reg' if x1-x0>50 else 'nrg',11,(128,255,255))
        k=big.p[big.o[Y:Y+h,X:X+w]].astype(float); g=orig(q,x0+2,y0+2,x0+2+w,y0+2+h).astype(float); f=np.linalg.lstsq(np.c_[g.reshape(-1,3),np.ones(w*h)],k.reshape(-1,3),rcond=None)[0]
        n=q.p[q.a[y0+2:y0+2+h,x0+2:x0+2+w]].reshape(-1,3); big.a[Y:Y+h,X:X+w]=big.near((np.c_[n,np.ones(w*h)]@f).clip(0,255)).reshape(h,w); big.rects.append((X,Y,X+w,Y+h)); print(t,round(v,3),X,Y)
head(G,ig,[(0,0,139,19,'Squad'),(0,19,115,38,'Captain'),(0,38,47,57,'Command'),(47,38,99,57,'Units'),(0,57,65,76,'Score'),(65,57,136,76,'Squad Atk'),(0,76,71,95,'Squad Def')])
head(U,iu,[(0,0,137,19,'Pilot'),(0,19,122,38,'Machine'),(0,38,46,57,'Level'),(46,38,94,57,'EXP'),(0,57,74,76,'HP'),(74,57,120,76,'Evasion'),(0,76,65,95,'Action Pts'),(65,76,111,95,'Defense')])
s0=pic('INFO/INFO_ST0.BMP')
for i,t in enumerate(('Machines',"Captain's Command",'Squad Attack','Squad Defense','Score Gained','Total Score')):
    y=52+21*i; s0.cols(56,y-1,165,y+20,180,2); s0.text(60,y,170,y+18,t,'sans',11,(255,255,255),al='l')
for x0,y0,t in ((63,403,'HP'),(63,427,'AP'),(208,403,'EV'),(208,427,'DF')): tag(s0,x0,y0,x0+21,y0+19,t)
# ---- results
rp=lambda r,g,b:(r>g+45)&(r>b-10)&(r>110)
def title(f,x0,y0,x1,y1,t,sz=26):
    v=pic(f); v.inp(x0+3,y0+2,x1-3,y1-2,rp,1,4); v.text(x0,y0,x1,y1,t,'ser',sz,(255,20,60),out=(255,170,190),aa=True)
title('RESULT/RWINDO00.BMP',192,3,343,34,'Kills'); title('RESULT/RWINDO04.BMP',89,3,394,34,'Score Ranking'); title('RESULT/RWINDO05.BMP',89,3,394,34,'Total Score Ranking')
title('RESULT/RWINDO07.BMP',149,3,454,34,'New Machines'); title('RESULT/RWINDO08.BMP',147,3,452,34,'Kill Ranking'); title('RESULT/RWINDO09.BMP',147,3,452,34,'Total Kill Ranking')
r1=pic('RESULT/RWINDO01.BMP')
for x0,y0,x1,t in ((177,22,277,'shot down!'),(146,54,246,'Level'),(288,54,388,'EXP')):
    r1.inp(x0+15,y0+3,x1-15,y0+19,lambda r,g,b:(abs(r-b)>18)|(r+g+b<300),2,5); r1.text(x0,y0,x1,y0+22,t,'sans',11,FIRE,sh=(60,60,60),gx=True)
r7=pic('RESULT/RWINDO07.BMP')
for x0,y0,x1,src,t in ((102,78,144,150,'Level'),(102,98,148,154,'HP'),(203,78,247,254,'Mobility'),(203,98,247,254,'Evasion'),(203,118,247,254,'Defense')):
    P0=orig(r7,x0,y0+1,x1,y0+14); H=r7.find(P0,1); print('RW07',t,H)
    r7.cols(x0,y0+1,x1,y0+17,src,2); r7.text(x0,y0,src+8,y0+15,t,'nar',12,FIRE,sh=(60,60,60),gx=True,al='l')
    for X,Y in H:
        if (X,Y)!=(x0,y0+1): r7.paste(X,Y,r7,x0,y0+1,src+4,y0+17)
r3=pic('RESULT/RWINDO03.BMP')
for i,t in enumerate(('Enemies Downed','Squads Destroyed','Objective','Score Gained','Total Score')):
    y=(82,141,200,261,320)[i]; r3.inp(31,y+2,198,y+42,rp,1,4); r3.text(33,y,197,y+44,t,'ser',26,(255,20,50),out=(255,170,190) if i<3 else (255,130,70),aa=True)
r3.inp(135,19,293,58,lambda r,g,b:(r>150)|(r+g+b<330),1,4); r3.text(133,17,295,60,'S c o r e','ser',34,(255,255,255),out=(30,30,70),aa=True)
# ---- save screen
S=pic('SYSTEM/SYSTEM2.BMP')
for i in range(5):
    y=62+51*i
    S.inp(62,y+8,148,y+38,lambda r,g,b:(r>g+60)&(r>b*0.75)|(r+g+b<200)|((r>200)&(b<120)),2,4)
    S.text(66-i,y+5,146-i,y+42,'AREA','ital',25,((255,0,255),(255,150,0)),sh=(40,30,60),aa=True)
    dk=lambda r,g,b:(r<140)&(g<100)
    for x0,x1,yy,t,al in ((185,237,2,'Level','l'),(280,352,2,'Stage','r'),(464,520,2,'part','l'),(185,275,25,'Saved on','l'),(299,320,25,'/','l'),(355,373,25,'/','l'),(409,428,25,'','l'),(461,480,25,':','l'),(515,534,25,':','l'),(568,589,25,'','l')):
        S.inp(x0,y+yy,x1,y+yy+19,dk,3,3)
        if t: S.text(x0+3 if al=='l' else x0,y+yy,x1-(3 if al=='r' else 0),y+yy+18,t,'lib',16,(20,10,130),aa=True,al=al)
# ---- title screen and the last picture
M=pic('SYSTEM/MENU.BMP'); wh=lambda r,g,b:(r>125)&(g>125)&(b>125)
M.inp(196,426,460,478,wh,2,4); M.inp(196,408,300,430,wh,2,4); M.inp(345,408,460,430,wh,2,4)
for y,t in ((425,'© 1998 BIG WEST'),(441,'© 1998 UPSTAR'),(457,'Translation by shadwolf-labs')): M.text(180,y,466,y+17,t,'lib',15,(255,255,255),out=(10,20,60),aa=True)
E_=pic('SYSTEM/ENDING.BMP')
# ---- town map
A=pic('MAP/AVGMAP.BMP'); GR=lambda r,g,b:(g>200)&(r<90)&(b<90)
def lab(x0,y0,x1,y1): A.inp(x0,y0,x1,y1,GR,1,3)
BX=dict(hq=(60,63,163,151),ka=(221,14,268,53),pk=(168,67,295,138),do=(51,173,114,228),am=(355,109,434,172),co=(462,91,549,178),sy=(230,241,285,280),sh=(338,184,441,279),de=(488,180,567,283))

TI=dict(hq=(0,289,105,376),co=(106,289,194,376),sh=(195,289,299,384),de=(300,289,380,392),am=(381,289,460,352),pk=(462,289,590,361),do=(381,354,445,409),ka=(446,361,494,401),sy=(495,361,551,401))
LA=dict(hq=(57,52,142,67),ka=(202,5,259,21),pk=(226,127,296,143),do=(50,219,95,235),am=(332,101,432,127),co=(445,83,540,98),sy=(217,231,274,246),sh=(332,265,376,281),de=(479,269,524,285))
TX=dict(hq=[('U.N. Forces HQ',60,53,'l')],ka=[("Karen's Home",204,5,'l')],pk=[('Hoshigaoka Park',294,128,'r')],do=[('Dormitory',53,220,'l')],am=[('Amusement',334,101,'l'),('Park',334,113,'l')],co=[('Concert Hall',448,84,'l')],sy=[('System',220,232,'l')],sh=[('Shopping',334,266,'l')],de=[('Lookout',482,270,'l')])
def draw(ox,oy,clip,k):
    for t,x,y,al in TX[k]:
        f=ImageFont.truetype(FN['sans'],11); w=int(f.getlength(t))+1; x=x if al=='l' else x-w
        A.text(x+ox,y+oy,x+ox+w+4,y+oy+13,t,'sans',11,(60,250,20),out=(0,0,0),al='l',clip=clip)
def line(k,ox,oy,clip,th=1):
    x0,y0,x1,y1=BX[k]; g=A.near((60,250,20))[0]; c=np.zeros(A.a.shape,bool); c[clip[1]:clip[3],clip[0]:clip[2]]=1; m=np.zeros_like(c)
    for y in (y0+oy,y1+oy):
        if 0<=y<410: m[y,x0+ox:x1+ox+1]=1
    for x in (x0+ox,x1+ox):
        if 0<=x<640: m[y0+oy:y1+oy+1,x]=1
    A.a[m&c]=g
oo=A.a.copy(); g0=(lambda q:(q[...,1]>200)&(q[...,0]<90)&(q[...,2]<90))(A.rgb().astype(int))
for k,(x0,y0,x1,y1) in LA.items():
    A.inp(x0,y0,x1,y1,lambda r,g,b:(g>150)&(r<100)&(b<100),2,4)
for k in LA: line(k,0,0,(0,0,640,287)); draw(0,0,(0,0,640,287),k)
for k,(x0,y0,x1,y1) in TI.items():
    # where does the label sit in the highlighted copy? find the best shift
    a,b_=x0-BX[k][0],y0-BX[k][1]; best=(-1,0,0)
    for dx in range(-3,4):
        for dy in range(-3,4):
            lx0,ly0,lx1,ly1=[v+w for v,w in zip(LA[k],(a+dx,b_+dy)*2)]; cx0,cy0,cx1,cy1=max(lx0,x0+3),max(ly0,y0+3),min(lx1,x1-3),min(ly1,y1-3)
            if cx1<=cx0 or cy1<=cy0: continue
            n=(g0[cy0:cy1,cx0:cx1]&g0[cy0-b_-dy:cy1-b_-dy,cx0-a-dx:cx1-a-dx]).sum()
            if n>best[0]: best=(n,dx,dy)
    n,dx,dy=best; dx=dy=0
    lx0,ly0,lx1,ly1=[v+w for v,w in zip(LA[k],(a+dx,b_+dy)*2)]; cl=(x0+2,y0+2,x1-2,y1-2); r=(max(lx0,cl[0]),max(ly0,cl[1]),min(lx1,cl[2]),min(ly1,cl[3]))
    if r[2]>r[0] and r[3]>r[1]: A.inp(*r,lambda r,g,b:(g>150)&(r<100)&(b<100),2,4); draw(a+dx,b_+dy,cl,k)
A.rects=[(0,0,640,410)]
