/* The parts for x86-64: blocks of SHA-256, and CRC-32C. The processor is asked once for each call. */
#include <immintrin.h>
#include <cpuid.h>
#include <stdint.h>
#include <stddef.h>
#include "far.h"
#define T(x) __attribute__((target(x),noinline))
static inline int has(int sha){unsigned a,b,c,d; __cpuid(1,a,b,c,d); if(!(c>>20&1)||!(c>>19&1)||!(c>>9&1))return 0; if(!sha)return 1; __cpuid(0,a,b,c,d); if(a<7)return 0; __cpuid_count(7,0,a,b,c,d); return b>>29&1;}
static const uint32_t K[64] __attribute__((aligned(16)))={0x428a2f98,0x71374491,0xb5c0fbcf,0xe9b5dba5,0x3956c25b,0x59f111f1,0x923f82a4,0xab1c5ed5,0xd807aa98,0x12835b01,0x243185be,0x550c7dc3,0x72be5d74,0x80deb1fe,0x9bdc06a7,0xc19bf174,0xe49b69c1,0xefbe4786,0x0fc19dc6,0x240ca1cc,0x2de92c6f,0x4a7484aa,0x5cb0a9dc,0x76f988da,0x983e5152,0xa831c66d,0xb00327c8,0xbf597fc7,0xc6e00bf3,0xd5a79147,0x06ca6351,0x14292967,0x27b70a85,0x2e1b2138,0x4d2c6dfc,0x53380d13,0x650a7354,0x766a0abb,0x81c2c92e,0x92722c85,0xa2bfe8a1,0xa81a664b,0xc24b8b70,0xc76c51a3,0xd192e819,0xd6990624,0xf40e3585,0x106aa070,0x19a4c116,0x1e376c08,0x2748774c,0x34b0bcb5,0x391c0cb3,0x4ed8aa4a,0x5b9cca4f,0x682e6ff3,0x748f82ee,0x78a5636f,0x84c87814,0x8cc70208,0x90befffa,0xa4506ceb,0xbef9a3f7,0xc67178f2};
T("sha,sse4.1,ssse3") static void sha_blocks(uint32_t*h,const uint8_t*p,size_t n){
  const __m128i turn=_mm_set_epi64x(0x0c0d0e0f08090a0bLL,0x0405060700010203LL);
  __m128i x=_mm_loadu_si128((const __m128i*)h),y=_mm_loadu_si128((const __m128i*)(h+4));
  x=_mm_shuffle_epi32(x,0xB1); y=_mm_shuffle_epi32(y,0x1B);
  __m128i s0=_mm_alignr_epi8(x,y,8),s1=_mm_blend_epi16(y,x,0xF0);
  for(;n;n--,p+=64){
    __m128i a0=s0,e0=s1,w0,w1,w2,w3;
#define IN(i) _mm_shuffle_epi8(_mm_loadu_si128((const __m128i*)(p+16*i)),turn)
#define FOUR(w,r) {__m128i k=_mm_add_epi32(w,_mm_load_si128((const __m128i*)(K+4*(r)))); s1=_mm_sha256rnds2_epu32(s1,s0,k); s0=_mm_sha256rnds2_epu32(s0,s1,_mm_shuffle_epi32(k,0x0E));}
#define NEXT(a,b,c,d) a=_mm_sha256msg2_epu32(_mm_add_epi32(_mm_sha256msg1_epu32(a,b),_mm_alignr_epi8(d,c,4)),d);
    w0=IN(0);w1=IN(1);w2=IN(2);w3=IN(3);
    FOUR(w0,0) FOUR(w1,1) FOUR(w2,2) FOUR(w3,3)
#define ROUND(r) NEXT(w0,w1,w2,w3) FOUR(w0,r) NEXT(w1,w2,w3,w0) FOUR(w1,r+1) NEXT(w2,w3,w0,w1) FOUR(w2,r+2) NEXT(w3,w0,w1,w2) FOUR(w3,r+3)
    ROUND(4) ROUND(8) ROUND(12)
    s0=_mm_add_epi32(s0,a0); s1=_mm_add_epi32(s1,e0);
  }
  x=_mm_shuffle_epi32(s0,0x1B); y=_mm_shuffle_epi32(s1,0xB1);
  _mm_storeu_si128((__m128i*)h,_mm_blend_epi16(x,y,0xF0)); _mm_storeu_si128((__m128i*)(h+4),_mm_alignr_epi8(y,x,8));
}
size_t wyve_sha256(uint32_t*h,const uint8_t*p,size_t n){ if(!has(1))return 0; sha_blocks(h,p,n); return n; }
static uint32_t times(uint32_t a,uint32_t b){uint32_t r=0;for(int i=0;i<32;i++){r^=b&(0u-(a>>31));a<<=1;b=(b>>1)^(0x82f63b78u&(0u-(b&1)));}return r;}
#define LANE 8192
T("sse4.2") static uint32_t crc_all(uint32_t c,const uint8_t*p,size_t n){
  while(n>=3*LANE){uint64_t a=c,b=0,d=0;
    for(size_t i=0;i<LANE;i+=8){uint64_t x,y,z;__builtin_memcpy(&x,p+i,8);__builtin_memcpy(&y,p+LANE+i,8);__builtin_memcpy(&z,p+2*LANE+i,8);a=_mm_crc32_u64(a,x);b=_mm_crc32_u64(b,y);d=_mm_crc32_u64(d,z);}
    c=times((uint32_t)a,FAR2)^times((uint32_t)b,FAR1)^(uint32_t)d;p+=3*LANE;n-=3*LANE;}
  while(n>=8){uint64_t x;__builtin_memcpy(&x,p,8);c=(uint32_t)_mm_crc32_u64(c,x);p+=8;n-=8;}
  while(n){c=_mm_crc32_u8(c,*p++);n--;}
  return c;}
uint64_t wyve_crc32c(uint32_t c,const uint8_t*p,size_t n){ if(!has(0))return 0; return (1ull<<32)|crc_all(c,p,n); }
