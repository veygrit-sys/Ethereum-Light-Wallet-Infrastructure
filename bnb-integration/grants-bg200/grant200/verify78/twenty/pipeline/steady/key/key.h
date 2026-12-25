#pragma once
#include <cstdint>
#include <cstring>
#include <string_view>
#include <unordered_set>
#include <vector>
#ifdef __SSE2__
#include <emmintrin.h>
#endif

namespace exactid {
struct RouteHash {
    using V=std::string_view;
    static std::uint64_t read(const char *s, unsigned width) {
        if (width==8) {
            std::uint64_t a;
            std::memcpy(&a,s,8);
            return a;
        }
        if (width==4) {
            std::uint32_t a;
            std::memcpy(&a,s,4);
            return a;
        }
        return static_cast<unsigned char>(*s);
    }
    std::uint64_t operator()(V id) const {
        const auto n=id.size();
        if (!n || n>16) return std::hash<V>{}(id);
        unsigned step=n>=8?8:n>=4?4:1;
        auto a=read(id.data(),step);
        auto b=read(id.data()+n-step,step);
        if(n==3)a|=std::uint64_t(static_cast<unsigned char>(id[1]))<<8;
        a^=0x9e3779b97f4a7c15ULL*n;
        b^=0x517cc1b727220a95ULL;
#if defined(__SIZEOF_INT128__)
        __uint128_t t=__uint128_t(a)*b;
        return std::uint64_t(t)^std::uint64_t(t>>64);
#else
        return std::hash<V>{}(id);
#endif
    }
};
// All views remain valid and immutable throughout the index lifetime.
// An insertion never moves a previous entry or removes a key.
template<class Hash=RouteHash> class BasicIndex {
    using View=std::string_view;
    struct alignas(64) Bucket {
        std::uint16_t tags[8]{}, lengths[8]{};
        std::uint32_t positions[8]{};
    };
    static_assert(sizeof(Bucket)==64);
    static constexpr std::size_t maxBuckets=1u<<19;
    static std::size_t capacity(std::size_t n){
        return n>=maxBuckets*5?maxBuckets:n/5+1;
    }
    View source;
    std::vector<Bucket> table;
    std::unordered_set<View> spill;
    bool external=false,empty=false;
    struct Pending {
        View id;
        Bucket *bin=nullptr;
        std::uint16_t tag=0;
        unsigned lane=0;
    } pending;
public:
    BasicIndex(View input,std::size_t estimate):source(input),table(capacity(estimate)){}
    BasicIndex(const BasicIndex&)=delete;
    BasicIndex& operator=(const BasicIndex&)=delete;
    std::size_t tableBytes()const{return table.size()*sizeof(Bucket);}
    std::size_t spilled()const{return spill.size();}
    bool contains(View id){
        pending.bin=nullptr;
        if(id.empty())return empty;
        const std::uint64_t h=Hash{}(id);
        const auto t=std::uint16_t(h>>48);
        const auto tag=std::uint16_t(t?t:1);
        std::size_t k=(std::uint64_t(std::uint32_t(h))*table.size())>>32;
        for(unsigned j=0;j<4;++j){
            auto& b=table[k];
            unsigned lane=8;
#ifdef __SSE2__
            auto v=_mm_load_si128(reinterpret_cast<const __m128i*>(b.tags));
            auto mask=[v](std::uint16_t f){
                return unsigned(_mm_movemask_epi8(_mm_cmpeq_epi16(v,_mm_set1_epi16(short(f)))))&0x5555u;
            };
            for(auto bits=mask(tag);bits;bits&=bits-1){
                unsigned i=unsigned(__builtin_ctz(bits))/2;
                if(b.lengths[i]==id.size()&&
                   !std::memcmp(source.data()+b.positions[i],id.data(),id.size()))return true;
            }
            if(auto avail=mask(0))lane=unsigned(__builtin_ctz(avail))/2;
#else
            for(unsigned i=0;i<8;++i){
                if(!b.tags[i]){lane=i;break;}
                if(b.tags[i]==tag&&b.lengths[i]==id.size()&&
                   !std::memcmp(source.data()+b.positions[i],id.data(),id.size()))return true;
            }
#endif
            if(lane<8){
                if(external&&spill.count(id))return true;
                pending={id,&b,tag,lane};
                return false;
            }
            if(++k==table.size())k=0;
        }
        return !spill.empty()&&spill.count(id);
    }
    void add(View id){
        if(id.empty()){empty=true;return;}
        if(!pending.bin||pending.id.data()!=id.data()||pending.id.size()!=id.size()){
            if(contains(id))return;
        }
        const auto p=pending;
        pending.bin=nullptr;
        const auto offset=reinterpret_cast<std::uintptr_t>(id.data())-
                          reinterpret_cast<std::uintptr_t>(source.data());
        if(!p.bin||id.size()>UINT16_MAX||offset>UINT32_MAX||
           offset>source.size()||id.size()>source.size()-offset){
            if(p.bin)external=true;
            spill.insert(id);
            return;
        }
        p.bin->tags[p.lane]=p.tag;
        p.bin->lengths[p.lane]=std::uint16_t(id.size());
        p.bin->positions[p.lane]=std::uint32_t(offset);
    }
};
using Index=BasicIndex<>;
}
