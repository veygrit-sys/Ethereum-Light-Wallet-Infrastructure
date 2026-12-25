#pragma once
#include <cstddef>
#include <cstdint>
#include <cstring>
#include <functional>
#include <string_view>
#include <unordered_set>
#include <vector>
#ifdef __SSE2__
#include <emmintrin.h>
#endif

namespace exactid {
// All inserted views (including input) must live unchanged until destruction.
// One cache line per bucket. Never infer identity from a fingerprint.
template<class Hash=std::hash<std::string_view>>
class BasicIndex {
    using View=std::string_view;
    struct alignas(64) Bucket {
        std::uint16_t tag[8]{}, len[8]{};
        std::uint32_t offset[8]{};
    };
    static_assert(sizeof(Bucket)==64);
    static std::size_t buckets(std::size_t estimate) {
        std::size_t n=1;
        while(n<(1u<<19) && n*4<estimate) n*=2;
        return n;
    }
    View source;
    std::vector<Bucket> table;
    std::unordered_set<View> spill;
    bool empty_seen=false,unpacked=false;
    struct Pending {
        View id;
        Bucket* bucket=nullptr;
        unsigned slot=0;
        std::uint16_t tag=0;
    } pending;
    static unsigned first(unsigned mask) {
        // Called only with a nonzero mask.
#if defined(__GNUC__) || defined(__clang__)
        return static_cast<unsigned>(__builtin_ctz(mask));
#else
        unsigned i=0;
        while(!(mask&1u)){++i;mask>>=1;}
        return i;
#endif
    }
public:
    explicit BasicIndex(View input, std::size_t estimate)
        :source(input),table(buckets(estimate)){}
    BasicIndex(const BasicIndex&)=delete;
    BasicIndex& operator=(const BasicIndex&)=delete;
    bool contains(View id) {
        pending.bucket=nullptr;
        if(id.empty())return empty_seen;
        const std::size_t h=Hash{}(id);
        auto& b=table[h&(table.size()-1)];
        const auto f=static_cast<std::uint16_t>(h>>(sizeof(h)*8-16));
        const std::uint16_t tag=f?f:1;
        unsigned free_slot=8;
#ifdef __SSE2__
        const auto tags=_mm_load_si128(reinterpret_cast<const __m128i*>(b.tag));
        const auto matches=[&](std::uint16_t key){
            return unsigned(_mm_movemask_epi8(_mm_cmpeq_epi16(tags,_mm_set1_epi16(short(key)))))&0x5555u;
        };
        for(unsigned mask=matches(tag); mask; mask&=mask-1){
            const unsigned i=first(mask)/2;
            if(b.len[i]==id.size() &&
               std::memcmp(source.data()+b.offset[i],id.data(),id.size())==0)return true;
        }
        if(auto available=matches(0))free_slot=first(available)/2;
#else
        for(unsigned i=0;i<8;++i){
            if(!b.tag[i]){free_slot=i;break;}
            if(b.tag[i]==tag && b.len[i]==id.size() &&
               std::memcmp(source.data()+b.offset[i],id.data(),id.size())==0)return true;
        }
#endif
        if((free_slot==8 || unpacked) && !spill.empty() && spill.count(id))return true;
        pending={id,&b,free_slot,tag};
        return false;
    }
    void add(View id) {
        if(id.empty()){empty_seen=true;return;}
        if(!pending.bucket || pending.id.data()!=id.data() || pending.id.size()!=id.size()){
            if(contains(id))return;
        }
        const auto p=pending;
        pending.bucket=nullptr;
        const auto pos=reinterpret_cast<std::uintptr_t>(id.data())-
                       reinterpret_cast<std::uintptr_t>(source.data());
        if(p.slot==8 || id.size()>UINT16_MAX || pos>UINT32_MAX ||
           pos>source.size() || id.size()>source.size()-pos){
            if(p.slot!=8)unpacked=true;
            spill.insert(id);
            return;
        }
        p.bucket->len[p.slot]=static_cast<std::uint16_t>(id.size());
        p.bucket->offset[p.slot]=static_cast<std::uint32_t>(pos);
        p.bucket->tag[p.slot]=p.tag;
    }
};
using Index=BasicIndex<>;
} // namespace exactid
