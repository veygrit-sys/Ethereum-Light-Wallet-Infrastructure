// Deterministic transfer faults. Check that a partial range is never duplicated.
#include <cassert>
#include <cerrno>
#include <iostream>
#include <string>
#include <string_view>
#include <unistd.h>
static int calls=0,mode=0;
static std::string input,output;
static ssize_t injected(int from,off64_t* offset,int to,off64_t* out,size_t length,unsigned flags){
 assert(from==7&&to==9&&!out&&!flags);
 ++calls;
 if(calls==1){errno=EINTR;return -1;}
 if(calls==2){
  assert(length>123);
  output.append(input,size_t(*offset),123);
  *offset+=123;
  return 123;
 }
 if(mode==0){errno=EXDEV;return -1;}
 if(mode==1)return 0;
 output.append(input,size_t(*offset),length);
 *offset+=off64_t(length);
 return ssize_t(length);
}
#define copy_file_range injected
#include "windows.h"
#undef copy_file_range
struct Stage {
 int fd=9;
 size_t fallbacks=0;
 bool writeAll(std::string_view chunk){++fallbacks;output.append(chunk);return true;}
};
int main(){
 for(unsigned i=0;i<(1u<<20)+300;++i)input+=char('a'+i%23);
 std::string_view span(input.data()+17,1u<<20);
 for(mode=0;mode<3;++mode){
  Stage stage;
  calls=0;
  output.clear();
  assert(steady::writeSpan(7,input.data(),input.size(),span,stage));
  assert(calls==3&&output==span&&stage.fallbacks==size_t(mode!=2));
 }
 std::cout<<"3 interrupted and partial transfer scenarios matched expected bytes\n";
}
