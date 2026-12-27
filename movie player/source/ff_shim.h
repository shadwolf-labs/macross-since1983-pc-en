/* Stand-ins for the parts of FFmpeg that indeo3.c uses. */
#ifndef FF_SHIM_H
#define FF_SHIM_H
#include <stdint.h>
#include <stddef.h>
#include <stdlib.h>
#include <string.h>
#include <errno.h>
#include <limits.h>
#define av_cold
#define av_unused __attribute__((unused))
#define av_assert2(x) ((void)0)
#define av_log(...) ((void)0)
#define ff_dlog(...) ((void)0)
#define avpriv_request_sample(...) ((void)0)
#define AVERROR(e) (-(e))
#define AVERROR_INVALIDDATA (-1000)
#define AVERROR_PATCHWELCOME (-1001)
#define FFALIGN(x,a) (((x)+(a)-1)&~((a)-1))
#define FFMIN(a,b) ((a)>(b)?(b):(a))
#define FFMAX(a,b) ((a)>(b)?(a):(b))
#define FFMIN3(a,b,c) FFMIN(FFMIN(a,b),c)
#define FFMAX3(a,b,c) FFMAX(FFMAX(a,b),c)
#define FFSWAP(t,a,b) do{t s_=b;b=a;a=s_;}while(0)
#define FF_ARRAY_ELEMS(a) (sizeof(a)/sizeof((a)[0]))
#define MKBETAG(a,b,c,d) MKTAG(d,c,b,a)
#define MKTAG(a,b,c,d) ((a)|((b)<<8)|((c)<<16)|((unsigned)(d)<<24))
#define HAVE_BIGENDIAN 0
#define HAVE_FAST_64BIT 0
#define AV_CODEC_FLAG_GRAY 0
#define CONFIG_GRAY 0
typedef struct {uint16_t v;} __attribute__((packed,may_alias)) u16_; typedef struct {uint32_t v;} __attribute__((packed,may_alias)) u32_; typedef struct {uint64_t v;} __attribute__((packed,may_alias)) u64_;
#define AV_RN16(p) (((const u16_*)(p))->v)
#define AV_RN32(p) (((const u32_*)(p))->v)
#define AV_RN64(p) (((const u64_*)(p))->v)
#define AV_RN32A AV_RN32
#define AV_RN64A AV_RN64
#define AV_WN16A(p,x) (((u16_*)(p))->v=(x))
#define AV_WN32A(p,x) (((u32_*)(p))->v=(x))
#define AV_WN64A(p,x) (((u64_*)(p))->v=(x))
#define AV_COPY32U(d,s) AV_WN32A(d,AV_RN32(s))
#define AV_COPY64U(d,s) AV_WN64A(d,AV_RN64(s))
static inline void copy_block4(uint8_t*d,const uint8_t*s,ptrdiff_t ds,ptrdiff_t ss,int h){for(;h>0;h--,d+=ds,s+=ss)AV_COPY32U(d,s);}
static inline unsigned bytestream_get_byte(const uint8_t**b){return *(*b)++;}
static inline unsigned bytestream_get_le32(const uint8_t**b){unsigned v=AV_RN32(*b);*b+=4;return v;}
typedef struct {const uint8_t*buffer,*buffer_end;} GetByteContext;
static inline void bytestream2_init(GetByteContext*g,const uint8_t*b,int n){g->buffer=b;g->buffer_end=b+n;}
static inline void bytestream2_skip(GetByteContext*g,unsigned n){g->buffer+=FFMIN((unsigned)(g->buffer_end-g->buffer),n);}
static inline unsigned bs2_(GetByteContext*g,int n){unsigned v=0;int i;if(g->buffer_end-g->buffer<n){g->buffer=g->buffer_end;return 0;}for(i=0;i<n;i++)v|=(unsigned)g->buffer[i]<<(8*i);g->buffer+=n;return v;}
#define bytestream2_get_le32(g) bs2_(g,4)
#define bytestream2_get_le16(g) bs2_(g,2)
#define bytestream2_get_byte(g) bs2_(g,1)
typedef struct {const uint8_t*buffer;int index,size_in_bits;} GetBitContext;
static inline int init_get_bits(GetBitContext*g,const uint8_t*b,int n){g->buffer=b;g->index=0;g->size_in_bits=n<0?0:n;return 0;}
static inline int get_bits_count(const GetBitContext*g){return g->index;}
static inline int get_bits_left(const GetBitContext*g){return g->size_in_bits-g->index;}
static inline unsigned get_bits(GetBitContext*g,int n){unsigned v=0;while(n--){v=v<<1|(g->index<g->size_in_bits?(g->buffer[g->index>>3]>>(7-(g->index&7)))&1:0);g->index++;}return v;}
static inline void skip_bits_long(GetBitContext*g,int n){g->index+=n;}
#define skip_bits skip_bits_long
static inline const uint8_t*align_get_bits(GetBitContext*g){g->index=(g->index+7)&~7;return g->buffer+(g->index>>3);}
typedef void(*op_pixels_func)(uint8_t*,const uint8_t*,ptrdiff_t,int);
typedef struct {op_pixels_func put_pixels_tab[3][4];} HpelDSPContext;
#define CP(n) static void cp##n(uint8_t*d,const uint8_t*s,ptrdiff_t p,int h){for(;h>0;h--,d+=p,s+=p)memcpy(d,s,n);}
CP(16) CP(8) CP(4)
static inline void ff_hpeldsp_init(HpelDSPContext*c,int f){(void)f;memset(c,0,sizeof*c);c->put_pixels_tab[0][0]=cp16;c->put_pixels_tab[1][0]=cp8;c->put_pixels_tab[2][0]=cp4;}
static inline void*av_malloc(size_t n){return calloc(1,n+64);}
static inline void av_freep(void*p){void**q=p;free(*q);*q=0;}
enum {AV_PIX_FMT_YUV410P,AVDISCARD_NONREF=99,AVDISCARD_NONKEY=100};
typedef struct {void*priv_data;int width,height,flags,skip_frame,pix_fmt,codec_id;} AVCodecContext;
typedef struct {uint8_t*data[4];int linesize[4];} AVFrame;
typedef struct {const uint8_t*data;int size;} AVPacket;
typedef int AVOnce;
#define AV_ONCE_INIT 0
#define ff_thread_once(o,f) (*(o)?0:(*(o)=1,f(),0))
static inline int av_image_check_size(int w,int h,int a,void*c){(void)a;(void)c;return w<16||h<16||w>2048||h>2048?-1:0;}
static inline int ff_set_dimensions(AVCodecContext*c,int w,int h){return w==c->width&&h==c->height?0:-1;}
#define ff_get_buffer(c,f,x) 0
#endif
