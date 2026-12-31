/* The parts for Arm: blocks of SHA-256, and CRC-32C. Each gives back how much it did. */
#include <arm_neon.h>
#include <arm_acle.h>
#include <stdint.h>
#include <stddef.h>
#include "far.h"
#ifdef __APPLE__
static inline int has_sha(void){return 1;} static inline int has_crc(void){return 1;}
#else
extern unsigned long getauxval(unsigned long);
static inline int has_sha(void){return (getauxval(16)>>6)&1;} static inline int has_crc(void){return (getauxval(16)>>7)&1;}
#endif
static const uint32_t K[64]={0x428a2f98,0x71374491,0xb5c0fbcf,0xe9b5dba5,0x3956c25b,0x59f111f1,0x923f82a4,0xab1c5ed5,0xd807aa98,0x12835b01,0x243185be,0x550c7dc3,0x72be5d74,0x80deb1fe,0x9bdc06a7,0xc19bf174,0xe49b69c1,0xefbe4786,0x0fc19dc6,0x240ca1cc,0x2de92c6f,0x4a7484aa,0x5cb0a9dc,0x76f988da,0x983e5152,0xa831c66d,0xb00327c8,0xbf597fc7,0xc6e00bf3,0xd5a79147,0x06ca6351,0x14292967,0x27b70a85,0x2e1b2138,0x4d2c6dfc,0x53380d13,0x650a7354,0x766a0abb,0x81c2c92e,0x92722c85,0xa2bfe8a1,0xa81a664b,0xc24b8b70,0xc76c51a3,0xd192e819,0xd6990624,0xf40e3585,0x106aa070,0x19a4c116,0x1e376c08,0x2748774c,0x34b0bcb5,0x391c0cb3,0x4ed8aa4a,0x5b9cca4f,0x682e6ff3,0x748f82ee,0x78a5636f,0x84c87814,0x8cc70208,0x90befffa,0xa4506ceb,0xbef9a3f7,0xc67178f2};
__attribute__((target("sha2"),noinline)) static void sha_blocks(uint32_t*h,const uint8_t*p,size_t n){
  uint32x4_t a=vld1q_u32(h),e=vld1q_u32(h+4);
  for(;n;n--,p+=64){
    uint32x4_t a0=a,e0=e,w0,w1,w2,w3;
#define IN(i) vreinterpretq_u32_u8(vrev32q_u8(vld1q_u8(p+16*i)))
#define FOUR(w,r) {uint32x4_t k=vaddq_u32(w,vld1q_u32(K+4*(r))),t=a; a=vsha256hq_u32(a,e,k); e=vsha256h2q_u32(e,t,k);}
#define NEXT(a,b,c,d) a=vsha256su1q_u32(vsha256su0q_u32(a,b),c,d);
    w0=IN(0);w1=IN(1);w2=IN(2);w3=IN(3);
    FOUR(w0,0) FOUR(w1,1) FOUR(w2,2) FOUR(w3,3)
#define ROUND(r) NEXT(w0,w1,w2,w3) FOUR(w0,r) NEXT(w1,w2,w3,w0) FOUR(w1,r+1) NEXT(w2,w3,w0,w1) FOUR(w2,r+2) NEXT(w3,w0,w1,w2) FOUR(w3,r+3)
    ROUND(4) ROUND(8) ROUND(12)
    a=vaddq_u32(a,a0); e=vaddq_u32(e,e0);
  }
  vst1q_u32(h,a); vst1q_u32(h+4,e);
}
size_t wyve_sha256(uint32_t*h,const uint8_t*p,size_t n){ if(!has_sha())return 0; sha_blocks(h,p,n); return n; }
/* a times b, both backwards, by the polynomial of CRC-32C */
static uint32_t times(uint32_t a,uint32_t b){uint32_t r=0;for(int i=0;i<32;i++){r^=b&(0u-(a>>31));a<<=1;b=(b>>1)^(0x82f63b78u&(0u-(b&1)));}return r;}
#define LANE 8192
__attribute__((target("crc"),noinline)) static uint32_t crc_all(uint32_t c,const uint8_t*p,size_t n){
  while(n>=3*LANE){uint32_t a=c,b=0,d=0;
    for(size_t i=0;i<LANE;i+=8){uint64_t x,y,z;__builtin_memcpy(&x,p+i,8);__builtin_memcpy(&y,p+LANE+i,8);__builtin_memcpy(&z,p+2*LANE+i,8);a=__crc32cd(a,x);b=__crc32cd(b,y);d=__crc32cd(d,z);}
    c=times(a,FAR2)^times(b,FAR1)^d;p+=3*LANE;n-=3*LANE;}
  while(n>=8){uint64_t x;__builtin_memcpy(&x,p,8);c=__crc32cd(c,x);p+=8;n-=8;}
  while(n){c=__crc32cb(c,*p++);n--;}
  return c;}
/* the sum goes on from c; the upper half says whether it was done */
uint64_t wyve_crc32c(uint32_t c,const uint8_t*p,size_t n){ if(!has_crc())return 0; return (1ull<<32)|crc_all(c,p,n); }
