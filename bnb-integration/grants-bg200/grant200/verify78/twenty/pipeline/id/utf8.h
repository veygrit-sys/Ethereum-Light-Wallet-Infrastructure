#pragma once
#include <cstddef>
#include <string_view>
#ifdef __SSE2__
#include <emmintrin.h>
#endif

namespace exactid {
// src starts immediately after the opening quote. Only accept the canonical
// UTF-8 spelling of JSON.stringify so raw-byte equality equals JS equality.
// Other spellings fall back to the caller's full JSON parser.
inline bool readId(std::string_view& src,std::string_view& raw,bool& valid){
    std::size_t i=0,units=0;
    bool high=false;
    while(i<src.size()){
#ifdef __SSE2__
        if(src.size()-i>=16){
            const auto v=_mm_loadu_si128(reinterpret_cast<const __m128i*>(src.data()+i));
            const auto delimiters=_mm_or_si128(_mm_cmpeq_epi8(v,_mm_set1_epi8(34)),
                                              _mm_cmpeq_epi8(v,_mm_set1_epi8(92)));
            const unsigned m=_mm_movemask_epi8(_mm_or_si128(delimiters,
                                          _mm_cmplt_epi8(v,_mm_set1_epi8(32))));
            const auto n=m?unsigned(__builtin_ctz(m)):16u;
            if(n){high=false;i+=n;units+=n;}
            if(!m)continue;
        }
#endif
        const auto byte=[&](std::size_t j){return static_cast<unsigned char>(src[j]);};
        const unsigned c=byte(i);
        if(c=='"'){
            raw=src.substr(0,i);
            valid=units!=0&&units<=256;
            src.remove_prefix(i+1);
            return true;
        }
        if(c<32)return false;
        ++i;++units;
        const bool previous_high=high;
        high=false;
        if(c=='\\'){
            if(i==src.size())return false;
            switch(src[i++]){
                case '"':case '\\':case 'b':case 'f':case 'n':case 'r':case 't':
                    break;
                case 'u':{
                    if(src.size()-i<4)return false;
                    unsigned v=0;
                    for(unsigned k=0;k<4;++k){
                        const unsigned d=byte(i++);
                        if(d-'0'<10)v=v*16+d-'0';
                        else if(d-'a'<6)v=v*16+d-'a'+10;
                        else return false;
                    }
                    if(v>=0xd800&&v<=0xdbff)high=true;
                    else if(v>=0xdc00&&v<=0xdfff){
                        if(previous_high)return false; // Canonical pair is four raw UTF-8 bytes.
                    }else if(v>=32||v==8||v==9||v==10||v==12||v==13)return false;
                    break;
                }
                default:return false;
            }
        }else if(c>=128){
            if(c<0xc2||c>0xf4)return false;
            unsigned n=c<0xe0?1:c<0xf0?2:3;
            if(src.size()-i<n)return false;
            const unsigned d=byte(i);
            if((c==0xe0&&d<0xa0)||(c==0xed&&d>=0xa0)||
               (c==0xf0&&d<0x90)||(c==0xf4&&d>=0x90))return false;
            for(unsigned k=0;k<n;++k)if((byte(i++)&0xc0)!=0x80)return false;
            if(n==3)++units;
        }
    }
    return false;
}
} // namespace exactid
