#pragma once
#include "../native/review.h"
#include <cstdlib>
#include <memory>

namespace faster {
using namespace budget;

// Infer a common printable prefix and canonical decimal suffix from the first
// raw ID. Equal numeric suffixes under this verified prefix mean equal IDs.
struct SuffixSet{
 static constexpr unsigned bound=1u<<26;
 std::unique_ptr<unsigned char,decltype(&std::free)> bits{
  static_cast<unsigned char*>(std::calloc(bound/8,1)),&std::free};
 V prefix;
 bool first=true;
 bool read(Reader& r,unsigned& k){
  if(first){
   if(!bits)return false;
   Reader look=r;
   V id;
   if(!look.text(id)||!valid(id))return false;
   size_t n=id.size();
   while(n&&unsigned(id[n-1]-'0')<10)--n;
   prefix=id.substr(0,n);
   first=false;
  }
  if(!r.take(prefix))return false;
  size_t i=0;
  k=0;
  while(i<r.src.size()&&i<8){
   unsigned d=unsigned(r.src[i]-'0');
   if(d>=10)break;
   k=10*k+d;
   ++i;
  }
  if(!i||k>=bound||i+prefix.size()>256||(i>1&&r.src.front()=='0'))return false;
  r.src.remove_prefix(i);
  return r.take(R"(","units":")");
 }
 bool contains(unsigned k)const{return bits.get()[k>>3]&(1u<<(k&7));}
 void add(unsigned k){bits.get()[k>>3]|=1u<<(k&7);}
};

struct Parsed{
 V key;
 Wide quantity;
 bool allowed;
};
struct Amounts{
 Parsed cache[512]{};
 const Parsed* parse(V s,V single){
  if(s.empty()||s.size()>78)return nullptr;
  U h=0;
  if(s.size()>=8)std::memcpy(&h,s.data()+s.size()-8,8);
  else h=std::hash<V>{}(s);
  auto& item=cache[((h^(h>>29))*0x9e3779b97f4a7c15ULL)>>55];
  if(item.key!=s){
   if(!number(s))return nullptr;
   item.key=s;
   item.allowed=s!="0"&&!lt(single,s);
   if(item.allowed)item.quantity=Wide::parse(s);
  }
  return &item;
 }
};

template<bool big> bool parse(Review& q,Reader r,const Policy& p){
 if(r.src=="]}")return true;
 SuffixSet ids;
 Amounts amounts;
 Wide rest=big?Wide::parse(p.cap):Wide{};
 I left=big?0:small(p.cap),single=big?0:small(p.single);
 size_t estimate=r.src.size()/(p.prefix.size()+20+(big?p.single.size()/2:0))+1;
 q.results.reserve(estimate);
 q.ranges.reserve(estimate/4);
 if(big)q.wide.reserve(estimate);
 bool adjoining=false;
 do{
  const char* begin=r.src.data();
  V recipient,units;
  unsigned key;
  if(!r.take(p.prefix)||!r.text(recipient)||!r.take(R"(,"id":")")||
     !ids.read(r,key)||!r.text(units)||!r.take("}"))return false;
  I result;
  if(ids.contains(key))result=REPLAY;
  else if(!p.permits(recipient))result=POLICY;
  else if(big){
   auto value=amounts.parse(units,p.single);
   if(!value)result=POLICY;
   else if(!value->allowed||!rest.spend(value->quantity))result=BUDGET;
   else{q.wide.push_back(rest);result=0;}
  }else if(!number(units))result=POLICY;
  else{
   I amount=units.size()>18?0:small(units);
   if(!amount||amount>single||amount>left)result=BUDGET;
   else{left-=amount;result=left;}
  }
  q.results.push_back(result);
  if(result>=0){
   ids.add(key);
   if(adjoining)q.ranges.back().end=r.src.data();
   else q.ranges.push_back({begin,r.src.data()});
  }
  adjoining=result>=0;
 }while(r.take(","));
 return r.src=="]}";
}

template<class Sink> int run(V input,Sink sink){
 if(input.size()>512u*1024*1024)return 3;
 {
  Reader r{input};
  Policy p;
  if(!r.take(R"({"p":)")||!p.load(r))return 3;
  if(p.allow.size()>1){
   Review q;
   bool ok=p.cap.size()>18||p.single.size()>18?parse<true>(q,r,p):parse<false>(q,r,p);
   if(ok)return q.emit(sink)?0:2;
  }
 }
 // Any mismatch discards all speculative state, with no sink calls.
 return budget::run(input,sink);
}
}
