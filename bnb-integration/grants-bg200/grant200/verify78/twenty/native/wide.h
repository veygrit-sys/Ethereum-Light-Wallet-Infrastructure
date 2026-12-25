#pragma once
#include <array>
#include <charconv>
#include <cstdint>
#include <cstring>
#include <string_view>
#include <unordered_set>
#include <vector>

namespace budget {
using V=std::string_view;
using U=std::uint64_t;
using I=std::int64_t;

// Five little-endian decimal limbs. The caller checks canonical uint256 width.
struct Wide {
 static constexpr U BASE=10000000000000000ULL;
 U w[5]{};
 static Wide parse(V s){
  Wide x;
  for(int i=0;!s.empty();++i){
   size_t count=s.size()<16?s.size():16;
   const char* end=s.data()+s.size();
   std::from_chars(end-count,end,x.w[i]);
   s.remove_suffix(count);
  }
  return x;
 }
 bool spend(const Wide& u){
  for(int i=4;i>=0;i--){
   if(w[i]<u.w[i])return false;
   if(w[i]>u.w[i])break;
  }
  U carry=0;
  for(int i=0;i<5;i++){
   U cost=u.w[i]+carry;
   carry=w[i]<cost;
   w[i]=w[i]-cost+(carry?BASE:0);
  }
  return true;
 }
 static void put4(char* dest,unsigned n){
  static constexpr char table[]=
   "00010203040506070809101112131415161718192021222324"
   "25262728293031323334353637383940414243444546474849"
   "50515253545556575859606162636465666768697071727374"
   "75767778798081828384858687888990919293949596979899";
  std::memcpy(dest,table+2*(n/100),2);
  std::memcpy(dest+2,table+2*(n%100),2);
 }
 static void put8(char* dest,unsigned n){put4(dest,n/10000);put4(dest+4,n%10000);}
 char* format(char* out)const{
  int i=4;
  while(i&&w[i]==0)--i;
  out=std::to_chars(out,out+16,w[i]).ptr;
  while(i){
   U value=w[--i];
   put8(out,value/100000000);
   put8(out+8,value%100000000);
   out+=16;
  }
  return out;
 }
};

struct WideCache {
 struct Item{V key;Wide value;};
 Item slots[512]{};
 const Wide& get(V key){
  U s=0;
  if(key.size()>=8)std::memcpy(&s,key.data()+key.size()-8,8);
  else s=std::hash<V>{}(key);
  size_t i=((s^(s>>29))*0x9e3779b97f4a7c15ULL)>>55;
  auto& slot=slots[i];
  if(slot.key!=key){slot.key=key;slot.value=Wide::parse(key);}
  return slot.value;
 }
};

// Exact accepted-ID table over immutable byte offsets. A collision always
// requires byte equality. Spill IDs after 48 probes to a set of string views.
struct Seen {
 const char* origin;
 std::vector<U> slots;
 std::unordered_set<V> spill;
 explicit Seen(V bytes,size_t estimate):origin(bytes.data()){
  size_t n=16;
  while(n<2*estimate)n*=2;
  slots.resize(n);
 }
 struct Probe{U* slot;U candidate;bool found;};
 Probe lookup(V id){
  U h=std::hash<V>{}(id);
  U key=((h>>32)&0xffffff00ULL)|(id.size()-1);
  U word=(U(id.data()-origin)<<32)|key;
  for(size_t i=0;i<48;i++){
   U& old=slots[(h+i)&(slots.size()-1)];
   if(!old)return {&old,word,false};
   if(std::uint32_t(old)==key&&
      !std::memcmp(origin+(old>>32),id.data(),id.size()))return {nullptr,0,true};
  }
  return {nullptr,0,spill.count(id)!=0};
 }
 void add(Probe q,V id){
  if(q.slot)*q.slot=q.candidate;
  else spill.insert(id);
 }
};
}
