// Motor do VanGogh: bonequinho 3D com acabamento de brinquedo (pele macia, cabelo esculpido, couro, tecido). So CPU.
// Cada quadro: mapa de sombra -> visibilidade por amostra (MSAA 4x) -> sombra suave filtrada -> cor.
#include <stdint.h>
#include <stdlib.h>
#include <stdio.h>
#include <string.h>
#include <math.h>
#include <omp.h>
#define NS 4
#define MAXLEV 13
#define BANDA 24
#define PI 3.14159265f
// pele: quanto a luz espalha em cada cor (3), o peso da sombra em cada cor (3) e a sombra de contato (2). Medido nas imagens do Tiago com lab/ajusta_pele
float r_pele[8]={0.47f,0.31f,0.24f,0.78f,1.0f,1.05f,0.24f,0.30f};
// r_viva: quanto a cor forte continua forte no claro (0 = curva de cinema por canal, que desbota a pele; 1 = guarda a cor inteira). r_ao: quanto a sombra de canto escurece a luz principal
float r_viva=0.55f, r_ao=0.45f, r_aof=0.65f;
typedef struct{int w,h,nl;uint8_t*l[MAXLEV];int lw[MAXLEV],lh[MAXLEV];} Tex;
static Tex TX[1024]; static int nTX=0;
static float LIN[256]; static int pronto=0;
static void tab_sombra(void);
static void inicia(void){ if(pronto) return; tab_sombra(); for(int i=0;i<256;i++){float c=i/255.f; LIN[i]=c<=0.04045f?c/12.92f:powf((c+0.055f)/1.055f,2.4f);} pronto=1; }

typedef struct{
  float cor[4];                        // cor linear + alfa
  float rug, f0, metal, pele;          // rugosidade, reflexo de frente, metal, espalhamento de pele
  float verniz, veludo, fio, emi;      // camada brilhante, brilho de tecido, reflexo de fio (cabelo), luz propria
  float relevo, relesc, corte, manchas;// forca e escala do relevo miudo, corte de alfa, variacao de cor
  int32_t tex, tiporel, dupla, camada; // textura, tipo de relevo, dupla face, camada transparente (0 = opaco)
  int32_t semluz, projeta, recebe, grupo;
} Mat;
typedef struct{
  float vp[16]; float cam[3]; float exp;
  float kd[3], kc[3], fd[3], fc[3], r1d[3], r1c[3], r2d[3], r2c[3]; // principal, enchimento, dois contraluzes
  float ceu[3], chao[3];
  float cx[5][12]; float cxc[5][3];    // caixas de luz para o reflexo: direcao, lado, cima, meia largura, meia altura, forca; cor
  float sm[12]; float smbias, smraio, smtex, smluz; // mapa de sombra; smtex = metros por texel; smluz = tamanho da luz
  float fogc[3]; float fog0, fog1, fogmax; float pxang; // pxang = metros por pixel a 1 m
  int32_t ncx, sombra, p0, p1;
} Quadro;
typedef struct{ float a[3],b[3],c[3]; float za,zb,zc; int32_t v[3]; int32_t mat; int16_t x0,x1,y0,y1; int32_t face; } Tri;

static int W=0,H=0,SM=2048;
static float *Z[NS]; static int32_t *ID[NS];
static float *COR,*PROF,*NOR,*SMZ,*SB,*SB2; static uint8_t*GRP;
static const float PS[4][2]={{0.375f,0.125f},{0.875f,0.375f},{0.125f,0.625f},{0.625f,0.875f}};
static float *IW=0,*SX=0,*SY=0; static int capV=0; static Tri*TR=0; static int capT=0,nTR=0; static int*BN=0,*BI=0; static int capB=0;
static inline float lim(float x,float a,float b){return x<a?a:x>b?b:x;}
static inline float sat1(float x){return x<0?0:x>1?1:x;}
static inline float suave(float a,float b,float x){ x=sat1((x-a)/(b-a)); return x*x*(3-2*x); }
static inline float dot3(const float*a,const float*b){return a[0]*b[0]+a[1]*b[1]+a[2]*b[2];}
static inline void nrm(float*v){ float l=1/sqrtf(v[0]*v[0]+v[1]*v[1]+v[2]*v[2]+1e-20f); v[0]*=l;v[1]*=l;v[2]*=l; }

void r_ini(int w,int h,int sm){
  inicia();
  if(W){ for(int s=0;s<NS;s++){free(Z[s]);free(ID[s]);} free(COR);free(PROF);free(NOR);free(SMZ);free(SB);free(SB2);free(GRP); }
  W=w;H=h;SM=sm; size_t n=(size_t)w*h;
  for(int s=0;s<NS;s++){Z[s]=aligned_alloc(64,(n*4+63)&~63ul);ID[s]=aligned_alloc(64,(n*4+63)&~63ul);}
  COR=aligned_alloc(64,(n*16+63)&~63ul);PROF=aligned_alloc(64,(n*4+63)&~63ul);NOR=aligned_alloc(64,(n*12+63)&~63ul);
  SMZ=aligned_alloc(64,((size_t)sm*sm*4+63)&~63ul);SB=aligned_alloc(64,(n*4+63)&~63ul);SB2=aligned_alloc(64,(n*4+63)&~63ul);GRP=calloc(n,1);
}
void r_tam(int w,int h){ W=w;H=h; } // desenha menor no mesmo espaco (fundo desfocado nao precisa de tudo)
float* r_cor(void){return COR;} float* r_prof(void){return PROF;} float* r_nor(void){return NOR;} uint8_t* r_grp(void){return GRP;} float* r_smz(void){return SMZ;}

// ---------------------------------------------------------------- texturas
static void mip(Tex*t,int rx0,int ry0,int rx1,int ry1){ // refaz os niveis so no retangulo pedido (nivel 0)
  int k=0; while((t->lw[k]>1||t->lh[k]>1)&&k+1<MAXLEV){
    int w=t->lw[k],h=t->lh[k],w2=w>1?w/2:1,h2=h>1?h/2:1; uint8_t*s=t->l[k]; uint8_t*d=t->l[k+1]; if(!d) d=t->l[k+1]=malloc((size_t)w2*h2*4);
    t->lw[k+1]=w2;t->lh[k+1]=h2; rx0/=2;ry0/=2;rx1=(rx1+1)/2;ry1=(ry1+1)/2; if(rx1>w2)rx1=w2; if(ry1>h2)ry1=h2; if(rx0>=rx1)rx0=rx1-1; if(ry0>=ry1)ry0=ry1-1; if(rx0<0)rx0=0; if(ry0<0)ry0=0;
    #pragma omp parallel for schedule(static) if((ry1-ry0)>128)
    for(int y=ry0;y<ry1;y++)for(int x=rx0;x<rx1;x++){
      int x0=x*2<w?x*2:w-1,x1=x0+1<w?x0+1:x0,y0=y*2<h?y*2:h-1,y1=y0+1<h?y0+1:y0;
      const uint8_t*p[4]={s+((size_t)y0*w+x0)*4,s+((size_t)y0*w+x1)*4,s+((size_t)y1*w+x0)*4,s+((size_t)y1*w+x1)*4};
      int a=p[0][3]+p[1][3]+p[2][3]+p[3][3]; uint8_t*o=d+((size_t)y*w2+x)*4;
      for(int c=0;c<3;c++) o[c]=(p[0][c]+p[1][c]+p[2][c]+p[3][c]+2)/4;
      o[3]=(a+2)/4; }
    k++; }
  t->nl=k+1;
}
int tex_add(const uint8_t*rgba,int w,int h){ inicia(); Tex*t=&TX[nTX]; memset(t,0,sizeof*t); t->w=w;t->h=h;t->lw[0]=w;t->lh[0]=h;t->l[0]=malloc((size_t)w*h*4); memcpy(t->l[0],rgba,(size_t)w*h*4); mip(t,0,0,w,h); return nTX++; }
void tex_ret(int id,const uint8_t*rgba,int x0,int y0,int w,int h,int passo){ // troca so um retangulo
  Tex*t=&TX[id]; for(int y=0;y<h;y++) memcpy(t->l[0]+((size_t)(y0+y)*t->w+x0)*4,rgba+(size_t)y*passo,(size_t)w*4); mip(t,x0,y0,x0+w,y0+h); }
static inline void lev(const Tex*t,int k,float u,float v,float o[4]){
  int w=t->lw[k],h=t->lh[k]; float fx=u*w-0.5f,fy=v*h-0.5f; int ix=(int)floorf(fx),iy=(int)floorf(fy); float ax=fx-ix,ay=fy-iy;
  int x0=ix%w; if(x0<0)x0+=w; int x1=x0+1==w?0:x0+1; int y0=iy%h; if(y0<0)y0+=h; int y1=y0+1==h?0:y0+1;
  const uint8_t*d=t->l[k]; const uint8_t*p00=d+((size_t)y0*w+x0)*4,*p10=d+((size_t)y0*w+x1)*4,*p01=d+((size_t)y1*w+x0)*4,*p11=d+((size_t)y1*w+x1)*4;
  float w00=(1-ax)*(1-ay),w10=ax*(1-ay),w01=(1-ax)*ay,w11=ax*ay;
  for(int c=0;c<3;c++) o[c]=LIN[p00[c]]*w00+LIN[p10[c]]*w10+LIN[p01[c]]*w01+LIN[p11[c]]*w11;
  o[3]=(p00[3]*w00+p10[3]*w10+p01[3]*w01+p11[3]*w11)*(1/255.f);
}
static inline void amostra(int id,float u,float v,float lod,float o[4]){
  const Tex*t=&TX[id]; if(lod<=0){lev(t,0,u,v,o);return;} int m=t->nl-1; if(lod>=m){lev(t,m,u,v,o);return;}
  int k=(int)lod; float f=lod-k; float a[4],b[4]; lev(t,k,u,v,a); lev(t,k+1,u,v,b); for(int c=0;c<4;c++)o[c]=a[c]+(b[c]-a[c])*f;
}

// ---------------------------------------------------------------- pele: malha acompanha os ossos (4 por vertice)
void pele(int n,const float*p,const float*nn,const uint16_t*j,const float*w,const float*M,float*op,float*on){
  #pragma omp parallel for schedule(static) if(n>4000)
  for(int i=0;i<n;i++){
    float m[12]={0}; for(int k=0;k<4;k++){float a=w[i*4+k]; if(a<=0)continue; const float*q=M+12*j[i*4+k]; for(int c=0;c<12;c++)m[c]+=a*q[c];}
    const float*v=p+3*i,*u=nn+3*i;
    for(int r=0;r<3;r++) op[3*i+r]=m[r*4]*v[0]+m[r*4+1]*v[1]+m[r*4+2]*v[2]+m[r*4+3];
    float a=m[0]*u[0]+m[1]*u[1]+m[2]*u[2],b=m[4]*u[0]+m[5]*u[1]+m[6]*u[2],c=m[8]*u[0]+m[9]*u[1]+m[10]*u[2]; float l=1.f/sqrtf(a*a+b*b+c*c+1e-20f);
    on[3*i]=a*l;on[3*i+1]=b*l;on[3*i+2]=c*l;
  }
}

// ---------------------------------------------------------------- pano: gola e peça solta que veste por cima da manga
// grade nr x nc, colunas em anel. x entra com um palpite do lado certo do braço e sai assentado. alvo e forca = para onde cada ponto volta;
// des = forma de descanso (dá os comprimentos); folga = distância mínima até a manga, por ponto; cap = cápsulas (a, raio a, b, raio b);
// el = tronco em elipse (cx, cz, meia largura, meia fundura, y de baixo, y de cima)
static inline void liga(float*x,const float*des,int i,int j,float k,float kc){
  float*a=x+3*i,*b=x+3*j; const float*p=des+3*i,*q=des+3*j; float d[3]={b[0]-a[0],b[1]-a[1],b[2]-a[2]},e[3]={q[0]-p[0],q[1]-p[1],q[2]-p[2]};
  float l=sqrtf(d[0]*d[0]+d[1]*d[1]+d[2]*d[2])+1e-9f,L=sqrtf(e[0]*e[0]+e[1]*e[1]+e[2]*e[2]); float c=(l-L)/l*0.5f*(l>L?k:kc); for(int m=0;m<3;m++){ a[m]+=d[m]*c; b[m]-=d[m]*c; }
}
void pano(int nr,int nc,float*x,const float*alvo,const float*forca,const float*des,const float*folga,int ncap,const float*cap,int nel,const float*el,int nit){
  int N=nr*nc;
  for(int it=0;it<nit;it++){
    for(int i=0;i<N;i++) for(int m=0;m<3;m++) x[3*i+m]+=(alvo[3*i+m]-x[3*i+m])*forca[i];
    for(int r=0;r<nr;r++) for(int q=0;q<nc;q++){ int c=(it&1)?nc-1-q:q,c1=(c+1)%nc,c2=(c+2)%nc; int i=r*nc+c;
      liga(x,des,i,r*nc+c1,0.55f,0.25f); liga(x,des,i,r*nc+c2,0.20f,0.12f);
      if(r+1<nr){ liga(x,des,i,i+nc,0.9f,0.9f); liga(x,des,i,(r+1)*nc+c1,0.25f,0.15f); liga(x,des,r*nc+c1,i+nc,0.25f,0.15f); }
      if(r+2<nr) liga(x,des,i,i+2*nc,0.6f,0.6f); }
    if(N<=1024){ // vinco fechado demais vira rasgo no desenho: cada ponto acompanha um pouco o caminho dos vizinhos
      float du[3072]; for(int r=0;r<nr;r++)for(int q=0;q<nc;q++){ int i=r*nc+q,a=r*nc+(q+1)%nc,b=r*nc+(q+nc-1)%nc; for(int m=0;m<3;m++) du[3*i+m]=0.5f*((x[3*a+m]-des[3*a+m])+(x[3*b+m]-des[3*b+m]))-(x[3*i+m]-des[3*i+m]); }
      for(int k=0;k<3*N;k++) x[k]+=du[k]*0.22f; }
    for(int i=0;i<N;i++){ float*p=x+3*i;
      for(int e=0;e<nel;e++){ const float*g=el+6*e; if(p[1]<g[4]||p[1]>g[5])continue; float a=(p[0]-g[0])/g[2],b=(p[2]-g[1])/g[3],q=sqrtf(a*a+b*b)+1e-9f; if(q<1){ p[0]=g[0]+(p[0]-g[0])/q; p[2]=g[1]+(p[2]-g[1])/q; } }
      for(int c=0;c<ncap;c++){ const float*g=cap+8*c; float ab[3]={g[4]-g[0],g[5]-g[1],g[6]-g[2]},ap[3]={p[0]-g[0],p[1]-g[1],p[2]-g[2]}; float t=lim((ap[0]*ab[0]+ap[1]*ab[1]+ap[2]*ab[2])/(ab[0]*ab[0]+ab[1]*ab[1]+ab[2]*ab[2]+1e-9f),0,1);
        float v[3]={ap[0]-ab[0]*t,ap[1]-ab[1]*t,ap[2]-ab[2]*t},d=sqrtf(v[0]*v[0]+v[1]*v[1]+v[2]*v[2])+1e-9f,R=g[3]+(g[7]-g[3])*t+folga[i*ncap+c]; if(d<R) for(int m=0;m<3;m++)p[m]+=v[m]/d*(R-d); } }
  }
}

// ---------------------------------------------------------------- mapa de sombra
static void sombra_tri(const float*a,const float*b,const float*c,int y0b,int y1b){
  float ar=(b[0]-a[0])*(c[1]-a[1])-(b[1]-a[1])*(c[0]-a[0]); if(fabsf(ar)<1e-9f)return; float ia=1/ar;
  float mny=fminf(a[1],fminf(b[1],c[1])),mxy=fmaxf(a[1],fmaxf(b[1],c[1]));
  int y0=(int)ceilf(mny-0.5f),y1=(int)floorf(mxy-0.5f); if(y0<y0b)y0=y0b; if(y1>y1b-1)y1=y1b-1;
  float A0=(b[1]-c[1])*ia,B0=(c[0]-b[0])*ia,A1=(c[1]-a[1])*ia,B1=(a[0]-c[0])*ia;
  for(int y=y0;y<=y1;y++){ float py=y+0.5f; float lo=0,hi=SM-1;
    float C0=B0*(py-c[1])-A0*c[0],C1=B1*(py-c[1])-A1*c[0]; float C2=1-C0-C1,A2=-A0-A1;
    float cc[3]={C0,C1,C2},aa[3]={A0,A1,A2}; int ok=1;
    for(int k=0;k<3;k++){ if(aa[k]>1e-12f){float x=-cc[k]/aa[k]-0.5f; if(x>lo)lo=x;} else if(aa[k]<-1e-12f){float x=-cc[k]/aa[k]-0.5f; if(x<hi)hi=x;} else if(cc[k]<0){ok=0;break;} }
    if(!ok)continue; int x0=(int)ceilf(lo),x1=(int)floorf(hi); if(x0<0)x0=0; if(x1>SM-1)x1=SM-1;
    float dz=A0*a[2]+A1*b[2]+A2*c[2],z=(C0*a[2]+C1*b[2]+C2*c[2])+dz*(x0+0.5f); float*row=SMZ+(size_t)y*SM;
    for(int x=x0;x<=x1;x++,z+=dz) if(z>row[x]) row[x]=z; }
}
void r_sombra(const Quadro*q,int nv,const float*p,int nt,const int32_t*tri,const int32_t*tm,const Mat*M,int limpa){
  static float*SP=0; static int capS=0; if(nv>capS){capS=nv+1024;SP=realloc(SP,(size_t)capS*12);} const float*s=q->sm;
  #pragma omp parallel for schedule(static)
  for(int i=0;i<nv;i++){ float x=p[3*i],y=p[3*i+1],z=p[3*i+2]; SP[3*i]=s[0]*x+s[1]*y+s[2]*z+s[3];SP[3*i+1]=s[4]*x+s[5]*y+s[6]*z+s[7];SP[3*i+2]=s[8]*x+s[9]*y+s[10]*z+s[11]; }
  int nb=(SM+63)/64; static int*SBI=0; static int capSB=0; int ini[260]={0},pos[260]; // SM ate 16384
  #define FAIXA_S(i,b0,b1) if(!M[tm[i]].projeta)continue; const float*A=SP+3*tri[3*i],*B=SP+3*tri[3*i+1],*C=SP+3*tri[3*i+2]; float mn=fminf(A[1],fminf(B[1],C[1])),mx=fmaxf(A[1],fmaxf(B[1],C[1])); if(mx<0||mn>SM)continue; int b0=(int)(mn/64),b1=(int)(mx/64); if(mn<0)b0=0; if(b1>nb-1)b1=nb-1;
  for(int i=0;i<nt;i++){ FAIXA_S(i,b0,b1) for(int b=b0;b<=b1;b++)ini[b+1]++; }
  for(int b=0;b<nb;b++)ini[b+1]+=ini[b]; if(ini[nb]>capSB){capSB=ini[nb]+4096;SBI=realloc(SBI,(size_t)capSB*4);} memcpy(pos,ini,sizeof pos);
  for(int i=0;i<nt;i++){ FAIXA_S(i,b0,b1) for(int b=b0;b<=b1;b++)SBI[pos[b]++]=i; }
  #pragma omp parallel for schedule(dynamic,1)
  for(int b=0;b<nb;b++){ int y0=b*64,y1=y0+64>SM?SM:y0+64; if(limpa) for(size_t i=(size_t)y0*SM;i<(size_t)y1*SM;i++)SMZ[i]=-1e9f;
    for(int e=ini[b];e<ini[b+1];e++){ int i=SBI[e]; sombra_tri(SP+3*tri[3*i],SP+3*tri[3*i+1],SP+3*tri[3*i+2],y0,y1); } }
}
// sombra com penumbra que cresce com a distancia. giro = padrao 4x4 que o borrao desfaz depois
static float SBU[16][12][2],SBR[16][20][2],RBU[12],RBR[20];
static void tab_sombra(void){ for(int i=0;i<12;i++)RBU[i]=sqrtf((i+0.5f)/12.f); for(int i=0;i<20;i++)RBR[i]=sqrtf((i+0.5f)/20.f);
  for(int g=0;g<16;g++){ float gi=g*(PI/8.f),cs=cosf(gi),sn=sinf(gi); for(int i=0;i<20;i++){ float a=i*2.399963f,cx=cosf(a),sx=sinf(a),dx=cx*cs-sx*sn,dy=cx*sn+sx*cs; if(i<12){SBU[g][i][0]=dx*RBU[i];SBU[g][i][1]=dy*RBU[i];} SBR[g][i][0]=dx*RBR[i];SBR[g][i][1]=dy*RBR[i]; } } }
static inline float le_sombra(const Quadro*q,const float P[3],const float N[3],float ndl,int g){
  float k=q->smbias*(1.f+1.8f*(1-sat1(ndl))); float p0=P[0]+N[0]*k,p1=P[1]+N[1]*k,p2=P[2]+N[2]*k;
  const float*m=q->sm; float x=m[0]*p0+m[1]*p1+m[2]*p2+m[3],y=m[4]*p0+m[5]*p1+m[6]*p2+m[7],z=m[8]*p0+m[9]*p1+m[10]*p2+m[11];
  if(x<3||y<3||x>SM-4||y>SM-4) return 1; z+=q->smbias*0.5f; float rb=q->smraio,ti=q->smtex*0.35f;
  float sb=0; int nbk=0; // procura quem faz sombra
  for(int i=0;i<12;i++){ int ix=(int)(x+SBU[g][i][0]*rb),iy=(int)(y+SBU[g][i][1]*rb); if(ix<0||iy<0||ix>SM-1||iy>SM-1)continue; float o=SMZ[(size_t)iy*SM+ix]; if(o>z+RBU[i]*rb*ti){sb+=o;nbk++;} }
  if(!nbk) return 1; float d=sb/nbk-z; float rp=lim(d*q->smluz/q->smtex,1.3f,rb); float s=0; int n=20;
  for(int i=0;i<n;i++){ int ix=(int)(x+SBR[g][i][0]*rp),iy=(int)(y+SBR[g][i][1]*rp); if(ix<0)ix=0; if(iy<0)iy=0; if(ix>SM-1)ix=SM-1; if(iy>SM-1)iy=SM-1; s+=SMZ[(size_t)iy*SM+ix]<=z+RBR[i]*rp*ti; }
  return s/n;
}

// ---------------------------------------------------------------- ruido
static inline float hs(int x,int y,int z){ uint32_t h=(uint32_t)x*374761393u+(uint32_t)y*668265263u+(uint32_t)z*2147483647u*3u; h=(h^(h>>13))*1274126177u; h^=h>>16; return (h&0xffffff)/16777215.f; }
static inline float ruido(float x,float y,float z,float g[3]){ // valor 0..1 e gradiente
  int ix=(int)floorf(x),iy=(int)floorf(y),iz=(int)floorf(z); float fx=x-ix,fy=y-iy,fz=z-iz; float ux=fx*fx*fx*(fx*(fx*6-15)+10),uy=fy*fy*fy*(fy*(fy*6-15)+10),uz=fz*fz*fz*(fz*(fz*6-15)+10);
  float dx=30*fx*fx*(fx*(fx-2)+1),dy=30*fy*fy*(fy*(fy-2)+1),dz=30*fz*fz*(fz*(fz-2)+1);
  float a=hs(ix,iy,iz),b=hs(ix+1,iy,iz),c=hs(ix,iy+1,iz),d=hs(ix+1,iy+1,iz),e=hs(ix,iy,iz+1),f=hs(ix+1,iy,iz+1),gg=hs(ix,iy+1,iz+1),h=hs(ix+1,iy+1,iz+1);
  float k0=a,k1=b-a,k2=c-a,k3=e-a,k4=a-b-c+d,k5=a-c-e+gg,k6=a-b-e+f,k7=-a+b+c-d+e-f-gg+h;
  g[0]=dx*(k1+k4*uy+k6*uz+k7*uy*uz); g[1]=dy*(k2+k5*uz+k4*ux+k7*uz*ux); g[2]=dz*(k3+k6*ux+k5*uy+k7*ux*uy);
  return k0+k1*ux+k2*uy+k3*uz+k4*ux*uy+k5*uy*uz+k6*uz*ux+k7*ux*uy*uz;
}
static inline float ruido1(float x,int s,float*d){ int i=(int)floorf(x); float f=x-i; float a=hs(i,s,7),b=hs(i+1,s,7); float u=f*f*(3-2*f); *d=(b-a)*6*f*(1-f); return a+(b-a)*u; }

typedef struct{const float*p,*n,*uv,*cor,*p0,*n0;const Mat*m;const Quadro*q;} Ctx;

static inline float d_ggx(float nh,float a){ float a2=a*a; float d=nh*nh*(a2-1)+1; return a2/(PI*d*d+1e-7f); }
static inline void ambiente(const Quadro*q,const float R[3],float rug,float o[3]){
  float t=R[1]*0.5f+0.5f; for(int k=0;k<3;k++) o[k]=(q->chao[k]+(q->ceu[k]-q->chao[k])*t)*0.55f;
  for(int i=0;i<q->ncx;i++){ const float*c=q->cx[i]; float f=dot3(R,c); if(f<=0.03f)continue; float a=fabsf(dot3(R,c+3))/f,b=fabsf(dot3(R,c+6))/f; float s=0.03f+rug*rug*1.25f; float hw=c[9],hh=c[10];
    float ia=suave(hw+s,hw-s,a),ib=suave(hh+s,hh-s,b); if(ia*ib<=0)continue; float g=ia*ib*(hw/(hw+s*0.8f))*(hh/(hh+s*0.8f))*c[11]*suave(0.03f,0.25f,f); for(int k=0;k<3;k++) o[k]+=q->cxc[i][k]*g; }
}

static inline void pontos(const Ctx*c,const Tri*t,float px,float py,float w[3],float P[3],float N[3]){
  float b[3]; for(int k=0;k<3;k++){ b[k]=t->a[k]*px+t->b[k]*py+t->c[k]; if(b[k]<0)b[k]=0; } float s=b[0]+b[1]+b[2]; b[0]/=s;b[1]/=s;b[2]/=s;
  w[0]=b[0]*IW[t->v[0]];w[1]=b[1]*IW[t->v[1]];w[2]=b[2]*IW[t->v[2]]; float iw=1/(w[0]+w[1]+w[2]); w[0]*=iw;w[1]*=iw;w[2]*=iw;
  const float*pa=c->p+3*t->v[0],*pb=c->p+3*t->v[1],*pc=c->p+3*t->v[2]; const float*na=c->n+3*t->v[0],*nb=c->n+3*t->v[1],*nc=c->n+3*t->v[2];
  for(int k=0;k<3;k++){P[k]=pa[k]*w[0]+pb[k]*w[1]+pc[k]*w[2];N[k]=na[k]*w[0]+nb[k]*w[1]+nc[k]*w[2];} nrm(N);
}

static void sombreia(const Ctx*c,const Tri*t,float px,float py,float sbuf,float o[4],float nn[3]){
  const Quadro*q=c->q; const Mat*m=&c->m[t->mat]; float w[3],P[3],N[3]; pontos(c,t,px,py,w,P,N);
  float V[3]={q->cam[0]-P[0],q->cam[1]-P[1],q->cam[2]-P[2]}; float dist=sqrtf(dot3(V,V)); V[0]/=dist;V[1]/=dist;V[2]/=dist;
  if(!t->face&&m->dupla){N[0]=-N[0];N[1]=-N[1];N[2]=-N[2];}
  const float*ca=c->cor+4*t->v[0],*cb=c->cor+4*t->v[1],*cc=c->cor+4*t->v[2]; float vc[4]; for(int k=0;k<4;k++) vc[k]=ca[k]*w[0]+cb[k]*w[1]+cc[k]*w[2];
  const float*ua=c->uv+2*t->v[0],*ub=c->uv+2*t->v[1],*uc=c->uv+2*t->v[2]; float u=ua[0]*w[0]+ub[0]*w[1]+uc[0]*w[2],v=ua[1]*w[0]+ub[1]*w[1]+uc[1]*w[2];
  float tx[4]={1,1,1,1};
  if(m->tex>=0){ float iw=1/(t->za*px+t->zb*py+t->zc); float g[2][2];
    for(int d=0;d<2;d++){ float e0=d?t->b[0]:t->a[0],e1=d?t->b[1]:t->a[1],e2=d?t->b[2]:t->a[2]; float q0=e0*IW[t->v[0]],q1=e1*IW[t->v[1]],q2=e2*IW[t->v[2]]; float dw=q0+q1+q2; g[d][0]=(ua[0]*q0+ub[0]*q1+uc[0]*q2-u*dw)*iw; g[d][1]=(ua[1]*q0+ub[1]*q1+uc[1]*q2-v*dw)*iw; }
    float tw=TX[m->tex].w,th=TX[m->tex].h; float d0=g[0][0]*g[0][0]*tw*tw+g[0][1]*g[0][1]*th*th,d1=g[1][0]*g[1][0]*tw*tw+g[1][1]*g[1][1]*th*th; float mx=d0>d1?d0:d1,mn=d0>d1?d1:d0; float r=sqrtf(mx)*0.6f+sqrtf(mn)*0.4f; float lod=r>1e-6f?log2f(r)-0.25f:0; amostra(m->tex,u,v,lod,tx); }
  float alb[3]={vc[0]*m->cor[0]*tx[0],vc[1]*m->cor[1]*tx[1],vc[2]*m->cor[2]*tx[2]}; float ao=vc[3]; o[3]=(m->corte>0?1:tx[3])*m->cor[3];
  float pex=dist*q->pxang; // metros por pixel aqui
  float rug=m->rug; float T[3]={0,0,0};
  // relevo miudo
  if(m->tiporel>0&&m->relevo>0){
    if(m->tiporel==5){ // fios: risco ao longo de v, muda com u
      const float*A=c->p+3*t->v[0],*B=c->p+3*t->v[1],*C=c->p+3*t->v[2]; float du1=ub[0]-ua[0],dv1=ub[1]-ua[1],du2=uc[0]-ua[0],dv2=uc[1]-ua[1]; float det=du1*dv2-du2*dv1;
      if(fabsf(det)>1e-12f){ float Tu[3]; det=1/det; for(int k=0;k<3;k++){ float e1=B[k]-A[k],e2=C[k]-A[k]; T[k]=(du1*e2-du2*e1)*det; Tu[k]=(dv2*e1-dv1*e2)*det; }
        float lu=sqrtf(dot3(Tu,Tu))+1e-9f; float d=dot3(T,N); for(int k=0;k<3;k++)T[k]-=N[k]*d; nrm(T); float Bn[3]={N[1]*T[2]-N[2]*T[1],N[2]*T[0]-N[0]*T[2],N[0]*T[1]-N[1]*T[0]}; if(dot3(Bn,Tu)<0){Bn[0]=-Bn[0];Bn[1]=-Bn[1];Bn[2]=-Bn[2];}
        int sd=(int)floorf(u*0.25f); float ond=v*0.9f; float d1,d2,d3,dl; float f1=m->relesc,f2=m->relesc*2.7f,f3=m->relesc*6.1f; float wv=ruido1(ond+sd*3.1f,sd+91,&dl)*0.35f;
        float n1=ruido1((u+wv*0.10f)*f1,sd,&d1),n2=ruido1((u+wv*0.06f)*f2,sd+13,&d2),n3=ruido1(u*f3,sd+29,&d3);
        float a1=sat1(1.6f-pex*f1/lu*1.6f),a2=sat1(1.6f-pex*f2/lu*1.6f)*0.55f,a3=sat1(1.6f-pex*f3/lu*1.6f)*0.32f; float k=m->relevo*(d1*a1+d2*a2+d3*a3); for(int j=0;j<3;j++)N[j]-=Bn[j]*k; nrm(N);
        float md=1+m->manchas*((n1-0.5f)*1.0f*a1+(n2-0.5f)*0.8f*a2/0.55f+(n3-0.5f)*0.6f*a3/0.32f); if(md<0.2f)md=0.2f; for(int j=0;j<3;j++)alb[j]*=md; } }
    else { const float*p0a=c->p0+3*t->v[0],*p0b=c->p0+3*t->v[1],*p0c=c->p0+3*t->v[2],*n0a=c->n0+3*t->v[0],*n0b=c->n0+3*t->v[1],*n0c=c->n0+3*t->v[2]; float X[3],N0[3]; for(int k=0;k<3;k++){X[k]=p0a[k]*w[0]+p0b[k]*w[1]+p0c[k]*w[2];N0[k]=n0a[k]*w[0]+n0b[k]*w[1]+n0c[k]*w[2];} nrm(N0); if(!t->face&&m->dupla){N0[0]=-N0[0];N0[1]=-N0[1];N0[2]=-N0[2];}
      float g[3]={0,0,0},gt[3]; float s=m->relesc; float val=0.5f; int tp=m->tiporel;
      #define SOMA(fr,am) { float f_=(fr)*s; float a_=(am)*sat1(1.7f-pex*f_*1.7f); if(a_>0.002f){ float vv=ruido(X[0]*f_+11.3f,X[1]*f_+5.7f,X[2]*f_+2.1f,gt); val+=(vv-0.5f)*a_; for(int k=0;k<3;k++)g[k]+=gt[k]*a_; } }
      if(tp==1){ SOMA(1.f,1.f) SOMA(2.9f,0.8f) SOMA(0.23f,0.55f) }           // couro: grao fino + ondulacao leve
      else if(tp==2){ SOMA(1.f,0.5f) SOMA(3.1f,1.0f) SOMA(0.2f,0.3f) }        // tecido
      else if(tp==3){ SOMA(1.f,0.7f) SOMA(2.3f,1.0f) SOMA(5.1f,0.9f) }        // camurca, feltro
      else if(tp==4){ SOMA(1.f,0.35f) SOMA(0.12f,0.35f) }                     // pele
      else if(tp==6){ float f_=s; float a_=sat1(1.7f-pex*f_*2.2f); float ph=X[1]*f_*6.2832f; float cx=atan2f(X[2],X[0])*18; g[1]+=cosf(ph+sinf(cx)*1.2f)*a_*1.6f; val+=0.5f*sinf(ph+sinf(cx)*1.2f)*a_; SOMA(2.f,0.4f) } // trico
      else if(tp==8){ float f_=s; float a_=sat1(1.7f-pex*f_*2.2f); float ph=X[0]*f_*6.2832f; float cx=atan2f(X[2],X[1]-0.645f)*9; g[0]+=cosf(ph+sinf(cx)*1.2f)*a_*1.6f; val+=0.5f*sinf(ph+sinf(cx)*1.2f)*a_; SOMA(2.f,0.4f) } // trico da manga: as carreiras dao a volta no braco
      else if(tp==7){ SOMA(1.f,1.0f) SOMA(2.1f,0.6f) SOMA(4.7f,0.35f) }       // amassado de nylon
      float dn=dot3(g,N0); float dl[3]; for(int k=0;k<3;k++) dl[k]=-(g[k]-dn*N0[k])*m->relevo; float ab=1+dot3(N0,N); if(ab>0.02f){ float kk=dot3(N,dl)/ab; for(int k=0;k<3;k++) dl[k]-=kk*(N0[k]+N[k]); } for(int k=0;k<3;k++)N[k]+=dl[k]; nrm(N);
      float md=1+m->manchas*(val-0.5f)*2; if(md<0.3f)md=0.3f; for(int k=0;k<3;k++)alb[k]*=md; rug=lim(rug+(val-0.5f)*0.10f*(m->manchas>0),0.05f,1);
    }
  }
  float nv=dot3(N,V); if(nv<0.02f){ float k=0.02f-nv; for(int j=0;j<3;j++)N[j]+=V[j]*k; nrm(N); nv=dot3(N,V); } nv=lim(nv,0.02f,1);
  nn[0]=N[0];nn[1]=N[1];nn[2]=N[2];
  if(m->semluz){ for(int k=0;k<3;k++)o[k]=alb[k]*(1+m->emi); goto nevoa; }
  { float ndl=dot3(N,q->kd); float sh=1; if(q->sombra&&m->recebe){ if(sbuf>=0) sh=sbuf; else sh=ndl>-0.3f?le_sombra(q,P,N,ndl,0):0; }
    float df[3],esp[3]={0,0,0}; const float*ES=r_pele,*PO=r_pele+3; float ndf=dot3(N,q->fd); float hemi=N[1]*0.5f+0.5f; float aoa=0.12f+0.88f*ao,aof=1-r_aof+r_aof*ao,dk=0;
    for(int k=0;k<3;k++){ float e=0.06f+m->pele*ES[k]; float d=sat1((ndl+e)/(1+e)); d=(k>0&&m->pele<=0)?dk:powf(d,1+e*0.6f); dk=d; float s_=m->pele>0?sh+(powf(sh+1e-5f,PO[k])-sh)*m->pele:sh; float fl=sat1((ndf+0.45f)/1.45f); float am=q->chao[k]+(q->ceu[k]-q->chao[k])*hemi; float aok=m->pele>0?powf(aoa,1-r_pele[6]*m->pele*(k==0?1.f:k==1?r_pele[7]:0.f)):aoa; df[k]=q->kc[k]*d*s_*(1-r_ao+r_ao*ao)+q->fc[k]*fl*aof+am*aok; }
    // contraluz: luz de tras que contorna
    float r1=sat1(dot3(N,q->r1d)*0.8f+0.2f),r2=sat1(dot3(N,q->r2d)*0.8f+0.2f); float fr=1-nv; float bo=0.25f+0.75f*fr*fr; for(int k=0;k<3;k++) df[k]+=(q->r1c[k]*r1*r1+q->r2c[k]*r2*r2)*bo*aof;
    float a=rug*rug; if(a<0.012f)a=0.012f; float Hh[3]={V[0]+q->kd[0],V[1]+q->kd[1],V[2]+q->kd[2]}; nrm(Hh); float nh=sat1(dot3(N,Hh)),nl=sat1(ndl),vh=sat1(dot3(V,Hh));
    float ff=powf(1-vh,5),fv=powf(1-nv,5)*(1-rug*0.6f); float R[3]; float d2=2*dot3(N,V); for(int k=0;k<3;k++)R[k]=N[k]*d2-V[k]; float am[3]; ambiente(q,R,rug,am); float osp=lim(ao*ao*1.15f,0,1)*(0.35f+0.65f*(0.4f+0.6f*sh));
    if(m->fio>0){ // cabelo: dois reflexos esticados na direcao do fio
      if(dot3(T,T)<0.5f){ T[0]=0;T[1]=-1;T[2]=0; float d=dot3(T,N); for(int k=0;k<3;k++)T[k]-=N[k]*d; nrm(T);} int sd=(int)floorf(u*0.25f); float dd; float jt=(ruido1(u*m->relesc*3.3f,sd+57,&dd)-0.5f)*0.30f;
      for(int l=0;l<2;l++){ float ex=l?14.f:62.f; float Tn[3]; float sf=(l?0.16f:-0.05f)+jt; for(int k=0;k<3;k++)Tn[k]=T[k]+N[k]*sf; nrm(Tn);
        for(int g=0;g<2;g++){ const float*Ld=g?q->fd:q->kd; const float*Lc=g?q->fc:q->kc; float h2[3]={V[0]+Ld[0],V[1]+Ld[1],V[2]+Ld[2]}; nrm(h2); float th=dot3(Tn,h2); float s1=sqrtf(1-th*th>0?1-th*th:0); float sp=powf(s1,ex)*suave(-1,0,th)*sat1(dot3(N,Ld)*1.2f+0.25f)*(g?aof:sh*(0.4f+0.6f*ao)); for(int k=0;k<3;k++) esp[k]+=m->fio*Lc[k]*sp*(l?alb[k]*2.4f+0.015f:0.10f+alb[k]*0.7f); } } }
    { float D=d_ggx(nh,a),g=0.25f/((nv*(1-a*0.5f)+a*0.5f)+1e-3f); for(int k=0;k<3;k++){ float f0=m->f0+(alb[k]-m->f0)*m->metal; float F=f0+(1-f0)*ff,Fv=f0+(1-f0)*fv*0.8f; float sp=D*g*nl/(nl*(1-a*0.5f)+a*0.5f+1e-3f)*F*1.1f; if(sp>6)sp=6; esp[k]+=q->kc[k]*sp*sh*(0.3f+0.7f*ao)+am[k]*Fv*osp; } }
    if(m->verniz>0){ float D=d_ggx(nh,0.02f); float am2[3]; ambiente(q,R,0.12f,am2); float F=0.04f+0.96f*powf(1-nv,5); float sp=D*0.25f*(0.04f+0.96f*ff); if(sp>4)sp=4; for(int k=0;k<3;k++) esp[k]+=m->verniz*(q->kc[k]*sp*sh*nl+am2[k]*F*osp); }
    if(m->veludo>0){ float vl=powf(1-nv,2.6f)*m->veludo; for(int k=0;k<3;k++) df[k]+=vl*(q->ceu[k]*0.8f+q->kc[k]*0.35f*sat1(ndl*0.5f+0.5f))*aof; }
    for(int k=0;k<3;k++) o[k]=alb[k]*(1-m->metal)*df[k]+esp[k]+alb[k]*m->emi;
    if(m->camada>0){ float qd=0.18f+0.82f*suave(0.10f,0.62f,nv); for(int k=0;k<3;k++) esp[k]*=qd; // de lado a lente continua transparente, em vez de virar um disco cinza
      float mx=esp[0]>esp[1]?esp[0]:esp[1]; if(esp[2]>mx)mx=esp[2]; float na=o[3]+(1-o[3])*sat1(mx*1.2f); if(na>1e-4f) for(int k=0;k<3;k++) o[k]=(alb[k]*df[k]*o[3]+esp[k])/na; o[3]=na; }
  }
  nevoa:
  if(q->fogmax>0){ float f=sat1((dist-q->fog0)/(q->fog1-q->fog0))*q->fogmax; for(int k=0;k<3;k++)o[k]+=(q->fogc[k]-o[k])*f; }
}

static inline int monta(const Mat*M,int A,int B,int C,int mat,Tri*t){
  if(IW[A]<=0||IW[B]<=0||IW[C]<=0) return 0; float x0=SX[A],y0=SY[A],x1=SX[B],y1=SY[B],x2=SX[C],y2=SY[C];
  float ar=(x1-x0)*(y2-y0)-(y1-y0)*(x2-x0); int frente=ar<0; if(!M[mat].dupla&&!frente) return 0; if(fabsf(ar)<1e-7f) return 0;
  float mnx=fminf(x0,fminf(x1,x2)),mxx=fmaxf(x0,fmaxf(x1,x2)),mny=fminf(y0,fminf(y1,y2)),mxy=fmaxf(y0,fmaxf(y1,y2)); if(mxx<0||mxy<0||mnx>=W||mny>=H) return 0;
  int X0=(int)floorf(mnx)-1,X1=(int)ceilf(mxx)+1,Y0=(int)floorf(mny)-1,Y1=(int)ceilf(mxy)+1; if(X0<0)X0=0; if(Y0<0)Y0=0; if(X1>W-1)X1=W-1; if(Y1>H-1)Y1=H-1; if(X0>X1||Y0>Y1)return 0;
  double ia=1.0/ar; double a0=(y1-y2)*ia,b0=(x2-x1)*ia,c0=-(a0*x2+b0*y2); double a1=(y2-y0)*ia,b1=(x0-x2)*ia,c1=-(a1*x2+b1*y2);
  if(a0*x0+b0*y0+c0<0){a0=-a0;b0=-b0;c0=-c0;a1=-a1;b1=-b1;c1=-c1;}
  t->a[0]=a0;t->b[0]=b0;t->c[0]=c0;t->a[1]=a1;t->b[1]=b1;t->c[1]=c1;t->a[2]=-a0-a1;t->b[2]=-b0-b1;t->c[2]=1-c0-c1;
  t->za=t->a[0]*IW[A]+t->a[1]*IW[B]+t->a[2]*IW[C]; t->zb=t->b[0]*IW[A]+t->b[1]*IW[B]+t->b[2]*IW[C]; t->zc=t->c[0]*IW[A]+t->c[1]*IW[B]+t->c[2]*IW[C];
  t->v[0]=A;t->v[1]=B;t->v[2]=C;t->mat=mat;t->x0=X0;t->x1=X1;t->y0=Y0;t->y1=Y1;t->face=frente; return 1;
}
static inline int faixa(const Tri*t,float py,float ox,int*x0,int*x1){
  float lo=t->x0,hi=t->x1; for(int k=0;k<3;k++){ float a=t->a[k],c=t->b[k]*py+t->c[k]; if(a>1e-12f){float x=-c/a-ox; if(x>lo)lo=x;} else if(a<-1e-12f){float x=-c/a-ox; if(x<hi)hi=x;} else if(c<0) return 0; }
  *x0=(int)ceilf(lo);*x1=(int)floorf(hi); return *x0<=*x1;
}

static inline int iguais(const Ctx*c,const Tri*a,const Tri*b,float px,float py){
  if(a->mat!=b->mat||a->face!=b->face) return 0; const float*na=c->n+3*a->v[0],*nb=c->n+3*b->v[0]; float d=dot3(na,nb); if(d<0.97f*sqrtf(dot3(na,na)*dot3(nb,nb))) return 0;
  const float*ca=c->cor+4*a->v[0],*cb=c->cor+4*b->v[0]; for(int k=0;k<4;k++) if(fabsf(ca[k]-cb[k])>0.05f) return 0;
  if(c->m[a->mat].tiporel==5&&(int)floorf(c->uv[2*a->v[0]]*0.25f)!=(int)floorf(c->uv[2*b->v[0]]*0.25f)) return 0;
  float ia=a->za*px+a->zb*py+a->zc,ib=b->za*px+b->zb*py+b->zc; return fabsf(ia-ib)<0.004f*ia;
}
// desenha tudo num quadro vazio. COR sai com alfa em [3] (cor ja multiplicada pela cobertura)
#include <time.h>
static double tk(void){struct timespec a;clock_gettime(CLOCK_THREAD_CPUTIME_ID,&a);return a.tv_sec+a.tv_nsec*1e-9;}
double TM[8];
int r_quadro(const Quadro*q,int nv,const float*p,const float*n,const float*uv,const float*cor,const float*p0,const float*n0,int nt,const int32_t*tri,const int32_t*tm,const Mat*M){
  double t0=tk(); if(nv>capV){capV=nv+1024; IW=realloc(IW,capV*4);SX=realloc(SX,capV*4);SY=realloc(SY,capV*4);} const float*m=q->vp;
  #pragma omp parallel for schedule(static)
  for(int i=0;i<nv;i++){ float x=p[3*i],y=p[3*i+1],z=p[3*i+2]; float cw=m[12]*x+m[13]*y+m[14]*z+m[15]; if(cw<0.05f){IW[i]=0;continue;} float iw=1/cw; SX[i]=((m[0]*x+m[1]*y+m[2]*z+m[3])*iw*0.5f+0.5f)*W; SY[i]=(0.5f-(m[4]*x+m[5]*y+m[6]*z+m[7])*iw*0.5f)*H; IW[i]=iw; }
  if(nt>capT){capT=nt+1024;TR=realloc(TR,(size_t)capT*sizeof(Tri));}
  int nop=0,maxcam=0; for(int i=0;i<nt;i++){ int cm=M[tm[i]].camada; if(cm>maxcam)maxcam=cm; if(cm>0) continue; nop+=monta(M,tri[3*i],tri[3*i+1],tri[3*i+2],tm[i],TR+nop); }
  int nbl=nop; for(int L=1;L<=maxcam;L++) for(int i=0;i<nt;i++) if(M[tm[i]].camada==L) nbl+=monta(M,tri[3*i],tri[3*i+1],tri[3*i+2],tm[i],TR+nbl); nTR=nbl;
  int nB=(H+BANDA-1)/BANDA; BN=realloc(BN,(nB+2)*4*2); int*BC=BN+nB+2; memset(BN,0,(nB+2)*8);
  for(int i=0;i<nTR;i++){ int b0=TR[i].y0/BANDA,b1=TR[i].y1/BANDA; for(int b=b0;b<=b1;b++)BN[b+1]++; }
  for(int b=0;b<nB;b++)BN[b+1]+=BN[b]; if(BN[nB]>capB){capB=BN[nB]+4096;BI=realloc(BI,capB*4);} memcpy(BC,BN,(nB+1)*4);
  for(int i=0;i<nTR;i++){ int b0=TR[i].y0/BANDA,b1=TR[i].y1/BANDA; for(int b=b0;b<=b1;b++)BI[BC[b]++]=i; }
  Ctx cx={p,n,uv,cor,p0,n0,M,q};
  TM[0]+=tk()-t0; t0=tk();
  // 1. visibilidade
  #pragma omp parallel for schedule(dynamic,1)
  for(int b=0;b<nB;b++){ int by0=b*BANDA,by1=by0+BANDA>H?H:by0+BANDA; size_t i0=(size_t)by0*W,cnt=(size_t)(by1-by0)*W; for(int s=0;s<NS;s++){ memset(Z[s]+i0,0,cnt*4); for(size_t k=0;k<cnt;k++)ID[s][i0+k]=-1; }
    for(int e=BN[b];e<BN[b+1];e++){ const Tri*t=TR+BI[e]; const Mat*mt=M+t->mat; if(mt->camada>0)break; int ya=t->y0>by0?t->y0:by0,yb=t->y1<by1-1?t->y1:by1-1; int cut=mt->corte>0&&mt->tex>=0;
      for(int y=ya;y<=yb;y++) for(int s=0;s<NS;s++){ float ox=PS[s][0],py=y+PS[s][1]; int x0,x1; if(!faixa(t,py,ox,&x0,&x1))continue; float*zr=Z[s]+(size_t)y*W; int32_t*ir=ID[s]+(size_t)y*W; float z=t->za*(x0+ox)+t->zb*py+t->zc; int id=BI[e];
          if(!cut){ for(int x=x0;x<=x1;x++,z+=t->za) if(z>zr[x]){zr[x]=z;ir[x]=id;} }
          else for(int x=x0;x<=x1;x++,z+=t->za) if(z>zr[x]){ float px=x+ox; float w0=(t->a[0]*px+t->b[0]*py+t->c[0])*IW[t->v[0]],w1=(t->a[1]*px+t->b[1]*py+t->c[1])*IW[t->v[1]],w2=(t->a[2]*px+t->b[2]*py+t->c[2])*IW[t->v[2]]; float iw=1/(w0+w1+w2);
              float u=(uv[2*t->v[0]]*w0+uv[2*t->v[1]]*w1+uv[2*t->v[2]]*w2)*iw,v=(uv[2*t->v[0]+1]*w0+uv[2*t->v[1]+1]*w1+uv[2*t->v[2]+1]*w2)*iw; const Tex*T=&TX[mt->tex]; float gx=(uv[2*t->v[0]]-uv[2*t->v[1]])*T->w,gy=(uv[2*t->v[0]+1]-uv[2*t->v[1]+1])*T->h; float dx=SX[t->v[0]]-SX[t->v[1]],dy=SY[t->v[0]]-SY[t->v[1]]; float r=sqrtf((gx*gx+gy*gy)/(dx*dx+dy*dy+1e-6f)); int k=r>1?(int)(log2f(r)):0; if(k>T->nl-1)k=T->nl-1; float o[4]; lev(T,k,u,v,o); if(o[3]*mt->cor[3]>=mt->corte){zr[x]=z;ir[x]=id;} } } } }
  TM[1]+=tk()-t0; t0=tk();
  // 2. sombra suave em tela: padrao 4x4 girado e depois media 4x4 respeitando a profundidade
  static const float GR[16]={0,8,2,10,12,4,14,6,3,11,1,9,15,7,13,5};
  if(q->sombra){
    #pragma omp parallel for schedule(dynamic,8)
    for(int y=0;y<H;y++) for(int x=0;x<W;x++){ size_t i=(size_t)y*W+x; int id=ID[0][i]; if(id<0)id=ID[3][i]; if(id<0)id=ID[1][i]; if(id<0)id=ID[2][i]; SB[i]=-1; PROF[i]=0; if(id<0)continue; const Tri*t=TR+id; const Mat*mt=M+t->mat; float w[3],P[3],N[3]; pontos(&cx,t,x+0.5f,y+0.5f,w,P,N); if(!t->face&&mt->dupla){N[0]=-N[0];N[1]=-N[1];N[2]=-N[2];} PROF[i]=1/(t->za*(x+.5f)+t->zb*(y+.5f)+t->zc); float ndl=dot3(N,q->kd); SB[i]=!mt->recebe||mt->semluz?1:ndl<-0.45f?0:le_sombra(q,P,N,ndl,(int)GR[(y&3)*4+(x&3)]); }
    #pragma omp parallel for schedule(dynamic,8)
    for(int y=0;y<H;y++) for(int x=0;x<W;x++){ size_t i=(size_t)y*W+x; if(SB[i]<0){SB2[i]=-1;continue;} float s=0,wt=0,z=PROF[i],th=z*0.006f; for(int j=-2;j<2;j++){ int yy=y+j; if(yy<0||yy>=H)continue; for(int k=-2;k<2;k++){ int xx=x+k; if(xx<0||xx>=W)continue; size_t a=(size_t)yy*W+xx; if(SB[a]<0||fabsf(PROF[a]-z)>th)continue; s+=SB[a];wt+=1; } } SB2[i]=wt>0?s/wt:SB[i]; }
  }
  TM[2]+=tk()-t0; t0=tk();
  // 3. cor
  #pragma omp parallel for schedule(dynamic,1)
  for(int b=0;b<nB;b++){ int by0=b*BANDA,by1=by0+BANDA>H?H:by0+BANDA; size_t i0=(size_t)by0*W,cnt=(size_t)(by1-by0)*W; float inv=1.f/NS;
    for(int y=by0;y<by1;y++) for(int x=0;x<W;x++){ size_t i=(size_t)y*W+x; int ids[NS],c[NS],k=0; float zm=0;
        for(int s=0;s<NS;s++){ int id=ID[s][i]; float z=Z[s][i]; if(z>zm)zm=z; if(id<0)continue; int j=0; for(;j<k;j++)if(ids[j]==id){c[j]++;break;} if(j==k){ids[k]=id;c[k++]=1;} }
        for(int j=1;j<k;j++) for(int g=0;g<j;g++) if(c[g]>0&&iguais(&cx,TR+ids[g],TR+ids[j],x+0.5f,y+0.5f)){ c[g]+=c[j]; c[j]=0; break; }
        float o[4]={0,0,0,0},N[3]={0,0,0}; float best=0; int gr=0; int id0=ID[0][i]; if(id0<0)id0=ID[3][i]; if(id0<0)id0=ID[1][i]; if(id0<0)id0=ID[2][i];
        for(int j=0;j<k;j++){ if(!c[j])continue; float r[4],nn[3]; const Tri*t=TR+ids[j]; float sb=-1; if(q->sombra){ if(ids[j]==id0) sb=SB2[i]; else { float z=1/(t->za*(x+.5f)+t->zb*(y+.5f)+t->zc); if(fabsf(z-PROF[i])<z*0.006f) sb=SB2[i]; } } sombreia(&cx,t,x+0.5f,y+0.5f,sb,r,nn); float w=c[j]*inv; for(int d=0;d<3;d++)o[d]+=(r[d]<0?0:r[d]>8?8:r[d])*w; o[3]+=w; if(w>best){best=w;N[0]=nn[0];N[1]=nn[1];N[2]=nn[2];gr=M[t->mat].grupo;} }
        GRP[i]=gr; memcpy(COR+i*4,o,16); PROF[i]=zm; memcpy(NOR+i*3,N,12); }
    int e=BN[b],e1=BN[b+1]; while(e<e1&&M[TR[BI[e]].mat].camada==0)e++;
    if(e<e1){ float*tmp=calloc(cnt*4,4); float*zn=calloc(cnt*NS,4); while(e<e1){ int cam=M[TR[BI[e]].mat].camada; int mx0=W,mx1=-1,my0=by1,my1=by0-1; int ea=e;
        // 1a passada: em cada amostra, a peca desta camada que esta mais perto. So ela aparece: aro, ponte e charneira que entram um no outro nao viram mancha escura
        for(;e<e1&&M[TR[BI[e]].mat].camada==cam;e++){ const Tri*t=TR+BI[e]; int ya=t->y0>by0?t->y0:by0,yb=t->y1<by1-1?t->y1:by1-1;
          for(int y=ya;y<=yb;y++) for(int x=t->x0;x<=t->x1;x++) for(int s=0;s<NS;s++){ float px=x+PS[s][0],py=y+PS[s][1]; if(t->a[0]*px+t->b[0]*py+t->c[0]<0||t->a[1]*px+t->b[1]*py+t->c[1]<0||t->a[2]*px+t->b[2]*py+t->c[2]<=0)continue; float z=t->za*px+t->zb*py+t->zc; float*g=zn+((size_t)(y-by0)*W+x)*NS+s; if(z>*g)*g=z; } }
        for(int q2=ea;q2<e;q2++){ const Tri*t=TR+BI[q2]; int ya=t->y0>by0?t->y0:by0,yb=t->y1<by1-1?t->y1:by1-1;
          for(int y=ya;y<=yb;y++) for(int x=t->x0;x<=t->x1;x++){ int cv=0; for(int s=0;s<NS;s++){ float px=x+PS[s][0],py=y+PS[s][1]; if(t->a[0]*px+t->b[0]*py+t->c[0]<0||t->a[1]*px+t->b[1]*py+t->c[1]<0||t->a[2]*px+t->b[2]*py+t->c[2]<=0)continue; float z=t->za*px+t->zb*py+t->zc; if(z>=Z[s][(size_t)y*W+x]*0.9998f&&z>=zn[((size_t)(y-by0)*W+x)*NS+s]*0.99985f)cv++; }
            if(!cv)continue; float r[4],nn[3]; sombreia(&cx,t,x+0.5f,y+0.5f,-1,r,nn); float a=sat1(r[3])*cv*inv; if(a<=0.002f)continue; float*g=tmp+((size_t)(y-by0)*W+x)*4; g[0]+=r[0]*a;g[1]+=r[1]*a;g[2]+=r[2]*a;g[3]+=a; if(x<mx0)mx0=x; if(x>mx1)mx1=x; if(y<my0)my0=y; if(y>my1)my1=y; } }
        for(int y=my0;y<=my1;y++)for(int x=mx0;x<=mx1;x++){ float*g=tmp+((size_t)(y-by0)*W+x)*4; if(g[3]<=0)continue; float a=g[3]>1?1:g[3],f=a/g[3]; float*d=COR+((size_t)y*W+x)*4; for(int k=0;k<3;k++)d[k]=d[k]*(1-a)+g[k]*f; d[3]=d[3]+(1-d[3])*a; g[0]=g[1]=g[2]=g[3]=0; }
        memset(zn,0,cnt*NS*4); }
      free(tmp); free(zn); }
  }
  TM[3]+=tk()-t0; return nTR;
}

// ---------------------------------------------------------------- oclusao em tela (meia resolucao): escurece encostos
void r_ssao(const float*prof,const float*alfa,float*sai,float raio,float fy,float forca){
  int w=W/2,h=H/2; static const float dirs[8][2]={{1,0},{0.7071f,0.7071f},{0,1},{-0.7071f,0.7071f},{-1,0},{-0.7071f,-0.7071f},{0,-1},{0.7071f,-0.7071f}};
  #pragma omp parallel for schedule(dynamic,8)
  for(int y=0;y<h;y++)for(int x=0;x<w;x++){ int X=x*2,Y=y*2; size_t i=(size_t)Y*W+X; float iw=prof[i]; float o=1; if(iw>0&&alfa[i*4+3]>0.5f){ float z=1/iw; float rp=raio*fy*iw; if(rp>120)rp=120; if(rp>1.5f){ float s=0; float j=GRP[i]*0+(((x&3)*4+(y&3)*7)&15)/16.f; float ca=cosf(j*0.785f),sa=sinf(j*0.785f);
        for(int d=0;d<8;d++){ float dx=dirs[d][0]*ca-dirs[d][1]*sa,dy=dirs[d][0]*sa+dirs[d][1]*ca; float mx=0; for(int k=1;k<=4;k++){ float r=rp*(k-0.6f*j)/4.f; int px=X+(int)(dx*r),py=Y+(int)(dy*r); if(px<0||py<0||px>=W||py>=H)continue; float iz=prof[(size_t)py*W+px]; if(iz<=0)continue; float zz=1/iz; float dz=z-zz; if(dz>0.003f&&dz<raio*2.0f){ float v=dz/(raio*0.8f); v=(v>1?1:v)*(1-dz/(raio*2.0f)); if(v>mx)mx=v; } } s+=mx; }
        o=1-forca*s/8*1.7f; if(o<0)o=0; } } sai[(size_t)y*w+x]=o; }
}
static inline void bil(const float*a,int w,int h,int c,float x,float y,float*o){ if(x<0)x=0;if(y<0)y=0; int ix=(int)x,iy=(int)y; if(ix>w-2)ix=w-2; if(iy>h-2)iy=h-2; if(ix<0)ix=0; if(iy<0)iy=0; float fx=x-ix,fy=y-iy; if(fx>1)fx=1;if(fy>1)fy=1; const float*p=a+((size_t)iy*w+ix)*c,*q=p+(size_t)w*c; for(int k=0;k<c;k++) o[k]=(p[k]*(1-fx)+p[c+k]*fx)*(1-fy)+(q[k]*(1-fx)+q[c+k]*fx)*fy; }
// aplica a oclusao direto na cor (so onde ha personagem ou cenario)
void r_aplica_ao(const float*ao,float forca){ int w2=W/2,h2=H/2;
  #pragma omp parallel for schedule(static)
  for(int y=0;y<H;y++)for(int x=0;x<W;x++){ size_t i=(size_t)y*W+x; if(COR[i*4+3]<=0)continue; float a; bil(ao,w2,h2,1,(x+.5f)*.5f-.5f,(y+.5f)*.5f-.5f,&a); a=1-(1-a)*forca; float l=COR[i*4]*.3f+COR[i*4+1]*.59f+COR[i*4+2]*.11f; float k=sat1(l*0.9f); a=a+(1-a)*k*0.45f; COR[i*4]*=powf(a,0.88f);COR[i*4+1]*=a;COR[i*4+2]*=powf(a,1.04f); } }
// junta personagem sobre fundo, brilho, vinheta, curva de filme e saida em 8 bits
void r_acaba(const float*fundo,const float*bl,int wb,int hb,float fbl,float exp,float vin,float sat,const float*tinta,float contraste,uint8_t*o){
  static uint8_t LU[4097]; static int f=0; if(!f){for(int i=0;i<=4096;i++){float x=i/4096.f; float y=x<=0.0031308f?12.92f*x:1.055f*powf(x,1/2.4f)-0.055f; LU[i]=(uint8_t)(y*255+0.5f);} f=1;}
  #pragma omp parallel for schedule(static)
  for(int y=0;y<H;y++) for(int x=0;x<W;x++){ size_t i=(size_t)y*W+x; float c[3]; float a=COR[i*4+3]; for(int k=0;k<3;k++) c[k]=COR[i*4+k]+(fundo?fundo[i*4+k]*(1-a):0); if(fbl>0){ float q[3]; bil(bl,wb,hb,3,(x+.5f)*wb/W-.5f,(y+.5f)*hb/H-.5f,q); for(int k=0;k<3;k++) c[k]+=q[k]*fbl; }
    float dx=(x-W*.5f)/(W*.5f),dy=(y-H*.5f)/(H*.5f); float v=1-vin*sat1((dx*dx+dy*dy-.25f)/1.75f); float g=c[0]*.2627f+c[1]*.678f+c[2]*.0593f;
    float s3[3],mx=0; for(int k=0;k<3;k++){ float s=(g+(c[k]-g)*sat)*exp*v*tinta[k]; if(s<0)s=0; s3[k]=s; if(s>mx)mx=s; } float tm=(mx*(2.51f*mx+0.03f))/(mx*(2.43f*mx+0.59f)+0.14f); float km=mx>1e-5f?tm/mx:0;
    for(int k=0;k<3;k++){ float s=s3[k]; float t=(s*(2.51f*s+0.03f))/(s*(2.43f*s+0.59f)+0.14f); t+=(s*km-t)*r_viva; t=t+(t*t*(3-2*t)-t)*contraste; o[i*3+k]=LU[(int)(sat1(t)*4096)]; } }
}

// ---------------------------------------------------------------- oclusao por vertice na pose de descanso (raios contra a malha)
typedef struct{float mn[3],mx[3];int l,r,ini,n;} BV; static BV*bv; static int nbv; static int*ord; static const float*gp; static const int32_t*gt; static float*cen;
static int cmpk; static int cmp(const void*a,const void*b){float x=cen[3**(int*)a+cmpk],y=cen[3**(int*)b+cmpk];return x<y?-1:x>y;}
static int faz(int ini,int n){ int me=nbv++; BV*b=bv+me; for(int k=0;k<3;k++){b->mn[k]=1e9f;b->mx[k]=-1e9f;} for(int i=ini;i<ini+n;i++)for(int j=0;j<3;j++){const float*v=gp+3*gt[3*ord[i]+j];for(int k=0;k<3;k++){if(v[k]<b->mn[k])b->mn[k]=v[k];if(v[k]>b->mx[k])b->mx[k]=v[k];}}
  if(n<=6){b->l=-1;b->ini=ini;b->n=n;return me;} int a=0; for(int k=1;k<3;k++)if(b->mx[k]-b->mn[k]>b->mx[a]-b->mn[a])a=k; cmpk=a; qsort(ord+ini,n,4,cmp); int h=n/2; int l=faz(ini,h); int r=faz(ini+h,n-h); bv[me].l=l;bv[me].r=r; return me; }
static int bate(const float*o,const float*d,float tmin,float tmax){ int st[64],sp=0; st[sp++]=0; float id[3]={1/d[0],1/d[1],1/d[2]}; while(sp){ BV*b=bv+st[--sp]; float t0=tmin,t1=tmax; for(int k=0;k<3;k++){float a=(b->mn[k]-o[k])*id[k],c=(b->mx[k]-o[k])*id[k]; if(a>c){float t=a;a=c;c=t;} if(a>t0)t0=a; if(c<t1)t1=c;} if(t0>t1)continue; if(b->l>=0){st[sp++]=b->l;st[sp++]=b->r;continue;}
    for(int i=b->ini;i<b->ini+b->n;i++){ const float*A=gp+3*gt[3*ord[i]],*B=gp+3*gt[3*ord[i]+1],*C=gp+3*gt[3*ord[i]+2]; float e1[3],e2[3],pv[3],tv[3],qv[3]; for(int k=0;k<3;k++){e1[k]=B[k]-A[k];e2[k]=C[k]-A[k];} pv[0]=d[1]*e2[2]-d[2]*e2[1];pv[1]=d[2]*e2[0]-d[0]*e2[2];pv[2]=d[0]*e2[1]-d[1]*e2[0]; float det=e1[0]*pv[0]+e1[1]*pv[1]+e1[2]*pv[2]; if(fabsf(det)<1e-12f)continue; float iv=1/det; for(int k=0;k<3;k++)tv[k]=o[k]-A[k]; float u=(tv[0]*pv[0]+tv[1]*pv[1]+tv[2]*pv[2])*iv; if(u<0||u>1)continue; qv[0]=tv[1]*e1[2]-tv[2]*e1[1];qv[1]=tv[2]*e1[0]-tv[0]*e1[2];qv[2]=tv[0]*e1[1]-tv[1]*e1[0]; float v=(d[0]*qv[0]+d[1]*qv[1]+d[2]*qv[2])*iv; if(v<0||u+v>1)continue; float t=(e2[0]*qv[0]+e2[1]*qv[1]+e2[2]*qv[2])*iv; if(t>tmin&&t<tmax)return 1; } } return 0; }
void ao_vert(int nt,const float*p,const int32_t*tri,int nq,const float*qp,const float*qn,float dist,int raios,float*sai){
  gp=p;gt=tri; bv=malloc((size_t)nt*2*sizeof(BV)+1024); nbv=0; ord=malloc((size_t)nt*4); cen=malloc((size_t)nt*12); for(int i=0;i<nt;i++){ord[i]=i;for(int k=0;k<3;k++)cen[3*i+k]=(p[3*tri[3*i]+k]+p[3*tri[3*i+1]+k]+p[3*tri[3*i+2]+k])/3;} faz(0,nt);
  #pragma omp parallel for schedule(dynamic,64)
  for(int i=0;i<nq;i++){ const float*N=qn+3*i; float t[3]={fabsf(N[0])<0.9f?1:0,fabsf(N[0])<0.9f?0:1,0}; float a[3]={N[1]*t[2]-N[2]*t[1],N[2]*t[0]-N[0]*t[2],N[0]*t[1]-N[1]*t[0]}; nrm(a); float b[3]={N[1]*a[2]-N[2]*a[1],N[2]*a[0]-N[0]*a[2],N[0]*a[1]-N[1]*a[0]}; int h=0; float o[3]={qp[3*i]+N[0]*0.0025f,qp[3*i+1]+N[1]*0.0025f,qp[3*i+2]+N[2]*0.0025f};
    for(int r=0;r<raios;r++){ float u=(r+0.5f)/raios,ph=r*2.399963f; float z=sqrtf(1-u*0.96f),s=sqrtf(u*0.96f); float cx=cosf(ph)*s,cy=sinf(ph)*s; float d[3]; for(int k=0;k<3;k++){d[k]=a[k]*cx+b[k]*cy+N[k]*z; if(fabsf(d[k])<1e-7f)d[k]=1e-7f;} h+=bate(o,d,0.001f,dist); } sai[i]=1-(float)h/raios; }
  free(bv);free(ord);free(cen);
}

// ---------------------------------------------------------------- fisica de fios (cabelo solto, brinco, cordao): cada junta e uma haste presa no pai
static inline void m3v(const float*m,const float*v,float*o){ o[0]=m[0]*v[0]+m[1]*v[1]+m[2]*v[2]; o[1]=m[3]*v[0]+m[4]*v[1]+m[5]*v[2]; o[2]=m[6]*v[0]+m[7]*v[1]+m[8]*v[2]; }
// jt: (no, pai); des: posicao de descanso em relacao ao pai; ax: direcao ate a ponta; par: rigidez, gravidade, arrasto, raio
// R,T: matrizes globais (9 e 3) de todos os nos; est: ponta atual e anterior; colisao com esferas (no, cx,cy,cz, raio)
void molas(int n,const int32_t*jt,const float*des,const float*ax,const float*par,float*R,float*T,float*est,int nc,const int32_t*cno,const float*cof,int ini){
  float ce[64][4]; if(nc>64)nc=64; for(int i=0;i<nc;i++){ float o[3]; m3v(R+9*cno[i],cof+4*i,o); for(int k=0;k<3;k++)ce[i][k]=o[k]+T[3*cno[i]+k]; ce[i][3]=cof[4*i+3]; }
  for(int i=0;i<n;i++){ int no=jt[2*i],pa=jt[2*i+1]; const float*Rp=R+9*pa; float h[3],d[3]; m3v(Rp,des+3*i,h); for(int k=0;k<3;k++)h[k]+=T[3*pa+k]; m3v(Rp,ax+3*i,d); float L=sqrtf(dot3(d,d))+1e-9f; float*c=est+6*i,*p=c+3; const float*q=par+4*i;
    if(ini){ for(int k=0;k<3;k++){c[k]=h[k]+d[k];p[k]=c[k];} }
    float nx[3]; for(int k=0;k<3;k++) nx[k]=c[k]+(c[k]-p[k])*(1-q[2])+(h[k]+d[k]-c[k])*q[0]; nx[1]-=q[1];
    float em[3]={0,0,0}; int toca=0;
    for(int it=0;it<3;it++){ float v[3]={nx[0]-h[0],nx[1]-h[1],nx[2]-h[2]}; float l=L/(sqrtf(dot3(v,v))+1e-9f); for(int k=0;k<3;k++)nx[k]=h[k]+v[k]*l; for(int s=0;s<nc;s++){ float e[3]={nx[0]-ce[s][0],nx[1]-ce[s][1],nx[2]-ce[s][2]}; float r=ce[s][3]+q[3]; float dd=dot3(e,e); if(dd<r*r){ dd=sqrtf(dd)+1e-9f; for(int k=0;k<3;k++){ float z=ce[s][k]+e[k]/dd*r; em[k]+=z-nx[k]; nx[k]=z; } toca=1; } } }
    { float v[3]={nx[0]-h[0],nx[1]-h[1],nx[2]-h[2]}; float l=L/(sqrtf(dot3(v,v))+1e-9f); for(int k=0;k<3;k++)nx[k]=h[k]+v[k]*l; }
    for(int k=0;k<3;k++){ p[k]=c[k]+em[k]; c[k]=nx[k]; if(toca) p[k]+=(c[k]-p[k])*0.35f; }
    float a[3]={d[0]/L,d[1]/L,d[2]/L},b[3]={(nx[0]-h[0])/L,(nx[1]-h[1])/L,(nx[2]-h[2])/L}; float vx[3]={a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0]}; float co=dot3(a,b); float kk=1/(1+co+1e-6f); float Q[9]={vx[0]*vx[0]*kk+co,vx[0]*vx[1]*kk-vx[2],vx[0]*vx[2]*kk+vx[1],vx[1]*vx[0]*kk+vx[2],vx[1]*vx[1]*kk+co,vx[1]*vx[2]*kk-vx[0],vx[2]*vx[0]*kk-vx[1],vx[2]*vx[1]*kk+vx[0],vx[2]*vx[2]*kk+co};
    float*Rn=R+9*no; for(int r=0;r<3;r++)for(int s=0;s<3;s++) Rn[r*3+s]=Q[r*3]*Rp[s]+Q[r*3+1]*Rp[3+s]+Q[r*3+2]*Rp[6+s]; for(int k=0;k<3;k++)T[3*no+k]=h[k]; }
}
