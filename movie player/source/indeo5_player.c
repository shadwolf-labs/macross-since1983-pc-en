/* Joins FFmpeg's Indeo 5 decoder (indeo5 folder, LGPL 2.1 or later) to the movie player. */
#include "ivi_shim.h"
static const uint8_t ff_zigzag_direct[64]={0,1,8,16,9,2,3,10,17,24,32,25,18,11,4,5,12,19,26,33,40,48,41,34,27,20,13,6,7,14,21,28,35,42,49,56,57,50,43,36,29,22,15,23,30,37,44,51,58,59,52,45,38,31,39,46,53,60,61,54,47,55,62,63};
#include "indeo5/ivi.h"
#include "indeo5/ivi_dsp.h"
#include "indeo5/ivi_dsp.c"
#include "indeo5/ivi.c"
#include "indeo5/indeo5.c"
typedef struct { AVCodecContext c; IVI45DecContext d; AVFrame f; } Ind5;
void indeo5_free(void*v){ Ind5*x=v; int i; if(!x)return; ff_ivi_decode_close(&x->c); for(i=0;i<3;i++)free(x->f.data[i]); free(x); }
void*indeo5_new(int w,int h){ Ind5*x=calloc(1,sizeof*x); int i; if(!x)return 0; x->c.priv_data=&x->d;x->c.width=w;x->c.height=h;
    for(i=0;i<3;i++){x->f.linesize[i]=(i?(w+3)/4:w)+64;x->f.data[i]=calloc(x->f.linesize[i],(i?(h+3)/4:h)+64);if(!x->f.data[i]){indeo5_free(x);return 0;}}
    if(decode_init(&x->c)<0){indeo5_free(x);return 0;} return x; }
int indeo5_decode(void*v,const uint8_t*b,int n,uint8_t**p,int*ls){ Ind5*x=v; AVPacket k={b,n}; int got=0,i,r=ff_ivi_decode_frame(&x->c,&x->f,&got,&k); for(i=0;i<3;i++){p[i]=x->f.data[i];ls[i]=x->f.linesize[i];} return r>=0&&got; }
