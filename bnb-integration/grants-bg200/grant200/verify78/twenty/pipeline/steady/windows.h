#pragma once
#include <cstdint>
#include <vector>
#include <sys/mman.h>
#include <unistd.h>
#include "../../native/review.h"
namespace steady {
// Read-only, immutable regular file mappings only. Never advise user buffers.
// A mapping remains addressable after DONTNEED. A later reference reloads
// clean bytes from the same file. Ignoring a failed hint preserves correctness.
class Window {
 const char *base=nullptr;
 size_t threshold=0;
 size_t cursor=0;
 static constexpr size_t MiB=1u<<20;
public:
 void set(budget::V v){
  if(v.size()>=11*MiB&&sysconf(_SC_PAGESIZE)==4096&&
     (reinterpret_cast<uintptr_t>(v.data())&4095)==0){
   base=v.data();
   threshold=11*MiB;
   cursor=4*MiB;
  }
 }
 // Release the already copied prefix on the second, ordered pass.
 void replay(const char* p){
  if(base&&size_t(p-base)>=4*MiB){
   madvise(const_cast<char*>(base),4*MiB,MADV_DONTNEED);
   base=nullptr;
  }
 }
 void advance(const char *p){
  if(!base||size_t(p-base)<threshold)return;
  size_t end=(size_t(p-base)-MiB)&~size_t(4095);
  madvise(const_cast<char*>(base)+cursor,end-cursor,MADV_DONTNEED);
  cursor=end;
  threshold=end+9*MiB;
 }
};
struct OffsetSpan {uint32_t begin,end;};
class Runs {
 const char *origin;
 std::vector<OffsetSpan> data;
public:
 Window* window;
 Runs(const char *base,Window* w=nullptr):origin(base),window(w){}
 void reserve(size_t n){data.reserve(n);}
 void record(bool adjacent,const char *a,const char *b){
  uint32_t end=uint32_t(b-origin);
  if(adjacent)data.back().end=end;
  else data.push_back({uint32_t(a-origin),end});
 }
 struct Cursor {
  const char *origin;
  std::vector<OffsetSpan>::const_iterator it;
  Window* window;
  budget::Segment operator*()const{
   if(window)window->replay(origin+it->begin);
   return {origin+it->begin,origin+it->end};
  }
  bool operator!=(const Cursor& b)const{return it!=b.it;}
  Cursor& operator++(){++it;return *this;}
 };
 Cursor begin()const{return {origin,data.begin(),window};}
 Cursor end()const{return {origin,data.end(),window};}
};
inline void record(std::vector<budget::Segment>& v,bool adjacent,const char *a,const char *b){
 if(adjacent)v.back().end=b;
 else v.push_back({a,b});
}
inline void record(Runs& v,bool adjacent,const char *a,const char *b){v.record(adjacent,a,b);}
}
#include <cerrno>
namespace steady {
template<class Staged>
bool writeSpan(int source,const char* origin,size_t n,budget::V bytes,Staged& out){
 size_t pos=reinterpret_cast<uintptr_t>(bytes.data())-reinterpret_cast<uintptr_t>(origin);
 if(out.fd>=0&&bytes.size()>=(1u<<20)&&pos<=n&&bytes.size()<=n-pos){
  off64_t offset=off64_t(pos);
  while(!bytes.empty()){
   ssize_t k=copy_file_range(source,&offset,out.fd,nullptr,bytes.size(),0);
   if(k<0&&errno==EINTR)continue;
   if(k<=0)break; // resume at the first byte not transferred
   bytes.remove_prefix(size_t(k));
  }
 }
 return bytes.empty()||out.writeAll(bytes);
}
}
