/* Since 1983: come back safely after the Windows key or Alt+Tab. Part of the English build, by shadwolf-labs.
   Compiled to a fixed address and added to MACROSS.EXE as section .eng by tools/build.py. No C library. */
#define CINTERFACE
#include <windows.h>
#include <ddraw.h>
#define IAT(t,a) (*(__typeof__(t)*)(a))
#define G(t,a) (*(t*)(a))
#define HWNDG G(HWND,0x4a3b00)
#define DD    G(LPDIRECTDRAW,0x49dc7c)
#define PRIM  G(LPDIRECTDRAWSURFACE,0x4abff8)
#define BACK  G(LPDIRECTDRAWSURFACE,0x495c14)
#define PEEK  IAT(BOOL(WINAPI*)(MSG*,HWND,UINT,UINT,UINT),0x4bc764)
#define TRANS IAT(BOOL(WINAPI*)(const MSG*),0x4bc7b8)
#define DISP  IAT(LRESULT(WINAPI*)(const MSG*),0x4bc7b4)
#define KEYS  IAT(SHORT(WINAPI*)(int),0x4bc768)
#define TICK  IAT(DWORD(WINAPI*)(void),0x4bc5c4)
#define LOADL IAT(HMODULE(WINAPI*)(LPCSTR),0x4bc628)
#define GPA   IAT(FARPROC(WINAPI*)(HMODULE,LPCSTR),0x4bc62c)
static BOOL (WINAPI*iconic)(HWND)=(void*)1; static void (WINAPI*slp)(DWORD)=(void*)1; static void (WINAPI*ex)(UINT)=(void*)1; static HWND (WINAPI*fg)(void)=(void*)1;
static LPDIRECTDRAWSURFACE snap[2]={(void*)1,(void*)1}; static DWORD last=1, have=2, busy=2;
static void init(void){ HMODULE u,k; if(iconic!=(void*)1)return; u=LOADL("user32.dll"); k=LOADL("kernel32.dll");
  iconic=(void*)GPA(u,"IsIconic"); fg=(void*)GPA(u,"GetForegroundWindow"); slp=(void*)GPA(k,"Sleep"); ex=(void*)GPA(k,"ExitProcess"); snap[0]=snap[1]=0; have=0; busy=0; last=0; }
static void pump(void){ MSG m; while(PEEK(&m,0,0,0,PM_REMOVE)){ if(m.message==WM_QUIT)ex(0); TRANS(&m); DISP(&m); } }
static void put(LPDIRECTDRAWSURFACE to,LPDIRECTDRAWSURFACE from){ to->lpVtbl->Blt(to,0,from,0,DDBLT_WAIT,0); }
static int lost(void){ return PRIM && PRIM->lpVtbl->IsLost(PRIM)!=DD_OK; }
/* wait until the game has the screen again, then take back the drawing memory and show the last picture */
static void back(void){ int n=0; if(busy||!HWNDG||!DD||!PRIM)return; busy=1;
  for(;;){ while(iconic(HWNDG)){ pump(); slp(30); n=0; }
    if(PRIM->lpVtbl->Restore(PRIM)==DD_OK && !lost()) break;
    pump(); slp(30); if(++n>300) break; }
  if(BACK)BACK->lpVtbl->Restore(BACK); { LPDIRECTDRAWPALETTE p=G(LPDIRECTDRAWPALETTE,0x4abff4); if(p){ PRIM->lpVtbl->SetPalette(PRIM,p); } }
  if(have){ if(BACK)put(BACK,snap[1]); put(PRIM,snap[0]); }
  busy=0; }
static void keep(void){ int i; DDSURFACEDESC d; DWORD t=TICK(); if(t-last<200||!PRIM||!BACK||!DD)return; last=t; if(fg()!=HWNDG)return;
  for(i=0;i<2;i++) if(!snap[i]){ char*p=(char*)&d; int k; for(k=0;k<(int)sizeof d;k++)((volatile char*)p)[k]=0; d.dwSize=sizeof d; d.dwFlags=DDSD_CAPS|DDSD_WIDTH|DDSD_HEIGHT; d.dwWidth=640; d.dwHeight=480; d.ddsCaps.dwCaps=DDSCAPS_OFFSCREENPLAIN|DDSCAPS_SYSTEMMEMORY;
    if(DD->lpVtbl->CreateSurface(DD,&d,&snap[i],0)!=DD_OK){ snap[i]=0; return; } }
  if(lost())return; put(snap[0],PRIM); put(snap[1],BACK); have=1; }
/* The space bar also moves messages on. Only in the loop that waits for a click on a message (it calls from 0x414151): story text, turn
   messages, goals. Menus, maps and YES/NO boxes have loops of their own and never get here. One press, one message; holding it does nothing more. */
static DWORD msgt=1; static int down=1;
static int space(void){ DWORD t=TICK(); int k=KEYS(VK_SPACE), now=(k&0x8000)!=0, r=0;
  if(t-msgt<=300) r=(now||(k&1))&&!down;      /* a longer gap means a new message: a press from before it does not count */
  down=now; msgt=t; return r; }
__attribute__((section(".entry"),used)) BOOL WINAPI my_peek(MSG*m,HWND h,UINT a,UINT b,UINT r){ init(); if(!busy){ if(HWNDG && (iconic(HWNDG)||lost())) back(); else keep(); } { BOOL got=PEEK(m,h,a,b,r);
  if(!got && __builtin_return_address(0)==(void*)0x414157 && fg()==HWNDG && space()){ m->hwnd=HWNDG; m->message=WM_LBUTTONDOWN; m->wParam=MK_LBUTTON; m->lParam=0; return 1; }
  return got; } }
__attribute__((section(".entry"),used)) int my_restore(void){ init(); if(!busy) back(); return 1; }   /* replaces the game's own 'surfaces lost' step */
__attribute__((section(".entry"),used)) int my_flip(void){ HRESULT h; init(); for(;;){ h=PRIM->lpVtbl->Flip(PRIM,0,DDFLIP_WAIT); if(h==DD_OK)return 1; if(h!=DDERR_WASSTILLDRAWING){ back(); pump(); slp(10);} } }
