// Linux Node-API C subset for builds without a development header package.
#include <charconv>
#include <cmath>
#include <cstdint>
#include <cstring>
#include <string_view>
using std::size_t;
using std::uint32_t;
using std::uint64_t;
using View=std::string_view;
using Env=struct napi_env__*;
using Obj=struct napi_value__*;
using Info=struct napi_callback_info__*;
using Callback=Obj(*)(Env,Info);
extern "C" {
 int napi_get_cb_info(Env,Info,size_t*,Obj*,Obj*,void**);
 int napi_create_function(Env,const char*,size_t,Callback,void*,Obj*);
 int napi_set_named_property(Env,Obj,const char*,Obj);
 int napi_is_buffer(Env,Obj,bool*);
 int napi_get_buffer_info(Env,Obj,void**,size_t*);
 int napi_get_value_double(Env,Obj,double*);
 int napi_get_undefined(Env,Obj*);
 int napi_create_uint32(Env,uint32_t,Obj*);
 int napi_create_buffer(Env,size_t,void**,Obj*);
}

namespace {
constexpr size_t maxBytes=256u*1024*1024;
constexpr double limit=9007199254740991.0;
static_assert(sizeof(double)==8 && sizeof(size_t)==8);
struct Bytes {
 char* data=nullptr;
 size_t n=0;
 bool get(Env env,Obj obj){
  bool valid=false;
  void *memory=nullptr;
  if(napi_is_buffer(env,obj,&valid)||!valid||napi_get_buffer_info(env,obj,&memory,&n)||
     !memory||n==0||n>maxBytes)return false;
  data=static_cast<char*>(memory);
  return true;
 }
};
Obj fail(Env e){Obj v=nullptr;napi_get_undefined(e,&v);return v;}
bool valid(double d){return d>=0&&d<=limit&&std::trunc(d)==d;}
bool number(Env e,Obj obj,uint64_t& x){
 double d;
 if(napi_get_value_double(e,obj,&d)||!valid(d))return false;
 x=static_cast<uint64_t>(d);
 return true;
}
bool take(View& src,View token){
 if(src.size()<token.size()||std::memcmp(src.data(),token.data(),token.size()))return false;
 src.remove_prefix(token.size());
 return true;
}
bool decimal(View& src,uint64_t& out){
 // At most fifteen digits. A longer field cannot pass the following delimiter.
 size_t i=0;
 uint64_t val=0;
 while(i<src.size()&&i<15){
  unsigned digit=static_cast<unsigned>(src[i]-'0');
  if(digit>=10)break;
  val=10*val+digit;
  ++i;
 }
 if(!i||(i>1&&src[0]=='0'))return false;
 out=val;
 src.remove_prefix(i);
 return true;
}
Obj scan(Env e,Info info){
 Obj args[5],out;
 size_t argc=5;
 Bytes rows,prefix,hist;
 uint64_t left,single;
 if(napi_get_cb_info(e,info,&argc,args,nullptr,nullptr)||argc!=5||
    !rows.get(e,args[0])||!prefix.get(e,args[1])||!number(e,args[2],left)||
    !number(e,args[3],single)||!hist.get(e,args[4]))return fail(e);
 View src(rows.data,rows.n),head(prefix.data,prefix.n);
 uint64_t prev=0;
 uint32_t n=0;
 for(;;){
  uint64_t id,u;
  if(!take(src,head)||!decimal(src,id)||(n&&id<=prev)||
     !take(src,"\",\"units\":\"")||!decimal(src,u)||!take(src,"\"}")||
     !u||u>single||u>left||n>=hist.n/8)return fail(e);
  prev=id;
  left-=u;
  double d=static_cast<double>(left);
  std::memcpy(hist.data+n*8,&d,8);
  ++n;
  if(src.empty())break;
  if(!take(src,","))return fail(e);
 }
 if(napi_create_uint32(e,n,&out))return fail(e);
 return out;
}
inline unsigned width(uint64_t x){
 unsigned n=1;
 while(x>=10000){x/=10000;n+=4;}
 if(x>=100){x/=100;n+=2;}
 return n+(x>=10);
}
inline double balance(const Bytes& history,size_t i){
 double d;
 std::memcpy(&d,history.data+8*i,8);
 return d;
}
Obj write(Env e,Info info){
 Obj args[2],out;
 size_t argc=2;
 Bytes rows,hist;
 if(napi_get_cb_info(e,info,&argc,args,nullptr,nullptr)||argc!=2||
    !rows.get(e,args[0])||!hist.get(e,args[1])||hist.n%8)return fail(e);
 constexpr View open="{\"results\":[";
 constexpr View head="{\"state\":\"within_declared_budget\",\"remaining\":\"";
 constexpr View tail="\",\"action\":false}";
 constexpr View mid="],\"reserved\":[";
 constexpr View close="]}";
 const size_t n=hist.n/8;
 if(n>rows.n/16+1)return fail(e);
 size_t size=open.size()+mid.size()+close.size()+rows.n+n*(head.size()+tail.size()+1)-1;
 for(size_t i=0;i<n;i++){
  double d=balance(hist,i);
  if(!valid(d))return fail(e);
  size+=width(static_cast<uint64_t>(d));
 }
 if(size>512u*1024*1024)return fail(e);
 void* memory=nullptr;
 if(napi_create_buffer(e,size,&memory,&out)||!memory)return fail(e);
 char* dest=static_cast<char*>(memory);
 char* const end=dest+size;
 auto copy=[&](View s){
  if(s.size()>static_cast<size_t>(end-dest))return false;
  std::memcpy(dest,s.data(),s.size());
  dest+=s.size();
  return true;
 };
 if(!copy(open))return fail(e);
 for(size_t i=0;i<n;i++){
  if((i&&!copy(","))||!copy(head))return fail(e);
  const double d=balance(hist,i);
  if(!valid(d))return fail(e);
  auto conv=std::to_chars(dest,end,static_cast<uint64_t>(d));
  if(conv.ec!=std::errc{})return fail(e);
  dest=conv.ptr;
  if(!copy(tail))return fail(e);
 }
 if(!copy(mid)||!copy(View(rows.data,rows.n))||!copy(close)||dest!=end)return fail(e);
 return out;
}
}
extern "C" Obj napi_register_module_v1(Env e,Obj exports){
 Obj s,w;
 if(napi_create_function(e,"scan",4,scan,nullptr,&s)||
    napi_create_function(e,"write",5,write,nullptr,&w)||
    napi_set_named_property(e,exports,"scan",s)||
    napi_set_named_property(e,exports,"write",w))return nullptr;
 return exports;
}
