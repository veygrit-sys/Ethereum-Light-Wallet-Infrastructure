// Raw internal ABI. The caller owns disjoint, aligned, sized little-endian buffers.
// 1: valid batch. 0: use the general reviewer. Never publish partial state.
using U = unsigned int;
using Q = unsigned long long;
using B = unsigned char;
static_assert(sizeof(U)==4 && sizeof(Q)==8);
#if defined(AVX)
#include <immintrin.h>
static inline __m256i unsigned_gt(__m256i x, __m256i y){
    const auto sign=_mm256_set1_epi32(-2147483647-1);
    return _mm256_cmpgt_epi32(_mm256_xor_si256(x,sign),_mm256_xor_si256(y,sign));
}
// Four inclusive uint64 prefixes. Never exceeds the bound n * UINT32_MAX.
static inline __m256i scan4(const U* a){
    auto v=_mm256_cvtepu32_epi64(_mm_loadu_si128((const __m128i*)a));
    auto pair=_mm256_add_epi64(v,_mm256_slli_si256(v,8));
    auto carry=_mm256_permute4x64_epi64(pair,_MM_SHUFFLE(1,1,0,0));
    return _mm256_add_epi64(pair,_mm256_blend_epi32(_mm256_setzero_si256(),carry,0xf0));
}
#endif

extern "C" int review(const U* ids,const U* a,U n,Q cap,U single,U fixed,Q* rem,B* ok){
    if(fixed>single) return 0;
    U i=0;
    Q total=0;
#if defined(AVX)
    if(n){
        if(!a[0] || a[0]>single || (fixed && fixed!=a[0]))return 0;
        total=a[0];i=1;
    }
    auto sums=_mm256_setzero_si256();
    for(;n-i>=8;i+=8){
        auto keys=_mm256_loadu_si256((const __m256i*)(ids+i));
        auto prior=_mm256_loadu_si256((const __m256i*)(ids+i-1));
        if(_mm256_movemask_epi8(unsigned_gt(keys,prior))!=-1)return 0;
        auto v=_mm256_loadu_si256((const __m256i*)(a+i));
        if(fixed){
            if(_mm256_movemask_epi8(_mm256_cmpeq_epi32(v,_mm256_set1_epi32((int)fixed)))!=-1)return 0;
        }else{
            auto bad=_mm256_or_si256(_mm256_cmpeq_epi32(v,_mm256_setzero_si256()),unsigned_gt(v,_mm256_set1_epi32((int)single)));
            if(!_mm256_testz_si256(bad,bad))return 0;
            sums=_mm256_add_epi64(sums,_mm256_cvtepu32_epi64(_mm256_castsi256_si128(v)));
            sums=_mm256_add_epi64(sums,_mm256_cvtepu32_epi64(_mm256_extracti128_si256(v,1)));
        }
    }
    alignas(32) Q lanes[4];
    _mm256_store_si256((__m256i*)lanes,sums);
    for(Q x:lanes) total+=x;
#endif
    for(;i<n;i++){
        if((i && ids[i]<=ids[i-1])||!a[i]||a[i]>single||(fixed && a[i]!=fixed))return 0;
        total+=a[i];
    }
    i=0;
    if(fixed){
        Q k=cap/fixed;
        if(k>n)k=n;
        for(;i<k;i++){rem[i]=cap-(Q)(i+1)*fixed;ok[i]=1;}
        for(;i<n;i++){rem[i]=cap-k*fixed;ok[i]=0;}
        return 1;
    }
    if(total<=cap){
#if defined(AVX)
        for(;n-i>=4;i+=4){
            auto v=scan4(a+i);
            auto left=_mm256_sub_epi64(_mm256_set1_epi64x((long long)cap),v);
            _mm256_storeu_si256((__m256i*)(rem+i),left);
            cap=(Q)_mm256_extract_epi64(left,3);
            ok[i]=ok[i+1]=ok[i+2]=ok[i+3]=1;
        }
#endif
        for(;i<n;i++){cap-=a[i];rem[i]=cap;ok[i]=1;}
    }else{
        for(;i<n;i++){
            ok[i]=a[i]<=cap;
            if(ok[i])cap-=a[i];
            rem[i]=cap;
        }
    }
    return 1;
}
