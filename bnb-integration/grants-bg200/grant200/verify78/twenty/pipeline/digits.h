#pragma once
#include "../native/wide.h"
#ifdef __SSE2__
#include <emmintrin.h>
#endif
namespace batch {
using namespace budget;
#ifdef __SSE2__
// Convert exactly 16 decimal places in pairs. Both reciprocal divisions
// are exhaustively checked for every four- and two-digit input.
inline void fixed16(char* out,U value){
 unsigned hi=unsigned(value/100000000),lo=unsigned(value%100000000);
 auto g=_mm_setr_epi16(hi/10000,hi%10000,lo/10000,lo%10000,0,0,0,0);
 auto h=_mm_srli_epi16(_mm_mulhi_epu16(g,_mm_set1_epi16(5243)),3);
 auto pairs=_mm_unpacklo_epi16(h,_mm_sub_epi16(g,_mm_mullo_epi16(h,_mm_set1_epi16(100))));
 auto t=_mm_mulhi_epu16(pairs,_mm_set1_epi16(6554));
 auto ones=_mm_sub_epi16(pairs,_mm_mullo_epi16(t,_mm_set1_epi16(10)));
 auto d=_mm_packus_epi16(_mm_unpacklo_epi16(t,ones),_mm_unpackhi_epi16(t,ones));
 _mm_storeu_si128(reinterpret_cast<__m128i*>(out),_mm_add_epi8(d,_mm_set1_epi8('0')));
}
#endif
inline char *decimal(char* out,const Wide &v){
#ifdef __SSE2__
 int i=4;
 while(i&&v.w[i]==0)--i;
 out=std::to_chars(out,out+16,v.w[i]).ptr;
 while(i){fixed16(out,v.w[--i]);out+=16;}
 return out;
#else
 return v.format(out);
#endif
}
}
