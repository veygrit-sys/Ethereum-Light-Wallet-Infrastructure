// Included from the generated batch namespace. Only the parser writes a free
// block. The ordered budget consumer owns a published block up to release().
struct ParsedRow {
 const char *start,*end;
 V id;
 unsigned key;
 bool valid;
 I preliminary;
 Wide cost;
};
struct Ahead {
 static constexpr unsigned capacity=1024,slots=4;
 struct Block {ParsedRow rows[capacity]; unsigned count;};
 std::unique_ptr<Block[]> blocks{new Block[slots]};
 std::mutex lock;
 std::condition_variable space,ready;
 unsigned head=0,tail=0;
 int status=0;
 bool closed=false,aborted=false;
 std::thread worker;
 Ahead(Reader r,const Policy& p):worker([this,r,&p]{
   int code;
   try{code=parse(r,p);}catch(...){code=2;}
   std::lock_guard<std::mutex> g(lock);
   status=code;closed=true;ready.notify_one();
 }){}
 ~Ahead(){
  {std::lock_guard<std::mutex> g(lock);aborted=true;}
  space.notify_one();
  worker.join();
 }
 int parse(Reader r,const Policy& p){
  faster::SuffixSet route;
  faster::Amounts amounts;
  bool enabled=true;
  for(;;){
   std::unique_lock<std::mutex> g(lock);
   space.wait(g,[&]{return aborted||tail-head<slots;});
   if(aborted)return 2;
   auto &b=blocks[tail%slots];
   g.unlock();
   b.count=0;
   bool more;
   do{
    auto &a=b.rows[b.count++];
    a.start=r.src.data();
    V recipient,units;
    bool matches=true;
    if(!scopeAndRecipient(r,p,matches,recipient))return 3;
    auto copy=r;
    if(enabled&&route.read(copy,a.key)){
     r=copy;
     a.valid=true;
    }else{
     if(route.first)enabled=false;
     a.key=faster::SuffixSet::bound;
     if(!exactid::readId(r.src,a.id,a.valid)||!r.take(R"(,"units":")"))return 3;
    }
    if(!r.text(units)||!r.take("}"))return 3;
    a.end=r.src.data();
    if(!matches)a.preliminary=SCOPE;
    else if(!a.valid||!p.permits(recipient))a.preliminary=POLICY;
    else{
     const auto *n=amounts.parse(units,p.single);
     if(!n)a.preliminary=POLICY;
     else if(!n->allowed)a.preliminary=BUDGET;
     else{a.preliminary=0;a.cost=n->quantity;}
    }
    more=r.take(",");
   }while(more&&b.count<capacity);
   g.lock();
   ++tail;
   ready.notify_one();
   if(!more)return r.src=="]}"?0:3;
  }
 }
 Block* take(){
  std::unique_lock<std::mutex> g(lock);
  ready.wait(g,[&]{return closed||tail!=head;});
  return tail==head?nullptr:&blocks[head%slots];
 }
 void release(){
  std::lock_guard<std::mutex> g(lock);
  ++head;space.notify_one();
 }
};
template<class Out,class Spans>
int overlap(Reader r,const Policy& p,Out& out,Spans& spans,steady::Window *pages){
 if(r.src=="]}")return 0;
 auto estimate=r.src.size()/(p.prefix.size()+20+p.single.size()/2)+1;
 Ahead queue(r,p);
 Identity ids(r.src,estimate);
 if(!ids.numeric.bits)return 2; // allocation guard added after study D
 spans.reserve(estimate/4);
 Wide rest=Wide::parse(p.cap);
 bool adjoining=false;
 while(auto* b=queue.take()){
  for(unsigned j=0;j<b->count;++j){
   const auto &a=b->rows[j];
   I code=a.preliminary;
   bool known=false;
   if(a.valid){
    if(a.key<faster::SuffixSet::bound)known=ids.numeric.contains(a.key);
    else {
     if(!ids.general)ids.general=std::make_unique<GeneralIndex>(ids.input,ids.estimate);
     known=ids.general->contains(a.id);
    }
   }
   if(known)code=REPLAY;
   else if(code==0){
    if(!rest.spend(a.cost))code=BUDGET;
    else{
     ids.add(a.key,a.id);
     steady::record(spans,adjoining,a.start,a.end);
    }
   }
   adjoining=code==0;
   if(pages)pages->advance(a.end);
   if(!out.template record<true>(code,rest))return 2;
  }
  queue.release();
 }
 return queue.status;
}
