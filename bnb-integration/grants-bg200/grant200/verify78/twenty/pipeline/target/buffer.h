#pragma once
#include "../output.h"
namespace bounded {
// The optional third stage owns a short FIFO. Pointers to the immutable
// request may be borrowed. Formatted segments must be copied or transferred before
// returning control to the formatter. At most four live payloads.
using budget::V;
template<class Sink>
struct Files {
 struct Page{
  std::unique_ptr<char[]> data;
  V bytes;
 };
 static constexpr unsigned pages=4;
 Page q[pages];
 V src;
 Sink& sink;
 std::mutex m;
 std::condition_variable ready,free;
 size_t start=0,end=0;
 bool closed=false,error=false;
#ifdef BUDGET_TRANSFER
 std::unique_ptr<char[]> active{new char[393216]};
 struct Producer{
  Files& q;
  char* page()const{return q.active.get();}
  bool operator()(V chunk)const{return q.send(chunk);}
 };
#endif
 std::thread worker;
 Files(V input,Sink& S):src(input),sink(S),worker([this](){drain();}){}
 void drain(){
  try{
   std::unique_lock<std::mutex> g(m);
   for(;;){
    ready.wait(g,[&](){return start<end||closed;});
    if(start==end)return;
    const auto v=q[start%pages].bytes;
    g.unlock();
    bool ok=sink(v);
    g.lock();
    if(!ok){error=true;free.notify_one();return;}
    start++;
    free.notify_one();
   }
  }catch(...){std::lock_guard<std::mutex> g(m);error=true;free.notify_one();}
 }
 bool send(V chunk){
  std::unique_lock<std::mutex> g(m);
  free.wait(g,[&](){return end-start<pages||error;});
  if(error)return false;
  Page& p=q[end%pages];
  g.unlock();
  auto offset=reinterpret_cast<uintptr_t>(chunk.data())-reinterpret_cast<uintptr_t>(src.data());
  if(offset<=src.size()&&chunk.size()<=src.size()-offset)p.bytes=chunk;
  else{
   if(chunk.size()>393216)return false;
   if(!p.data)p.data.reset(new char[393216]);
#ifdef BUDGET_TRANSFER
   if(chunk.data()!=active.get())return false;
   active.swap(p.data);
#else
   std::memcpy(p.data.get(),chunk.data(),chunk.size());
#endif
   p.bytes=V(p.data.get(),chunk.size());
  }
  g.lock();
  ++end;
  ready.notify_one();
  return true;
 }
 bool finish(){
  {std::lock_guard<std::mutex> g(m);closed=true;}
  ready.notify_one();
  worker.join();
  return !error;
 }
 ~Files(){if(worker.joinable())finish();}
};
template<class Sink> int file(V input,Sink s){
 if(input.size()<(1u<<20))return batch::memory(input,s);
 Files<Sink> output(input,s);
#ifdef BUDGET_TRANSFER
 int result=batch::file(input,typename Files<Sink>::Producer{output});
#else
 int result=batch::file(input,[&](V v){return output.send(v);});
#endif
 return output.finish()?result:2;
}
}
