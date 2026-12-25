#include "digits.h"
#include <cassert>
#include <random>
#include <cstdio>
using namespace budget;
int main(){
 for(unsigned k=0;k<10000;k++)assert(k/100==((k*5243)>>19));
 for(unsigned k=0;k<100;k++)assert(k/10==((k*6554)>>16));
 auto check=[](Wide value){
  char a[80],b[80];
  auto last=batch::decimal(a,value);
  auto end=value.format(b);
  assert(V(a,last-a)==V(b,end-b));
  (void)last;(void)end;
 };
 for(unsigned k=0;k<10000;k++){
  Wide v;
  v.w[4]=1;
  for(int i=0;i<4;i++)v.w[i]=U(k)*1000100010001ULL;
  check(v);
 }
 std::mt19937_64 rng(56);
 for(int k=0;k<100000;k++){
  Wide v;
  for(int i=0;i<k%6;i++)v.w[i]=rng()%Wide::BASE;
  check(v);
 }
 puts("110000 full decimal strings, 10100 reciprocal checks");
}
