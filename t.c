#include <stdio.h>
#include <stdlib.h>
#include <stdint.h>
#include <string.h>
#include <time.h>
size_t wyve_sha256(uint32_t*,const uint8_t*,size_t); uint64_t wyve_crc32c(uint32_t,const uint8_t*,size_t);
static uint32_t slow(uint32_t c,const uint8_t*p,size_t n){while(n--){c^=*p++;for(int k=0;k<8;k++)c=(c>>1)^(0x82f63b78u&(0u-(c&1)));}return c;}
static double now(void){struct timespec t;clock_gettime(CLOCK_MONOTONIC,&t);return t.tv_sec*1e3+t.tv_nsec/1e6;}
int main(void){size_t n=100000000;uint8_t*b=calloc(n,1);for(size_t i=0;i<n;i+=4096)b[i]=(uint8_t)(i*19+7);
 for(int k=0;k<3;k++){double t=now();uint32_t c=(uint32_t)wyve_crc32c(~0u,b,n)^~0u;printf("crc %u %.1f ms\n",c,now()-t);}
 srand(3);int bad=0;uint8_t r[70000];for(int i=0;i<70000;i++)r[i]=rand();for(int i=0;i<4000;i++){size_t o=rand()%64,m=i<600?i:rand()%60000;if((uint32_t)wyve_crc32c(7,r+o,m)!=slow(7,r+o,m))bad++;}printf("crc wrong %d of 4000\n",bad);
 n=67108864;memset(b,0,n);for(size_t i=0;i<n;i+=4096)b[i]=(uint8_t)(i*31+17);
 for(int k=0;k<3;k++){uint32_t h[8]={0x6a09e667,0xbb67ae85,0x3c6ef372,0xa54ff53a,0x510e527f,0x9b05688c,0x1f83d9ab,0x5be0cd19};double t=now();wyve_sha256(h,b,n/64);uint8_t l[64]={0x80};uint64_t q=__builtin_bswap64(n*8);memcpy(l+56,&q,8);wyve_sha256(h,l,1);printf("sha ");for(int i=0;i<8;i++)printf("%08x",h[i]);printf(" %.1f ms\n",now()-t);}
}
