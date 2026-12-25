#pragma once
#include "scan.h"
#include "digits.h"
#include <thread>
#include <mutex>
#include <condition_variable>
namespace batch {
constexpr size_t rows=2048,depth=8;
template<class Sink> class Writer {
 Sink& sink;
 bool comma=false;
  // One complete result fits in 160 bytes. Never send uninitialized padding.
  static constexpr size_t capacity=393216;
#ifdef BUDGET_TRANSFER
  // The consumer only recycles a page after its last write returned.
  char* chunk=sink.page();
#else
  char chunk[capacity];
#endif
  char* out=chunk;
  const char* end=chunk+capacity;
  bool flush(){
   bool ok=sink(V(chunk,size_t(out-chunk)));
#ifdef BUDGET_TRANSFER
   if(!ok)return false;
   chunk=sink.page();
   end=chunk+capacity;
#endif
   out=chunk;
   return ok;
  }
  void append(V s){std::memcpy(out,s.data(),s.size());out+=s.size();};


public:
 explicit Writer(Sink& s):sink(s){append(R"({"results":[)");}
 bool block(const Collect& b){
  size_t j=0;
  constexpr V reasons[]={"","replay","scope_or_expiry","policy","budget"};
  for(I code:b.results){
   if(end-out<160&&!flush())return false;
   if(comma)*out++=',';
   comma=true;
   if(code<0){
    append(R"({"state":"hold","reason":")");
    append(reasons[-code]);
   }else{
    append(R"({"state":"within_declared_budget","remaining":")");
    if(b.wide.empty())out=std::to_chars(out,out+20,code).ptr;
    else out=decimal(out,b.wide[j++]);
   }
   append(R"(","action":false})");
  }

  return j==b.wide.size();
 }
 bool finish(const std::vector<Segment>& ranges){
  if(end-out<32&&!flush())return false;
  append(R"(],"reserved":[)");
  bool first=true;
  for(const auto& span:ranges){
   if(!first)*out++=',';
   first=false;
   V bytes(span.start,span.end-span.start);
   if(bytes.size()+8>size_t(end-out)){
    if(!flush())return false;
    if(bytes.size()>capacity/2){if(!sink(bytes))return false;continue;}
   }
   append(bytes);
  }
  append("]}");
  return flush();
 }
};
// A bounded queue. Only the consumer accesses emitted bytes until join().
template<class Sink> class Stream{
 Collect ring[depth];
 std::mutex lock;
 std::condition_variable ready,space;
 size_t produced=0,consumed=0;
 bool done=false,failed=false;
 Writer<Sink> writer;
 std::thread worker;
 void consume(){
  try{
   std::unique_lock<std::mutex> g(lock);
   for(;;){
    ready.wait(g,[&]{return done||consumed<produced;});
    if(consumed==produced)return;
    Collect& b=ring[consumed%depth];
    g.unlock();
    bool ok=writer.block(b);
    b.results.clear();b.wide.clear();
    g.lock();
    if(!ok){failed=true;space.notify_one();return;}
    ++consumed;
    space.notify_one();
   }
  }catch(...){std::lock_guard<std::mutex> g(lock);failed=true;space.notify_one();}
 }
 bool publish(){
  std::unique_lock<std::mutex> g(lock);
  ++produced;
  ready.notify_one();
  space.wait(g,[&]{return failed||produced-consumed<depth;});
  return !failed;
 }
 void join(){
  {std::lock_guard<std::mutex> g(lock);done=true;}
  ready.notify_one();
  worker.join();
 }
public:
 explicit Stream(Sink& sink,bool wide):writer(sink){
  for(auto &b:ring){b.results.reserve(rows);if(wide)b.wide.reserve(rows);}
  worker=std::thread(&Stream::consume,this);
 }
 ~Stream(){if(worker.joinable())join();}
 template<bool big> bool record(I x,const Wide& value){
  Collect &b=ring[produced%depth];
  b.record<big>(x,value);
  return b.results.size()<rows||publish();
 }
 bool finish(const std::vector<Segment>& spans){
  if(!ring[produced%depth].results.empty()&&!publish())return false;
  join();
  return !failed&&writer.finish(spans);
 }
};
template<class Sink> int file(V input,Sink sink){
 if(input.size()<(1u<<20))return memory(input,sink);
 Reader r{input};
 Policy p;
 if(!load(r,p))return 3;
 std::vector<Segment> spans;
 Stream<Sink> q(sink,wide(p));
 int status=wide(p)?scan<true>(r,p,q,spans):scan<false>(r,p,q,spans);
 if(status)return status;
 return q.finish(spans)?0:2;
}
}
