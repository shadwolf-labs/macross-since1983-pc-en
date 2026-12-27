/* MacrossMovies.dll - optional movie player for three Windows games on modern PCs:
     MACROSS Another Story (Upstar, 1999), MACROSS: Since 1983 (Upstar, 1998)
     and Super Dimension Fortress Macross VO (Bothtec, 2001)
   The English versions of these games look for this file beside the game. If it is there, the movies play inside the game's
   own screen. If it is not there, the games skip their movies. Nothing else in the games depends on it.
   It plays the game's ORIGINAL .avi files (Microsoft Video 1, Cinepak, Indeo 3, Indeo 5, PCM sound). It does not write files or use the network.
   Indeo 3 and Indeo 5 decoders: indeo3.c and the indeo5 folder, from FFmpeg (LGPL 2.1 or later).
   Build: i686-w64-mingw32-gcc -O2 -s -shared -static-libgcc -o MacrossMovies.dll MacrossMovies.c indeo3.c indeo5_player.c MacrossMovies.def -lgdi32 -lwinmm */
#include <windows.h>
#include <mmsystem.h>
#include <stdlib.h>
#include <string.h>
#define DEVID 0x7A53
#define PLAY_MAGIC 0x504C4159      /* Another Story: play an in-story movie from start to end */
#define STYLE_83 0xD0000002      /* the window styles Since 1983 and VO ask for: this is how the games are told apart */
#define STYLE_VO 0x5000010A
typedef unsigned char u8; typedef unsigned short u16; typedef unsigned int u32;
void *indeo3_new(int w,int h); int indeo3_decode(void*,const u8*,int,u8**,int*); void indeo3_free(void*);
void *indeo5_new(int w,int h); int indeo5_decode(void*,const u8*,int,u8**,int*); void indeo5_free(void*);
typedef struct { u8 y[4], u, v; } Vec;               /* u,v already +128 removed when used */
typedef struct {
    u8 *file; u32 size; int w,h,nf; double fps; u32 *voff,*vlen; u8 *pcm; u32 npcm; WAVEFORMATEX wf; int codec;
    u32 *pix; Vec (*cb)[2][256]; int cur;            /* pix: 32-bit top-down */
    void*ind; HWAVEOUT wo; WAVEHDR hd; DWORD t0; int playing, done;
} Movie;
static u32 r32(const u8*p){return p[0]|p[1]<<8|p[2]<<16|(u32)p[3]<<24;}
static u32 b16(const u8*p){return p[0]<<8|p[1];}
static u32 b24(const u8*p){return p[0]<<16|p[1]<<8|p[2];}
/* ---- AVI ---- */
static void walk(Movie*m,u32 a,u32 e,int pass,int*nv,u32*na,int*st){
    while(a+8<=e){ u8*p=m->file+a; u32 n=r32(p+4); u32 b=a+8; if(n>e-b) n=e-b;
        if(!memcmp(p,"LIST",4)&&n>=4) walk(m,b+4,b+n,pass,nv,na,st);
        else if(!memcmp(p,"strh",4)&&n>=28){ *st=0; if(!memcmp(p+8,"vids",4)){*st=1; if(r32(p+28)) m->fps=(double)r32(p+32)/r32(p+28);} else if(!memcmp(p+8,"auds",4)) *st=2; }
        else if(!memcmp(p,"strf",4)){ if(*st==1&&n>=40){ m->w=r32(p+12); m->h=abs((int)r32(p+16)); u8*c=p+24; m->codec=(c[0]|32)=='i'&&(c[1]|32)=='v'&&c[2]=='3'?3:(c[0]|32)=='i'&&(c[1]|32)=='v'&&c[2]=='5'?5:(c[0]|32)=='c'&&(c[1]|32)=='v'?2:((c[0]|32)=='c'||(c[0]|32)=='m')&&(p[22]==16)?1:0; }
            else if(*st==2&&n>=16){ memcpy(&m->wf,p+8,16); m->wf.cbSize=0; } }
        else if(p[0]>='0'&&p[0]<='9'&&p[1]>='0'&&p[1]<='9'){
            if(p[2]=='d'||(p[2]=='i'&&p[3]=='d')){ if(pass){m->voff[*nv]=b;m->vlen[*nv]=n;} (*nv)++; }
            else if(p[2]=='w'&&p[3]=='b'){ if(pass) memcpy(m->pcm+*na,m->file+b,n); *na+=n; } }
        a=b+n+(n&1);
    }
}
static void movie_free(Movie*m){ if(!m)return; if(m->wo){waveOutReset(m->wo);waveOutUnprepareHeader(m->wo,&m->hd,sizeof m->hd);waveOutClose(m->wo);}
    if(m->codec==5) indeo5_free(m->ind); else indeo3_free(m->ind); free(m->file);free(m->voff);free(m->vlen);free(m->pcm);free(m->pix);free(m->cb);free(m);}
static Movie*movie_open(const char*fn){
    Movie*m=calloc(1,sizeof*m); DWORD g=0; int nv=0,st=0; u32 na=0;
    HANDLE f=CreateFileA(fn,GENERIC_READ,FILE_SHARE_READ,0,OPEN_EXISTING,0,0); if(f==INVALID_HANDLE_VALUE){free(m);return 0;}
    m->size=GetFileSize(f,0); m->file=malloc(m->size+64); if(!m->file||!ReadFile(f,m->file,m->size,&g,0)) g=0; CloseHandle(f);
    if(g<64||memcmp(m->file,"RIFF",4)){movie_free(m);return 0;}
    memset(m->file+g,0,64); m->size=g;
    walk(m,12,g,0,&nv,&na,&st);
    if(!nv||!m->codec||m->w<4||m->h<4||m->w>2048||m->h>2048||m->fps<=0){movie_free(m);return 0;}
    m->voff=calloc(nv,4);m->vlen=calloc(nv,4);m->pcm=malloc(na+4);m->pix=calloc((m->w+8)*(m->h+8),4);m->cb=calloc(64,sizeof*m->cb);
    m->nf=nv; m->npcm=na; nv=0;na=0;st=0; walk(m,12,g,1,&nv,&na,&st); m->cur=-1; return m;
}
/* ---- Microsoft Video 1, 16 bit ---- */
static u32 c15(u32 c){u32 r=c>>10&31,g=c>>5&31,b=c&31;return (r<<3|r>>2)<<16|(g<<3|g>>2)<<8|(b<<3|b>>2);}
static void msv1(Movie*m,const u8*s,const u8*e){
    int skip=0,bx,by,x,y;
    for(by=m->h/4-1;by>=0;by--)for(bx=0;bx<m->w/4;bx++){
        u32 c[8]; int k,n; if(skip){skip--;continue;} if(s+2>e)return;
        k=s[0]|s[1]<<8; s+=2; u32*o=m->pix+(by*4+3)*m->w+bx*4;   /* bottom row first */
        if((k&0xFC00)==0x8400){ skip=(k&0x3FF)-1; if(skip<0)skip=0; continue; }
        if(k<0x8000){ if(s+4>e)return; n=2; if((s[0]|s[1]<<8)&0x8000){n=8; if(s+16>e)return;}
            for(x=0;x<n;x++) c[x]=c15(s[2*x]|s[2*x+1]<<8); s+=2*n;
            for(y=0;y<4;y++)for(x=0;x<4;x++,k>>=1){ int i=(k&1)^1; if(n==8) i+=(y>>1)*4+(x>>1)*2; o[x-y*m->w]=c[i]; }
        } else { u32 v=c15(k); for(y=0;y<4;y++)for(x=0;x<4;x++) o[x-y*m->w]=v; }
    }
}
/* ---- Cinepak ---- */
static u32 yuv(int y,int u,int v){ u-=128;v-=128; int r=y+2*v,g=y-u/2-v,b=y+2*u;
    #define C(q) (q<0?0:q>255?255:q)
    return C(r)<<16|C(g)<<8|C(b); }
static void codebook(Vec*cb,int id,const u8*s,const u8*e){
    int n=(id&4)?4:6,i,k; u32 flag=0,mask=0;
    for(i=0;i<256;i++){
        if(id&1){ if(!(mask>>=1)){ if(s+4>e)return; flag=b16(s)<<16|b16(s+2); s+=4; mask=0x80000000; } if(!(flag&mask)) continue; }
        if(s+n>e)return; for(k=0;k<4;k++)cb[i].y[k]=s[k];
        if(n==6){cb[i].u=s[4]+128;cb[i].v=s[5]+128;}else cb[i].u=cb[i].v=128; s+=n;
    }
}
static void vectors(Movie*m,Vec (*cb)[256],int id,const u8*s,const u8*e,int x1,int y1,int x2,int y2){
    u32 flag=0,mask=0; int x,y,i,k; 
    #define BIT(r) { if(!(mask>>=1)){ if(s+4>e)return; flag=b16(s)<<16|b16(s+2); s+=4; mask=0x80000000; } r=(flag&mask)!=0; }
    for(y=y1;y<y2;y+=4)for(x=x1;x<x2;x+=4){ int upd=1,v4=0; if(y+4>m->h||x+4>m->w) {}
        if(id&1) BIT(upd); if(!upd) continue; if(!(id&2)) BIT(v4);
        u32 o[16];
        if(!v4){ if(s>=e)return; Vec*c=&cb[0][*s++]; for(i=0;i<4;i++){ u32 p=yuv(c->y[i],c->u,c->v); int q=(i>>1)*8+(i&1)*2; o[q]=o[q+1]=o[q+4]=o[q+5]=p; } }
        else { if(s+4>e)return; for(k=0;k<4;k++){ Vec*c=&cb[1][*s++]; for(i=0;i<4;i++) o[(k>>1)*8+(k&1)*2+(i>>1)*4+(i&1)]=yuv(c->y[i],c->u,c->v); } }
        for(i=0;i<16;i++){ int X=x+(i&3),Y=y+(i>>2); if(X<m->w&&Y<m->h&&X>=0&&Y>=0) m->pix[Y*m->w+X]=o[i]; }
    }
}
static void cinepak(Movie*m,const u8*s,const u8*e){
    int fl,ns,i,y0=0; if(s+10>e)return; fl=s[0]; ns=b16(s+8); s+=10; if(ns>64)ns=64;
    if(s+6<=e&&s[0]==0xFE&&s[1]==0) s+=6;
    for(i=0;i<ns&&s+12<=e;i++){
        u32 n=b24(s+1); int y1=b16(s+4),x1=b16(s+6),y2=b16(s+8),x2=b16(s+10); const u8*p=s+12,*q;
        if(n<12||n>(u32)(e-s)) n=e-s; q=s+n;
        if(!y1){y1=y0;y2+=y0;} if(i&&!(fl&1)) memcpy(m->cb[i],m->cb[i-1],sizeof m->cb[i]);
        while(p+4<=q){ int id=p[0]; u32 k=b24(p+1); const u8*r; if(k<4)break; if(k>(u32)(q-p))k=q-p; r=p+k;
            if((id&0xF8)==0x20) codebook(m->cb[i][(id&2)?0:1],id,p+4,r);
            else if(id>=0x30&&id<=0x32) vectors(m,m->cb[i],id,p+4,r,x1,y1,x2,y2);
            p=r; }
        y0=y2; s=q;
    }
}
static void ind3(Movie*m,const u8*s,const u8*e){ u8*p[3]; int ls[3],x,y; if(!m->ind) m->ind=(m->codec==5?indeo5_new:indeo3_new)(m->w,m->h); if(!m->ind||!(m->codec==5?indeo5_decode:indeo3_decode)(m->ind,s,e-s,p,ls)) return;
    for(y=0;y<m->h;y++)for(x=0;x<m->w;x++){ int Y=(p[0][y*ls[0]+x]-16)*298,U=p[1][(y>>2)*ls[1]+(x>>2)]-128,V=p[2][(y>>2)*ls[2]+(x>>2)]-128,r=(Y+409*V+128)>>8,g=(Y-100*U-208*V+128)>>8,b=(Y+516*U+128)>>8; m->pix[y*m->w+x]=C(r)<<16|C(g)<<8|C(b); } }
static int decode_to(Movie*m,int f){ int ch=0; if(f>=m->nf)f=m->nf-1;
    while(m->cur<f){ m->cur++; ch=1; if(m->vlen[m->cur]){ const u8*s=m->file+m->voff[m->cur]; (m->codec==1?msv1:m->codec>=3?ind3:cinepak)(m,s,s+m->vlen[m->cur]); } }
    return ch; }
/* ---- playback ---- */
static void start(Movie*m){
    m->playing=1; if(m->npcm&&m->wf.nAvgBytesPerSec&&waveOutOpen(&m->wo,WAVE_MAPPER,&m->wf,0,0,CALLBACK_NULL)==0){
        m->hd.lpData=(char*)m->pcm;m->hd.dwBufferLength=m->npcm-m->npcm%m->wf.nBlockAlign;
        if(waveOutPrepareHeader(m->wo,&m->hd,sizeof m->hd)||waveOutWrite(m->wo,&m->hd,sizeof m->hd)){waveOutClose(m->wo);m->wo=0;} } else m->wo=0;
    m->t0=timeGetTime(); }
/* the clock follows the sound card, but never waits on a sound card that does not move */
static double now(Movie*m){ double t=(timeGetTime()-m->t0)/1000.0; if(m->wo&&!(m->hd.dwFlags&WHDR_DONE)){ MMTIME q; q.wType=TIME_BYTES; if(!waveOutGetPosition(m->wo,&q,sizeof q)&&q.wType==TIME_BYTES){ double a=(double)q.u.cb/m->wf.nAvgBytesPerSec; if(a>t-0.5) return a; } } return t; }
static void draw(Movie*m,HDC dc,int W,int H){ BITMAPINFO bi; memset(&bi,0,sizeof bi); bi.bmiHeader.biSize=40;bi.bmiHeader.biWidth=m->w;bi.bmiHeader.biHeight=-m->h;bi.bmiHeader.biPlanes=1;bi.bmiHeader.biBitCount=32;
    SetStretchBltMode(dc,COLORONCOLOR); StretchDIBits(dc,0,0,W,H,0,0,m->w,m->h,m->pix,&bi,DIB_RGB_COLORS,SRCCOPY); GdiFlush(); }
typedef struct { void**v; } Com;
static void draw_surface(Movie*m,Com*s,int W,int H){ HDC dc=0; if(!s||IsBadReadPtr(s,4)||IsBadReadPtr(s->v,0x70)) return;
    if(((HRESULT(__stdcall*)(Com*,HDC*))s->v[17])(s,&dc)>=0&&dc){ draw(m,dc,W,H); ((HRESULT(__stdcall*)(Com*,HDC))s->v[26])(s,dc); } }
/* ================ Another Story: the movie runs by itself and tells the game when it is over ================ */
/* the game's screen surface, found the same way its own player finds it (MacrossAS.exe 0x41EC9E) */
static Com*surface_as(void){ DWORD*p=(DWORD*)0x461c84; int i; static const int o[4]={0x74,8,0,4};
    if((DWORD)GetModuleHandleA(0)!=0x400000) return 0;
    for(i=0;i<5;i++){ if(IsBadReadPtr(p,4)||!*p) return 0; if(i==4) break; p=(DWORD*)(*p+o[i]); } return (Com*)*p; }
static LRESULT CALLBACK proc_as(HWND w,UINT msg,WPARAM a,LPARAM l){
    Movie*m=(Movie*)GetWindowLongA(w,0); RECT r;
    switch(msg){
    case WM_USER+153: movie_free(m); m=l?movie_open((char*)l):0; SetWindowLongA(w,0,(LONG)m); SetTimer(w,1,10,0); return m?0:1;   /* MCIWNDM_OPENA */
    case WM_USER+100: return DEVID;                                                       /* MCIWNDM_GETDEVICEID */
    case WM_ERASEBKGND: GetClientRect(w,&r); if(!m) FillRect((HDC)a,&r,GetStockObject(BLACK_BRUSH)); return 1;
    case WM_PAINT: { PAINTSTRUCT ps; HDC dc=BeginPaint(w,&ps); GetClientRect(w,&r); if(m&&m->cur>=0) draw(m,dc,r.right,r.bottom); else FillRect(dc,&r,GetStockObject(BLACK_BRUSH)); EndPaint(w,&ps); return 0; }
    case WM_TIMER:
        if(!m){ KillTimer(w,1); PostMessageA(GetParent(w),MM_MCINOTIFY,MCI_NOTIFY_SUCCESSFUL,DEVID); return 0; }
        if(m->done) return 0; if(!m->playing) start(m);
        { double t=now(m); int f=(int)(t*m->fps); GetClientRect(w,&r);
          if(decode_to(m,f)){ HDC dc=GetDC(w); draw(m,dc,r.right,r.bottom); ReleaseDC(w,dc); draw_surface(m,surface_as(),r.right,r.bottom); }
          if(f>=m->nf){ m->done=1; KillTimer(w,1); PostMessageA(GetParent(w),MM_MCINOTIFY,MCI_NOTIFY_SUCCESSFUL,DEVID); } }
        return 0;
    case WM_CLOSE: DestroyWindow(w); return 0;
    case WM_DESTROY: KillTimer(w,1); SetWindowLongA(w,0,0); movie_free(m); return 0; }
    return DefWindowProcA(w,msg,a,l);
}
static void play_blocking(Com*s,const char*fn){ Movie*m=movie_open(fn); MSG q; if(!m) return; start(m);
    for(;;){ double t=now(m); int f=(int)(t*m->fps); if(decode_to(m,f)) draw_surface(m,s,640,480); if(f>=m->nf) break; PeekMessageA(&q,0,0,0,PM_NOREMOVE); Sleep(5); }
    movie_free(m); }
/* ================ Since 1983: the game says play, then keeps asking for the position until the end is reached ================ */
static Com*surface_83(void){ return (DWORD)GetModuleHandleA(0)==0x400000?*(Com**)0x4abff8:0; }
static int skip(void){ static int was=1; int k=0; static const int v[]={VK_LBUTTON,VK_RBUTTON,VK_ESCAPE,VK_RETURN,VK_SPACE}; int i,r; for(i=0;i<5;i++) if(GetAsyncKeyState(v[i])&0x8000) k=1; r=k&&!was; was=k; return r; }
static LRESULT CALLBACK proc_83(HWND w,UINT msg,WPARAM a,LPARAM l){
    Movie*m=(Movie*)GetWindowLongA(w,0); MSG q; int f;
    switch(msg){
    case WM_USER+153: movie_free(m); m=l?movie_open((char*)l):0; SetWindowLongA(w,0,(LONG)m); return m?0:1;   /* MCIWNDM_OPENA */
    case WM_USER+105: return m?m->nf:0;                                                   /* MCIWNDM_GETLENGTH */
    case MCI_PLAY: if(m){ skip(); start(m); } return 0;
    case WM_USER+102: if(!m) return 0;                                                    /* MCIWNDM_GETPOSITIONA */
        if(!m->playing) start(m); f=(int)(now(m)*m->fps);
        if(decode_to(m,f)) draw_surface(m,surface_83(),640,480);
        while(PeekMessageA(&q,0,0,0,PM_REMOVE)){ TranslateMessage(&q); DispatchMessageA(&q); }
        Sleep(4); return f>=m->nf||skip()?m->nf:f;
    case MCI_CLOSE: movie_free(m); SetWindowLongA(w,0,0); return 0;
    case WM_CLOSE: DestroyWindow(w); return 0;
    case WM_DESTROY: SetWindowLongA(w,0,0); movie_free(m); return 0; }
    return DefWindowProcA(w,msg,a,l);
}
/* ================ VO: the game says play, keeps asking for the position, and checks its own keys for skipping. Music comes from the game. ================ */
static LRESULT CALLBACK proc_vo(HWND w,UINT msg,WPARAM a,LPARAM l){
    Movie*m=(Movie*)GetWindowLongA(w,0); RECT r; int f;
    switch(msg){
    case WM_USER+153: movie_free(m); m=l?movie_open((char*)l):0; SetWindowLongA(w,0,(LONG)m); return 0;    /* MCIWNDM_OPENA. No movie: length 0, so the game goes on */
    case WM_USER+104: case WM_USER+105: return m?m->nf:0;                                 /* MCIWNDM_GETEND, GETLENGTH */
    case WM_USER+122: if(m&&!m->playing) start(m); return 0;                              /* MCIWNDM_PLAYFROM */
    case WM_USER+102: if(!m) return 0;                                                    /* MCIWNDM_GETPOSITIONA */
        if(!m->playing) start(m); f=(int)(now(m)*m->fps);
        if(decode_to(m,f)){ HDC dc=GetDC(w); GetClientRect(w,&r); draw(m,dc,r.right,r.bottom); ReleaseDC(w,dc); }
        Sleep(2); return f>=m->nf?m->nf:f;
    case WM_ERASEBKGND: return 1;
    case WM_PAINT: { PAINTSTRUCT ps; HDC dc=BeginPaint(w,&ps); GetClientRect(w,&r); if(m&&m->cur>=0) draw(m,dc,r.right,r.bottom); else FillRect(dc,&r,GetStockObject(BLACK_BRUSH)); EndPaint(w,&ps); return 0; }
    case MCI_CLOSE: movie_free(m); SetWindowLongA(w,0,0); return 0;
    case WM_CLOSE: DestroyWindow(w); return 0;
    case WM_DESTROY: SetWindowLongA(w,0,0); movie_free(m); return 0; }
    return DefWindowProcA(w,msg,a,l);
}
/* ================ the one function the games call ================ */
HWND __cdecl MCIWndCreateA(HWND parent,HINSTANCE hi,DWORD style,const char*file){
    static ATOM done; int s83=style==STYLE_83; HWND w;
    if(style==PLAY_MAGIC){ play_blocking((Com*)hi,file); return 0; }
    if(!done){ WNDCLASSA k; memset(&k,0,sizeof k); k.lpfnWndProc=s83?proc_83:style==STYLE_VO?proc_vo:proc_as;k.hInstance=hi;k.lpszClassName="MacrossMovie";k.cbWndExtra=4;k.hCursor=LoadCursorA(0,(char*)IDC_ARROW); done=RegisterClassA(&k); }
    w=CreateWindowExA(0,"MacrossMovie","",s83?WS_CHILD:WS_CHILD|WS_VISIBLE,0,0,0,0,parent,0,hi,0); return w; }
BOOL WINAPI DllMain(HINSTANCE h,DWORD r,void*x){ if(r==DLL_PROCESS_ATTACH) DisableProcessWindowsGhosting(); return TRUE; }
#ifdef TEST
#include <stdio.h>
int main(int c,char**v){ Movie*m=movie_open(v[1]); int i,j; if(!m) return 1; fprintf(stderr,"%dx%d %d frames %f fps pcm %u\n",m->w,m->h,m->nf,m->fps,m->npcm); FILE*o=fopen(v[2],"wb");
  for(i=0;i<m->nf;i++){ decode_to(m,i); fwrite(m->pix,4,m->w*m->h,o);} FILE*p=fopen(v[3],"wb"); fwrite(m->pcm,1,m->npcm,p); return 0; }
#endif
