// All F_2 factorizations R_3 = U V with row weight of U <= 2, column weight of V <= 3,
// up to relabeling of labels. Edge-labeled forests: row x = edge {i,j} or half-edge {i}.
#include <bits/stdc++.h>
using namespace std; int K=3,N=8,A=2,B=3; unsigned R[8]; array<array<int,2>,8> L; long found=0,total=0;
map<vector<vector<int>>,int> dummy; set<vector<unsigned>> sols; // sorted list of columns of U (as row bitmasks)
bool ok(vector<unsigned>&c){int m=c.size(); for(int y=0;y<N;y++){bool f=false; for(int i=0;i<m&&!f;i++){ if(c[i]==R[y])f=true; for(int j=i+1;j<m&&!f;j++){ if((c[i]^c[j])==R[y])f=true; if(B>2)for(int l=j+1;l<m&&!f;l++) if((c[i]^c[j]^c[l])==R[y])f=true;}} if(!f)return false;} return true;}
void rec(int x,int used){ if(x==N){ total++; vector<unsigned>c(used,0); for(int r=0;r<N;r++)for(int l:L[r]) if(l>=0)c[l]|=1u<<r; if(ok(c)){ sort(c.begin(),c.end()); sols.insert(c);} return;}
 for(int i=0;i<=used;i++){ L[x]={i,-1}; rec(x+1,max(used,i+1)); int u=max(used,i+1); for(int j=i+1;j<=u;j++){ L[x]={i,j}; rec(x+1,max(u,j+1)); } } }
int main(){ for(int y=0;y<8;y++){R[y]=0; for(int x=0;x<8;x++) if(!(x&y))R[y]|=1u<<x;} rec(0,0);
 int p[3]={0,1,2}; vector<array<int,8>> G; do{ array<int,8>g; for(int x=0;x<8;x++){int z=0; for(int i=0;i<3;i++) if(x>>i&1) z|=1<<p[i]; g[x]=z;} G.push_back(g);}while(next_permutation(p,p+3));
 map<int,int> st; int reps=0; map<int,vector<unsigned>> ex; for(auto&c:sols){ int s=0; bool rep=true; for(auto&g:G){ vector<unsigned>d; for(unsigned q:c){unsigned z=0; for(int x=0;x<8;x++) if(q>>x&1) z|=1u<<g[x]; d.push_back(z);} sort(d.begin(),d.end()); if(d==c)s++; if(d<c)rep=false;} if(rep){reps++; st[s]++; ex[s]=c;} }
 printf("candidates %ld, solutions U %zu, up to S_3 %d\n",total,sols.size(),reps); for(auto&t:st){printf("stabilizer order %d: %d classes; example columns of U:",t.first,t.second); for(unsigned q:ex[t.first]){printf(" {"); for(int x=0;x<8;x++) if(q>>x&1)printf("%d ",x); printf("}");} puts("");} }
