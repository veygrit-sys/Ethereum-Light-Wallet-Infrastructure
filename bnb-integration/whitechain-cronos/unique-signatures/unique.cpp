// Synthetic digest-level secp256k1 test only; fixed public test key is not a user wallet.
// No transaction, EIP-712 or network. Distinct digests and nonce points; no signature cache.
#include <openssl/ec.h>
#include <openssl/bn.h>
#include <openssl/obj_mac.h>
#include <openssl/sha.h>
#include <array>
#include <vector>
#include <thread>
#include <iostream>
#include <fstream>
#include <chrono>
#include <atomic>
#include <stdexcept>
#include <cstdio>
using B=std::array<unsigned char,32>;
struct V{B z,r,s; unsigned char v;};
static_assert(sizeof(V)==97);
void ok(bool c){if(!c)throw std::runtime_error("crypto failure");}
struct C{
 EC_GROUP*g=EC_GROUP_new_by_curve_name(NID_secp256k1); BN_CTX*ctx=BN_CTX_new();
 BIGNUM*n=BN_new(),*half=BN_new(),*d=BN_new(),*k=BN_new(),*z=BN_new(),*r=BN_new(),*s=BN_new(),*x=BN_new(),*y=BN_new(),*inv=BN_new(),*a=BN_new(),*b=BN_new();
 EC_POINT*Q=EC_POINT_new(g),*R=EC_POINT_new(g);
 C(){ok(g&&ctx&&R&&Q&&EC_GROUP_get_order(g,n,ctx));ok(BN_rshift1(half,n));ok(BN_set_word(d,0x87654321));ok(EC_POINT_mul(g,Q,d,nullptr,nullptr,ctx));}
 ~C(){for(auto p:{n,half,d,k,z,r,s,x,y,inv,a,b})BN_free(p);EC_POINT_free(Q);EC_POINT_free(R);BN_CTX_free(ctx);EC_GROUP_free(g);}
 void write(B&out,BIGNUM*p){ok(BN_bn2binpad(p,out.data(),32)==32);}
 void read(const B&in,BIGNUM*p){ok(BN_bin2bn(in.data(),32,p)!=nullptr);}
 V make(uint64_t i,bool first){
  V v{};unsigned char b8[8];for(int j=0;j<8;j++)b8[j]=(i>>(8*j))&255; SHA256(b8,8,v.z.data());read(v.z,z);
  ok(BN_set_word(k,i+1));if(first){ok(EC_POINT_mul(g,R,k,nullptr,nullptr,ctx));}else{ok(EC_POINT_add(g,R,R,EC_GROUP_get0_generator(g),ctx));}ok(EC_POINT_get_affine_coordinates(g,R,x,y,ctx));ok(BN_copy(r,x)!=nullptr&&BN_cmp(r,n)<0&&!BN_is_zero(r));
  ok(BN_mod_mul(a,r,d,n,ctx));ok(BN_mod_add(a,a,z,n,ctx));ok(BN_mod_inverse(inv,k,n,ctx)!=nullptr);ok(BN_mod_mul(s,inv,a,n,ctx)&&!BN_is_zero(s));v.v=27+BN_is_odd(y);
  if(BN_cmp(s,half)>0){ok(BN_sub(s,n,s));v.v=55-v.v;}
  write(v.r,r);write(v.s,s);return v;
 }
 bool verify(const V&v){
  read(v.z,z);read(v.r,r);read(v.s,s);
  if(BN_is_zero(r)||BN_cmp(r,n)>=0||BN_is_zero(s)||BN_cmp(s,half)>0||(v.v!=27&&v.v!=28))return false;
  ok(BN_mod_inverse(inv,s,n,ctx)!=nullptr);ok(BN_mod_mul(a,z,inv,n,ctx));ok(BN_mod_mul(b,r,inv,n,ctx));
  ok(EC_POINT_mul(g,R,a,Q,b,ctx)); // R = (z/s)G + (r/s)Q, binding known public key and recovery parity.
  if(EC_POINT_is_at_infinity(g,R))return false;
  ok(EC_POINT_get_affine_coordinates(g,R,x,y,ctx));return BN_cmp(x,r)==0&&27+BN_is_odd(y)==v.v;
 }
};
int main(int argc,char**argv){
 if(argc!=5)return 2;
 std::string mode=argv[1];uint64_t count=std::stoull(argv[2]);unsigned threads=std::stoul(argv[3]);std::string file=argv[4];if(!count||threads<1||threads>16||count>1000000||!(mode=="generate"||mode=="verify"))return 2;
 auto t=std::chrono::steady_clock::now();std::atomic<uint64_t>accepted{0},mutations{0};std::atomic<bool>failed{false};
 // Independent bounded partitions. Each verifier uses a local file range and one OpenSSL context.
 if(mode=="generate"){std::ofstream f(file,std::ios::binary|std::ios::trunc);if(!f)return 2;f.seekp(count*sizeof(V)-1);f.put(0);}
 std::vector<std::thread> ts;
 for(unsigned j=0;j<threads;j++)ts.emplace_back([&,j]{try{
  C c;uint64_t begin=count*j/threads,end=count*(j+1)/threads;
  std::fstream f(file,std::ios::in|std::ios::out|std::ios::binary);if(!f)throw std::runtime_error("file");
  if(mode=="generate")f.seekp(begin*sizeof(V));else f.seekg(begin*sizeof(V));
  for(uint64_t i=begin;i<end;i++){V v{};if(mode=="generate"){v=c.make(i,i==begin);f.write((char*)&v,sizeof(v));}
   else{f.read((char*)&v,sizeof(v));if(!f||!c.verify(v))throw std::runtime_error("verification failed");
    if(i%997==0){auto q=v;q.v=55-q.v;ok(!c.verify(q));q=v;q.z[0]^=1;ok(!c.verify(q));mutations+=2;}}
   accepted++;
  }ok(bool(f));
 }catch(const std::exception&e){std::cerr<<e.what()<<"\n";failed=true;}});
 for(auto&x:ts)x.join();
 if(failed||accepted!=count)return 1;
 std::cout<<"{\"mode\":\""<<mode<<"\",\"rows\":"<<accepted<<",\"threads\":"<<threads<<",\"seconds\":"<<std::chrono::duration<double>(std::chrono::steady_clock::now()-t).count()<<",\"mutations_rejected\":"<<mutations<<"}\n";
}
