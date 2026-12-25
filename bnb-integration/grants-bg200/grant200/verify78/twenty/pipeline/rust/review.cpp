// Resident numeric trial only. For ABI requirements see README.md.
#include <array>
#include <cstdint>
#include <cstring>
#include <vector>

using B = std::uint8_t;
using U = std::uint32_t;
using W = std::uint64_t;
using Value = std::array<W,4>;

static inline Value load(const W* words) {
    return {words[0], words[1], words[2], words[3]};
}

static inline bool exceeds(Value a, Value b) {
    for (int j=3; j>=0; --j)
        if (a[j]!=b[j]) return a[j]>b[j];
    return false;
}

static inline void debit(Value& left, Value amount) {
    W borrow=0;
    for (int j=0; j<4; ++j) {
        W partial=left[j]-amount[j];
        W next=(left[j]<amount[j]) || (partial<borrow);
        left[j]=partial-borrow;
        borrow=next;
    }
}

// Row indices in slots are one-based. A probe hit requires full byte equality.
extern "C" int review(const B* ids, U bytes, const U* offsets, const W* amounts,
                      const B* allowed, U n, const W* policy, W* balances, B* status) {
    if (!n || n>(1u<<20) || offsets[0] || offsets[n]!=bytes) return 0;
    U size=2;
    while (size<2*n) size*=2;
    std::vector<U> slots(size,0);
    Value left=load(policy), limit=load(policy+4);
    for (U i=0; i<n; ++i) {
        U a=offsets[i], b=offsets[i+1];
        if (a>=b || b>bytes || b-a>1024 || allowed[i]>1) return 0;
        U h=b-a;
        for (U j=a; j<b; ++j) h=h*257+ids[j];
        U k=((h^(h>>16))*2654435761u)&(size-1);
        while (slots[k]) {
            U prev=slots[k]-1;
            if (offsets[prev+1]-offsets[prev]==b-a &&
                !std::memcmp(ids+offsets[prev],ids+a,b-a)) break;
            k=(k+1)&(size-1);
        }
        Value amount=load(amounts+4*i);
        if (slots[k]) status[i]=1;
        else if (!allowed[i]) status[i]=2;
        else if (amount==Value{} || exceeds(amount,limit) || exceeds(amount,left)) status[i]=3;
        else {
            debit(left,amount);
            slots[k]=i+1;
            status[i]=0;
        }
        for (int j=0; j<4; ++j) balances[4*i+j]=left[j];
    }
    return 1;
}
