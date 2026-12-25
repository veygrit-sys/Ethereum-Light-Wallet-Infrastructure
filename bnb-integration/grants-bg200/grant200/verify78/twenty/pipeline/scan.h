#pragma once
#include "../accelerated/fast.h"
#include "id/index.h"
#include "id/utf8.h"
namespace batch {
using namespace budget;

// Fix the prefix before classifying any IDs. Each key has exactly one route.
struct Identity {
 faster::SuffixSet numeric;
 std::unique_ptr<exactid::Index> general;
 V input;
 size_t estimate;
 bool enabled=true;
 Identity(V in,size_t n):input(in),estimate(n){}
 bool read(Reader &r,unsigned &k,V &id,bool &validId,bool &known){
  if(enabled){
   Reader t=r;
   if(numeric.read(t,k)){
    r=t;
    validId=true;
    known=numeric.contains(k);
    return true;
   }
   if(numeric.first)enabled=false;
  }
  k=faster::SuffixSet::bound;
  if(!exactid::readId(r.src,id,validId)||!r.take(R"(,"units":")"))return false;
  if(!validId){known=false;return true;}
  if(!general)general=std::make_unique<exactid::Index>(input,estimate);
  known=general->contains(id);
  return true;
 }
 void add(unsigned k,V id){
  if(k<faster::SuffixSet::bound)numeric.add(k);else general->add(id);
 }
};
inline bool scopeAndRecipient(Reader &r,const Policy &p,bool &matches,V &recipient){
 if(!r.take(p.prefix)){
  V chain,asset,agent,version;
  if(!r.take(R"({"chain":)")||!r.integer(chain)||
     !r.take(R"(,"asset":")")||!r.text(asset)||!r.take(R"(,"agent":")")||!r.text(agent)||
     !r.take(R"(,"version":")")||!r.text(version)||!r.take(R"(,"recipient":")"))return false;
  matches=chain==p.chain&&asset==p.asset&&agent==p.agent&&version==p.version;
 }
 return r.text(recipient)&&r.take(R"(,"id":")");
}
template<bool big,class Out>
int scan(Reader r,const Policy& p,Out& out,std::vector<Segment>& spans){
 if(r.src=="]}")return 0;
 size_t estimate=r.src.size()/(p.prefix.size()+20+(big?p.single.size()/2:0))+1;
 Identity ids(r.src,estimate);
 spans.reserve(estimate/4);
 faster::Amounts amounts;
 Wide rest=big?Wide::parse(p.cap):Wide{};
 I left=big?0:small(p.cap), single=big?0:small(p.single);
 bool adjoining=false;
 do {
  const char* start=r.src.data();
  V recipient,id,units;
  bool known,validId,matches=true;
  unsigned k;
  if(!scopeAndRecipient(r,p,matches,recipient)||!ids.read(r,k,id,validId,known)||
     !r.text(units)||!r.take("}"))return 3;
  I code;
  if(known)code=REPLAY;
  else if(!matches)code=SCOPE;
  else if(!validId||!p.permits(recipient))code=POLICY;
  else if constexpr(big){
   auto n=amounts.parse(units,p.single);
   if(!n)code=POLICY;
   else if(!n->allowed||!rest.spend(n->quantity))code=BUDGET;
   else code=0;
  }else if(!number(units))code=POLICY;
  else {
   I n=units.size()>18?0:small(units);
   if(!n||n>single||n>left)code=BUDGET;
   else{left-=n;code=left;}
  }
  if(code>=0){
   ids.add(k,id);
   if(adjoining)spans.back().end=r.src.data();
   else spans.push_back({start,r.src.data()});
  }
  adjoining=code>=0;
  if(!out.template record<big>(code,rest))return 2;
 }while(r.take(","));
 return r.src=="]}"?0:3;
}
struct Collect:Review{
 template<bool big> bool record(I code,const Wide& rest){
  results.push_back(code);
  if(big&&code>=0)wide.push_back(rest);
  return true;
 }
};
inline bool wide(const Policy &p){return p.cap.size()>18||p.single.size()>18;}
inline bool load(Reader& r,Policy& p){
 return r.src.size()<=(512u<<20)&&r.take(R"({"p":)")&&p.load(r);
}
template<class Sink> int memory(V input,Sink sink){
 Reader r{input};
 Policy p;
 if(!load(r,p))return 3;
 Collect out;
 int status=wide(p)?scan<true>(r,p,out,out.ranges):scan<false>(r,p,out,out.ranges);
 if(status)return status;
 return out.emit(sink)?0:2;
}
}
