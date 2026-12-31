// First exact check. Union-find under six generators, arithmetic base-three distances.
#include <algorithm>
#include <array>
#include <cstdint>
#include <iostream>
#include <numeric>
#include <vector>
using namespace std;
const int V=2187;
using Digits=array<int,7>;
Digits digits[V];
int root[V];
int findset(int x){return root[x]==x?x:root[x]=findset(root[x]);}
int encode(const Digits& d){int x=0;for(int c:d)x=3*x+c;return x;}
int dist(int a,int b){
    int n=0;
    while(a!=b){n+=a%3!=b%3;a/=3;b/=3;}
    return n;
}
int main(){
    iota(root,root+V,0);
    for(int x=0;x<V;++x){
        int t=x;
        for(int i=6;i>=0;--i){digits[x][i]=t%3;t/=3;}
    }
    // Matchings 0:13/24, 1:14/23, 2:12/34. Swap adjacent head axes.
    const int tail[3][3]={{1,0,2},{2,1,0},{1,0,2}};
    for(int x=0;x<V;++x)for(int g=0;g<6;++g){
        auto y=digits[x];
        if(g<3){
            swap(y[1+g],y[2+g]);
            for(int j=5;j<7;++j)y[j]=tail[g][y[j]];
        }else if(g<5){
            int a=g-3,b=a+1;
            for(int j=0;j<5;++j)if(y[j]==a||y[j]==b)y[j]=a+b-y[j];
        }else swap(y[5],y[6]);
        int l=findset(x),r=findset(encode(y));root[max(l,r)]=min(l,r);
    }
    vector<int> reps;
    for(int i=0;i<V;i++)if(findset(i)==i)reps.push_back(i);
    int n=int(reps.size());
    if(n>62||n<3)return 2;
    vector<int> w(n),core(n);
    vector<vector<int>> z(n,vector<int>(n)),u=z;
    vector<uint64_t> shadow(n);
    for(int y=0;y<V;++y){
        int j=lower_bound(reps.begin(),reps.end(),findset(y))-reps.begin();
        ++w[j];int old;
        if(!(cin>>old)||old<0||old>1)return 3;
        core[j]+=old;
        for(int i=0;i<n;++i){
            int d=dist(y,reps[i]);
            if(d<=1)shadow[i]|=1ULL<<j;
            z[i][j]+=d==0?12:(d==1?6:0);
            u[i][j]+=d==0?13:(d==1?4:(d==2?1:0));
        }
    }
    int wR=0;
    uint64_t R=0;
    for(int i=0;i<n;++i){
        if(core[i]&&core[i]!=w[i])return 4;
        if(core[i]){R|=1ULL<<i;wR+=w[i];}
        cout<<"orbit "<<reps[i]<<' '<<w[i]<<' '<<shadow[i]<<'\n';
    }
    if(wR!=180)return 5;
    using Count=unsigned long long;
    array<Count,185> cnt{},fail{};
    array<int,185> best,lowH;
    best.fill(100000);lowH.fill(V+1);
    Count nodes=0;
    int depth=0;
    auto check=[&](uint64_t selected,int m,uint64_t covered){
        ++cnt[m];int h=0,cap=0;
        vector<int> hitsZ(n),hitsN(n);
        for(int j=0;j<n;++j)if(!(covered>>j&1)){
            h+=w[j];
            for(int i=0;i<n;++i){hitsZ[i]+=z[i][j];hitsN[i]+=u[i][j];}
        }
        for(int i=0;i<n;++i)cap=max({cap,hitsZ[i],hitsN[i]});
        if(h && !cap)throw 1;
        int charge=3*m+(h?(18*h+cap-1)/cap:0);
        if(selected==R)charge=max(charge,3*m+15);
        best[m]=min(best[m],charge);lowH[m]=min(lowH[m],h);
        if(charge<555)++fail[m];
    };
    auto walk=[&](auto&& self,int j,int size,uint64_t mask,uint64_t covered)->void{
        ++nodes; depth=max(depth,j);
        if(j==n){check(mask,size,covered);return;}
        self(self,j+1,size,mask,covered);
        if(size+w[j]<=184) self(self,j+1,size+w[j],mask|(1ULL<<j),covered|shadow[j]);
    };
    walk(walk,0,0,0,0);
    for(int m=0;m<=184;++m)if(cnt[m])
        cout<<"size "<<m<<' '<<cnt[m]<<' '<<lowH[m]<<' '<<best[m]<<' '<<fail[m]<<'\n';
    cout<<"nodes "<<nodes<<' '<<depth<<'\n';
}
