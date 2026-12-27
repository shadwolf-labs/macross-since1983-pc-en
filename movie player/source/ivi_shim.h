/* Stand-ins for the parts of FFmpeg that indeo5.c, ivi.c and ivi_dsp.c use (little-endian bit reader, code tables). */
#ifndef IVI_SHIM_H
#define IVI_SHIM_H
#include "ff_shim.h"
#undef skip_bits
#define init_get_bits  ivi_init_get_bits_
#define av_assert0(x) do{ if(!(x)) return AVERROR_INVALIDDATA; }while(0)
#define av_fallthrough ((void)0)
#define av_always_inline inline
#define avpriv_report_missing_feature(...) ((void)0)
#define AV_CODEC_ID_INDEO4 4
#define FFSIGN(a) ((a)>0?1:-1)
#define av_calloc(n,s) calloc((n),(s))
#define av_mallocz(n) calloc(1,(n))
#define av_image_check_size2(w,h,m,f,l,c) av_image_check_size(w,h,0,c)
#define av_frame_move_ref(a,b) ((void)0)
#define av_frame_unref(a) ((void)0)
#define av_frame_free(a) ((void)0)
static inline uint8_t av_clip_uint8(int a){return a<0?0:a>255?255:a;}
static inline int av_clip(int a,int l,int h){return a<l?l:a>h?h:a;}
static inline unsigned av_clip_uintp2(int a,int p){int m=(1<<p)-1;return a<0?0:a>m?m:a;}
/* bits are taken from the low end of each byte first */
#define get_bits le_get_bits
#define get_bits_long le_get_bits
#define get_bits1(g) le_get_bits(g,1)
#define show_bits le_show_bits
#define skip_bits(g,n) ((g)->index+=(n))
static inline int init_get_bits8(GetBitContext*g,const uint8_t*b,int n){ if(n<0||n>(1<<27)||!b) return AVERROR_INVALIDDATA; g->buffer=b;g->index=0;g->size_in_bits=n*8;return 0;}
static inline unsigned le_show_bits(const GetBitContext*g,int n){ unsigned p=g->index>>3,e=g->size_in_bits>>3; int i; uint64_t v=0;
    if(p+8<=e) v=AV_RN64(g->buffer+p); else for(i=0;i<8&&p+i<e;i++) v|=(uint64_t)g->buffer[p+i]<<(8*i);
    v>>=g->index&7; return n<32?(unsigned)v&((1u<<n)-1):(unsigned)v; }
static inline unsigned le_get_bits(GetBitContext*g,int n){ unsigned v=le_show_bits(g,n); g->index+=n; return v; }
typedef struct {int16_t sym,len;} VLCElem;
typedef struct VLC {int bits; VLCElem*table; int table_size,table_allocated;} VLC;
enum {VLC_INIT_USE_STATIC=1,VLC_INIT_OUTPUT_LE=2};
static inline int ivi_vlc_init(VLC*v,int nb,int n,const uint8_t*len,const uint16_t*code,int flags){ int i,j,k,size=1<<nb;
    if(!(flags&VLC_INIT_USE_STATIC)) v->table=malloc(size*sizeof(VLCElem)); if(!v->table) return AVERROR(ENOMEM);
    for(i=0;i<size;i++){v->table[i].sym=-1;v->table[i].len=0;} v->bits=nb;v->table_size=size;
    for(i=0;i<n;i++){ unsigned c=code[i],r=0; for(j=0;j<len[i];j++) r|=((c>>j)&1)<<(len[i]-1-j); for(k=r;k<size;k+=1<<len[i]){v->table[k].sym=i;v->table[k].len=len[i];} }
    return 0; }
#define vlc_init(v,nb,n,b,bw,bs,c,cw,cs,f) ivi_vlc_init(v,nb,n,b,c,f)
#define ff_vlc_free(v) (free((v)->table),(v)->table=0)
static inline int get_vlc2(GetBitContext*g,const VLCElem*t,int nb,int depth){ VLCElem e=t[le_show_bits(g,nb)]; (void)depth; g->index+=e.len; return e.sym; }
#endif
