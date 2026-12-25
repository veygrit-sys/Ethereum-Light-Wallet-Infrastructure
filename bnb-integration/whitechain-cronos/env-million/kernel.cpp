// Local budget-only fixed-limb kernel. File format little-endian; no identity or signature checks.
#include <array>
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <stdexcept>
#include <string>
#include <cstring>
#include <bit>
using U=std::array<uint64_t,4>;
U parse(std::string s){
 if(s.empty()||s.size()>64)throw std::runtime_error("budget length");
 U a{};for(char c:s){unsigned d=c>='0'&&c<='9'?c-'0':c>='a'&&c<='f'?c-'a'+10:16;if(d>15)throw std::runtime_error("budget hex");
 for(int i=3;i>0;--i)a[i]=(a[i]<<4)|(a[i-1]>>60);
 a[0]=(a[0]<<4)|d;}return a;
}
bool le(const U&a,const U&b){for(int i=3;i>=0;--i)if(a[i]!=b[i])return a[i]<b[i];return true;}
void sub(U&b,const U&a){uint64_t borrow=0;for(int i=0;i<4;++i){uint64_t x=b[i],y=a[i],z=x-y;uint64_t c=x<y;b[i]=z-borrow;borrow=c|(z<borrow);}}
int main(int argc,char**argv){
 try{
 if(argc!=5)return 2;
 std::string mode=argv[1];size_t width=mode=="wide"?32:mode=="narrow"?4:0;if(!width)return 2;
 if constexpr(std::endian::native!=std::endian::little)return 2;
 U left=parse(argv[2]);if(width==4&&(left[1]||left[2]||left[3]||left[0]>UINT32_MAX))return 2;
 FILE*in=fopen(argv[3],"rb");FILE*out=fopen(argv[4],"wb");if(!in||!out)return 2;
 std::array<unsigned char,65536> buf{};std::array<unsigned char,16384> flags{};
 size_t count=0;
 while(size_t got=fread(buf.data(),1,buf.size(),in)){
  if(got%width)return 3;
  size_t rows=got/width;
  if(width==4){
   uint32_t balance=static_cast<uint32_t>(left[0]);
   for(size_t i=0;i<rows;i++){
    uint32_t a;std::memcpy(&a,buf.data()+i*4,4);
    bool ok=a<=balance;balance-=ok?a:0;flags[i]=ok;
   }
   left[0]=balance;
  }else{
   for(size_t i=0;i<rows;i++){
    U a;std::memcpy(a.data(),buf.data()+i*32,32);
    bool ok=le(a,left);if(ok)sub(left,a);flags[i]=ok;
   }
  }
  if(fwrite(flags.data(),1,rows,out)!=rows)return 4;
  count+=rows;
 }
 if(ferror(in)||fclose(in)||fclose(out)||!count)return 4;
 // Linux per-exec high watermark, separate from wait4's inherited high watermark.
 FILE*status=fopen("/proc/self/status","r");if(status){char line[256];while(fgets(line,sizeof line,status)){unsigned k;if(sscanf(line,"VmHWM: %u kB",&k)==1){printf("%u\n",k);break;}}fclose(status);}
 return 0;
 }catch(...){return 2;}
}
