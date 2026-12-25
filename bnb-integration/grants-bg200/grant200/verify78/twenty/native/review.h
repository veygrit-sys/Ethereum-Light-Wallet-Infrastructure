#pragma once
#include "wide.h"
#ifdef __SSE2__
#include <emmintrin.h>
#endif
#include <charconv>
#include <cstdint>
#include <cstring>
#include <string>
#include <string_view>
#include <unordered_set>
#include <vector>

namespace budget {
constexpr V MAX="115792089237316195423570985008687907853269984665640564039457584007913129639935";
inline bool lt(V a,V b){return a.size()!=b.size()?a.size()<b.size():a<b;}
inline bool valid(V s){return !s.empty()&&s.size()<=256;}
inline bool scope(V s){return valid(s)&&s.find('|')==V::npos;}
inline bool number(V s){
 if(s.empty()||lt(MAX,s)||(s.size()>1&&s[0]=='0'))return false;
#ifdef __SSE2__
 // Map bytes '0'..'9' to signed -128..-119 and detect any larger value.
 if(s.size()>=16){
  auto digits=[](const char* start){
   auto v=_mm_loadu_si128(reinterpret_cast<const __m128i*>(start));
   auto d=_mm_add_epi8(v,_mm_set1_epi8(80));
   return _mm_movemask_epi8(_mm_cmpgt_epi8(d,_mm_set1_epi8(-119)))==0;
  };
  for(size_t i=0;i<s.size()-16;i+=16)if(!digits(s.data()+i))return false;
  return digits(s.data()+s.size()-16);
 }
#endif
 for(char c:s)if(unsigned(c-'0')>=10)return false;
 return true;
}
inline I small(V s){
 I n=0;
 for(char c:s)n=10*n+(c-'0');
 return n;
}
struct Reader{
 V src;
 bool take(V s){
  if(src.size()<s.size()||std::memcmp(src.data(),s.data(),s.size()))return false;
  src.remove_prefix(s.size());
  return true;
 }
 // JSON string contents, with opening quote already consumed.
 bool text(V& s){
  size_t i=0;
#ifdef __SSE2__
  while(src.size()-i>=16){
   auto v=_mm_loadu_si128(reinterpret_cast<const __m128i*>(src.data()+i));
   auto invalid=_mm_or_si128(_mm_cmplt_epi8(v,_mm_set1_epi8(32)),_mm_cmpeq_epi8(v,_mm_set1_epi8(127)));
   auto special=_mm_or_si128(_mm_cmpeq_epi8(v,_mm_set1_epi8(34)),_mm_cmpeq_epi8(v,_mm_set1_epi8(92)));
   unsigned mask=_mm_movemask_epi8(_mm_or_si128(invalid,special));
   if(mask){
    i+=__builtin_ctz(mask);
    if(src[i]!='"')return false;
    s=src.substr(0,i);src.remove_prefix(i+1);return true;
   }
   i+=16;
  }
#endif
  for(;i<src.size();i++){
   unsigned char c=src[i];
   if(c=='"'){s=src.substr(0,i);src.remove_prefix(i+1);return true;}
   if(c<32||c>=127||c=='\\')return false;
  }
  return false;
 }
 bool integer(V& s){
  size_t n=0;
  while(n<src.size()&&unsigned(src[n]-'0')<10)++n;
  if(!n||n>16||(n>1&&src[0]=='0'))return false;
  s=src.substr(0,n);
  src.remove_prefix(n);
  return !lt("9007199254740991",s);
 }
};

struct Policy{
 V chain,asset,agent,version,cap,single;
 std::unordered_set<V> allow;
 std::string head,prefix;
 V recipient[256]{};
 static unsigned key(V s){return (s.size()*29+unsigned(s[0]))&255;}
 bool permits(V s)const{
  return valid(s)&&(recipient[key(s)]==s||allow.count(s)!=0);
 }
 bool load(Reader& r){
  const char* start=r.src.data();
  V until;
  if(!r.take(R"({"chain":)")||!r.integer(chain)||(chain!="56"&&chain!="204")||
     !r.take(R"(,"asset":")")||!r.text(asset)||!scope(asset)||
     !r.take(R"(,"agent":")")||!r.text(agent)||!scope(agent)||
     !r.take(R"(,"version":")")||!r.text(version)||!scope(version))return false;
  head.assign(start,r.src.data()-start);
  if(!r.take(R"(,"from":0,"until":)")||!r.integer(until)||until=="0"||
     !r.take(R"(,"revoked":false,"limit":")")||!r.text(cap)||!number(cap)||
     !r.take(R"(,"single":")")||!r.text(single)||!number(single)||
     !r.take(R"(,"recipients":[)"))return false;
  prefix=head+R"(,"recipient":")";
  do{
   V s;
   if(!r.take("\"")||!r.text(s)||!valid(s))return false;
   if(allow.empty()){head+=R"(,"recipient":")";head.append(s);head+=R"(","id":")";}
   allow.insert(s);recipient[key(s)]=s;
  }while(r.take(","));
  return r.take(R"(]},"rows":[)");
 }
};

struct Segment{const char* start;const char* end;};
enum {REPLAY=-1,SCOPE=-2,POLICY=-3,BUDGET=-4};
struct Review{
 std::vector<I> results;
 std::vector<Wide> wide;
 std::vector<Segment> ranges;

 // This pass proves uniqueness by strict ordering and requires all rows to fit.
 bool ordered(Reader r,const Policy& p){
  if(p.cap.size()>18||p.single.size()>18)return false;
  I left=small(p.cap),single=small(p.single);
  V last;
  const char* begin=r.src.data();
  do{
   V id,units;
   if(!r.take(p.head)||!r.text(id)||!valid(id)||!lt(last,id)||!r.take(R"(,"units":")"))return false;
   last=id;
   I n=0;
   size_t digits=0;
   while(digits<r.src.size()&&digits<18){
    unsigned d=unsigned(r.src[digits]-'0');
    if(d>=10)break;
    n=n*10+d;
    ++digits;
   }
   if(!n||r.src[0]=='0'||n>left||n>single)return false;
   r.src.remove_prefix(digits);
   if(!r.take("\"}"))return false;
   left-=n;
   results.push_back(left);
  }while(r.take(","));
  if(r.src!="]}")return false;
  ranges.push_back({begin,r.src.data()});
  return true;
 }

 template<bool big,bool orderedOnly> bool review(Reader r,const Policy& p){
  results.clear();wide.clear();ranges.clear();
  I left=big?0:small(p.cap),single=big?0:small(p.single);
  Wide rest=big?Wide::parse(p.cap):Wide{};
  WideCache cache;
  const size_t estimate=r.src.size()/(p.prefix.size()+25+(big?p.single.size()/2:0))+1;
  Seen seen(r.src,orderedOnly?0:estimate);
  if(big)wide.reserve(estimate);
  bool adjoining=false;
  V prev;
  do{
   const char* start=r.src.data();
   V id,units;
   bool match=true,allowed=true;
   if(orderedOnly){
    if(!r.take(p.head))return false;
   }else if(r.take(p.prefix)){
    V recipient;
    if(!r.text(recipient)||!r.take(R"(,"id":")"))return false;
    allowed=p.permits(recipient);
   }else{
    V chain,asset,agent,version,recipient;
    if(!r.take(R"({"chain":)")||!r.integer(chain)||
       !r.take(R"(,"asset":")")||!r.text(asset)||
       !r.take(R"(,"agent":")")||!r.text(agent)||
       !r.take(R"(,"version":")")||!r.text(version)||
       !r.take(R"(,"recipient":")")||!r.text(recipient)||
       !r.take(R"(,"id":")"))return false;
    match=chain==p.chain&&asset==p.asset&&agent==p.agent&&version==p.version;
    allowed=p.permits(recipient);
   }
   if(!r.text(id)||!r.take(R"(,"units":")")||!r.text(units)||!r.take("}"))return false;
   Seen::Probe probe{};
   if(orderedOnly){
    if(!valid(id)||!lt(prev,id))return false;
    prev=id;
   }else if(valid(id))probe=seen.lookup(id);
   I outcome;
   if(probe.found)outcome=REPLAY;
   else if(!match)outcome=SCOPE;
   else if(!allowed||!valid(id)||!number(units))outcome=POLICY;
   else if(big){
    if(units=="0"||lt(p.single,units)||!rest.spend(cache.get(units)))outcome=BUDGET;
    else{wide.push_back(rest);outcome=0;}
   }else{
    I n=units.size()>18?0:small(units);
    if(!n||n>left||n>single)outcome=BUDGET;
    else{left-=n;outcome=left;}
   }
   results.push_back(outcome);
   if(outcome>=0){
    if(!orderedOnly)seen.add(probe,id);
    if(adjoining)ranges.back().end=r.src.data();
    else ranges.push_back({start,r.src.data()});
   }
   adjoining=outcome>=0;
  }while(r.take(","));
  return r.src=="]}";
 }

 template<class Sink> bool emit(Sink& sink)const{
  // One complete result fits in 160 bytes. Never send uninitialized padding.
  char chunk[131072];
  char* out=chunk;
  const char* end=chunk+sizeof(chunk);
  auto flush=[&](){bool ok=sink(V(chunk,size_t(out-chunk)));out=chunk;return ok;};
  auto append=[&](V s){std::memcpy(out,s.data(),s.size());out+=s.size();};
  append(R"({"results":[)");
  bool comma=false;
  size_t j=0;
  constexpr V reasons[]={"","replay","scope_or_expiry","policy","budget"};
  for(I code:results){
   if(end-out<160&&!flush())return false;
   if(comma)*out++=',';
   comma=true;
   if(code<0){
    append(R"({"state":"hold","reason":")");
    append(reasons[-code]);
   }else{
    append(R"({"state":"within_declared_budget","remaining":")");
    if(wide.empty())out=std::to_chars(out,out+20,code).ptr;
    else out=wide[j++].format(out);
   }
   append(R"(","action":false})");
  }
  if(end-out<32&&!flush())return false;
  append(R"(],"reserved":[)");
  bool first=true;
  for(const auto& span:ranges){
   if(!first)*out++=',';
   first=false;
   V bytes(span.start,span.end-span.start);
   if(bytes.size()+8>size_t(end-out)){
    if(!flush())return false;
    if(bytes.size()>sizeof(chunk)/2){if(!sink(bytes))return false;continue;}
   }
   append(bytes);
  }
  append("]}");
  return flush();
 }
};
template<class Sink> int run(V input,Sink sink){
 if(input.size()>512u*1024*1024)return 3;
 Reader r{input};
 Policy p;
 if(!r.take(R"({"p":)")||!p.load(r))return 3;
 Review review;
 if(r.src!="]}"){
  review.results.reserve(r.src.size()/(p.head.size()+14)+1);
  bool one=p.allow.size()==1;
  if(p.cap.size()>18||p.single.size()>18){
   if(!(one&&review.review<true,true>(r,p))&&!review.review<true,false>(r,p))return 3;
  }else if(!(one&&review.ordered(r,p))&&!review.review<false,false>(r,p))return 3;
 }
 return review.emit(sink)?0:2;
}
}
