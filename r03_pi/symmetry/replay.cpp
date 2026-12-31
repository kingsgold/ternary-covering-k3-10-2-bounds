// Independent: explicit action and lexicographic classes. No inclusion-tree recursion.
#include <algorithm>
#include <iostream>
#include <set>
#include <map>
#include <string>
#include <vector>
#include <utility>
#include <tuple>
#include <limits>
using namespace std;
using Bits=unsigned long long;
string label(const string& s){
    string best=s;
    string pos="1234";
    do{
        string letters="012";
        // A two-color matching is determined by its edge containing vertex 1.
        string rename;
        for(char partner:string("342")){
            int a=pos.find('1')+1, b=pos.find(partner)+1;
            if(a!=1 && b!=1){
                int c=2;while(c==a||c==b)++c;
                b=c;
            }else if(b==1)b=a;
            rename+=char('0'+string("342").find(char('0'+b)));
        }
        do{
            string y;
            for(char k:"0"+pos)y+=letters[s[k-'0']-'0'];
            char f=rename[s[5]-'0'],g=rename[s[6]-'0'];
            y+=min(f,g);y+=max(f,g);
            best=min(best,y);
        }while(next_permutation(letters.begin(),letters.end()));
    }while(next_permutation(pos.begin(),pos.end()));
    return best;
}
struct Aggregate {
    long long total=0,insufficient=0;
    int holes=2188,value=100000;
};
int main(){
    map<string,vector<string>> classes;
    string w;
    set<string> old;
    for(int i=0;i<2187;++i){
        string digits;
        for(int x=i,j=0;j<7;++j,x/=3)digits=char('0'+x%3)+digits;
        classes[label(digits)].push_back(digits);
    }
    while(cin>>w)old.insert(w);
    if(old.size()!=180)return 2;
    int n=classes.size();
    if(n>62||n<3)return 3;
    vector<string> points;
    vector<int> size;
    Bits original=0;
    for(auto& e:classes){
        int id=points.size();
        points.push_back(e.first);
        size.push_back(e.second.size());
        if(old.count(e.first))original|=Bits(1)<<id;
        for(auto& x:e.second)if(old.count(x)!=old.count(e.first))return 4;
    }
    // Coefficients for each target class from a fixed center class representative.
    vector<Bits> mask(n,0);
    vector<vector<pair<int,int>>> a(n,vector<pair<int,int>>(n));
    for(int i=0;i<n;++i){
        for(int j=0;j<n;++j)for(auto& y:classes.at(points[j])){
            int matches=0;for(int z=0;z<7;++z)matches+=y[z]==points[i][z];
            if(matches>=6)mask[i]|=Bits(1)<<j;
            if(matches==7){a[j][i].first+=13;a[j][i].second+=12;}
            if(matches==6){a[j][i].first+=4;a[j][i].second+=6;}
            if(matches==5)++a[j][i].first;
        }
        cout<<"orbit "<<stoi(points[i],nullptr,3)<<' '<<size[i]<<' '<<mask[i]<<'\n';
    }
    using Row=tuple<int,Bits,Bits>;
    vector<Row> front{{0,0,0}};
    long long nodes=1;
    for(int i=0;i<n;++i){
        size_t begin=front.size();
        for(size_t k=0;k<begin;++k){
            auto [weight,chosen,border]=front[k];
            if(weight+size[i]<185)front.emplace_back(weight+size[i],chosen+(Bits(1)<<i),border|mask[i]);
        }
        nodes+=front.size();
    }
    map<int,Aggregate> stats;
    for(auto [m,s,cov]:front){
        Bits absent=((Bits(1)<<n)-1)^cov;
        vector<int> missing;
        int h=0;
        while(absent){
            int j=__builtin_ctzll(absent);
            h+=size[j]; missing.push_back(j); absent&=absent-1;
        }
        int required=0;
        if(h){
            int most=0;
            for(int i=0;i<n;++i){
                int hitN=0,hitZ=0;
                for(int j:missing){hitN+=a[j][i].first;hitZ+=a[j][i].second;}
                most=max(most,max(hitN,hitZ));
            }
            if(!most)return 5;
            required=1+(18*h-1)/most;
        }
        if(s==original)required=max(required,15);
        auto& t=stats[m];t.total++;
        t.holes=min(t.holes,h);
        t.value=min(t.value,3*m+required);
        t.insufficient+=3*m+required<=554;
    }
    for(auto& [m,b]:stats)cout<<"size "<<m<<' '<<b.total<<' '<<b.holes<<' '<<b.value<<' '<<b.insufficient<<'\n';
    cout<<"nodes "<<nodes<<' '<<n<<'\n';
}
