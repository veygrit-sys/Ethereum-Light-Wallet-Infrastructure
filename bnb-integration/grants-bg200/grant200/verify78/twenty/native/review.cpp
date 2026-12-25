#include "review.h"
#include <cerrno>
#include <chrono>
#include <cstdio>
#include <cstdlib>
#include <fcntl.h>
#include <sys/mman.h>
#include <sys/resource.h>
#include <sys/stat.h>
#include <unistd.h>

struct Staged {
 std::string path;
 int fd=-1;
 explicit Staged(const char* target):path(std::string(target)+".stage.XXXXXX"){}
 bool writeAll(std::string_view bytes){
  if(fd<0){fd=mkstemp(path.data());if(fd<0)return false;}
  while(!bytes.empty()){
   ssize_t n=write(fd,bytes.data(),bytes.size());
   if(n<0&&errno==EINTR)continue;
   if(n<=0)return false;
   bytes.remove_prefix(size_t(n));
  }
  return true;
 }
 bool finish(const char* target){
  int x=fd;
  fd=-1;
  if(close(x)||rename(path.c_str(),target)){unlink(path.c_str());return false;}
  return true;
 }
 ~Staged(){if(fd>=0){close(fd);unlink(path.c_str());}}
};
int reviewFile(const char* src,const char* dst){
 int fd=open(src,O_RDONLY|O_CLOEXEC);
 struct stat s{},t{};
 if(fd<0||fstat(fd,&s)||!S_ISREG(s.st_mode))return 2;
 if(!stat(dst,&t)&&s.st_dev==t.st_dev&&s.st_ino==t.st_ino)return 2;
 if(!s.st_size||s.st_size>512*1024*1024)return 3;
 size_t n=size_t(s.st_size);
 void* data=mmap(nullptr,n,PROT_READ,MAP_PRIVATE,fd,0);
 close(fd);
 if(data==MAP_FAILED)return 2;
 Staged save(dst);
 int code=budget::run(std::string_view(static_cast<const char*>(data),n),
                     [&](std::string_view b){return save.writeAll(b);});
 munmap(data,n);
 if(code)return code;
 return save.finish(dst)?0:2;
}
int main(int argc,char** argv){
 if(argc!=3)return 2;
 auto start=std::chrono::steady_clock::now();
 try{
  int status=reviewFile(argv[1],argv[2]);
  if(status)return status;
 }catch(...){return 2;}
 auto stop=std::chrono::steady_clock::now();
 double ms=std::chrono::duration<double,std::milli>(stop-start).count();
 struct rusage usage{};
 getrusage(RUSAGE_SELF,&usage);
 std::printf("%.6f,%ld\n",ms,usage.ru_maxrss);
 return 0;
}
