// Find cut–cost pairs whose witnesses can all be hit by nine primes.
// c++ -O3 -std=c++17 checks/nine_exclusions.cpp -o check_nine
// ./check_nine data/robustness.csv 9 > nine_exclusions.csv
#include <array>
#include <algorithm>
#include <cassert>
#include <cmath>
#include <fstream>
#include <iostream>
#include <map>
#include <numeric>
#include <sstream>
#include <stdexcept>
#include <string>
#include <utility>
#include <vector>

using Edge = std::array<int,4>;
using Edges = std::vector<Edge>;
bool prime(int n) {
    if(n<2) return false;
    for(int d=2;d*d<=n;++d) if(n%d==0) return false;
    return true;
}
long long nodes=0;

// Find a set within the vertex budget that meets every edge.
bool cover(const Edges& edges, int points, int budget, std::vector<int>& chosen) {
    ++nodes;
    if(edges.empty()) return true;
    if(!budget) return false;
    std::vector<int> degrees(points);
    for (const Edge& e:edges) for(int v:e) ++degrees[v];
    auto top=degrees;
    auto stop=top.begin()+std::min(budget,points);
    std::partial_sort(top.begin(),stop,top.end(),std::greater<int>());
    if(std::accumulate(top.begin(),stop,0)<(int)edges.size()) return false;
    std::vector<bool> used(points,false);
    int matching=0, best=4*(int)edges.size()+1;
    Edge pivot{};
    for(const Edge& e:edges) {
        if(!used[e[0]] && !used[e[1]] && !used[e[2]] && !used[e[3]]) {
            for(int v:e) used[v]=true;
            if(++matching>budget) return false;
        }
        int score=degrees[e[0]]+degrees[e[1]]+degrees[e[2]]+degrees[e[3]];
        if(score<best) {pivot=e;best=score;}
    }
    std::sort(pivot.begin(),pivot.end(),[&](int a,int b){return degrees[a]>degrees[b];});
    for (int v:pivot) {
        Edges remaining;
        remaining.reserve(edges.size()-degrees[v]);
        for(const Edge& e:edges)
            if(e[0]!=v && e[1]!=v && e[2]!=v && e[3]!=v) remaining.push_back(e);
        chosen.push_back(v);
        if(cover(remaining,points,budget-1,chosen)) return true;
        chosen.pop_back();
    }
    return false;
}
struct Pair {int a,b,dist;};
int main(int argc,char** argv) {
    if(argc<2 || argc>3) return 2;
    int budget = argc==3 ? std::stoi(argv[2]) : 9;
    if (budget<0 || budget>15) throw std::runtime_error("budget must be between 0 and 15");
    std::ifstream in(argv[1]); if(!in) throw std::runtime_error("input file not found");
    std::string s;std::getline(in,s);
    std::map<int,std::vector<std::pair<int,int>>> records;
    while(std::getline(in,s)) {
        std::replace(s.begin(),s.end(),',',' ');
        std::istringstream line(s);
        int x,d,w;if(!(line>>x>>d>>w)) throw std::runtime_error("invalid columns");
        records[x].push_back({d,w});
    }
    int n=0,found=0;
    long long nwitness=0;
    std::cout<<"cut,cost,witnesses,exclusions\n";
    for(auto& [x,group]:records) {
        std::sort(group.begin(),group.end()); int maxcost=group.back().first;
        std::vector<int> pts,ls,rs;
        for(int p=x-maxcost; p<=x+maxcost; p+=2) if(prime(p)) {
            (p<=x?ls:rs).push_back(pts.size()); pts.push_back(p);
        }
        std::vector<std::vector<Pair>> rhs(maxcost+1);
        for(auto b:rs) for(auto c:rs) if(b<c) {
            int dist=pts[b]+pts[c]-2*x;
            if(dist<=maxcost) rhs[dist].push_back({b,c,dist});
        }
        std::vector<Pair> lhs;
        for(auto a:ls) for(auto b:ls) if(a<b) {
            int dist=2*x-pts[a]-pts[b];
            if(dist<=maxcost) lhs.push_back({a,b,dist});
        }
        for(auto [d,w]:group) {
            ++n;
            Edges edges;edges.reserve(w);
            for(auto a:lhs) if(a.dist<=d)
                for(auto b:rhs[d-a.dist]) edges.push_back({a.a,a.b,b.a,b.b});
            if((int)edges.size()!=w) throw std::runtime_error("witness count differs from reference");
            nwitness+=w;
            std::vector<int> chosen;
            if(!cover(edges,pts.size(),budget,chosen)) continue;
            ++found;
            std::sort(chosen.begin(),chosen.end());
            for(const Edge& e:edges)
                if(std::none_of(e.begin(),e.end(),[&](int v){return std::binary_search(chosen.begin(),chosen.end(),v);}))
                    throw std::runtime_error("invalid hitting set");
            std::cout<<x<<','<<d<<','<<w<<',';
            for(size_t i=0;i<chosen.size();++i) std::cout<<(i?" ":"")<<pts[chosen[i]];
            std::cout<<"\n";
        }
    }
    std::cerr<<"budget="<<budget<<" targets="<<n<<" witnesses="<<nwitness<<" hitting_sets="<<found<<" search_calls="<<nodes<<"\n";
}
