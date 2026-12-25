// Local Node-API declarations, as in tenfold/native/json.cpp. Linux Node 24.
#include "../native/review.h"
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
 int napi_get_undefined(Env,Obj*);
 int napi_create_uint32(Env,uint32_t,Obj*);
}
static Obj fail(Env env){Obj v=nullptr;napi_get_undefined(env,&v);return v;}
static Obj review(Env e,Info info){
 Obj args[2],ok;
 size_t argc=2,n[2]{};
 void *buf[2]{};
 if(napi_get_cb_info(e,info,&argc,args,nullptr,nullptr)||argc!=2)return fail(e);
 for(int k:{0,1}){
  bool b=false;
  if(napi_is_buffer(e,args[k],&b)||!b||napi_get_buffer_info(e,args[k],&buf[k],&n[k])||
     !buf[k]||!n[k]||n[k]>(1u<<30))return fail(e);
 }
 uintptr_t a=reinterpret_cast<uintptr_t>(buf[0]),b=reinterpret_cast<uintptr_t>(buf[1]);
 if(a<=b?b-a<n[0]:a-b<n[1])return fail(e);
 size_t used=0;
 try{
  int code=budget::run(std::string_view(static_cast<const char*>(buf[0]),n[0]),[&](std::string_view chunk){
   if(chunk.size()>n[1]-used)return false;
   std::memcpy(static_cast<char*>(buf[1])+used,chunk.data(),chunk.size());
   used+=chunk.size();
   return true;
  });
  if(code||!used||napi_create_uint32(e,uint32_t(used),&ok))return fail(e);
 }catch(...){return fail(e);}
 return ok;
}
extern "C" Obj napi_register_module_v1(Env env,Obj exports){
 Obj f;
 if(napi_create_function(env,"review",6,review,nullptr,&f)||napi_set_named_property(env,exports,"review",f))return nullptr;
 return exports;
}
