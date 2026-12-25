#include "key.h"
#define exactid previous
#include "../../id/index.h"
#undef exactid
#include <chrono>
#include <iostream>
#include <random>
#include <string>
#include <utility>
#include <cassert>
using View=std::string_view;
using namespace std::chrono;
constexpr unsigned N=100000;
struct Trace {
 std::string input;
 std::vector<std::pair<unsigned,unsigned>> rows;
 std::vector<bool> allow;
 std::vector<unsigned char> expected;
 explicit Trace(unsigned mode) {
  std::mt19937_64 rng(31741+mode);
  std::vector<std::string> keys;
  for(unsigned i=0;i<N;++i){
   auto v=std::to_string(rng()%10000000);
   auto x=std::to_string(rng());
   std::string key;
   if(mode==0){
    std::string prefix[]={"受注/","訂","M:","A\t","","Ι","ç/","LN-"};
    key=prefix[rng()%8]+v;
   }else if(mode==1){
    key="référence :"+x+"-"+std::to_string(i);
   }else{
    key="payment/"+v;
   }
   if(i>0&&rng()%7==0)key=keys[rng()%keys.size()];
   rows.emplace_back(input.size(),key.size());
   input+=key;
   input.append(121,'.');
   allow.push_back(rng()%100<((mode==2)?100:74));
   keys.push_back(key);
  }
  std::unordered_set<View> admitted;
  for(unsigned i=0;i<N;++i){
   auto id=view(i);
   bool hit=admitted.count(id);
   expected.push_back(hit);
   if(!hit&&allow[i])admitted.insert(id);
  }
 }
 View view(unsigned i)const{return View(input).substr(rows[i].first,rows[i].second);}
};
template<class Index> long long measure(const Trace& data){
 std::vector<unsigned char> result(N);
 auto start=steady_clock::now();
 {
  Index t(data.input,N);
  for(unsigned i=0;i<N;++i){
   View x=data.view(i);
   bool hit=t.contains(x);
   result[i]=hit;
   if(!hit&&data.allow[i])t.add(x);
  }
 }
 auto ns=duration_cast<nanoseconds>(steady_clock::now()-start).count();
 assert(result==data.expected);
 return ns;
}
int main(){
 std::cout<<"profile,pair,first,prior_ns,new_ns,table_bytes,spill_keys\n";
 for(unsigned profile=0;profile<3;profile++){
  Trace d(profile);
  std::size_t memory=0,spill=0;
  {
   exactid::Index t(d.input,N);
   for(unsigned i=0;i<N;++i){
    auto id=d.view(i);
    if(!t.contains(id)&&d.allow[i])t.add(id);
   }
   memory=t.tableBytes();spill=t.spilled();
  }
  for(unsigned j=0;j<26;j++){
   long long a,b;
   if(j%2){a=measure<previous::Index>(d);b=measure<exactid::Index>(d);}
   else {b=measure<exactid::Index>(d);a=measure<previous::Index>(d);}
   if(j>=2)std::cout<<profile<<','<<(j-1)<<','<<(j%2?"prior":"new")<<','<<a<<','<<b<<','<<memory<<','<<spill<<'\n';
  }
 }
}
