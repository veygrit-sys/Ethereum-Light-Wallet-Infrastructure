#pragma once
#include "../../../accelerated/fast.h"
namespace pace {
using namespace budget;
// Policy-local. An entire validated recipient header must agree before the
// cached permission is used. A miss leaves the reader unchanged.
struct Headers {
 struct Item { V bytes; bool allowed=false; };
 Item cache[256]{};
 bool read(Reader& r,const Policy& p,bool& matches,bool& allowed){
  auto start=r.src;
  if(start.size()<=p.prefix.size())return false;
  auto& item=cache[static_cast<unsigned char>(start[p.prefix.size()])];
  if(!item.bytes.empty()&&r.take(item.bytes)){
   allowed=item.allowed;
   return true;
  }
  V recipient;
  if(!batch::scopeAndRecipient(r,p,matches,recipient))return false;
  allowed=p.permits(recipient);
  if(matches)item={start.substr(0,start.size()-r.src.size()),allowed};
  return true;
 }
};
// Repetitions of the same canonical amount can skip rescanning the decimal
// and the JSON delimiter. The short fingerprint only selects a candidate.
// An exact comparison includes BOTH the closing quote and closing brace.
struct Amounts {
 struct Entry { V bytes; faster::Parsed value; };
 Entry table[512]{};
 bool read(Reader& r,const Policy& p,V& raw,const faster::Parsed*& parsed){
  const auto wire=r.src;
  auto slot=[](V s){
   U word=0;
   std::memcpy(&word,s.data(),8);
   return unsigned(((word^(word>>31))*0x9e3779b97f4a7c15ULL)>>55);
  };
  if(wire.size()>=10){
   auto& known=table[slot(wire)];
   if(!known.bytes.empty()&&r.take(known.bytes)){
    parsed=&known.value;
    raw=parsed->key;
    return true;
   }
  }
  if(!r.text(raw)||!r.take("}"))return false;
  if(!number(raw)){parsed=nullptr;return true;}
  // Short amounts cannot use the 8-byte fingerprint. Reserve one
  // scratch entry for the current row, never for future cache hits.
  auto& e=raw.size()<8?scratch:table[slot(raw)];
  e.bytes=wire.substr(0,raw.size()+2);
  e.value.key=raw;e.value.allowed=raw!="0"&&!lt(p.single,raw);
  if(e.value.allowed)e.value.quantity=Wide::parse(raw);
  parsed=&e.value;
  return true;
 }
 Entry scratch{};
};
}
