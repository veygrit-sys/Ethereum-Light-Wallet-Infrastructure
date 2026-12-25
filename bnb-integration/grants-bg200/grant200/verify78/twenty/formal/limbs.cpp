// Differential test for the same decimal parser, arithmetic and formatter used by the CLI.
#include "../native/review.h"
#include <iostream>
int main(){
 std::ios::sync_with_stdio(false);
 std::string a,b;
 while(std::cin>>a>>b){
  if(!budget::number(a)||!budget::number(b))return 2;
  auto x=budget::Wide::parse(a), y=budget::Wide::parse(b);
  char out[96];
  bool ok=x.spend(y);
  auto* end=x.format(out);
  std::cout<<int(ok)<<" "<<std::string_view(out,end-out)<<'\n';
 }
 return 0;
}
