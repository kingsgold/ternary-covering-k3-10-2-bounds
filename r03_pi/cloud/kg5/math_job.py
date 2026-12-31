from pathlib import Path
import sys, os, tempfile, traceback
result_dir = Path("/kaggle/working")
os.chdir(tempfile.mkdtemp(prefix="cover-run-"))
stream = (result_dir/"replay.txt").open("w",buffering=1)
sys.stdout = sys.stderr = stream

print("S05 START",flush=True)
try:
    PUBLIC = ['0000001000', '0000001111', '0000001222', '0000022000', '0000022111', '0001122000', '0001122111', '0001122222', '0001201012', '0001201120', '0001201201', '0001210012', '0001210120', '0001210201', '0002101000', '0002101111', '0002101222', '0002110021', '0002110102', '0002110210', '0002222021', '0002222102', '0002222210', '0010100012', '0010100120', '0010100201', '0010212012', '0010212120', '0010212201', '0010221000', '0010221111', '0010221222', '0011011021', '0011011102', '0011011210', '0012002012', '0012002120', '0012002201', '0012020012', '0012020120', '0012020201', '0020112000', '0020112111', '0020112222', '0020121012', '0020121120', '0020121201', '0020200021', '0020200102', '0020200210', '0021002000', '0021002111', '0021002222', '0021020000', '0021020111', '0021020222', '0022011012', '0022011120', '0022011201', '0100111012', '0100111120', '0100111201', '0100202012', '0100202120', '0100202201', '0100220012', '0100220120', '0100220201', '0101000000', '0101000111', '0101000222', '0102012000', '0102012111', '0102012222', '0102021021', '0102021102', '0102021210', '0110022021', '0110022102', '0110022210', '0111101021', '0111101102', '0111101210', '0111102012', '0111102120', '0111102201', '0111110012', '0111110120', '0111110201', '0111112021', '0111112102', '0111112210', '0111120021', '0111120102', '0111120210', '0111121000', '0111121111', '0111121222', '0112200000', '0112200111', '0112200222', '0112211021', '0112211102', '0112211210', '0120001000', '0120001111', '0120001222', '0120010021', '0120010102', '0120010210', '0121211000', '0121211111', '0121211222', '0121222000', '0121222111', '0121222222', '0122100000', '0122100111', '0122100222', '0122122021', '0122122102', '0122122210', '0200102021', '0200102102', '0200102210', '0200120000', '0200120111', '0200120222', '0200211021', '0200211102', '0200211210', '0201012000', '0201012111', '0201012222', '0201021012', '0201021120', '0201021201', '0202000021', '0202000102', '0202000210', '0210001021', '0210001102', '0210001210', '0210010012', '0210010120', '0210010201', '0211200000', '0211200111', '0211200222', '0211222021', '0211222102', '0211222210', '0212111000', '0212111111', '0212111222', '0212122021', '0212122102', '0212122210', '0220022012', '0220022120', '0220022201', '0221100000', '0221100111', '0221100222', '0221111000', '0221111111', '0221111222', '0222201012', '0222201120', '0222201201', '0222202000', '0222202111', '0222202222', '0222210012', '0222210120', '0222210201', '0222212021', '0222212102', '0222212210', '0222220021', '0222220102', '0222220210', '0222221021', '0222221102', '0222221210', '1000001000', '1000001111', '1000001222', '1000002000', '1000002111', '1000002222', '1000010000', '1000010111', '1000010222', '1000012012', '1000012120', '1000012201', '1000020021', '1000020102', '1000020210', '1000021021', '1000021102', '1000021210', '1001122012', '1001122120', '1001122201', '1002200000', '1002200111', '1002200222', '1002211012', '1002211120', '1002211201', '1010100012', '1010100120', '1010100201', '1011011021', '1011011102', '1011011210', '1011202000', '1011202111', '1011202222', '1011220012', '1011220120', '1011220201', '1012112000', '1012112111', '1012112222', '1012121000', '1012121111', '1012121222', '1020211021', '1020211102', '1020211210', '1020222012', '1020222120', '1020222201', '1021101021', '1021101102', '1021101210', '1021110012', '1021110120', '1021110201', '1022000021', '1022000102', '1022000210', '1022022000', '1022022111', '1022022222', '1100111000', '1100111111', '1100111222', '1101000012', '1101000120', '1101000201', '1101212021', '1101212102', '1101212210', '1101221000', '1101221111', '1101221222', '1102102012', '1102102120', '1102102201', '1102120021', '1102120102', '1102120210', '1110022000', '1110022111', '1110022222', '1110201021', '1110201102', '1110201210', '1110210000', '1110210111', '1110210222', '1111101000', '1111101111', '1111101222', '1111122000', '1111122111', '1112001012', '1112001120', '1112001201', '1112010000', '1112010111', '1112010222', '1112222021', '1112222102', '1112222210', '1120102012', '1120102120', '1120102201', '1120120012', '1120120120', '1120120201', '1121012012', '1121012120', '1121012201', '1121021012', '1121021120', '1121021201', '1121200021', '1121200102', '1121200210', '1122111012', '1122111120', '1122111201', '1200200012', '1200200120', '1200200201', '1200222021', '1200222102', '1200222210', '1201101021', '1201101102', '1201101210', '1201110012', '1201110120', '1201110201', '1202011021', '1202011102', '1202011210', '1202022012', '1202022120', '1202022201', '1210112021', '1210112102', '1210112210', '1210121012', '1210121120', '1210121201', '1211002021', '1211002102', '1211002210', '1211020021', '1211020102', '1211020210', '1211211021', '1211211102', '1211211210', '1212100000', '1212100111', '1212100222', '1220000012', '1220000120', '1220000201', '1220011000', '1220011111', '1220011222', '1221122000', '1221122111', '1221122222', '1222201000', '1222201111', '1222201222', '1222202021', '1222202102', '1222202210', '1222210000', '1222210111', '1222210222', '1222212012', '1222212120', '1222212201', '1222220012', '1222220120', '1222220201', '1222221000', '1222221111', '1222221222', '2000001021', '2000001102', '2000001210', '2000002021', '2000002102', '2000002210', '2000010021', '2000010102', '2000010210', '2000012012', '2000012120', '2000012201', '2000020012', '2000020120', '2000020201', '2000021000', '2000021111', '2000021222', '2001100021', '2001100102', '2001100210', '2001111021', '2001111102', '2001111210', '2002222000', '2002222111', '2002222222', '2010111012', '2010111120', '2010111201', '2010122021', '2010122102', '2010122210', '2011000012', '2011000120', '2011000201', '2011022021', '2011022102', '2011022210', '2012201000', '2012201111', '2012201222', '2012210021', '2012210102', '2012210210', '2020200000', '2020200111', '2020200222', '2021212012', '2021212120', '2021212201', '2021221021', '2021221102', '2021221210', '2022011012', '2022011120', '2022011201', '2022102021', '2022102102', '2022102210', '2022120000', '2022120111', '2022120222', '2100100012', '2100100120', '2100100201', '2100122000', '2100122111', '2100122222', '2101011000', '2101011111', '2101011222', '2101022021', '2101022102', '2101022210', '2102201021', '2102201102', '2102201210', '2102210012', '2102210120', '2102210201', '2110000012', '2110000120', '2110000201', '2110011012', '2110011120', '2110011201', '2111101000', '2111101111', '2111101222', '2111102000', '2111102111', '2111102222', '2111110000', '2111110111', '2111110222', '2111112021', '2111112102', '2111112210', '2111120021', '2111120102', '2111120210', '2111121012', '2111121120', '2111121201', '2112222012', '2112222120', '2112222201', '2120212000', '2120212111', '2120212222', '2120221021', '2120221102', '2120221210', '2121200012', '2121200120', '2121200201', '2122002021', '2122002102', '2122002210', '2122020012', '2122020120', '2122020201', '2122111021', '2122111102', '2122111210', '2200211000', '2200211111', '2200211222', '2201202012', '2201202120', '2201202201', '2201220000', '2201220111', '2201220222', '2202000000', '2202000111', '2202000222', '2202112012', '2202112120', '2202112201', '2202121012', '2202121120', '2202121201', '2210202000', '2210202111', '2210202222', '2210220021', '2210220102', '2210220210', '2211211012', '2211211120', '2211211201', '2212012000', '2212012111', '2212012222', '2212021000', '2212021111', '2212021222', '2212100012', '2212100120', '2212100201', '2220022000', '2220022111', '2220022222', '2220101021', '2220101102', '2220101210', '2220110021', '2220110102', '2220110210', '2221001012', '2221001120', '2221001201', '2221010021', '2221010102', '2221010210', '2221122012', '2221122120', '2221122201', '2222201012', '2222201120', '2222201201', '2222222000', '2222222111']
    SRC_DSU = '// First exact check. Union-find under six generators, arithmetic base-three distances.\n#include <algorithm>\n#include <array>\n#include <cstdint>\n#include <iostream>\n#include <numeric>\n#include <vector>\nusing namespace std;\nconst int V=2187;\nusing Digits=array<int,7>;\nDigits digits[V];\nint root[V];\nint findset(int x){return root[x]==x?x:root[x]=findset(root[x]);}\nint encode(const Digits& d){int x=0;for(int c:d)x=3*x+c;return x;}\nint dist(int a,int b){\n    int n=0;\n    while(a!=b){n+=a%3!=b%3;a/=3;b/=3;}\n    return n;\n}\nint main(){\n    iota(root,root+V,0);\n    for(int x=0;x<V;++x){\n        int t=x;\n        for(int i=6;i>=0;--i){digits[x][i]=t%3;t/=3;}\n    }\n    // Matchings 0:13/24, 1:14/23, 2:12/34. Swap adjacent head axes.\n    const int tail[3][3]={{1,0,2},{2,1,0},{1,0,2}};\n    for(int x=0;x<V;++x)for(int g=0;g<6;++g){\n        auto y=digits[x];\n        if(g<3){\n            swap(y[1+g],y[2+g]);\n            for(int j=5;j<7;++j)y[j]=tail[g][y[j]];\n        }else if(g<5){\n            int a=g-3,b=a+1;\n            for(int j=0;j<5;++j)if(y[j]==a||y[j]==b)y[j]=a+b-y[j];\n        }else swap(y[5],y[6]);\n        int l=findset(x),r=findset(encode(y));root[max(l,r)]=min(l,r);\n    }\n    vector<int> reps;\n    for(int i=0;i<V;i++)if(findset(i)==i)reps.push_back(i);\n    int n=int(reps.size());\n    if(n>62||n<3)return 2;\n    vector<int> w(n),core(n);\n    vector<vector<int>> z(n,vector<int>(n)),u=z;\n    vector<uint64_t> shadow(n);\n    for(int y=0;y<V;++y){\n        int j=lower_bound(reps.begin(),reps.end(),findset(y))-reps.begin();\n        ++w[j];int old;\n        if(!(cin>>old)||old<0||old>1)return 3;\n        core[j]+=old;\n        for(int i=0;i<n;++i){\n            int d=dist(y,reps[i]);\n            if(d<=1)shadow[i]|=1ULL<<j;\n            z[i][j]+=d==0?12:(d==1?6:0);\n            u[i][j]+=d==0?13:(d==1?4:(d==2?1:0));\n        }\n    }\n    int wR=0;\n    uint64_t R=0;\n    for(int i=0;i<n;++i){\n        if(core[i]&&core[i]!=w[i])return 4;\n        if(core[i]){R|=1ULL<<i;wR+=w[i];}\n        cout<<"orbit "<<reps[i]<<\' \'<<w[i]<<\' \'<<shadow[i]<<\'\\n\';\n    }\n    if(wR!=180)return 5;\n    using Count=unsigned long long;\n    array<Count,185> cnt{},fail{};\n    array<int,185> best,lowH;\n    best.fill(100000);lowH.fill(V+1);\n    Count nodes=0;\n    int depth=0;\n    auto check=[&](uint64_t selected,int m,uint64_t covered){\n        ++cnt[m];int h=0,cap=0;\n        vector<int> hitsZ(n),hitsN(n);\n        for(int j=0;j<n;++j)if(!(covered>>j&1)){\n            h+=w[j];\n            for(int i=0;i<n;++i){hitsZ[i]+=z[i][j];hitsN[i]+=u[i][j];}\n        }\n        for(int i=0;i<n;++i)cap=max({cap,hitsZ[i],hitsN[i]});\n        if(h && !cap)throw 1;\n        int charge=3*m+(h?(18*h+cap-1)/cap:0);\n        if(selected==R)charge=max(charge,3*m+15);\n        best[m]=min(best[m],charge);lowH[m]=min(lowH[m],h);\n        if(charge<555)++fail[m];\n    };\n    auto walk=[&](auto&& self,int j,int size,uint64_t mask,uint64_t covered)->void{\n        ++nodes; depth=max(depth,j);\n        if(j==n){check(mask,size,covered);return;}\n        self(self,j+1,size,mask,covered);\n        if(size+w[j]<=184) self(self,j+1,size+w[j],mask|(1ULL<<j),covered|shadow[j]);\n    };\n    walk(walk,0,0,0,0);\n    for(int m=0;m<=184;++m)if(cnt[m])\n        cout<<"size "<<m<<\' \'<<cnt[m]<<\' \'<<lowH[m]<<\' \'<<best[m]<<\' \'<<fail[m]<<\'\\n\';\n    cout<<"nodes "<<nodes<<\' \'<<depth<<\'\\n\';\n}\n'
    SRC_CANON = '// Independent: explicit action and lexicographic classes. No inclusion-tree recursion.\n#include <algorithm>\n#include <iostream>\n#include <set>\n#include <map>\n#include <string>\n#include <vector>\n#include <utility>\n#include <tuple>\n#include <limits>\nusing namespace std;\nusing Bits=unsigned long long;\nstring label(const string& s){\n    string best=s;\n    string pos="1234";\n    do{\n        string letters="012";\n        // A two-color matching is determined by its edge containing vertex 1.\n        string rename;\n        for(char partner:string("342")){\n            int a=pos.find(\'1\')+1, b=pos.find(partner)+1;\n            if(a!=1 && b!=1){\n                int c=2;while(c==a||c==b)++c;\n                b=c;\n            }else if(b==1)b=a;\n            rename+=char(\'0\'+string("342").find(char(\'0\'+b)));\n        }\n        do{\n            string y;\n            for(char k:"0"+pos)y+=letters[s[k-\'0\']-\'0\'];\n            char f=rename[s[5]-\'0\'],g=rename[s[6]-\'0\'];\n            y+=min(f,g);y+=max(f,g);\n            best=min(best,y);\n        }while(next_permutation(letters.begin(),letters.end()));\n    }while(next_permutation(pos.begin(),pos.end()));\n    return best;\n}\nstruct Aggregate {\n    long long total=0,insufficient=0;\n    int holes=2188,value=100000;\n};\nint main(){\n    map<string,vector<string>> classes;\n    string w;\n    set<string> old;\n    for(int i=0;i<2187;++i){\n        string digits;\n        for(int x=i,j=0;j<7;++j,x/=3)digits=char(\'0\'+x%3)+digits;\n        classes[label(digits)].push_back(digits);\n    }\n    while(cin>>w)old.insert(w);\n    if(old.size()!=180)return 2;\n    int n=classes.size();\n    if(n>62||n<3)return 3;\n    vector<string> points;\n    vector<int> size;\n    Bits original=0;\n    for(auto& e:classes){\n        int id=points.size();\n        points.push_back(e.first);\n        size.push_back(e.second.size());\n        if(old.count(e.first))original|=Bits(1)<<id;\n        for(auto& x:e.second)if(old.count(x)!=old.count(e.first))return 4;\n    }\n    // Coefficients for each target class from a fixed center class representative.\n    vector<Bits> mask(n,0);\n    vector<vector<pair<int,int>>> a(n,vector<pair<int,int>>(n));\n    for(int i=0;i<n;++i){\n        for(int j=0;j<n;++j)for(auto& y:classes.at(points[j])){\n            int matches=0;for(int z=0;z<7;++z)matches+=y[z]==points[i][z];\n            if(matches>=6)mask[i]|=Bits(1)<<j;\n            if(matches==7){a[j][i].first+=13;a[j][i].second+=12;}\n            if(matches==6){a[j][i].first+=4;a[j][i].second+=6;}\n            if(matches==5)++a[j][i].first;\n        }\n        cout<<"orbit "<<stoi(points[i],nullptr,3)<<\' \'<<size[i]<<\' \'<<mask[i]<<\'\\n\';\n    }\n    using Row=tuple<int,Bits,Bits>;\n    vector<Row> front{{0,0,0}};\n    long long nodes=1;\n    for(int i=0;i<n;++i){\n        size_t begin=front.size();\n        for(size_t k=0;k<begin;++k){\n            auto [weight,chosen,border]=front[k];\n            if(weight+size[i]<185)front.emplace_back(weight+size[i],chosen+(Bits(1)<<i),border|mask[i]);\n        }\n        nodes+=front.size();\n    }\n    map<int,Aggregate> stats;\n    for(auto [m,s,cov]:front){\n        Bits absent=((Bits(1)<<n)-1)^cov;\n        vector<int> missing;\n        int h=0;\n        while(absent){\n            int j=__builtin_ctzll(absent);\n            h+=size[j]; missing.push_back(j); absent&=absent-1;\n        }\n        int required=0;\n        if(h){\n            int most=0;\n            for(int i=0;i<n;++i){\n                int hitN=0,hitZ=0;\n                for(int j:missing){hitN+=a[j][i].first;hitZ+=a[j][i].second;}\n                most=max(most,max(hitN,hitZ));\n            }\n            if(!most)return 5;\n            required=1+(18*h-1)/most;\n        }\n        if(s==original)required=max(required,15);\n        auto& t=stats[m];t.total++;\n        t.holes=min(t.holes,h);\n        t.value=min(t.value,3*m+required);\n        t.insufficient+=3*m+required<=554;\n    }\n    for(auto& [m,b]:stats)cout<<"size "<<m<<\' \'<<b.total<<\' \'<<b.holes<<\' \'<<b.value<<\' \'<<b.insufficient<<\'\\n\';\n    cout<<"nodes "<<nodes<<\' \'<<n<<\'\\n\';\n}\n'
    """Dual exact orbit replay. No inputs except the public ternary data and both sources."""
    from collections import Counter
    import json
    from pathlib import Path
    import subprocess


    def orbit_proof(src1,src2,public):
        reps=Counter(w[:7] for w in public)
        old=sorted(x for x in reps if reps[x]==3 and len(set(x[:5]))!=1)
        if len(old)!=180:
            raise ValueError("R")
        zero=[0]*2187
        for w in old:
            zero[int(w,3)]=1
        def compile_check(name,source):
            Path(name+".cc").write_text(source)
            subprocess.run(["g++","-Wall","-Wextra","-Werror","-std=c++17","-O2",name+".cc","-o",name],check=True,timeout=40)
        def invoke(name,data,want):
            p=subprocess.run(["./"+name],input=data,capture_output=True,text=True,timeout=60)
            if p.returncode!=want:
                raise RuntimeError(name+" "+str(p.returncode))
            return p.stdout
        compile_check("dsu",src1)
        compile_check("canonical",src2)
        a=invoke("dsu"," ".join(map(str,zero)),0)
        b=invoke("canonical","\n".join(old),0)
        if a!=b:
            print("DSU",a,flush=True)
            print("CANON",b,flush=True)
            raise ValueError("different quotient")
        broken=zero.copy()
        broken[int(old[0],3)]=0
        broken[0]=1
        invoke("dsu"," ".join(map(str,broken)),4)
        invoke("canonical","\n".join(["0000000",*old[1:]]),4)
        invoke("canonical","\n".join(old[1:]),2)
        rows=[line.split() for line in a.splitlines()]
        groups=[[int(t) for t in r[1:]] for r in rows if r[0]=="orbit"]
        results=[[int(t) for t in r[1:]] for r in rows if r[0]=="size"]
        nodes,depth=map(int,rows[-1][1:])
        if sum(r[1] for r in groups)!=2187 or len(groups)!=depth or rows[-1][0]!="nodes":
            raise ValueError("size")
        if results[0][:3]!=[0,1,2187] or not any(r[0]==180 and r[2]<=9 for r in results):
            raise ValueError("baseline")
        data=dict(groups=groups,results=results,nodes=nodes,depth=depth,
                  leaves=sum(r[1] for r in results),controls=3)
        print("FLATS",json.dumps(data),flush=True)
        return data


    ORBIT_DATA=orbit_proof(SRC_DSU,SRC_CANON,PUBLIC)

    """Find nonnegative integer weights on the missed orbits. Floats have no proof role."""
    import json
    import warnings
    import numpy as np
    from scipy.optimize import linprog


    def find_prices(data):
        groups=data["groups"]
        n=len(groups)
        universe=np.arange(2187)
        basis=3**np.arange(6,-1,-1)
        W=universe[:,None]//basis%3
        maps=[]
        for i,b in [(1,1),(2,2),(3,1)]:
            v=W.copy()
            v[:,[i,i+1]]=v[:,[i+1,i]]
            v[:,5:]=np.where(v[:,5:]==0,b,np.where(v[:,5:]==b,0,v[:,5:]))
            maps.append(v@basis)
        maps.append(W[:,[0,1,2,3,4,6,5]]@basis)
        for f in ([1,2,0],[0,2,1]):
            v=W.copy()
            v[:,:5]=np.array(f)[v[:,:5]]
            maps.append(v@basis)
        t=universe
        while True:
            u=np.minimum(t,t[maps].min(axis=0))
            if np.array_equal(t,u):
                break
            t=u
        reps,ids,w=np.unique(t,return_inverse=True,return_counts=True)
        ids=ids.ravel()
        if list(zip(reps,w))!=[tuple(row[:2]) for row in groups]:
            raise ValueError("price quotient")
        d=(W[reps,None,:]!=W).sum(axis=2)
        hist=[np.stack([np.bincount(ids[row==r],minlength=n) for row in d]) for r in range(3)]
        cost=np.vstack([12*hist[0]+6*hist[1],13*hist[0]+4*hist[1]+hist[2]])
        border=[sum(1<<int(j) for j in np.flatnonzero(row)) for row in hist[0]+hist[1]]
        if border!=[row[2] for row in groups]:
            raise ValueError("price neighbors")
        todo={(0,0,0)}
        for j,(_,size,hit) in enumerate(groups):
            todo |= {(m+size,mask|(1<<j),cov|hit) for m,mask,cov in todo if m+size<=184}
        if len(todo)!=data["leaves"]:
            raise ValueError("price subsets")
        found=[]
        cache={}
        for m,mask,cov in sorted(todo):
            if m==180:  # already settled by the baseline counting proof
                continue
            y=np.array([j for j in range(n) if not cov>>j&1],dtype=int)
            if not len(y):
                continue
            rem=554-3*m
            block=cost[:,y]
            if 18*w[y].sum()>rem*block.sum(axis=1).max():
                continue
            if cov not in cache:
                with warnings.catch_warnings():
                    warnings.filterwarnings("ignore",message="Unrecognized options")
                    sol=linprog(-18*w[y],A_ub=block,b_ub=np.ones(2*n),bounds=(0,None),
                                method="highs",options={"threads":1,"time_limit":1.0})
                cache[cov]=sol.x if sol.success else None
            price=cache[cov]
            if price is None:
                continue
            for scale in (100,10000,1000000,100000000):
                p=np.rint(scale*price).astype(np.int64)
                if min(p)>=0 and 18*int(w[y]@p)>rem*int((block@p).max()):
                    vec=np.zeros(n,dtype=np.int64)
                    vec[y]=p
                    found.append([mask,vec.tolist()])
                    break
        return found


    CERTIFICATES=find_prices(ORBIT_DATA)
    print("PRICES",json.dumps(CERTIFICATES,separators=(",",":")),flush=True)

    """Exact checker, no optimizer. Run on the private clean VM with its transcript as argument."""
    from collections import Counter
    from itertools import permutations, combinations, product
    import json
    import numpy as np


    def ok(test,why):
        if not test:
            raise ValueError(why)


    def classes(groups):
        # Act independently on each representative by all 288 explicit permutations.
        ids=[-1]*2187
        pair=[{frozenset((1,i)),frozenset({1,2,3,4}-{1,i})} for i in (3,4,2)]
        for j,(x,size,_) in enumerate(groups):
            v=[x//(3**k)%3 for k in reversed(range(7))]
            orbit=set()
            for order in permutations(range(1,5)):
                f=(0,)+order
                tails=[pair.index({frozenset(f[i] for i in edge) for edge in t}) for t in pair]
                a,b=tails[v[5]],tails[v[6]]
                for digits in permutations(range(3)):
                    h=sum(digits[v[i]]*3**(6-f[i]) for i in range(5))
                    orbit.update((h+3*a+b,h+3*b+a))
            ok(len(orbit)==size and min(orbit)==x,"orbit size")
            for y in orbit:
                ok(ids[y]==-1,"overlap")
                ids[y]=j
        ok(-1 not in ids,"partition")
        return ids


    def capacities(ids,n):
        # Enumerate the exact shells around EVERY possible center, not only orbit reps.
        costs=np.zeros((2,2187,n),dtype=np.int64)
        shadow=[0]*n
        for i in range(2187):
            j=ids[i]
            shadow[j]|=1<<j
            costs[0,i,j]=12
            costs[1,i,j]=13
            before=[]
            for k in (1,3,9,27,81,243,729):
                digit=i//k%3
                moves=[(v-digit)*k for v in (0,1,2) if digit!=v]
                for delta in moves:
                    row=ids[i+delta]
                    shadow[j]|=1<<row
                    costs[0,i,row]+=6
                    costs[1,i,row]+=4
                    for prev in before:
                        costs[1,i,ids[i+delta+prev]]+=1
                before+=moves
        ok(np.all(costs[0].sum(axis=1)==96) and np.all(costs[1].sum(axis=1)==153),"shell counts")
        return costs.reshape(-1,n),shadow


    def replay_prices(data,public,certs):
        groups=data["groups"]
        n=len(groups)
        ok(n==26 and len(certs)>0,"missing prices")
        sizes=[g[1] for g in groups]
        ids=classes(groups)
        cost,shadow=capacities(ids,n)
        ok(shadow==[g[2] for g in groups],"neighbors")
        R={int(p,3) for p,c in Counter(w[:7] for w in public).items() if c==3 and len(set(p[:5]))>1}
        old=sum(1<<i for i,(rep,_,_) in enumerate(groups) if rep in R)
        ok(len(R)==180 and {i for i,k in enumerate(ids) if old>>k&1}==R,"old support")
        def ratio(weight,covered):
            ok(len(weight)==n and all(type(w)==int and 0<=w<=100000000 for w in weight),"price range")
            ok(all(not w or not covered>>j&1 for j,w in enumerate(weight)),"non-hole price")
            demand=18*sum(size*w for size,w in zip(sizes,weight))
            ok(demand>0,"empty witness")
            # Every scalar product is <=153*10^8, within signed 64 bits.
            bound=int(np.max(cost@np.array(weight,dtype=np.int64)))
            ok(bound>0,"empty capacity")
            return (demand+bound-1)//bound
        # Independent deletion controls for the price certificates.
        for bad,covered in [([0]*n,0),([-1]+[0]*(n-1),0),([1]*n,1)]:
            try:
                ratio(bad,covered)
            except ValueError:
                continue
            raise ValueError("invalid certificate accepted")
        index=dict(certs)
        ok(len(index)==len(certs),"duplicate prices")
        stats={}
        non_R=[]
        def visit(j,mask,cov,m):
            if j<n:
                visit(j+1,mask,cov,m)
                if m+sizes[j]<185:
                    visit(j+1,mask+(1<<j),cov|shadow[j],m+sizes[j])
                return
            y=[int(not cov>>b&1) for b in range(n)]
            holes=sum(s*t for s,t in zip(sizes,y))
            charge=ratio(y,cov) if holes else 0
            if mask==old:
                ok(holes==9,"old holes")
                charge=max(charge,15)
            elif m==180:
                non_R.append((charge,holes))
            initial=3*m+charge
            weak=int(initial<555)
            if mask in index:
                ok(weak,"redundant vector")
                charge=ratio(index.pop(mask),cov)
                ok(3*m+charge>=555,"insufficient price")
            row=stats.setdefault(m,[m,0,2188,100000,0,100000,0])
            row[1]+=1
            row[2]=min(row[2],holes)
            row[3]=min(row[3],initial)
            row[4]+=weak
            row[5]=min(row[5],3*m+charge)
            row[6]+=int(3*m+charge<555)
        visit(0,0,0,0)
        rows=sorted(stats.values())
        ok(not index and [r[:5] for r in rows]==data["results"],"baseline and completeness")
        ok(sum(r[4]-r[6] for r in rows)==len(certs),"weight accounting")
        return dict(rows=rows,controls=3,certificates=len(certs),other180=len(non_R),
                    other180_min_charge=min(x[0] for x in non_R),other180_min_holes=min(x[1] for x in non_R),
                    largest_unresolved=max(r[0] for r in rows if r[6]))


    if __name__=="__main__" and "CERTIFICATES" not in globals():
        import sys
        from pathlib import Path
        lines=Path(sys.argv[1]).read_text().splitlines()
        def record(key):
            out=[json.loads(t[len(key)+1:]) for t in lines if t.startswith(key+" ")]
            ok(len(out)==1,key)
            return out[0]
        public=Path("r00_phase0/evidence/covering-code-3-10-2-upper-555.txt").read_text().splitlines()
        ok(replay_prices(record("FLATS"),public,record("PRICES"))==record("WEIGHTED"),"transcript")
        print("integer replay OK")

    print("WEIGHTED",json.dumps(replay_prices(ORBIT_DATA, PUBLIC, CERTIFICATES)),flush=True)

    LEAN = {'lean-toolchain': 'leanprover/lean4:v4.36.0\n', 'lakefile.toml': 'name = "support"\nversion = "0.1.0"\ndefaultTargets = ["Defect", "Panel"]\n\n[[lean_lib]]\nname = "Panel"\n\n[[lean_lib]]\nname = "Defect"\n', 'Defect.lean': "import Init\n\n/- Arithmetic cut for the exceptional columns. A 'shift' counted here has\n   nonzero-sum suffix and prefix distance one from a fixed exception. -/\nnamespace Defect\n\nstructure Budget where\n  a : Nat\n  b : Nat\n  c : Nat\n  f : Nat\n  sa : Nat\n  sb : Nat\n  sc : Nat\n\ndef Near (n s : Nat) : Prop := 2 ≤ n ∧ s ≤ n ∧ (n ≤ 4 → s < n)\ndef Good (b : Budget) : Prop :=\n  b.a + b.b + b.c + b.f ≤ 9 ∧ Near b.a b.sa ∧ Near b.b b.sb ∧ Near b.c b.sc\n\ntheorem atLeastTwo (n remote : Nat)\n    (other : n + remote + 2*2 ≤ 9) (enough : 18 ≤ 13*n + remote) : 2 ≤ n := by\n  omega\n\ntheorem shift (n s f : Nat) (n2 : 2 ≤ n) (hs : s ≤ n)\n    (budget : n + f + 4 ≤ 9) (load : 18 ≤ 13*(n-s) + 4*s + f) :\n    Near n s := by\n  unfold Near\n  omega\n\n-- The first two entries are any two groups at distance 3 from a chosen target.\ntheorem narrow (b : Budget) (good : Good b) :\n    b.f ≤ 3 ∧ (0 < b.f → b.f + b.sa + b.sb ≤ 5) ∧\n    (b.f = 3 → b.sa ≤ 1) ∧ (b.f = 2 → b.sa ≤ 2) := by\n  unfold Good Near at good\n  omega\n\n-- A double defect leaves at most one internal suffix at the prefix.\n-- All h hosts have nonzero-sum suffix. Remaining far words are weak at x.\ndef host1 (h : Nat) := min (6 + 4*h) 16\ndef host2 (h : Nat) := min (12 + 2*h) 18\n\ntheorem double_loss (b : Budget) (good : Good b) (h : Nat) (hh : h ≤ b.f)\n    (tight : h = 3 → b.sb = 0) :\n    host1 h + (b.f - h) + b.sa + b.sb < 18 := by\n  have := narrow b good\n  unfold Good Near at good\n  unfold host1\n  omega\n\ntheorem unhosted (b : Budget) (good : Good b) (single : b.f = 0 → b.sb = 0) :\n    host2 0 + b.f + b.sa + b.sb < 18 := by\n  have := narrow b good\n  unfold Good Near at good\n  unfold host2\n  omega\n\ntheorem two_hosts (b : Budget) (good : Good b) (h k : Nat)\n    (one : 1 ≤ h) (two : 1 ≤ k) (sum : h + k ≤ b.f)\n    (least : h ≤ k) : h = 1 ∧ host2 h + (b.f - h) + b.sa < 18 := by\n  have := narrow b good\n  unfold host2\n  omega\n\ntheorem forced_three (u f pinned : Nat) (six : 6 ≤ u) (hit : u ≤ 2 * (f - pinned))\n    (few : f ≤ 3) (ok : pinned ≤ f) : f = 3 ∧ pinned = 0 ∧ u = 6 := by omega\n\ntheorem deficit (r t n : Nat) (small : r + t ≤ 554)\n    (external : 16 ≤ t) (account : 540 ≤ r + n) : 2 ≤ n := by omega\nend Defect\n\n#print axioms Defect.atLeastTwo\n#print axioms Defect.shift\n#print axioms Defect.narrow\n#print axioms Defect.double_loss\n#print axioms Defect.unhosted\n#print axioms Defect.two_hosts\n#print axioms Defect.forced_three\n#print axioms Defect.deficit\n", 'Panel.lean': 'import Init\n\n/- Necessary marginal capacities for the three diagonal demands.\n   The finite suffix mask test discharges the last 16/18/18 case. -/\nnamespace Panel\n\ntheorem shifts (d b s w : Nat) (size : d+b+s+w=6)\n    (vol : 54 ≤ 15*d+12*b+6*s+2*w)\n    (col : d=2 → s=4 → ∃ i j : Nat, 18 = 2 + 12*i + 6*j) :\n    w ≤ 2 ∧ s+w ≤ 3 := by\n  by_cases bad : d=2 ∧ s=4\n  · obtain ⟨i,j,h⟩ := col bad.1 bad.2\n    omega\n  · omega\n\ntheorem four (k0 k1 k2 l0 l1 l2 : Nat)\n    (units : k0+k1+k2 ≤ 8)\n    (capacities : l0 ≤ 4+6*k0 ∧ l1 ≤ 4+6*k1 ∧ l2 ≤ 4+6*k2)\n    (order : l0 ≤ l1 ∧ l1 ≤ l2 ∧ l2 ≤ 18)\n    (many : 52 ≤ l0+l1+l2) :\n    k0=2 ∧ k1=3 ∧ k2=3 ∧ l0=16 ∧ l1=18 ∧ l2=18 := by omega\n\ntheorem rigid (di b s w : Nat)\n    (four : di+b+s+w=4)\n    (two : 2*di+b+s=2)\n    (sat : 16 ≤ 13*di+6*b+6*s+w) :\n    di=1 ∧ b=0 ∧ s=0 ∧ w=3 := by omega\n\ntheorem last_three (b j k : Nat)\n    (z : b+j+k=3) (mid : 2*j+b=3)\n    (cap : 18 ≤ 1+13*j+k+4*b) : b=1 ∧ j=1 ∧ k=1 := by omega\n\n-- u contributors to the private slice, h of them close. A close one\n-- contributes nothing to the opposite diagonal. For m=6, u=5 is possible\n-- in this capacity relaxation, but only at h=0.\ntheorem opposite (m u h : Nat) (budget : m ≤ 6) (part : u ≤ m)\n    (load : 18+h ≤ u + 13*(m-u)) :\n    u+1 ≤ m ∧ (m ≤ 5 ∨ 0 < h → u+2 ≤ m) := by omega\n\ntheorem hosted (m u h z : Nat) (size : m ≤ 6) (foreign : h ≤ 2)\n    (internal : z ≤ 2) (slots : h ≤ u) (part : u ≤ m)\n    (load : 18+h ≤ u + 13*(m-u))\n    (cap : 18 ≤ min (6*z+4*h) (12+2*h) + (u-h)) :\n    h=2 ∧ z=2 ∧ u=4 := by\n  have ⟨base, tight⟩ := opposite m u h size part load\n  by_cases hh : 0 < h\n  · have := tight (Or.inr hh)\n    omega\n  · omega\n\ntheorem typeT (main peers localN : Nat) (tight : main ≤ 3) (pair : peers ≤ 1)\n    (host : localN ≤ 1) (takesSlot : localN ≤ main) :\n    12 + 2*localN + (main-localN) + peers < 18 := by omega\n\ntheorem account (outside z loss : Nat) (removed : 540 ≤ z+loss)\n    (budget : outside+z ≤ 554) (few : loss ≤ 1) : outside ≤ 15 := by omega\nend Panel\n#print axioms Panel.shifts\n#print axioms Panel.four\n#print axioms Panel.rigid\n#print axioms Panel.last_three\n#print axioms Panel.opposite\n#print axioms Panel.hosted\n#print axioms Panel.typeT\n#print axioms Panel.account\n'}
    """Recheck both small proof modules in a new project, on one logical core."""
    import json
    import os
    from pathlib import Path
    import re
    import subprocess


    def kernel(sources,folder):
        folder.mkdir()
        for name,s in sources.items():
            if name.endswith(".lean"):
                if re.findall("^import (.*)$",s,re.M)!=["Init"] or re.search(r"\b(axiom|sorry|unsafe|admit|Mathlib|native_decide|extern)\b",s):
                    raise ValueError("trust")
            (folder/name).write_text(s)
        cpu = min(os.sched_getaffinity(0))
        env=dict(os.environ,LEAN_NUM_THREADS="1",OMP_NUM_THREADS="1")
        def run(label, args, want=0, data=None):
            p = subprocess.run(["taskset","-c",str(cpu),*args],cwd=folder,env=env,text=True,input=data,
                               stdout=subprocess.PIPE,stderr=subprocess.STDOUT,timeout=90)
            (folder/(label+".log")).write_text(p.stdout)
            print(label,p.stdout[-2600:],flush=True)
            if p.returncode!=want:
                raise RuntimeError(label+" exit "+str(p.returncode))
            return p.stdout
        version=run("version",["lean","--version"])
        if "Lean (version 4.36.0," not in version:
            raise ValueError("Lean version")
        build = run("build",["lake","build"])
        if "warning:" in build or "Built Defect (" not in build or "Built Panel (" not in build:
            raise ValueError("cold build")
        proofs=dict(re.findall(r"'([\w.]+)' depends on axioms: \[([^]]*)\]",build))
        expected = set(re.findall(r"#print axioms (\S+)","\n".join(sources.values())))
        if set(proofs)!=expected or len(proofs)!=16 or any(set(q.split(", ")) - {"propext","Classical.choice","Quot.sound"} for q in proofs.values()):
            raise ValueError("axioms")
        replay=run("kernel",["lake","env","leanchecker","-v","Defect","Panel"])
        if set(replay.splitlines())!={"replaying Defect","replaying Panel"}:
            raise ValueError("replay")
        # Reintroduce the invalid unqualified strengthening caught on the first replay.
        wrong = "import Panel\nexample (u m : Nat) (h : m ≤ 6) (p : u ≤ m) (z : 18 ≤ u + 13*(m-u)) : u+2 ≤ m := (Panel.opposite m u 0 h p z).1\n"
        failed=run("negative",["lake","env","lean","-j","1","--stdin"],1,wrong)
        if not all(t in failed for t in ["Type mismatch","u + 1","u + 2"]):
            raise ValueError("negative")
        return {"lean":"4.36.0","cores":1,"kernel":replay.splitlines(),"axioms":proofs,"wrong_strengthening_rejected":True}


    """Colab entry: use the official release tarball, not a mutable default Lean version."""
    from pathlib import Path
    import os
    import subprocess

    version="lean-4.36.0-linux"
    url="https://github.com/leanprover/lean4/releases/download/v4.36.0/"+version+".tar.zst"
    print("LEAN release request",flush=True)
    subprocess.run(["curl","--fail","--silent","--show-error","--location","--max-time","140",url,"-o","lean.tar.zst"],check=True,timeout=150)
    print("LEAN archive received",flush=True)
    if not __import__("shutil").which("zstd"):
        import zstandard as zstd
        with open("lean.tar.zst","rb") as r,open("lean.tar","wb") as w:
            zstd.ZstdDecompressor().copy_stream(r,w)
        subprocess.run(["tar","xf","lean.tar"],check=True,timeout=120)
    else:
        subprocess.run(["tar","--zstd","-xf","lean.tar.zst"],check=True,timeout=120)
    os.environ["PATH"] = str(Path(version).resolve()/"bin")+":"+os.environ["PATH"]
    proof=kernel(LEAN,Path("clean"))
    print("LEANPASS",json.dumps(proof),flush=True)

except BaseException:
    traceback.print_exc(file=stream)
    print("S05 FAILED",file=stream,flush=True)
else:
    print("S05 END",file=stream,flush=True)
stream.flush()
