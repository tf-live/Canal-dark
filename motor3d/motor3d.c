// Motor 3D do Infinito_X: malha com esqueleto, luz suave de desenho, sombra, contorno e MSAA. So CPU.
#include <stdint.h>
#include <stdlib.h>
#include <stdio.h>
#include <string.h>
#include <math.h>
#include <omp.h>
#define NSMAX 8
#define MAXLEV 13
#define BANDA 24
typedef struct{int w,h,nl;uint8_t*l[MAXLEV];int lw[MAXLEV],lh[MAXLEV];} Tex;
static Tex TX[1024]; static int nTX=0;
static float LIN[256]; static int pronto=0;
static void inicia(void){ if(pronto) return; for(int i=0;i<256;i++){float c=i/255.f; LIN[i]=c<=0.04045f?c/12.92f:powf((c+0.055f)/1.055f,2.4f);} pronto=1; }

typedef struct{
  float cor[4];        // tinta (linear)
  float sombra[3];     // tom da sombra
  float rim, spec, specpow, emi;
  float cont;          // contorno em metros
  float contcor[3];    // multiplicador da cor no contorno
  float corte;         // alfa minimo (0 = opaco)
  float recebe;        // 0..1 quanto recebe de sombra
  float rampa0, rampa1;// terminador
  float pele;          // brilho avermelhado no terminador
  int32_t tex, dupla, camada, semluz, projeta, texemi, fundo, pad; // camada>0: mistura em ordem
} Mat;

typedef struct{
  float vp[16]; float cam[3]; float L[3]; float lc[3]; float ceu[3]; float chao[3];
  float sm[12]; float smtam; float smbias; float smraio; float rimc[3]; float rimp;
  float fogc[3]; float fog0, fog1, fogmax; float exp;
  int32_t tem_sombra, contorno;
} Quadro;

typedef struct{
  float a[3],b[3],c[3];   // baricentricas afins
  float za,zb,zc;         // 1/w
  int32_t v[3]; int32_t mat; int16_t x0,x1,y0,y1; int16_t cont; int16_t face;
} Tri;

static int W=0,H=0,NS=4,SM=2048;
static float *Z[NSMAX]; static int32_t *ID[NSMAX];
static float *FZ[NSMAX]; static float *FCOR,*FLUZ; // fundo guardado
static float *COR,*PROF,*NOR; static float *SMZ;
static const float P4[4][2]={{0.375f,0.125f},{0.875f,0.375f},{0.125f,0.625f},{0.625f,0.875f}};
static const float P8[8][2]={{0.5625f,0.3125f},{0.4375f,0.6875f},{0.8125f,0.5625f},{0.3125f,0.1875f},{0.1875f,0.8125f},{0.0625f,0.4375f},{0.6875f,0.9375f},{0.9375f,0.0625f}};
static const float (*PS)[2]=P4;
static int DES=0; static float DLG=1; static uint8_t*GRP=0; // modo desenho (anime), espessura do traco, grupo do pixel (0 cenario, 1 personagem, 2 efeito)
void r_desenho(int liga,float larg){DES=liga;DLG=larg;}
uint8_t* r_grp(void){return GRP;}

void r_ini(int w,int h,int ns,int sm){
  inicia();
  if(W){ for(int s=0;s<NSMAX;s++){free(Z[s]);free(ID[s]);free(FZ[s]);Z[s]=0;ID[s]=0;FZ[s]=0;} free(COR);free(GRP);free(PROF);free(NOR);free(SMZ);free(FCOR);free(FLUZ); }
  W=w;H=h;NS=ns;SM=sm; GRP=calloc((size_t)w*h,1); PS=ns>4?P8:P4; size_t n=(size_t)w*h;
  for(int s=0;s<ns;s++){Z[s]=aligned_alloc(64,(n*4+63)&~63ul);ID[s]=aligned_alloc(64,(n*4+63)&~63ul);FZ[s]=calloc(n,4);}
  COR=aligned_alloc(64,(n*16+63)&~63ul);PROF=aligned_alloc(64,(n*4+63)&~63ul);NOR=aligned_alloc(64,(n*12+63)&~63ul);
  SMZ=aligned_alloc(64,((size_t)sm*sm*4+63)&~63ul); FCOR=calloc(n*4,4); FLUZ=calloc(n*4,4);
}
float* r_cor(void){return COR;} float* r_prof(void){return PROF;} float* r_nor(void){return NOR;} float* r_smz(void){return SMZ;}
float* r_fcor(void){return FCOR;} float* r_fluz(void){return FLUZ;} float* r_fz(int s){return FZ[s];}

static void mip(Tex*t){
  int k=0; while((t->lw[k]>1||t->lh[k]>1)&&k+1<MAXLEV){
    int w=t->lw[k],h=t->lh[k],w2=w>1?w/2:1,h2=h>1?h/2:1; uint8_t*s=t->l[k]; uint8_t*d=t->l[k+1]; if(!d) d=t->l[k+1]=malloc((size_t)w2*h2*4);
    t->lw[k+1]=w2;t->lh[k+1]=h2;
    #pragma omp parallel for schedule(static) if(h2>128)
    for(int y=0;y<h2;y++)for(int x=0;x<w2;x++){
      int x0=x*w/w2,x1=x0+1<w?x0+1:x0,y0=y*h/h2,y1=y0+1<h?y0+1:y0;
      const uint8_t*p[4]={s+((size_t)y0*w+x0)*4,s+((size_t)y0*w+x1)*4,s+((size_t)y1*w+x0)*4,s+((size_t)y1*w+x1)*4};
      int a=p[0][3]+p[1][3]+p[2][3]+p[3][3]; uint8_t*o=d+((size_t)y*w2+x)*4;
      for(int c=0;c<3;c++){ if(a>0){int v=0;for(int i=0;i<4;i++)v+=p[i][c]*p[i][3]; o[c]=(v+a/2)/a;} else o[c]=(p[0][c]+p[1][c]+p[2][c]+p[3][c]+2)/4; }
      o[3]=(a+2)/4; }
    k++; }
  t->nl=k+1;
}
int tex_add(const uint8_t*rgba,int w,int h){ inicia(); Tex*t=&TX[nTX]; memset(t,0,sizeof*t); t->w=w;t->h=h;t->lw[0]=w;t->lh[0]=h;t->l[0]=malloc((size_t)w*h*4); memcpy(t->l[0],rgba,(size_t)w*h*4); mip(t); return nTX++; }
void tex_troca(int id,const uint8_t*rgba){ Tex*t=&TX[id]; memcpy(t->l[0],rgba,(size_t)t->w*t->h*4); mip(t); }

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

static inline float limpa(float x,float a,float b){return x<a?a:x>b?b:x;}
static inline float suave(float a,float b,float x){ x=limpa((x-a)/(b-a),0,1); return x*x*(3-2*x); }

// ---- mapa de sombra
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
static inline float le_sombra(const Quadro*q,const float P[3],const float N[3],float ndl){
  float k=q->smbias*(1.f+2.0f*(1-limpa(ndl,0,1))); float p0=P[0]+N[0]*k,p1=P[1]+N[1]*k,p2=P[2]+N[2]*k;
  const float*m=q->sm; float x=m[0]*p0+m[1]*p1+m[2]*p2+m[3],y=m[4]*p0+m[5]*p1+m[6]*p2+m[7],z=m[8]*p0+m[9]*p1+m[10]*p2+m[11];
  if(x<3||y<3||x>SM-4||y>SM-4) return 1; z+=q->smbias*0.35f; float r=q->smraio; float s=0; 
  static const float off[12][2]={{-0.326f,-0.406f},{-0.840f,-0.074f},{-0.696f,0.457f},{-0.203f,0.621f},{0.962f,-0.195f},{0.473f,-0.480f},{0.519f,0.767f},{0.185f,-0.893f},{0.507f,0.064f},{0.896f,0.412f},{-0.322f,-0.933f},{-0.792f,-0.598f}};
  for(int i=0;i<12;i++){ int ix=(int)(x+off[i][0]*r),iy=(int)(y+off[i][1]*r); if(ix<0)ix=0; if(iy<0)iy=0; if(ix>SM-1)ix=SM-1; if(iy>SM-1)iy=SM-1; s+=SMZ[(size_t)iy*SM+ix]<=z; }
  return s/12;
}

typedef struct{const float*p,*n,*uv,*ao;const Mat*m;const Quadro*q;const Tri*t;} Ctx;

static inline void sombreia(const Ctx*c,const Tri*t,float px,float py,float o[4],float nn[3],float*luzdir){
  const Quadro*q=c->q; const Mat*m=&c->m[t->mat];
  float b[3]; for(int k=0;k<3;k++) b[k]=t->a[k]*px+t->b[k]*py+t->c[k];
  for(int k=0;k<3;k++) if(b[k]<0)b[k]=0; float s=b[0]+b[1]+b[2]; b[0]/=s;b[1]/=s;b[2]/=s;
  // b sao baricentricas em tela; w por vertice esta embutido em za..zc? usa iw guardado nas posicoes projetadas
  extern float *IW; float w0=b[0]*IW[t->v[0]],w1=b[1]*IW[t->v[1]],w2=b[2]*IW[t->v[2]]; float iw=1/(w0+w1+w2); w0*=iw;w1*=iw;w2*=iw;
  const float*pa=c->p+3*t->v[0],*pb=c->p+3*t->v[1],*pc=c->p+3*t->v[2]; const float*na=c->n+3*t->v[0],*nb=c->n+3*t->v[1],*nc=c->n+3*t->v[2];
  float P[3],N[3]; for(int k=0;k<3;k++){P[k]=pa[k]*w0+pb[k]*w1+pc[k]*w2;N[k]=na[k]*w0+nb[k]*w1+nc[k]*w2;}
  float l=1/sqrtf(N[0]*N[0]+N[1]*N[1]+N[2]*N[2]+1e-20f); N[0]*=l;N[1]*=l;N[2]*=l;
  float V[3]={q->cam[0]-P[0],q->cam[1]-P[1],q->cam[2]-P[2]}; float dist=sqrtf(V[0]*V[0]+V[1]*V[1]+V[2]*V[2]); l=1/dist; V[0]*=l;V[1]*=l;V[2]*=l;
  float nv=N[0]*V[0]+N[1]*V[1]+N[2]*V[2]; if(!t->face&&m->dupla){N[0]=-N[0];N[1]=-N[1];N[2]=-N[2];nv=-nv;}
  float tx[4]={1,1,1,1}; float u=0,v=0,lod=0;
  if(m->tex>=0||m->texemi>=0){ const float*ua=c->uv+2*t->v[0],*ub=c->uv+2*t->v[1],*uc=c->uv+2*t->v[2]; u=ua[0]*w0+ub[0]*w1+uc[0]*w2; v=ua[1]*w0+ub[1]*w1+uc[1]*w2;
    // derivadas em tela
    float W0=t->za*0+iw; (void)W0; float g[2][2];
    for(int d=0;d<2;d++){ float e0=t->a[0],e1=t->a[1],e2=t->a[2]; if(d){e0=t->b[0];e1=t->b[1];e2=t->b[2];}
      float q0=e0*IW[t->v[0]],q1=e1*IW[t->v[1]],q2=e2*IW[t->v[2]]; float dw=q0+q1+q2; g[d][0]=(ua[0]*q0+ub[0]*q1+uc[0]*q2-u*dw)*iw; g[d][1]=(ua[1]*q0+ub[1]*q1+uc[1]*q2-v*dw)*iw; }
    int id=m->tex>=0?m->tex:m->texemi; float tw=TX[id].w,th=TX[id].h; float d0=g[0][0]*g[0][0]*tw*tw+g[0][1]*g[0][1]*th*th,d1=g[1][0]*g[1][0]*tw*tw+g[1][1]*g[1][1]*th*th;
    float mx=d0>d1?d0:d1,mn=d0>d1?d1:d0; float r=sqrtf(mx)*0.65f+sqrtf(mn)*0.35f; lod=r>1e-6f?log2f(r)-0.15f:0; if(m->tex>=0) amostra(m->tex,u,v,lod,tx); }
  float alb[3]={tx[0]*m->cor[0],tx[1]*m->cor[1],tx[2]*m->cor[2]}; o[3]=tx[3]*m->cor[3];
  nn[0]=N[0];nn[1]=N[1];nn[2]=N[2];
  if(t->cont){ if(DES){ static const float TINTA[3]={0.010f,0.006f,0.012f}; for(int k=0;k<3;k++)o[k]=alb[k]*0.045f+TINTA[k]; } else for(int k=0;k<3;k++)o[k]=alb[k]*m->contcor[k]; o[3]=1; if(luzdir){luzdir[0]=luzdir[1]=luzdir[2]=0;} return; }
  float ao=1; if(c->ao){ao=c->ao[t->v[0]]*w0+c->ao[t->v[1]]*w1+c->ao[t->v[2]]*w2;}
  if(m->semluz){ for(int k=0;k<3;k++)o[k]=alb[k]*(1+m->emi); if(luzdir){luzdir[0]=luzdir[1]=luzdir[2]=0;} }
  else if(DES){
    float ndl=N[0]*q->L[0]+N[1]*q->L[1]+N[2]*q->L[2]; float cen=(m->rampa0+m->rampa1)*0.5f; float e=ndl-(1-ao)*0.42f; float fw=0.022f;
    float r=suave(cen-fw,cen+fw,e); float sh=1; if(q->tem_sombra&&m->recebe>0&&r>0){ sh=suave(0.36f,0.64f,le_sombra(q,P,N,ndl)); sh=1-(1-sh)*(m->recebe>0.5f?1.f:m->recebe); }
    float t1=r*sh; for(int k=0;k<3;k++){ float amb=(q->chao[k]+q->ceu[k])*0.5f; float sd=alb[k]*m->sombra[k]*amb,lt=alb[k]*q->lc[k]; o[k]=sd+(lt-sd)*t1; if(luzdir)luzdir[k]=0; }
    if(m->spec>0){ float hx=V[0]+q->L[0],hy=V[1]+q->L[1],hz=V[2]+q->L[2]; float hl=1/sqrtf(hx*hx+hy*hy+hz*hz+1e-12f); float nh=(N[0]*hx+N[1]*hy+N[2]*hz)*hl; if(nh>0){ float sp=suave(0.50f,0.56f,powf(nh,m->specpow))*(m->spec>1?0.75f:m->spec*0.75f)*t1; for(int k=0;k<3;k++) o[k]+=sp*(0.12f+0.80f*alb[k]); } }
    if(m->emi>0){ if(m->texemi>=0){ float g[4]; amostra(m->texemi,u,v,lod,g); for(int k=0;k<3;k++)o[k]+=g[k]*m->emi*g[3]; } else for(int k=0;k<3;k++)o[k]+=alb[k]*m->emi; }
  }
  else{
    float ndl=N[0]*q->L[0]+N[1]*q->L[1]+N[2]*q->L[2];
    float r=suave(m->rampa0,m->rampa1,ndl); float sh=1; if(q->tem_sombra&&m->recebe>0&&r>0){ sh=le_sombra(q,P,N,ndl); sh=1-(1-sh)*m->recebe; }
    float k0=N[1]*0.5f+0.5f; float t1=r*sh; float mao=0.35f+0.65f*ao;
    for(int k=0;k<3;k++){ float amb=q->chao[k]+(q->ceu[k]-q->chao[k])*k0; float sd=alb[k]*m->sombra[k]*amb*mao,lt=alb[k]*q->lc[k]*(0.55f+0.45f*ao); 
      if(luzdir){ o[k]=sd; luzdir[k]=(lt-sd)*r; if(luzdir[k]<0)luzdir[k]=0; o[k]+=0; } else o[k]=sd+(lt-sd)*t1; }
    if(m->pele>0){ float bb=4*t1*(1-t1)*m->pele; o[0]+=alb[0]*0.20f*bb; o[1]+=alb[1]*0.03f*bb; o[2]+=alb[2]*0.01f*bb; }
    if(m->rim>0){ float f=1-limpa(nv,0,1); f=powf(f,q->rimp)*m->rim*(0.45f+0.55f*N[1]*0.5f+0.275f)*ao; for(int k=0;k<3;k++) o[k]+=q->rimc[k]*f*(0.35f+alb[k]); }
    if(m->spec>0){ float hx=V[0]+q->L[0],hy=V[1]+q->L[1],hz=V[2]+q->L[2]; float hl=1/sqrtf(hx*hx+hy*hy+hz*hz+1e-12f); float nh=(N[0]*hx+N[1]*hy+N[2]*hz)*hl; if(nh>0){ float sp=powf(nh,m->specpow)*m->spec*(0.25f+0.75f*sh); for(int k=0;k<3;k++) o[k]+=sp*q->lc[k]*(0.35f+0.65f*alb[k]*2); } }
    if(m->emi>0){ if(m->texemi>=0){ float e[4]; amostra(m->texemi,u,v,lod,e); for(int k=0;k<3;k++)o[k]+=e[k]*m->emi*e[3]; } else for(int k=0;k<3;k++)o[k]+=alb[k]*m->emi; }
  }
  if(q->fogmax>0){ float f=limpa((dist-q->fog0)/(q->fog1-q->fog0),0,1)*q->fogmax; for(int k=0;k<3;k++)o[k]+=(q->fogc[k]-o[k])*f; if(luzdir)for(int k=0;k<3;k++)luzdir[k]*=1-f; }
}

float *IW=0; static float *SX=0,*SY=0; static float *HP=0; static int capV=0; static Tri*TR=0; static int capT=0; static int nTR=0;
static int *BN=0,*BI=0; static int capB=0;

static inline int monta(const Quadro*q,const Mat*M,int a,int b,int c,int mat,int cont,Tri*t,int base){
  // base: 0 = malha normal, nv = casco do contorno
  int A=a+base,B=b+base,C=c+base; if(IW[A]<=0||IW[B]<=0||IW[C]<=0) return 0;
  float x0=SX[A],y0=SY[A],x1=SX[B],y1=SY[B],x2=SX[C],y2=SY[C];
  float ar=(x1-x0)*(y2-y0)-(y1-y0)*(x2-x0); int frente=ar<0; // y para baixo: antihorario no mundo = area negativa
  if(cont){ if(frente) return 0; } else if(!M[mat].dupla&&!frente) return 0;
  if(fabsf(ar)<1e-7f) return 0;
  float mnx=fminf(x0,fminf(x1,x2)),mxx=fmaxf(x0,fmaxf(x1,x2)),mny=fminf(y0,fminf(y1,y2)),mxy=fmaxf(y0,fmaxf(y1,y2));
  if(mxx<0||mxy<0||mnx>=W||mny>=H) return 0;
  int X0=(int)floorf(mnx)-1,X1=(int)ceilf(mxx)+1,Y0=(int)floorf(mny)-1,Y1=(int)ceilf(mxy)+1; if(X0<0)X0=0; if(Y0<0)Y0=0; if(X1>W-1)X1=W-1; if(Y1>H-1)Y1=H-1; if(X0>X1||Y0>Y1)return 0;
  double ia=1.0/ar; double a0=(y1-y2)*ia,b0=(x2-x1)*ia,c0=-(a0*x2+b0*y2); double a1=(y2-y0)*ia,b1=(x0-x2)*ia,c1=-(a1*x2+b1*y2);
  // orientacao: b0 em v0 tem que valer 1
  double chk=a0*x0+b0*y0+c0; if(chk<0){a0=-a0;b0=-b0;c0=-c0;a1=-a1;b1=-b1;c1=-c1;}
  t->a[0]=a0;t->b[0]=b0;t->c[0]=c0;t->a[1]=a1;t->b[1]=b1;t->c[1]=c1;t->a[2]=-a0-a1;t->b[2]=-b0-b1;t->c[2]=1-c0-c1;
  t->za=t->a[0]*IW[A]+t->a[1]*IW[B]+t->a[2]*IW[C]; t->zb=t->b[0]*IW[A]+t->b[1]*IW[B]+t->b[2]*IW[C]; t->zc=t->c[0]*IW[A]+t->c[1]*IW[B]+t->c[2]*IW[C];
  t->v[0]=a;t->v[1]=b;t->v[2]=c;t->mat=mat;t->x0=X0;t->x1=X1;t->y0=Y0;t->y1=Y1;t->cont=cont;t->face=frente; return 1;
}
static inline int faixa(const Tri*t,float py,float ox,int*x0,int*x1){
  float lo=t->x0,hi=t->x1; for(int k=0;k<3;k++){ float a=t->a[k],c=t->b[k]*py+t->c[k]; if(a>1e-12f){float x=-c/a-ox; if(x>lo)lo=x;} else if(a<-1e-12f){float x=-c/a-ox; if(x<hi)hi=x;} else if(c<0) return 0; }
  *x0=(int)ceilf(lo);*x1=(int)floorf(hi); return *x0<=*x1;
}

// modo: 0 = quadro completo sobre vazio; 1 = guarda como fundo; 2 = desenha por cima do fundo guardado
int r_quadro(const Quadro*q,int nv,const float*p,const float*n,const float*uv,const float*ao,int nt,const int32_t*tri,const int32_t*tm,const Mat*M,int modo){
  size_t NP=(size_t)W*H;
  if(nv*2>capV){capV=nv*2+1024; IW=realloc(IW,capV*4);SX=realloc(SX,capV*4);SY=realloc(SY,capV*4);}
  int faz_cont=q->contorno; const float*m=q->vp;
  // largura do contorno por vertice
  static float*LC=0; static int capL=0; if(nv>capL){capL=nv+1024;LC=realloc(LC,capL*4);} memset(LC,0,nv*4);
  if(faz_cont) for(int i=0;i<nt;i++){ float w=M[tm[i]].cont; if(w>0) for(int k=0;k<3;k++){int v=tri[3*i+k]; if(w>LC[v])LC[v]=w;} }
  #pragma omp parallel for schedule(static)
  for(int i=0;i<nv;i++){ for(int h=0;h<=faz_cont;h++){ float x=p[3*i],y=p[3*i+1],z=p[3*i+2]; if(h){ if(LC[i]<=0){IW[nv+i]=0;continue;} float dx=q->cam[0]-x,dy=q->cam[1]-y,dz=q->cam[2]-z; float d=sqrtf(dx*dx+dy*dy+dz*dz); float k=LC[i]*(0.45f+0.55f*limpa(d/4.0f,0.3f,2.5f)); if(DES) k*=DLG; x+=n[3*i]*k;y+=n[3*i+1]*k;z+=n[3*i+2]*k; }
      float cw=m[12]*x+m[13]*y+m[14]*z+m[15]; int o=h?nv+i:i; if(cw<0.05f){IW[o]=0;continue;} float iw=1/cw; float cx=(m[0]*x+m[1]*y+m[2]*z+m[3])*iw,cy=(m[4]*x+m[5]*y+m[6]*z+m[7])*iw;
      SX[o]=(cx*0.5f+0.5f)*W; SY[o]=(0.5f-cy*0.5f)*H; IW[o]=iw; } }
  if(nt*2>capT){capT=nt*2+1024;TR=realloc(TR,(size_t)capT*sizeof(Tri));}
  int nop=0; // opacos primeiro
  for(int i=0;i<nt;i++){ if(M[tm[i]].camada>0) continue; nop+=monta(q,M,tri[3*i],tri[3*i+1],tri[3*i+2],tm[i],0,TR+nop,0); if(faz_cont&&M[tm[i]].cont>0) nop+=monta(q,M,tri[3*i],tri[3*i+1],tri[3*i+2],tm[i],1,TR+nop,nv); }
  int nbl=nop; int maxcam=0; for(int i=0;i<nt;i++) if(M[tm[i]].camada>maxcam)maxcam=M[tm[i]].camada;
  for(int L=1;L<=maxcam;L++) for(int i=0;i<nt;i++) if(M[tm[i]].camada==L) nbl+=monta(q,M,tri[3*i],tri[3*i+1],tri[3*i+2],tm[i],0,TR+nbl,0);
  nTR=nbl;
  // sombra
  if(q->tem_sombra){
    static float*SP=0; static int capS=0; if(nv>capS){capS=nv+1024;SP=realloc(SP,(size_t)capS*12);} const float*s=q->sm;
    #pragma omp parallel for schedule(static)
    for(int i=0;i<nv;i++){ float x=p[3*i],y=p[3*i+1],z=p[3*i+2]; SP[3*i]=s[0]*x+s[1]*y+s[2]*z+s[3];SP[3*i+1]=s[4]*x+s[5]*y+s[6]*z+s[7];SP[3*i+2]=s[8]*x+s[9]*y+s[10]*z+s[11]; }
    int nb=(SM+63)/64;
    #pragma omp parallel for schedule(dynamic,1)
    for(int b=0;b<nb;b++){ int y0=b*64,y1=y0+64>SM?SM:y0+64; for(size_t i=(size_t)y0*SM;i<(size_t)y1*SM;i++)SMZ[i]=-1e9f;
      for(int i=0;i<nt;i++){ if(!M[tm[i]].projeta)continue; const float*A=SP+3*tri[3*i],*B=SP+3*tri[3*i+1],*C=SP+3*tri[3*i+2]; float mn=fminf(A[1],fminf(B[1],C[1])),mx=fmaxf(A[1],fmaxf(B[1],C[1])); if(mx<y0||mn>y1)continue; sombra_tri(A,B,C,y0,y1); } }
  }
  // divide em faixas
  int nB=(H+BANDA-1)/BANDA; BN=realloc(BN,(nB+2)*4*2); int*BC=BN+nB+2; memset(BN,0,(nB+2)*8);
  for(int i=0;i<nTR;i++){ int b0=TR[i].y0/BANDA,b1=TR[i].y1/BANDA; for(int b=b0;b<=b1;b++)BN[b+1]++; }
  for(int b=0;b<nB;b++)BN[b+1]+=BN[b]; if(BN[nB]>capB){capB=BN[nB]+4096;BI=realloc(BI,capB*4);} memcpy(BC,BN,(nB+1)*4);
  for(int i=0;i<nTR;i++){ int b0=TR[i].y0/BANDA,b1=TR[i].y1/BANDA; for(int b=b0;b<=b1;b++)BI[BC[b]++]=i; }
  Ctx cx={p,n,uv,ao,M,q,TR};
  #pragma omp parallel for schedule(dynamic,1)
  for(int b=0;b<nB;b++){
    int by0=b*BANDA,by1=by0+BANDA>H?H:by0+BANDA; size_t i0=(size_t)by0*W,cnt=(size_t)(by1-by0)*W;
    for(int s=0;s<NS;s++){ if(modo==2) memcpy(Z[s]+i0,FZ[s]+i0,cnt*4); else memset(Z[s]+i0,0,cnt*4); for(size_t k=0;k<cnt;k++)ID[s][i0+k]=-1; }
    int e0=BN[b],e1=BN[b+1],e;
    for(e=e0;e<e1;e++){ const Tri*t=TR+BI[e]; const Mat*mt=M+t->mat; if(mt->camada>0)break; int ya=t->y0>by0?t->y0:by0,yb=t->y1<by1-1?t->y1:by1-1; int cut=mt->corte>0&&mt->tex>=0;
      for(int y=ya;y<=yb;y++) for(int s=0;s<NS;s++){ float ox=PS[s][0],py=y+PS[s][1]; int x0,x1; if(!faixa(t,py,ox,&x0,&x1))continue; float*zr=Z[s]+(size_t)y*W; int32_t*ir=ID[s]+(size_t)y*W; float z=t->za*(x0+ox)+t->zb*py+t->zc; int id=BI[e];
          if(!cut){ for(int x=x0;x<=x1;x++,z+=t->za) if(z>zr[x]){zr[x]=z;ir[x]=id;} }
          else for(int x=x0;x<=x1;x++,z+=t->za) if(z>zr[x]){ float px=x+ox; float w0=(t->a[0]*px+t->b[0]*py+t->c[0])*IW[t->v[0]],w1=(t->a[1]*px+t->b[1]*py+t->c[1])*IW[t->v[1]],w2=(t->a[2]*px+t->b[2]*py+t->c[2])*IW[t->v[2]]; float iw=1/(w0+w1+w2);
              float u=(uv[2*t->v[0]]*w0+uv[2*t->v[1]]*w1+uv[2*t->v[2]]*w2)*iw,v=(uv[2*t->v[0]+1]*w0+uv[2*t->v[1]+1]*w1+uv[2*t->v[2]+1]*w2)*iw; const Tex*T=&TX[mt->tex]; float gx=(uv[2*t->v[0]]-uv[2*t->v[1]])*T->w,gy=(uv[2*t->v[0]+1]-uv[2*t->v[1]+1])*T->h; float dx=SX[t->v[0]]-SX[t->v[1]],dy=SY[t->v[0]]-SY[t->v[1]]; float r=sqrtf((gx*gx+gy*gy)/(dx*dx+dy*dy+1e-6f)); int k=r>1?(int)(log2f(r)):0; if(k>T->nl-1)k=T->nl-1; float o[4]; lev(T,k,u,v,o); if(o[3]*mt->cor[3]>=mt->corte){zr[x]=z;ir[x]=id;} } }
    }
    // cor
    float inv=1.f/NS;
    for(int y=by0;y<by1;y++) for(int x=0;x<W;x++){ size_t i=(size_t)y*W+x; int ids[NSMAX],c[NSMAX],k=0; float zm=0; int vaz=0;
        for(int s=0;s<NS;s++){ int id=ID[s][i]; float z=Z[s][i]; if(z>zm)zm=z; if(id<0){vaz++;continue;} int j=0; for(;j<k;j++)if(ids[j]==id){c[j]++;break;} if(j==k){ids[k]=id;c[k++]=1;} }
        float o[4]={0,0,0,0},ld[3]={0,0,0},N[3]={0,0,0}; float best=0; int gr=0;
        for(int j=0;j<k;j++){ float r[4],nn[3],l3[3]; sombreia(&cx,TR+ids[j],x+0.5f,y+0.5f,r,nn,modo==1?l3:0); float w=c[j]*inv; for(int d=0;d<3;d++)o[d]+=r[d]*w; o[3]+=w; if(modo==1)for(int d=0;d<3;d++)ld[d]+=l3[d]*w; if(w>best){best=w;N[0]=nn[0];N[1]=nn[1];N[2]=nn[2];gr=M[TR[ids[j]].mat].pad;} }
        GRP[i]=gr;
        if(modo==2&&vaz){ float w=vaz*inv; for(int d=0;d<3;d++)o[d]+=FCOR[i*4+d]*w; }
        COR[i*4]=o[0];COR[i*4+1]=o[1];COR[i*4+2]=o[2];COR[i*4+3]=o[3]; PROF[i]=zm; NOR[i*3]=N[0];NOR[i*3+1]=N[1];NOR[i*3+2]=N[2];
        if(modo==1){FLUZ[i*4]=ld[0];FLUZ[i*4+1]=ld[1];FLUZ[i*4+2]=ld[2];FLUZ[i*4+3]=0;} }
    // camadas com transparencia
    if(e<e1){ float*tmp=calloc(cnt*4,4); while(e<e1){ int cam=M[TR[BI[e]].mat].camada; int mx0=W,mx1=-1,my0=by1,my1=by0-1;
        for(;e<e1&&M[TR[BI[e]].mat].camada==cam;e++){ const Tri*t=TR+BI[e]; int ya=t->y0>by0?t->y0:by0,yb=t->y1<by1-1?t->y1:by1-1; int atras=M[t->mat].fundo;
          for(int y=ya;y<=yb;y++) for(int x=t->x0;x<=t->x1;x++){ int cv=0; for(int s=0;s<NS;s++){ float px=x+PS[s][0],py=y+PS[s][1]; if(t->a[0]*px+t->b[0]*py+t->c[0]<0||t->a[1]*px+t->b[1]*py+t->c[1]<0||t->a[2]*px+t->b[2]*py+t->c[2]<=0)continue; float z=t->za*px+t->zb*py+t->zc; float zz=Z[s][(size_t)y*W+x]; if(z>=zz*(atras?0.955f:0.9994f))cv++; }
            if(!cv)continue; float r[4],nn[3]; sombreia(&cx,t,x+0.5f,y+0.5f,r,nn,0); float a=r[3]*cv*inv; if(a<=0.002f)continue; float*g=tmp+((size_t)(y-by0)*W+x)*4; g[0]+=r[0]*a;g[1]+=r[1]*a;g[2]+=r[2]*a;g[3]+=a; if(x<mx0)mx0=x; if(x>mx1)mx1=x; if(y<my0)my0=y; if(y>my1)my1=y; } }
        for(int y=my0;y<=my1;y++)for(int x=mx0;x<=mx1;x++){ float*g=tmp+((size_t)(y-by0)*W+x)*4; if(g[3]<=0)continue; float a=g[3]>1?1:g[3],f=a/g[3]; float*d=COR+((size_t)y*W+x)*4; for(int k=0;k<3;k++)d[k]=d[k]*(1-a)+g[k]*f; if(d[3]<a)d[3]=d[3]+(1-d[3])*a; g[0]=g[1]=g[2]=g[3]=0; } }
      free(tmp); }
  }
  if(modo==1){ for(int s=0;s<NS;s++) memcpy(FZ[s],Z[s],NP*4); memcpy(FCOR,COR,NP*16); }
  return nTR;
}

// recebe sombra dos personagens no fundo guardado: FCOR = ambiente, FLUZ = luz direta; escreve em destino (fundo com sombra)
void r_fundo_sombra(const Quadro*q,const float*ivp,const float*amb,const float*luz,float*dest,int npe,const float*pe,float forca){
  #pragma omp parallel for schedule(dynamic,8)
  for(int y=0;y<H;y++) for(int x=0;x<W;x++){ size_t i=(size_t)y*W+x; float iw=FZ[0][i]; const float*a=amb+i*4,*l=luz+i*4; float*d=dest+i*4; float s=1,oc=1;
    if(iw>0&&(l[0]+l[1]+l[2]>1e-5f||npe)){ float w=1/iw; float nx=((x+PS[0][0])/W*2-1)*w,ny=(1-(y+PS[0][1])/H*2)*w; float P[3]; // ivp: 3x4 que leva (nx,ny,w,1) ao mundo
      for(int k=0;k<3;k++)P[k]=ivp[k*4]*nx+ivp[k*4+1]*ny+ivp[k*4+2]*w+ivp[k*4+3];
      if(q->tem_sombra&&l[0]+l[1]+l[2]>1e-5f){ float N[3]={0,1,0}; s=le_sombra(q,P,N,1); s=1-(1-s)*forca; }
      for(int j=0;j<npe;j++){ const float*c=pe+j*5; float dx=P[0]-c[0],dy=(P[1]-c[1]),dz=P[2]-c[2]; float r2=(dx*dx+dz*dz)/(c[3]*c[3])+dy*dy/(c[3]*c[3]); if(r2<6) oc*=1-c[4]*expf(-r2*1.35f); } }
    for(int k=0;k<3;k++) d[k]=(a[k]+l[k]*s)*oc; d[3]=a[3]; }
}

// oclusao de ambiente em tela (metade da resolucao)
void r_ssao(const float*prof,const float*nor,const float*alfa,float*sai,float raio,float fy,float forca){
  int w=W/2,h=H/2; static const float dirs[8][2]={{1,0},{0.7071f,0.7071f},{0,1},{-0.7071f,0.7071f},{-1,0},{-0.7071f,-0.7071f},{0,-1},{0.7071f,-0.7071f}};
  #pragma omp parallel for schedule(dynamic,8)
  for(int y=0;y<h;y++)for(int x=0;x<w;x++){ int X=x*2,Y=y*2; size_t i=(size_t)Y*W+X; float iw=prof[i]; float o=1; if(iw>0&&alfa[i*4+3]>0.5f){ float z=1/iw; float rp=raio*fy*iw; if(rp>90)rp=90; if(rp>1.5f){ float s=0; unsigned hsh=(x*73856093u)^(y*19349663u); float j=((hsh>>8)&255)/255.f; float ca=cosf(j*0.785f),sa=sinf(j*0.785f);
        for(int d=0;d<8;d++){ float dx=dirs[d][0]*ca-dirs[d][1]*sa,dy=dirs[d][0]*sa+dirs[d][1]*ca; float mx=0; for(int k=1;k<=3;k++){ float r=rp*(k-0.5f*j)/3.f; int px=X+(int)(dx*r),py=Y+(int)(dy*r); if(px<0||py<0||px>=W||py>=H)continue; float iz=prof[(size_t)py*W+px]; if(iz<=0)continue; float zz=1/iz; float dz=z-zz; if(dz>0.004f&&dz<raio*2.2f){ float v=dz/raio; v=(v>1?1:v)*(1-dz/(raio*2.2f)); if(v>mx)mx=v; } } s+=mx; }
        o=1-forca*s/8*1.6f; if(o<0)o=0; } } sai[(size_t)y*w+x]=o; }
}

// oclusao de ambiente por vertice, na pose de descanso (raios contra a malha)
typedef struct{float mn[3],mx[3];int l,r,ini,n;} BV; static BV*bv; static int nbv; static int*ord; static const float*gp; static const int32_t*gt; static float*cen;
static int cmpk; static int cmp(const void*a,const void*b){float x=cen[3**(int*)a+cmpk],y=cen[3**(int*)b+cmpk];return x<y?-1:x>y;}
static int faz(int ini,int n){ int me=nbv++; BV*b=bv+me; for(int k=0;k<3;k++){b->mn[k]=1e9f;b->mx[k]=-1e9f;} for(int i=ini;i<ini+n;i++)for(int j=0;j<3;j++){const float*v=gp+3*gt[3*ord[i]+j];for(int k=0;k<3;k++){if(v[k]<b->mn[k])b->mn[k]=v[k];if(v[k]>b->mx[k])b->mx[k]=v[k];}}
  if(n<=6){b->l=-1;b->ini=ini;b->n=n;return me;} int a=0; for(int k=1;k<3;k++)if(b->mx[k]-b->mn[k]>b->mx[a]-b->mn[a])a=k; cmpk=a; qsort(ord+ini,n,4,cmp); int h=n/2; int l=faz(ini,h); int r=faz(ini+h,n-h); bv[me].l=l;bv[me].r=r; return me; }
static int bate(const float*o,const float*d,float tmin,float tmax){ int st[64],sp=0; st[sp++]=0; float id[3]={1/d[0],1/d[1],1/d[2]}; while(sp){ BV*b=bv+st[--sp]; float t0=tmin,t1=tmax; for(int k=0;k<3;k++){float a=(b->mn[k]-o[k])*id[k],c=(b->mx[k]-o[k])*id[k]; if(a>c){float t=a;a=c;c=t;} if(a>t0)t0=a; if(c<t1)t1=c;} if(t0>t1)continue; if(b->l>=0){st[sp++]=b->l;st[sp++]=b->r;continue;}
    for(int i=b->ini;i<b->ini+b->n;i++){ const float*A=gp+3*gt[3*ord[i]],*B=gp+3*gt[3*ord[i]+1],*C=gp+3*gt[3*ord[i]+2]; float e1[3],e2[3],pv[3],tv[3],qv[3]; for(int k=0;k<3;k++){e1[k]=B[k]-A[k];e2[k]=C[k]-A[k];} pv[0]=d[1]*e2[2]-d[2]*e2[1];pv[1]=d[2]*e2[0]-d[0]*e2[2];pv[2]=d[0]*e2[1]-d[1]*e2[0]; float det=e1[0]*pv[0]+e1[1]*pv[1]+e1[2]*pv[2]; if(fabsf(det)<1e-12f)continue; float iv=1/det; for(int k=0;k<3;k++)tv[k]=o[k]-A[k]; float u=(tv[0]*pv[0]+tv[1]*pv[1]+tv[2]*pv[2])*iv; if(u<0||u>1)continue; qv[0]=tv[1]*e1[2]-tv[2]*e1[1];qv[1]=tv[2]*e1[0]-tv[0]*e1[2];qv[2]=tv[0]*e1[1]-tv[1]*e1[0]; float v=(d[0]*qv[0]+d[1]*qv[1]+d[2]*qv[2])*iv; if(v<0||u+v>1)continue; float t=(e2[0]*qv[0]+e2[1]*qv[1]+e2[2]*qv[2])*iv; if(t>tmin&&t<tmax)return 1; } } return 0; }
void ao_vert(int nv,const float*p,const float*n,int nt,const int32_t*tri,int nq,const float*qp,const float*qn,float dist,int raios,float*sai){
  gp=p;gt=tri; bv=malloc((size_t)nt*2*sizeof(BV)+1024); nbv=0; ord=malloc(nt*4); cen=malloc((size_t)nt*12); for(int i=0;i<nt;i++){ord[i]=i;for(int k=0;k<3;k++)cen[3*i+k]=(p[3*tri[3*i]+k]+p[3*tri[3*i+1]+k]+p[3*tri[3*i+2]+k])/3;} faz(0,nt);
  #pragma omp parallel for schedule(dynamic,64)
  for(int i=0;i<nq;i++){ const float*N=qn+3*i; float t[3]={fabsf(N[0])<0.9f?1:0,fabsf(N[0])<0.9f?0:1,0}; float a[3]={N[1]*t[2]-N[2]*t[1],N[2]*t[0]-N[0]*t[2],N[0]*t[1]-N[1]*t[0]}; float l=1/sqrtf(a[0]*a[0]+a[1]*a[1]+a[2]*a[2]+1e-12f); for(int k=0;k<3;k++)a[k]*=l; float b[3]={N[1]*a[2]-N[2]*a[1],N[2]*a[0]-N[0]*a[2],N[0]*a[1]-N[1]*a[0]}; int h=0; float o[3]={qp[3*i]+N[0]*0.004f,qp[3*i+1]+N[1]*0.004f,qp[3*i+2]+N[2]*0.004f};
    for(int r=0;r<raios;r++){ float u=(r+0.5f)/raios,ph=r*2.399963f; float z=sqrtf(1-u*0.96f),s=sqrtf(u*0.96f); float cx=cosf(ph)*s,cy=sinf(ph)*s; float d[3]; for(int k=0;k<3;k++){d[k]=a[k]*cx+b[k]*cy+N[k]*z; if(fabsf(d[k])<1e-7f)d[k]=1e-7f;} h+=bate(o,d,0.002f,dist); } sai[i]=1-(float)h/raios; }
  free(bv);free(ord);free(cen);
}
// linear -> sRGB 8 bits com curva suave nos claros
void r_final(const float*c,int n,float exp,uint8_t*o){ static uint8_t L[4097]; static int f=0; if(!f){for(int i=0;i<=4096;i++){float x=i/4096.f; float y=x<=0.0031308f?12.92f*x:1.055f*powf(x,1/2.4f)-0.055f; L[i]=(uint8_t)(y*255+0.5f);} f=1;}
  #pragma omp parallel for schedule(static)
  for(int i=0;i<n;i++) for(int k=0;k<3;k++){ float x=c[i*4+k]*exp; if(x<0)x=0; if(x>0.72f) x=0.72f+(1-0.72f)*(1-expf(-(x-0.72f)/(1-0.72f))); o[i*3+k]=L[(int)(limpa(x,0,1)*4096)]; } }

// ---- molas (cabelo, barba, saia, capa): cada junta e uma haste presa no pai
// jt: n x 2 int (no, pai) em ordem; ax: n x 3 vetor de descanso ate a ponta (espaco do pai em pose T); par: n x 4 (rigidez, gravidade, arrasto, raio)
// R,T: matrizes globais de todos os nos (9 e 3 floats), escritas para os nos das molas; est: n x 6 estado (atual, anterior)
static inline void m3v(const float*m,const float*v,float*o){ o[0]=m[0]*v[0]+m[1]*v[1]+m[2]*v[2]; o[1]=m[3]*v[0]+m[4]*v[1]+m[5]*v[2]; o[2]=m[6]*v[0]+m[7]*v[1]+m[8]*v[2]; }
void molas(int n,const int32_t*jt,const float*des,const float*ax,const float*par,float*R,float*T,float*est,int nc,const int32_t*cno,const float*cof,int ini,int sub,const float*vento,const int32_t*grupo){
  // des: n x 3 deslocamento de descanso da junta em relacao ao pai
  for(int i=0;i<n;i++){ int no=jt[2*i],pai=jt[2*i+1]; const float*Rp=R+9*pai; float h[3],d[3]; m3v(Rp,des+3*i,h); for(int k=0;k<3;k++)h[k]+=T[3*pai+k]; m3v(Rp,ax+3*i,d); float L=sqrtf(d[0]*d[0]+d[1]*d[1]+d[2]*d[2])+1e-9f; float*c=est+6*i,*p=c+3; const float*q=par+4*i;
    if(ini){ for(int k=0;k<3;k++){c[k]=h[k]+d[k];p[k]=c[k];} }
    else { float u[3]={d[0]/L,d[1]/L,d[2]/L}; float nx[3]; for(int k=0;k<3;k++) nx[k]=c[k]+(c[k]-p[k])*(1-q[2])+u[k]*q[0]*L+(vento?vento[k]*L:0); nx[1]-=q[1]*L;
      for(int it=0;it<2;it++){ float e[3]={nx[0]-h[0],nx[1]-h[1],nx[2]-h[2]}; float l=sqrtf(e[0]*e[0]+e[1]*e[1]+e[2]*e[2])+1e-9f; for(int k=0;k<3;k++)nx[k]=h[k]+e[k]/l*L;
        for(int j=0;j<nc;j++){ if(!((grupo[i]>>cno[4*j+3])&1))continue; const float*o=cof+7*j; float a[3],b[3]; const float*Rc=R+9*cno[4*j]; m3v(Rc,o,a); for(int k=0;k<3;k++)a[k]+=T[3*cno[4*j]+k]; const float*Rd=R+9*cno[4*j+1]; m3v(Rd,o+3,b); for(int k=0;k<3;k++)b[k]+=T[3*cno[4*j+1]+k];
          float ab[3]={b[0]-a[0],b[1]-a[1],b[2]-a[2]}; float t=((nx[0]-a[0])*ab[0]+(nx[1]-a[1])*ab[1]+(nx[2]-a[2])*ab[2])/(ab[0]*ab[0]+ab[1]*ab[1]+ab[2]*ab[2]+1e-12f); t=limpa(t,0,1); float s[3]={a[0]+ab[0]*t,a[1]+ab[1]*t,a[2]+ab[2]*t}; float g[3]={nx[0]-s[0],nx[1]-s[1],nx[2]-s[2]}; float dd=sqrtf(g[0]*g[0]+g[1]*g[1]+g[2]*g[2])+1e-9f,r=o[6]+q[3]; if(dd<r){ for(int k=0;k<3;k++)nx[k]=s[k]+g[k]/dd*r; } } }
      { float e[3]={nx[0]-h[0],nx[1]-h[1],nx[2]-h[2]}; float l=sqrtf(e[0]*e[0]+e[1]*e[1]+e[2]*e[2])+1e-9f; for(int k=0;k<3;k++)nx[k]=h[k]+e[k]/l*L; }
      for(int k=0;k<3;k++){p[k]=c[k];c[k]=nx[k];} }
    // rotacao do no: gira o descanso do pai ate a haste
    float a[3]={d[0]/L,d[1]/L,d[2]/L},b[3]={(c[0]-h[0])/L,(c[1]-h[1])/L,(c[2]-h[2])/L}; float v[3]={a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0]}; float co=a[0]*b[0]+a[1]*b[1]+a[2]*b[2]; float k=1/(1+co+1e-6f);
    float Q[9]={co+v[0]*v[0]*k,v[0]*v[1]*k-v[2],v[0]*v[2]*k+v[1],v[1]*v[0]*k+v[2],co+v[1]*v[1]*k,v[1]*v[2]*k-v[0],v[2]*v[0]*k-v[1],v[2]*v[1]*k+v[0],co+v[2]*v[2]*k}; float*Rn=R+9*no; float tmp[9]; for(int r=0;r<3;r++)for(int s=0;s<3;s++)tmp[r*3+s]=Q[r*3]*Rp[s]+Q[r*3+1]*Rp[3+s]+Q[r*3+2]*Rp[6+s]; memcpy(Rn,tmp,36); for(int s=0;s<3;s++)T[3*no+s]=h[s]; }
}

// junta tudo: oclusao, foco, brilho, vinheta, curva e sRGB
static inline void bil(const float*a,int w,int h,int c,float x,float y,float*o){ x=limpa(x,0,w-1.001f);y=limpa(y,0,h-1.001f); int ix=(int)x,iy=(int)y; float fx=x-ix,fy=y-iy; const float*p=a+((size_t)iy*w+ix)*c,*q=p+(size_t)w*c; for(int k=0;k<c;k++) o[k]=(p[k]*(1-fx)+p[c+k]*fx)*(1-fy)+(q[k]*(1-fx)+q[c+k]*fx)*fy; }
void r_compoe(const float*ao,const float*b1,const float*b2,const float*bl,float z0,float z1,float dof,float fbl,float vin,float exp,const float*tinta,float sat,uint8_t*o){
  static uint8_t LU[4097]; static int f=0; if(!f){for(int i=0;i<=4096;i++){float x=i/4096.f; float y=x<=0.0031308f?12.92f*x:1.055f*powf(x,1/2.4f)-0.055f; LU[i]=(uint8_t)(y*255+0.5f);} f=1;}
  int w2=W/2,h2=H/2,w4=W/4,h4=H/4;
  #pragma omp parallel for schedule(dynamic,8)
  for(int y=0;y<H;y++) for(int x=0;x<W;x++){ size_t i=(size_t)y*W+x; float c[3]={COR[i*4],COR[i*4+1],COR[i*4+2]}; float a=1; if(ao) bil(ao,w2,h2,1,(x+.5f)*.5f-.5f,(y+.5f)*.5f-.5f,&a); for(int k=0;k<3;k++) c[k]*=a;
    if(dof>0){ float iw=PROF[i]; float z=iw>0?1/iw:1e3f; float k=limpa((z-z0)/(z1-z0),0,1); k=k*k*(3-2*k)*dof; if(k>0.004f){ float p[3],q[3]; bil(b1,w2,h2,3,(x+.5f)*.5f-.5f,(y+.5f)*.5f-.5f,p); float t=k*2>1?1:k*2; for(int j=0;j<3;j++) c[j]+=(p[j]-c[j])*t; if(k>.5f){ bil(b2,w4,h4,3,(x+.5f)*.25f-.5f,(y+.5f)*.25f-.5f,q); t=k*2-1; for(int j=0;j<3;j++) c[j]+=(q[j]-c[j])*t; } } }
    if(fbl>0){ float q[3]; bil(bl,w4,h4,3,(x+.5f)*.25f-.5f,(y+.5f)*.25f-.5f,q); for(int j=0;j<3;j++) c[j]+=q[j]*fbl; }
    float dx=(x-W*.5f)/(W*.5f),dy=(y-H*.5f)/(H*.5f); float v=1-vin*limpa((dx*dx+dy*dy-.35f)/1.65f,0,1); float g=(c[0]*.3f+c[1]*.59f+c[2]*.11f);
    for(int k=0;k<3;k++){ float s=(g+(c[k]-g)*sat)*exp*v*tinta[k]; if(s<0)s=0; if(s>.72f)s=.72f+.28f*(1-expf(-(s-.72f)/.28f)); o[i*3+k]=LU[(int)(limpa(s,0,1)*4096)]; } }
}

// ---- modo desenho: risco nas quinas e nas sobreposicoes (nanquim), com forca e grossura diferentes para personagem e fundo
void r_tinta(float fp,float ff,float rp,float rf){
  size_t n=(size_t)W*H; static float*E=0; static size_t cE=0; if(n>cE){free(E);E=malloc(n*4);cE=n;}
  #pragma omp parallel for schedule(dynamic,16)
  for(int y=0;y<H;y++)for(int x=0;x<W;x++){ size_t i=(size_t)y*W+x; E[i]=0; float iw=PROF[i]; if(iw<=0)continue; int g=GRP[i]; float f=g==1?fp:ff; if(f<=0)continue; float z=1/iw; int r=(int)((g==1?rp:rf)*H/1080.f+0.5f); if(r<1)r=1; const float*N=NOR+3*i; float en=0,ed=0; static const int D[4][2]={{1,0},{0,1},{1,1},{1,-1}};
    for(int k=0;k<4;k++){ int dx=D[k][0]*r,dy=D[k][1]*r; if(k>1){dx=(dx*3+(dx>0?2:-2))/4;dy=(dy*3+(dy>0?2:-2))/4;} int x0=x-dx,y0=y-dy,x1=x+dx,y1=y+dy; if(x0<0||y0<0||x1<0||y1<0||x0>=W||x1>=W||y0>=H||y1>=H)continue; size_t a=(size_t)y0*W+x0,b=(size_t)y1*W+x1; float za=PROF[a]>0?1/PROF[a]:1e3f,zb=PROF[b]>0?1/PROF[b]:1e3f; float d2=za+zb-2*z; float th=(g==1?0.0068f:0.016f)*z; float v=limpa((d2-th)/(th*0.8f),0,1); if(v>ed)ed=v;
      if(fabsf(za-z)<th*2.2f&&fabsf(zb-z)<th*2.2f&&GRP[a]==g&&GRP[b]==g){ const float*A=NOR+3*a,*B=NOR+3*b; float dt=A[0]*B[0]+A[1]*B[1]+A[2]*B[2]; float w=limpa(((g==1?0.45f:0.55f)-dt)/0.35f,0,1); if(w>en)en=w; } }
    (void)N; float longe=g==1?1:limpa(1.35f-(z-3.f)/14.f,0.25f,1); float e=(ed>en*0.8f?ed:en*0.8f)*f*longe; E[i]=e>1?1:e; }
  // suaviza de leve (serrilhado) e aplica: tinta = cor do lugar bem escurecida
  #pragma omp parallel for schedule(dynamic,16)
  for(int y=1;y<H-1;y++)for(int x=1;x<W-1;x++){ size_t i=(size_t)y*W+x; float e=(E[i]*4+(E[i-1]+E[i+1]+E[i-W]+E[i+W])*2+(E[i-W-1]+E[i-W+1]+E[i+W-1]+E[i+W+1]))/16.f; if(e<=0.004f)continue; e=e*1.35f; if(e>1)e=1; float*c=COR+4*i; for(int k=0;k<3;k++){ float t=c[k]*0.06f+(k==1?0.006f:0.011f); c[k]+=(t-c[k])*e; } }
}
// fundo com cara de pintado: filtro de Kuwahara (4 janelas) so no cenario, em meia resolucao
void r_pintura(int R,float forca){
  int w=W/2,h=H/2; int sw=w+1; size_t ns=(size_t)sw*(h+1); static double*S=0; static size_t cS=0; if(ns*5>cS){free(S);S=malloc(ns*5*8);cS=ns*5;} static float*O=0; static size_t cO=0; if((size_t)w*h*3>cO){free(O);O=malloc((size_t)w*h*12);cO=(size_t)w*h*3;}
  static float*Q=0; static size_t cQ=0; if((size_t)w*h*5>cQ){free(Q);Q=malloc((size_t)w*h*20);cQ=(size_t)w*h*5;}
  #pragma omp parallel for schedule(static)
  for(int y=0;y<h;y++)for(int x=0;x<w;x++){ float*q=Q+((size_t)y*w+x)*5; float c[3]={0,0,0};float m=0; for(int j=0;j<2;j++)for(int k=0;k<2;k++){ size_t i=(size_t)(y*2+j)*W+x*2+k; if(GRP[i]!=0)continue; for(int d=0;d<3;d++)c[d]+=sqrtf(COR[i*4+d]>0?COR[i*4+d]:0); m+=1; } if(m>0){ for(int d=0;d<3;d++)c[d]/=m; m=1; } q[0]=c[0];q[1]=c[1];q[2]=c[2]; float l=c[0]*.3f+c[1]*.59f+c[2]*.11f; q[3]=l*l; q[4]=m; }
  memset(S,0,(size_t)sw*40); for(int y=0;y<h;y++){ double a[5]={0,0,0,0,0}; double*r=S+(size_t)(y+1)*sw*5,*u=S+(size_t)y*sw*5; for(int d=0;d<5;d++)r[d]=0; const float*q=Q+(size_t)y*w*5; for(int x=0;x<w;x++){ for(int d=0;d<5;d++){ a[d]+=q[x*5+d]; r[(x+1)*5+d]=u[(x+1)*5+d]+a[d]; } } }
  #pragma omp parallel for schedule(dynamic,8)
  for(int y=0;y<h;y++)for(int x=0;x<w;x++){ float bv=1e9f,bc[3]={0,0,0}; float*o=O+((size_t)y*w+x)*3; for(int k=0;k<4;k++){ int x0=x-(k&1?0:R),x1=x+(k&1?R:0)+1,y0=y-(k&2?0:R),y1=y+(k&2?R:0)+1; if(x0<0)x0=0;if(y0<0)y0=0;if(x1>w)x1=w;if(y1>h)y1=h; const double*A=S+((size_t)y0*sw+x0)*5,*B=S+((size_t)y0*sw+x1)*5,*C=S+((size_t)y1*sw+x0)*5,*D=S+((size_t)y1*sw+x1)*5; double m=D[4]-B[4]-C[4]+A[4]; if(m<1)continue; float c[3]; for(int d=0;d<3;d++)c[d]=(D[d]-B[d]-C[d]+A[d])/m; float l=c[0]*.3f+c[1]*.59f+c[2]*.11f; float v=(D[3]-B[3]-C[3]+A[3])/m-l*l; v=v+0.00001f; if(v<bv){bv=v;bc[0]=c[0];bc[1]=c[1];bc[2]=c[2];} } for(int d=0;d<3;d++)o[d]=bv<1e8f?bc[d]:Q[((size_t)y*w+x)*5+d]; }
  #pragma omp parallel for schedule(dynamic,8)
  for(int y=0;y<H;y++)for(int x=0;x<W;x++){ size_t i=(size_t)y*W+x; if(GRP[i]!=0)continue; float fx=(x+.5f)*.5f-.5f,fy=(y+.5f)*.5f-.5f; if(fx<0)fx=0;if(fy<0)fy=0; int ix=(int)fx,iy=(int)fy; if(ix>w-2)ix=w-2;if(iy>h-2)iy=h-2; fx-=ix;fy-=iy; if(fx>1)fx=1;if(fy>1)fy=1; const float*p=O+((size_t)iy*w+ix)*3,*q=p+w*3; for(int d=0;d<3;d++){ float v=(p[d]*(1-fx)+p[3+d]*fx)*(1-fy)+(q[d]*(1-fx)+q[3+d]*fx)*fy; v=v*v; COR[i*4+d]+=(v-COR[i*4+d])*forca; } }
}
