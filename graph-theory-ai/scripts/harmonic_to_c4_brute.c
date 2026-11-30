/* Independent exhaustive check: count all vertex maps f: Z4^2 -> Z4 with f(0,0)=0
   that are harmonic morphisms onto C4 (no edge to an opposite vertex, and at each
   vertex #neighbors at +1 equals #neighbors at -1).  4^15 maps per graph. */
#include <stdio.h>
static int adj[16][6];
static void build(const int om[6][2]){
  for(int a=0;a<4;a++)for(int b=0;b<4;b++)for(int k=0;k<6;k++)
    adj[4*a+b][k]=4*((a+om[k][0])&3)+((b+om[k][1])&3);
}
static long count(int *nonconst){
  long tot=0; *nonconst=0; int f[16]; f[0]=0;
  for(long code=0; code<(1L<<30); code++){
    long c=code; for(int i=1;i<16;i++){f[i]=c&3;c>>=2;}
    int good=1;
    for(int v=0;v<16&&good;v++){int up=0,dn=0;
      for(int k=0;k<6;k++){int d=(f[adj[v][k]]-f[v])&3; if(d==2){good=0;break;} if(d==1)up++; else if(d==3)dn++;}
      if(up!=dn) good=0;}
    if(good){tot++; for(int i=1;i<16;i++) if(f[i]!=0){(*nonconst)++;break;}}
  }
  return tot;
}
int main(void){
  const int rook[6][2]={{1,0},{3,0},{2,0},{0,1},{0,3},{0,2}};
  const int shr[6][2]={{1,0},{3,0},{0,1},{0,3},{1,1},{3,3}};
  int nc; long t;
  build(rook); t=count(&nc); printf("rook: harmonic maps with f(0,0)=0: %ld, nonconstant: %d\n",t,nc);
  build(shr);  t=count(&nc); printf("shrikhande: harmonic maps with f(0,0)=0: %ld, nonconstant: %d\n",t,nc);
  return 0;
}
