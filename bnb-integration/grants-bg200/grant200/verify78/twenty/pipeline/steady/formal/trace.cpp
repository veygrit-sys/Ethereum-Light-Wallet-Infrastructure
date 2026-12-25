// Produce offsets from the production scanner, not an emulated segmentation.
#ifdef STEADY_TRACE
#include "scan.h"
#else
#include "../../scan.h"
#endif
#include "../windows.h"
#include <iostream>
#include <string>

int main(){
 std::string input;
 while(std::getline(std::cin,input)){
  budget::Reader r{input};
  budget::Policy p;
  if(!batch::load(r,p))return 1;

  batch::Collect q;
  int status=batch::wide(p)?batch::scan<true>(r,p,q,q.ranges):batch::scan<false>(r,p,q,q.ranges);
  if(status)return 2;
  static_assert(sizeof(steady::OffsetSpan)==8);
  steady::Runs compact(input.data());
#ifdef STEADY_TRACE
  batch::Collect direct;
  status=batch::wide(p)?batch::scan<true>(r,p,direct,compact):batch::scan<false>(r,p,direct,compact);
  if(status||direct.results!=q.results)return 6;
#else
  const char* begin=r.src.data();
  bool adjacent=false;
  for(auto verdict:q.results){
   // Fixture keys cannot contain a closing brace. The production scanner
   // above performs full parsing. This locator is confined to the trace.
   const char* stop=std::strchr(begin,'}');
   if(!stop)return 3;
   ++stop;
   if(verdict>=0)compact.record(adjacent,begin,stop);
   adjacent=verdict>=0;
   begin=stop+1;
  }
#endif
  bool sep=false;
  size_t count=0;
  for(const auto &span:compact){
   if(count>=q.ranges.size()||span.start!=q.ranges[count].start||
      span.end!=q.ranges[count].end)return 4;
   ++count;
   if(sep)std::cout<<',';
   sep=true;
   std::cout<<span.start-input.data()<<':'<<span.end-input.data();
  }
  if(count!=q.ranges.size())return 5;
  std::cout<<'\n';
 }
}
