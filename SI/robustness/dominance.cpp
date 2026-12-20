#include <iostream>
#include <vector>
#include <algorithm>
using namespace std;
struct Edge {int x,y;};
using Row=vector<Edge>;
// Edges sorted from smallest to largest loss. Greedily use the
// largest eligible second loss, saving more flexible edges for later.
bool covers(const Row &a,const Row &b){
 if(a.size()<b.size())return false;
 unsigned used=0;
 for(auto z:b){
   int best=-1;
   for(int k=0;k<(int)a.size() && a[k].x<=z.x;k++)
    if(!(used&(1u<<k)) && a[k].y<=z.y && (best<0||a[k].y>a[best].y))best=k;
   if(best<0)return false;
   used|=1u<<best;
 }
 return true;
}
int main(){
 int n;
 while(cin>>n){
 vector<Row> a(n); vector<bool> lost(n,false);
 for(auto &r:a){int m;cin>>m;r.resize(m);for(auto &z:r)cin>>z.x>>z.y;}
 long long pairs[2]={},cmp[2]={},equal[2]={};
 for(int i=0;i<n;i++)for(int j=0;j<i;j++){
   bool p=covers(a[i],a[j]),q=covers(a[j],a[i]);
   if(p&&!q)lost[j]=true;
   if(q&&!p)lost[i]=true;
   for(int l=0;l<=int(min(a[i].size(),a[j].size())>=2);l++){
    pairs[l]++;cmp[l]+=p||q;equal[l]+=p&&q;
   }
 }
 for(int l=0;l<2;l++){
  int count=0,front=0;
  for(int i=0;i<n;i++)if(a[i].size()>size_t(l)){count++;front+=!lost[i];}
  cout<<count<<" "<<pairs[l]<<" "<<cmp[l]<<" "<<equal[l]<<" "<<front<<endl;
 }
 }
}
