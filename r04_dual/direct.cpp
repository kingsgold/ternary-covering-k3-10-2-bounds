// Integer-only replay: sorted distances, radial matrix splitting and direct cube scan.
#include <algorithm>
#include <array>
#include <cstdint>
#include <iostream>
#include <set>
#include <string>
#include <vector>
using namespace std;
using i64=long long;
constexpr int space=59049;
int dist(int x,int y){
    int d=0;
    for(;x!=y;x/=3,y/=3)d+=x%3!=y%3;
    return d;
}
i64 leaves=0,zeros=0;
bool psd(const vector<i64>& row){
    if(row.size()==1){++leaves; zeros+=row.front()==0;return row.front()>=0;}
    vector<i64> s,t;
    for(size_t i=1;i<row.size();++i){
        s.push_back(row[i-1]+2*row[i]); t.push_back(row[i-1]-row[i]);
    }
    return psd(s)&&psd(t);
}
int main(int argc,char** argv){
    if(argc!=3)return 9;
    const int premium=stoi(argv[1]),floor=stoi(argv[2]);
    vector<int> words,centers,neigh;
    set<string> seen;
    string line;
    while(getline(cin,line)){
        if(line.size()!=10||line.find_first_not_of("012")!=string::npos||!seen.insert(line).second)return 2;
        words.push_back(stoi(line,nullptr,3));
    }
    if(words.size()!=555)return 2;
    vector<i64> row;
    int q=0;
    for(int d=0;d<=10;++d){
        int gram=0,sphere=0,local=0;
        for(int z=0;z<space;++z){
            int a=dist(0,z),b=dist(q,z);
            gram+=a<=2&&b<=2;
            sphere+=a==2&&b<=2;
            local+=a==1&&b<=2;
            if(d==0){
                if(a==1)neigh.push_back(z);
                if(a<=2)centers.push_back(z);
            }
        }
        if(d<=2&&sphere<floor)return 3;
        if(local!=(d<=1?20:d==2?4:d==3?3:0))return 4;
        row.push_back(i64(space)*(gram-21*(d==0)-3*(d==1))-premium);
        cout<<gram<<' ';
        q=q*3+1;
    }
    if(!psd(row))return 5;
    int fan=0,pairs=0;
    for(int a:centers)for(int b:centers)if(b<=a){
        int good=0;
        for(int y:neigh){
            int r=dist(a,y),s=dist(b,y);
            good+=(r>=2&&s>=2&&(r>2||s>2));
        }
        fan=max(fan,good);++pairs;
    }
    if(fan>16||pairs!=20301)return 6;
    i64 moment=0;
    int peak=0;
    for(int y=0;y<space;++y){
        int t=-1;
        for(int x:words)t+=dist(x,y)<=2;
        if(t<0)return 7;
        moment+=t*(t-1);peak=max(peak,t);
    }
    i64 worst=1LL<<60;
    for(i64 m=0;m<324;++m){
        i64 slack=42*m+18*(201*m-space)-2*space;
        if(slack<0)continue;
        for(i64 t=0;t<m;++t)if(18*(floor*(t+1)-180)-34*180<=slack){
            if(t>=2&&t*(t-1)>18*t-34)return 8;
        }
        worst=min(worst,i64(space)*(-582*m+2*space-slack)+premium*m*m);
    }
    if(worst<=0)return 8;
    cout<<fan<<' '<<pairs<<' '<<moment<<' '<<peak<<' '<<worst<<' '<<leaves<<' '<<zeros<<'\n';
}
