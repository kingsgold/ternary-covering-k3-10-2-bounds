// Colab kernel. A fixed high-yield 3-flat; four independent 2-flats;
// the final 2-flat is optional and may be thinned. No UNSAT verdict.
#include <algorithm>
#include <array>
#include <cstdint>
#include <chrono>
#include <vector>
#include <unordered_map>
#include <iostream>
using namespace std;
using mask = uint64_t;
inline int pc(mask m) {return __builtin_popcountll(m);}
struct Col {
    mask m;
    int id, cnt;
};
using Clock = chrono::steady_clock;
extern "C" int findpatch(int n, const int* starts, const int* where, const int* val,
                         int m, int limit, int* out, long long* report) {
    const auto begin = Clock::now();
    const mask all = (1ULL << (5*m))-1;
    vector<Col> full;
    unordered_map<mask,int> partial;
    int best2=0, control=0;
    for (int i=0;i<n;i++) {
        int start=starts[i],end=starts[i+1];
        if (end-start<2) continue;
        mask ctrl=0;
        for (int j=start;j<end;++j) ctrl|=1ULL<<where[j];
        if(pc(ctrl)==m) ++control;
        for(int z=0;z<5;++z){
            mask hit=0, dbl=0;
            for(int j=start;j<end;++j) {
                mask bit=1ULL<<(5*where[j]+(val[j]+z)%5);
                dbl|=hit&bit;
                hit|=bit;
            }
            for(mask s=dbl;s;s=(s-1)&dbl) partial.emplace(s,5*i+z);
            best2=max(best2,pc(dbl));
            int count=pc(hit);
            if(count>=6) full.push_back({hit,5*i+z,count});
        }
    }
    sort(full.begin(),full.end(),[](Col a,Col b){
        if(a.cnt!=b.cnt)return a.cnt>b.cnt;
        if(a.m!=b.m)return a.m<b.m;
        return a.id<b.id;
    });
    // Keep one copy per mask but preserve a zero-layer translate for each orbit.
    full.erase(unique(full.begin(),full.end(), [](Col a,Col b){return a.m==b.m;}),full.end());
    int nc=int(full.size());
    report[0]=nc;report[1]=best2;report[2]=control;report[3]=0;
    long long visits=0;
    if (!nc || full.front().cnt*4+best2 < 5*m) return 0;
    int low=5*m-best2;
    auto save=[&](int a,int b,int c,int d,int p) {
        out[0]=full[a].id;out[1]=full[b].id;out[2]=full[c].id;out[3]=full[d].id;out[4]=p;
        report[4]=visits;
    };
    // Restrict the first z to 0 and order the four columns by yield.
    // Ties may be chosen in any order at the first level.
    for(int goal=5*m;goal>=low;--goal) {
        for(int a=0; a<nc && 4*full[a].cnt>=goal;++a){
            if(full[a].id%5)continue;
            const auto A=full[a];
            for(int b=0; b<nc && A.cnt+3*full[b].cnt>=goal;++b){
                if(full[b].cnt>A.cnt)continue;
                mask ab=A.m|full[b].m;
                int c2=pc(ab);
                if(c2+2*full[b].cnt<goal)continue;
                for(int c=b+1; c<nc && c2+2*full[c].cnt>=goal;++c){
                    mask abc=ab|full[c].m;
                    int c3=pc(abc);
                    if(c3+full[c].cnt<goal)continue;
                    if(((++visits)&16383)==0 &&
                        chrono::duration_cast<chrono::milliseconds>(Clock::now()-begin).count()>limit){
                        report[4]=visits;
                        return -1;
                    }
                    for(int d=c+1; d<nc && c3+full[d].cnt>=goal;++d) {
                        mask remain=all & ~(abc|full[d].m);
                        int hits=5*m-pc(remain);
                        if(hits<goal) continue;
                        report[3]=max(report[3],(long long)hits);
                        if(!remain) {save(a,b,c,d,-1); return 1;}
                        auto last=partial.find(remain);
                        if(last!=partial.end()) {save(a,b,c,d,last->second);return 1;}
                    }
                }
            }
        }
    }
    report[4]=visits;
    return 0;
}
