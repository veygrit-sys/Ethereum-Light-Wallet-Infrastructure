// Exact membership differential. Every query has a distinct offset in immutable storage.
#include "routing.h"
#include <algorithm>
#include <cassert>
#include <iostream>
#include <random>
#include <string>
#include <unordered_set>
#include <vector>
using V=std::string_view;
using Keys=std::vector<std::string>;
static size_t probes=0;
static void run(const Keys &keys,size_t estimate){
 std::string bytes;
 for(int rep=0;rep<4;++rep)for(const auto &s:keys)bytes+=s;
 steady::MixedIndex index(bytes,estimate);
 std::unordered_set<std::string> accepted;
 size_t pos=0;
 for(int pass=0;pass<4;++pass){
  for(size_t i=0;i<keys.size();++i){
   const auto &key=keys[i];
   V req(bytes.data()+pos,key.size());
   pos+=key.size();
   bool replay=accepted.count(key)!=0;
   assert(index.contains(req)==replay);
   ++probes;
   // Reject some first appearances, then retry. No intervening lookup is
   // allowed between admission and add, matching the production scanner.
   if(!replay&&(pass>=2||(i+pass)%3==0)){
    accepted.insert(key);
    index.add(req);
   }
   if(pass==3)assert(replay);
  }
 }
 assert(pos==bytes.size());
}
int main(){
 Keys shapes={"x0z","x00z","x000z","x1z","x01z","x001z","x0001z","x10z",
              "x4194303z","x4194304z","x41943040z","x0004194303z",
              "X1z","x1Z","x1z0","x1z00","x1z2","x1z3","x2z3","x2z2",
              "0","00","000","1","01","001","10","010","0010","0a2","a2",
              "数字なし","領収1号","領収01号","é1","é1",R"(\u00002)",R"(\\u00002)",
              R"(a\"1b)",R"(a\\1b)",R"(a\t1b)","１２３","١٢٣",std::string(256,'0')};
 for(int n:{63,64,65,256})shapes.push_back(std::string(n-1,'a')+"1");
 for(int i=0;i<16;++i){
  // Rotate which shapes fit the eight slots including the all-zero family.
  std::rotate(shapes.begin(),shapes.begin()+7,shapes.end());
  run(shapes,i%2?1:shapes.size());
 }
 std::mt19937 random(90125);
 Keys randomIds;
 for(int i=0;i<10000;++i){
  const auto n=random()%(1u<<23);
  randomIds.push_back(std::string(1,char('A'+random()%14))+std::string(random()%5,'0')+
                      std::to_string(n)+"x"+std::to_string(random()%3));
  if(i%11==0)randomIds.push_back(randomIds.back());
 }
 run(randomIds,1); // Only eight in-table fallback slots. Force spill.
 run(randomIds,randomIds.size());
 std::cout<<probes<<" mixed route probes matched unordered_set\n";
}
