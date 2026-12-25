// Linux Node-API C subset for builds without a development header package.
#include <cmath>
#include <cstdint>
#include <cstring>
using std::size_t;
using std::uint32_t;
using std::uint64_t;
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
// BPE1 columns and an independent BPR1 balance vector. Wrapper has already
// checked the scope, canonical header and exact lengths. Use memcpy so no
// assumption about C++ object lifetime or alignment of JS backing storage.
Obj scan(Env e,Info info){
 Obj args[5],out;
 size_t argc=5;
 Bytes ids,amounts,balances;
 uint64_t left,single;
 if(napi_get_cb_info(e,info,&argc,args,nullptr,nullptr)||argc!=5||
    !ids.get(e,args[0])||!amounts.get(e,args[1])||
    !number(e,args[2],left)||!number(e,args[3],single)||!balances.get(e,args[4])||
    ids.n%4||amounts.n!=ids.n||balances.n!=ids.n*2)return fail(e);
 const size_t n=ids.n/4;
 uint32_t prev=0;
 for(size_t i=0;i<n;i++){
  uint32_t id,u;
  std::memcpy(&id,ids.data+4*i,4);
  std::memcpy(&u,amounts.data+4*i,4);
  if((i&&id<=prev)||u==0||u>single||u>left)return fail(e);
  prev=id;
  left-=u;
  const double d=static_cast<double>(left);
  std::memcpy(balances.data+8*i,&d,8);
 }
 if(napi_create_uint32(e,static_cast<uint32_t>(n),&out))return fail(e);
 return out;
}
}
extern "C" Obj napi_register_module_v1(Env e,Obj exports){
 Obj fn;
 if(napi_create_function(e,"scan",4,scan,nullptr,&fn)||
    napi_set_named_property(e,exports,"scan",fn))return nullptr;
 return exports;
}
