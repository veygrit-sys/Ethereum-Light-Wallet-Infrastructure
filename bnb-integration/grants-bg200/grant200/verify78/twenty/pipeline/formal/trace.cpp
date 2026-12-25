#include "../id/index.h"
#include <iostream>
#include <sstream>
#include <string>
#include <vector>
using V = std::string_view;
struct Collision { std::size_t operator()(V) const {return 0;} };
struct Op {std::string key; unsigned ext,commit; std::size_t pos;};
template<class T>
unsigned run(T& idx, V key, unsigned commit) {
    const bool before=idx.contains(key);
    if(!before && commit) idx.add(key);
    return 2*unsigned(before)+unsigned(idx.contains(key));
}
int main() {
    std::string storage, line;
    std::vector<Op> ops;
    while (std::getline(std::cin,line)) {
        std::istringstream in(line);
        Op op;
        if (!(in>>op.ext>>op.commit)) return 2;
        unsigned octet;
        while(in>>octet){
            if(octet>255) return 3;
            op.key.push_back(static_cast<char>(octet));
        }
        op.pos=storage.size();
        storage+=op.key;
        ops.push_back(std::move(op));
    }
    exactid::BasicIndex<Collision> all(storage,0);
    exactid::Index real(storage,ops.size());
    for(const auto& op:ops){
        V key=op.ext?V(op.key):V(storage).substr(op.pos,op.key.size());
        auto x=run(all,key,op.commit);
        if(x!=run(real,key,op.commit))return 4;
        std::cout << (x>>1) << (x&1) << '\n';
    }
}
