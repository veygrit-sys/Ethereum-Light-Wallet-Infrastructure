#include "index.h"
#include "utf8.h"
#include <cassert>
#include <iostream>
#include <set>
#include <string>
#include <vector>
#ifdef NDEBUG
#error Keep assertions enabled.
#endif
using S=std::string;
using V=std::string_view;

struct OneBucket {
    std::size_t operator()(V) const { return 0; }
};
struct FixedTag {
    std::size_t operator()(V s) const {
        return std::hash<V>{}(s)&0xffffu;
    }
};
template<class Index> std::size_t sample(std::size_t n,std::size_t estimate){
    S data;
    std::vector<std::pair<std::size_t,std::size_t>> spans;
    auto write=[&](const S& id){
        spans.emplace_back(data.size(),id.size());
        data+=id;
    };
    for(std::size_t i=0;i<n;++i){
        const std::size_t j=(i*7919)%n;
        S text=(i%2?"shipment/":"注文/")+std::to_string(j)+S("\0",1)+std::to_string(i/7);
        write(text);
        if(i%3==0)write(text);
    }
    // Additional malformed bytes exercise the generic index, not the JSON decoder.
    for(auto s:{"", "0","00","001","A","a","e\xcc\x81","\xc3\xa9","\xff"})write(s);
    write(S(65535,'x'));
    write(S(65536,'x'));
    write(S(65536,'y'));
    Index index(data,estimate);
    std::set<V> expected;
    std::size_t checked=0;
    auto view=[&](std::size_t i){
        auto p=spans[i];
        return V(data).substr(p.first,p.second);
    };
    // External representation can enter spill while this bucket still has room.
    const S external(view(0));
    index.add(external);
    expected.insert(external);
    assert(index.contains(view(0)));
    std::size_t total=spans.size();
    for(std::size_t pass=0;pass<2;++pass){
        for(std::size_t j=0;j<total;++j){
            auto i=pass==0?j:total-1-j;
            V id=view(i);
            const bool hit=index.contains(id);
            assert(hit==(expected.count(id)>0));
            ++checked;
            if(!hit&&(pass||i%5)){
                if(i%11==0)index.contains(view((i+1)%total));
                index.add(id);
                expected.insert(id);
                if(i%17==0)index.add(id);
            }
        }
    }
    for(std::size_t i=0;i<total;++i){
        assert(index.contains(view(i)));
        ++checked;
    }
    assert(index.contains({}));
    assert(!index.contains("never admitted"));
    return checked;
}
int main(){
    std::size_t canonical=0,invalid_length=0;
    S line;
    while(std::getline(std::cin,line)){
        assert(line.size()>=3);
        V token(line);
        bool expected=token.front()=='1';
        token.remove_prefix(1);
        assert(token.front()=='"' && token.back()=='"');
        V copy=token.substr(1),raw;
        bool valid=false;
        assert(exactid::readId(copy,raw,valid));
        assert(copy.empty() && raw==token.substr(1,token.size()-2));
        assert(expected==valid);
        ++canonical;
        if(!valid)++invalid_length;
    }
    assert(canonical>=65536);
    std::size_t rejected=0;
    auto reject=[&](S s){
        V src=s,raw="unchanged";
        bool valid=false;
        assert(!exactid::readId(src,raw,valid));
        assert(src==s && raw=="unchanged" && !valid);
        ++rejected;
    };
    for(auto s:{"","\\","\\u","\\u0","\\u00","\\u000","\\uXXXX","\\u0041","\\u000a",
                "\\u000A","\\u0008","\\u000d","\\u001F","\\uD800","\\ud800\\udc00","\\/",
                "\\x","\xc0\x80","\xc1\x80","\xed\xa0\x80","\xe0\x80\x91","\xf4\x90\x80\x80",
                "\xf0\x88\x80\x80","\xf5\x80\x80\x80","\xff","\x80","\xc2","\xe3\x80","\xf0\x90\x80"}){
        if(*s)reject(S(s)+"\"");
        reject(S(s));
    }
    for(unsigned k=0;k<32;++k)reject(S(1,char(k))+"\"");
    for(std::size_t n:{0u,1u,15u,16u,17u,31u,63u}){
        reject(S(n,'a')+"\\udbff\\udfff\"");
        reject(S(n,'a')+"\xed\xbf\xbf\"");
        reject(S(n,'a')+"\xc3\x28\"");
    }
    V trailer="a\\\"b\",\"units\":\"2\"}",raw;
    bool valid=false;
    assert(exactid::readId(trailer,raw,valid)&&valid);
    assert(raw=="a\\\"b" && trailer==",\"units\":\"2\"}");
    const auto common=sample<exactid::Index>(100000,100000);
    const auto collision=sample<exactid::BasicIndex<OneBucket>>(3073,0);
    const auto tag=sample<exactid::BasicIndex<FixedTag>>(8191,8191);
    std::cout<<"{\"canonical\":"<<canonical<<",\"invalid_length\":"<<invalid_length
             <<",\"fallback\":"<<rejected<<",\"regular_probes\":"<<common
             <<",\"constant_hash_probes\":"<<collision
             <<",\"constant_tag_probes\":"<<tag<<"}\n";
}
