#pragma once
#include "key/key.h"
#include <memory>
#include <cstdlib>
#include <string_view>
namespace steady {
// Optional fast route for mixed templates. Each distinct (prefix, number of
// leading zeroes, suffix) has its own bit. Both string fields are checked
// exactly. IDs are complete, already validated canonical JSON contents.
class MixedIndex {
 using V=std::string_view;
 struct Shape {V head,tail;size_t zeros;};
 Shape shapes[8]{};
 unsigned count=0;
 static constexpr unsigned bound=1u<<22;
 std::unique_ptr<unsigned char,decltype(&std::free)> flags{
  static_cast<unsigned char*>(std::calloc(bound,1)),&std::free};
 unsigned number=0,mask=0;
 V input;
 size_t estimate;
 std::unique_ptr<exactid::Index> other;
 bool route(V s){
  if(!flags||s.size()<2||s.size()>64)return false;
  size_t i=0;
  while(i<s.size()&&unsigned(s[i]-'0')>=10)++i;
  if(i==s.size())return false;
  size_t begin=i;
  while(i<s.size()&&s[i]=='0')++i;
  const size_t zeros=i-begin;
  number=0;
  while(i<s.size()&&unsigned(s[i]-'0')<10){
   number=10*number+unsigned(s[i]-'0');
   if(number>=bound)return false;
   ++i;
  }
  V head=s.substr(0,begin),tail=s.substr(i);
  unsigned j=0;
  for(;j<count;++j){
   const auto& shape=shapes[j];
   if(shape.head.size()==head.size()&&shape.tail.size()==tail.size()&&
      shape.zeros==zeros&&shape.head==head&&shape.tail==tail)break;
  }
  if(j==count){
   if(count==8)return false;
   shapes[count++]={head,tail,zeros};
  }
  mask=1u<<j;
  return true;
 }
public:
 MixedIndex(V in,size_t expected):input(in),estimate(expected){}
 bool contains(V id){
  if(route(id))return (flags.get()[number]&mask)!=0;
  mask=0;
  if(!other)other=std::make_unique<exactid::Index>(input,estimate);
  return other->contains(id);
 }
 // Called only for a valid admission immediately after its lookup.
 void add(V id){
  if(mask)flags.get()[number]|=mask;
  else other->add(id);
 }
};
}
