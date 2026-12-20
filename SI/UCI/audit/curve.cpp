#include <iostream>
#include <vector>
#include <random>
#include <algorithm>
#include <cassert>
using namespace std;
int bits(int i){return __builtin_popcount(i);}
int main(){
 vector<int> choice[32][6];
 for(int mask=0;mask<32;mask++) for(int z=0;z<=mask;z++)
  if((mask&z)==z)choice[mask][bits(z)].push_back(z);
 int n,m,seed;
 while(cin>>n>>m>>seed){
 vector<int> start(n);for(auto &u:start)cin>>u;
 vector<int> a=start;
 mt19937 gen(seed);
 auto draw=[&](int size){return uniform_int_distribution<int>(0,size-1)(gen);};
 for(int t=0;t<=1000;t++){
  for(int z=0;z<(t==0?100:5)*n;z++){
   int i=draw(n),j=draw(n-1);if(j>=i)j++;
   int both=a[i]&a[j],pool=a[i]^a[j];
   auto &v=choice[pool][bits(a[i]^both)];
   if(v.size()>1){
    int u=v[draw(v.size())];a[i]=both|u;a[j]=both|(pool^u);
   }
  }
  if(!t)continue;
  int freq[32]={},diff[5]={};
  for(int i=0;i<n;i++){
   assert(bits(start[i])==bits(a[i]));freq[a[i]]++;
   for(int j=0;j<m;j++)diff[j]+=((a[i]>>j)&1)-((start[i]>>j)&1);
  }
  for(int j=0;j<m;j++){
   assert(!diff[j]);
   for(int k=j+1;k<m;k++){
    int p=(1<<j)|(1<<k),count=0;
    for(int q=p;q<(1<<m);q++)if((q&p)==p)count+=freq[q];
    cout<<count<<' ';
   }
  }
  cout<<'\n';
 }
 }
}
