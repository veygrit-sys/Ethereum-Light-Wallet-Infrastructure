#include "output.h"
#include <stdexcept>
#include <fstream>
#include <iostream>
#include <cassert>
int main(int argc,char** argv){
 assert(argc==2);
 std::ifstream in(argv[1]);
 std::string request((std::istreambuf_iterator<char>(in)),{});
 assert(request.size()>=1048576);
 std::string ref;
 assert(batch::memory(request,[&](budget::V bytes){ref.append(bytes);return true;})==0);
 size_t count=0,offset=0;
 assert(batch::file(request,[&](budget::V bytes){
  assert(ref.compare(offset,bytes.size(),bytes)==0);
  offset+=bytes.size();++count;return true;
 })==0);
 assert(offset==ref.size()&&count>4);
 for(size_t stop:{size_t(1),size_t(3),count/2,count}){
  for(bool throws:{false,true}){
   size_t i=0;
   int result;
   try{
    result=batch::file(request,[&](budget::V){
     if(++i!=stop)return true;
     if(throws)throw std::runtime_error("injected sink failure");
     return false;
    });
   }catch(const std::runtime_error&){assert(throws);result=2;}
   assert(result==2&&i==stop);
  }
 }
 std::cout<<"8 injected sink failures, output order verified\n";
}
