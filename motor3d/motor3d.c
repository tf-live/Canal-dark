// Motor 3D do Infinito_X: malha com esqueleto, luz suave de desenho, sombra, contorno e MSAA. So CPU.
#include <stdint.h>
#include <stdlib.h>
#include <stdio.h>
#include <string.h>
#include <math.h>
#include <omp.h>
#if defined(__AVX512F__)&&defined(__AVX512VL__)&&defined(__AVX512DQ__)&&defined(__AVX512BW__)
#include <immintrin.h>
#define LARGO 1
#endif
#define NSMAX 8
#define MAXLEV 13
#define BANDA 24
typedef struct{int w,h,nl;uint8_t*l[MAXLEV];int lw[MAXLEV],lh[MAXLEV]; int32_t tw[16],th[16],of[16];} Tex;
static Tex TX[1024]; static int nTX=0;
static float LIN[256]; static int pronto=0;
static void inicia(void){ if(pronto) return; for(int i=0;i<256;i++){float c=i/255.f; LIN[i]=c*(0.06372034f+c*(0.19666384f+c*(2.09285628f+c*(-3.27742761f+c*(2.96600752f+c*-1.04444288f)))));} pronto=1; }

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
static int DES=0,LARG=1,JUNTA=1; void r_junta(int j){JUNTA=j;} static float DLG=1; void r_largo(int l){LARG=l;} static uint8_t*GRP=0; // modo desenho (anime), espessura do traco, grupo do pixel (0 cenario, 1 personagem, 2 efeito)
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
  if(!t->l[1]){ size_t of=(size_t)t->lw[0]*t->lh[0]; int w=t->lw[0],h=t->lh[0]; t->of[0]=0; for(int j=1;j<MAXLEV&&(w>1||h>1);j++){ w=w>1?w/2:1; h=h>1?h/2:1; t->of[j]=(int32_t)of; t->l[j]=t->l[0]+of*4; of+=(size_t)w*h; } }
  int k=0; while((t->lw[k]>1||t->lh[k]>1)&&k+1<MAXLEV){
    int w=t->lw[k],h=t->lh[k],w2=w>1?w/2:1,h2=h>1?h/2:1; uint8_t*s=t->l[k]; uint8_t*d=t->l[k+1];
    t->lw[k+1]=w2;t->lh[k+1]=h2;
    #pragma omp parallel for schedule(static) if(h2>128)
    for(int y=0;y<h2;y++)for(int x=0;x<w2;x++){
      int x0=x*w/w2,x1=x0+1<w?x0+1:x0,y0=y*h/h2,y1=y0+1<h?y0+1:y0;
      const uint8_t*p[4]={s+((size_t)y0*w+x0)*4,s+((size_t)y0*w+x1)*4,s+((size_t)y1*w+x0)*4,s+((size_t)y1*w+x1)*4};
      int a=p[0][3]+p[1][3]+p[2][3]+p[3][3]; uint8_t*o=d+((size_t)y*w2+x)*4;
      for(int c=0;c<3;c++){ if(a>0){int v=0;for(int i=0;i<4;i++)v+=p[i][c]*p[i][3]; o[c]=(v+a/2)/a;} else o[c]=(p[0][c]+p[1][c]+p[2][c]+p[3][c]+2)/4; }
      o[3]=(a+2)/4; }
    k++; }
  t->nl=k+1; for(int j=0;j<16;j++){int q=j<t->nl?j:t->nl-1; t->tw[j]=t->lw[q];t->th[j]=t->lh[q];if(j>=t->nl)t->of[j]=t->of[q];}
}
int tex_add(const uint8_t*rgba,int w,int h){ inicia(); Tex*t=&TX[nTX]; memset(t,0,sizeof*t); t->w=w;t->h=h;t->lw[0]=w;t->lh[0]=h;size_t tot=0; for(int a=w,b=h,j=0;j<MAXLEV;j++){tot+=(size_t)a*b; if(a==1&&b==1)break; a=a>1?a/2:1; b=b>1?b/2:1;} t->l[0]=aligned_alloc(64,(tot*4+64+63)&~63ul); memcpy(t->l[0],rgba,(size_t)w*h*4); mip(t); return nTX++; }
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
  int k=(int)lod; float f=lod-k; if(DES){ f=(f-0.2f)*(1/0.6f); if(f<=0){lev(t,k,u,v,o);return;} if(f>=1){lev(t,k+1,u,v,o);return;} } float a[4],b[4]; lev(t,k,u,v,a); lev(t,k+1,u,v,b); for(int c=0;c<4;c++)o[c]=a[c]+(b[c]-a[c])*f;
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
  if(y0>y1)return; const float A2=-A0-A1; const float aa[3]={A0,A1,A2}; float ra[3]; for(int k=0;k<3;k++)ra[k]=fabsf(aa[k])>1e-12f?-1.f/aa[k]:0;
  for(int y=y0;y<=y1;y++){ float py=y+0.5f; float lo=0,hi=SM-1;
    float C0=B0*(py-c[1])-A0*c[0],C1=B1*(py-c[1])-A1*c[0]; float C2=1-C0-C1;
    float cc[3]={C0,C1,C2}; int ok=1;
    for(int k=0;k<3;k++){ if(aa[k]>1e-12f){float x=cc[k]*ra[k]-0.5f; if(x>lo)lo=x;} else if(aa[k]<-1e-12f){float x=cc[k]*ra[k]-0.5f; if(x<hi)hi=x;} else if(cc[k]<0){ok=0;break;} }
    if(!ok)continue; int x0=(int)ceilf(lo),x1=(int)floorf(hi); if(x0<0)x0=0; if(x1>SM-1)x1=SM-1;
    float dz=A0*a[2]+A1*b[2]+A2*c[2],z=(C0*a[2]+C1*b[2]+C2*c[2])+dz*(x0+0.5f); float*row=SMZ+(size_t)y*SM;
#ifdef LARGO
    if(x0>x1)continue; { __m512 vz=_mm512_fmadd_ps(_mm512_set1_ps(dz),_mm512_setr_ps(0,1,2,3,4,5,6,7,8,9,10,11,12,13,14,15),_mm512_set1_ps(z)),d16=_mm512_set1_ps(dz*16); for(int x=x0;x<=x1;x+=16){ int r=x1-x+1; __mmask16 k=r>=16?(__mmask16)0xffff:(__mmask16)((1u<<r)-1); _mm512_mask_storeu_ps(row+x,k,_mm512_max_ps(vz,_mm512_maskz_loadu_ps(k,row+x))); vz=_mm512_add_ps(vz,d16); } }
#else
    for(int x=x0;x<=x1;x++,z+=dz) if(z>row[x]) row[x]=z;
#endif
  }
}
static inline float le_sombra(const Quadro*q,const float P[3],const float N[3],float ndl){
  float k=q->smbias*(1.f+2.0f*(1-limpa(ndl,0,1))); float p0=P[0]+N[0]*k,p1=P[1]+N[1]*k,p2=P[2]+N[2]*k;
  const float*m=q->sm; float x=m[0]*p0+m[1]*p1+m[2]*p2+m[3],y=m[4]*p0+m[5]*p1+m[6]*p2+m[7],z=m[8]*p0+m[9]*p1+m[10]*p2+m[11];
  if(x<3||y<3||x>SM-4||y>SM-4) return 1; z+=q->smbias*0.35f; float r=q->smraio; float s=0; 
  static const float off[12][2]={{-0.326f,-0.406f},{-0.840f,-0.074f},{-0.696f,0.457f},{-0.203f,0.621f},{0.962f,-0.195f},{0.473f,-0.480f},{0.519f,0.767f},{0.185f,-0.893f},{0.507f,0.064f},{0.896f,0.412f},{-0.322f,-0.933f},{-0.792f,-0.598f}};
  if(DES){ static const int pt[4]={4,10,1,6}; int a=0; for(int j=0;j<4;j++){ int i=pt[j]; int ix=(int)(x+off[i][0]*r*1.25f),iy=(int)(y+off[i][1]*r*1.25f); if(ix<0)ix=0; if(iy<0)iy=0; if(ix>SM-1)ix=SM-1; if(iy>SM-1)iy=SM-1; a+=SMZ[(size_t)iy*SM+ix]<=z; } if(a==0||a==4) return a*0.25f; }
  for(int i=0;i<12;i++){ int ix=(int)(x+off[i][0]*r),iy=(int)(y+off[i][1]*r); if(ix<0)ix=0; if(iy<0)iy=0; if(ix>SM-1)ix=SM-1; if(iy>SM-1)iy=SM-1; s+=SMZ[(size_t)iy*SM+ix]<=z; }
  return s/12;
}

#ifdef LARGO
#define PASSO16 _mm512_setr_ps(0,1,2,3,4,5,6,7,8,9,10,11,12,13,14,15)
#endif
static inline void linha_z(float*zr,int32_t*ir,int n,float z,float dz,int id){
#ifdef LARGO
  if(n>3){ __m512 vz=_mm512_fmadd_ps(_mm512_set1_ps(dz),PASSO16,_mm512_set1_ps(z)),d16=_mm512_set1_ps(dz*16); __m512i vi=_mm512_set1_epi32(id);
    for(int i=0;i<n;i+=16){ int r=n-i; __mmask16 k=r>=16?(__mmask16)0xffff:(__mmask16)((1u<<r)-1); __m512 o=_mm512_maskz_loadu_ps(k,zr+i); __mmask16 g=_mm512_mask_cmp_ps_mask(k,vz,o,_CMP_GT_OQ); if(g){_mm512_mask_storeu_ps(zr+i,g,vz);_mm512_mask_storeu_epi32(ir+i,g,vi);} vz=_mm512_add_ps(vz,d16); } return; }
#endif
  for(int i=0;i<n;i++,z+=dz) if(z>zr[i]){zr[i]=z;ir[i]=id;}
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
    if(m->spec>0){ float hx=V[0]+q->L[0],hy=V[1]+q->L[1],hz=V[2]+q->L[2]; float hl=1/sqrtf(hx*hx+hy*hy+hz*hz+1e-12f); float nh=(N[0]*hx+N[1]*hy+N[2]*hz)*hl; if(nh>0.7f){ float sp=suave(0.50f,0.56f,powf(nh,m->specpow))*(m->spec>1?0.75f:m->spec*0.75f)*t1; for(int k=0;k<3;k++) o[k]+=sp*(0.12f+0.80f*alb[k]); } }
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


#ifdef LARGO
typedef __m512 V; typedef __m512i VI; typedef __mmask16 MK;
static inline V vlim(V x,V a,V b){return _mm512_min_ps(_mm512_max_ps(x,a),b);}
static inline V vsua(float a,float b,V x){ V t=vlim((x-a)*(1.f/(b-a)),_mm512_setzero_ps(),_mm512_set1_ps(1)); return t*t*(3.f-2.f*t); }
static inline V vlog2(V x){ V e=_mm512_getexp_ps(x),m=_mm512_getmant_ps(x,_MM_MANT_NORM_1_2,_MM_MANT_SIGN_zero); return e+(-2.78684575f+m*(5.04697861f+m*(-3.49261960f+m*(1.59397599f+m*(-0.40488876f+m*0.04343132f))))); }
static inline V vexp2(V x){ V i=_mm512_floor_ps(x),f=x-i; return _mm512_scalef_ps(1.00000727f+f*(0.69293141f+f*(0.24170999f+f*(0.05166703f+f*0.01367656f))),i); }
static inline V vlin(V c){ return c*(0.06372034f+c*(0.19666384f+c*(2.09285628f+c*(-3.27742761f+c*(2.96600752f+c*-1.04444288f))))); }
static inline V canal(VI p,int d){ return _mm512_cvtepi32_ps(_mm512_and_si512(_mm512_srli_epi32(p,d),_mm512_set1_epi32(255)))*(1/255.f); }
static inline void vlev(const Tex*t,VI k,V u,V v,V o[4]){
  VI tw=_mm512_permutexvar_epi32(k,_mm512_loadu_si512(t->tw)),th=_mm512_permutexvar_epi32(k,_mm512_loadu_si512(t->th)),of=_mm512_permutexvar_epi32(k,_mm512_loadu_si512(t->of)); V fw=_mm512_cvtepi32_ps(tw),fh=_mm512_cvtepi32_ps(th);
  V fx=u*fw-0.5f,fy=v*fh-0.5f; V lx=_mm512_floor_ps(fx),ly=_mm512_floor_ps(fy); V ax=fx-lx,ay=fy-ly; VI um=_mm512_set1_epi32(1),ze=_mm512_setzero_si512();
  VI x0=_mm512_cvtps_epi32(lx-fw*_mm512_floor_ps(lx/fw)),y0=_mm512_cvtps_epi32(ly-fh*_mm512_floor_ps(ly/fh)); x0=_mm512_mask_mov_epi32(x0,_mm512_cmpge_epi32_mask(x0,tw)|_mm512_cmplt_epi32_mask(x0,ze),ze); y0=_mm512_mask_mov_epi32(y0,_mm512_cmpge_epi32_mask(y0,th)|_mm512_cmplt_epi32_mask(y0,ze),ze);
  VI x1=_mm512_add_epi32(x0,um),y1=_mm512_add_epi32(y0,um); x1=_mm512_mask_mov_epi32(x1,_mm512_cmpge_epi32_mask(x1,tw),ze); y1=_mm512_mask_mov_epi32(y1,_mm512_cmpge_epi32_mask(y1,th),ze);
  VI r0=_mm512_add_epi32(of,_mm512_mullo_epi32(y0,tw)),r1=_mm512_add_epi32(of,_mm512_mullo_epi32(y1,tw)); const int*b=(const int*)t->l[0]; VI p[4]={_mm512_i32gather_epi32(_mm512_add_epi32(r0,x0),b,4),_mm512_i32gather_epi32(_mm512_add_epi32(r0,x1),b,4),_mm512_i32gather_epi32(_mm512_add_epi32(r1,x0),b,4),_mm512_i32gather_epi32(_mm512_add_epi32(r1,x1),b,4)};
  V w[4]={(1.f-ax)*(1.f-ay),ax*(1.f-ay),(1.f-ax)*ay,ax*ay}; for(int c=0;c<4;c++)o[c]=_mm512_setzero_ps(); for(int j=0;j<4;j++){ for(int c=0;c<3;c++)o[c]+=vlin(canal(p[j],8*c))*w[j]; o[3]+=canal(p[j],24)*w[j]; }
}
static inline V vsombra(const Quadro*q,const V P[3],const V N[3],V ndl,MK pede){
  V um=_mm512_set1_ps(1),ze=_mm512_setzero_ps(); V k=q->smbias*(1.f+2.0f*(1.f-vlim(ndl,ze,um))); V p0=P[0]+N[0]*k,p1=P[1]+N[1]*k,p2=P[2]+N[2]*k; const float*m=q->sm;
  V x=m[0]*p0+m[1]*p1+m[2]*p2+m[3],y=m[4]*p0+m[5]*p1+m[6]*p2+m[7],z=m[8]*p0+m[9]*p1+m[10]*p2+m[11]; float li=SM-4; MK d=_mm512_mask_cmp_ps_mask(pede,x,_mm512_set1_ps(3),_CMP_GE_OQ); d=_mm512_mask_cmp_ps_mask(d,y,_mm512_set1_ps(3),_CMP_GE_OQ); d=_mm512_mask_cmp_ps_mask(d,x,_mm512_set1_ps(li),_CMP_LE_OQ); d=_mm512_mask_cmp_ps_mask(d,y,_mm512_set1_ps(li),_CMP_LE_OQ); if(!d)return um;
  z=z+q->smbias*0.35f; float r=q->smraio; VI mx=_mm512_set1_epi32(SM-1),zi=_mm512_setzero_si512(),sm=_mm512_set1_epi32(SM); V s=ze;
  static const float off[12][2]={{-0.326f,-0.406f},{-0.840f,-0.074f},{-0.696f,0.457f},{-0.203f,0.621f},{0.962f,-0.195f},{0.473f,-0.480f},{0.519f,0.767f},{0.185f,-0.893f},{0.507f,0.064f},{0.896f,0.412f},{-0.322f,-0.933f},{-0.792f,-0.598f}}; static const int pt[4]={4,10,1,6};
  for(int j=0;j<4;j++){ int i=pt[j]; VI ix=_mm512_min_epi32(_mm512_max_epi32(_mm512_cvttps_epi32(x+off[i][0]*r*1.25f),zi),mx),iy=_mm512_min_epi32(_mm512_max_epi32(_mm512_cvttps_epi32(y+off[i][1]*r*1.25f),zi),mx); V h=_mm512_mask_i32gather_ps(ze,d,_mm512_add_epi32(_mm512_mullo_epi32(iy,sm),ix),SMZ,4); s=_mm512_mask_add_ps(s,_mm512_mask_cmp_ps_mask(d,h,z,_CMP_LE_OQ),s,um); }
  V o=_mm512_mask_mov_ps(um,d,s*0.25f); MK a=_mm512_mask_cmp_ps_mask(d,s,ze,_CMP_GT_OQ); a=_mm512_mask_cmp_ps_mask(a,s,_mm512_set1_ps(4),_CMP_LT_OQ); if(!a)return o; s=ze;
  for(int i=0;i<12;i++){ VI ix=_mm512_min_epi32(_mm512_max_epi32(_mm512_cvttps_epi32(x+off[i][0]*r),zi),mx),iy=_mm512_min_epi32(_mm512_max_epi32(_mm512_cvttps_epi32(y+off[i][1]*r),zi),mx); V h=_mm512_mask_i32gather_ps(ze,a,_mm512_add_epi32(_mm512_mullo_epi32(iy,sm),ix),SMZ,4); s=_mm512_mask_add_ps(s,_mm512_mask_cmp_ps_mask(a,h,z,_CMP_LE_OQ),s,um); }
  return _mm512_mask_mov_ps(o,a,s*(1/12.f));
}
extern float *IW;
// pinta n pixels seguidos do mesmo triangulo. Devolve 0 se o material precisa do caminho comum
static int corrida(const Ctx*c,const Tri*t,int y,int x0,int n){
  const Quadro*q=c->q; const Mat*m=&c->m[t->mat]; if(t->cont||q->fogmax>0||(m->emi>0&&m->texemi>=0)||(m->tex<0&&m->texemi>=0)) return 0;
  const int A=t->v[0],B=t->v[1],C=t->v[2]; const float i0=IW[A],i1=IW[B],i2=IW[C],py=y+0.5f; const float*pa=c->p+3*A,*pb=c->p+3*B,*pc=c->p+3*C,*na=c->n+3*A,*nb=c->n+3*B,*nc=c->n+3*C,*ua=c->uv+2*A,*ub=c->uv+2*B,*uc=c->uv+2*C;
  const float d0=t->b[0]*py+t->c[0],d1=t->b[1]*py+t->c[1],d2=t->b[2]*py+t->c[2]; const float sg=(!t->face&&m->dupla)?-1.f:1.f; V um=_mm512_set1_ps(1),ze=_mm512_setzero_ps(); const Tex*T=m->tex>=0?&TX[m->tex]:0; float g0=0,g1=0,g2=0,h0=0,h1=0,h2=0;
  g0=t->a[0]*i0;g1=t->a[1]*i1;g2=t->a[2]*i2;h0=t->b[0]*i0;h1=t->b[1]*i1;h2=t->b[2]*i2; const float gw=g0+g1+g2,hw=h0+h1+h2,gu=ua[0]*g0+ub[0]*g1+uc[0]*g2,gv=ua[1]*g0+ub[1]*g1+uc[1]*g2,hu=ua[0]*h0+ub[0]*h1+uc[0]*h2,hv=ua[1]*h0+ub[1]*h1+uc[1]*h2;
  size_t base=(size_t)y*W+x0; const int grp=m->pad;
  for(int i=0;i<n;i+=16){ int r=n-i; MK mk=r>=16?(MK)0xffff:(MK)((1u<<r)-1); V px=PASSO16+(x0+i+0.5f);
    V b0=_mm512_max_ps(t->a[0]*px+d0,ze),b1=_mm512_max_ps(t->a[1]*px+d1,ze),b2=_mm512_max_ps(t->a[2]*px+d2,ze); V w0=b0*i0,w1=b1*i1,w2=b2*i2,iw=1.f/(w0+w1+w2); w0*=iw;w1*=iw;w2*=iw; V bs=b0+b1+b2; V iwr=iw*bs; // iwr = 1/w real do pixel
    V P[3],N[3]; for(int k=0;k<3;k++){P[k]=pa[k]*w0+pb[k]*w1+pc[k]*w2;N[k]=na[k]*w0+nb[k]*w1+nc[k]*w2;} V l=sg/_mm512_sqrt_ps(N[0]*N[0]+N[1]*N[1]+N[2]*N[2]+1e-20f); for(int k=0;k<3;k++)N[k]*=l;
    V tx[4]={um,um,um,um}; if(T){ V u=ua[0]*w0+ub[0]*w1+uc[0]*w2,v=ua[1]*w0+ub[1]*w1+uc[1]*w2; V e0=(gu-u*gw)*iwr*(float)T->w,e1=(gv-v*gw)*iwr*(float)T->h,f0=(hu-u*hw)*iwr*(float)T->w,f1=(hv-v*hw)*iwr*(float)T->h; V a=e0*e0+e1*e1,b=f0*f0+f1*f1; V rr=_mm512_sqrt_ps(_mm512_max_ps(a,b))*0.65f+_mm512_sqrt_ps(_mm512_min_ps(a,b))*0.35f; V lod=vlog2(_mm512_max_ps(rr,_mm512_set1_ps(1e-6f)))-0.15f; float mm=T->nl-1; lod=vlim(lod,ze,_mm512_set1_ps(mm)); V kf=_mm512_floor_ps(lod); V f=(lod-kf-0.2f)*(1/0.6f); VI k=_mm512_cvtps_epi32(kf);
        MK hi=_mm512_cmp_ps_mask(f,um,_CMP_GE_OQ); k=_mm512_mask_add_epi32(k,hi,k,_mm512_set1_epi32(1)); f=_mm512_mask_mov_ps(_mm512_max_ps(f,ze),hi,ze); vlev(T,k,u,v,tx); MK me=_mm512_mask_cmp_ps_mask(mk,f,ze,_CMP_GT_OQ); if(me){ V t2[4]; vlev(T,_mm512_add_epi32(k,_mm512_set1_epi32(1)),u,v,t2); for(int d=0;d<4;d++)tx[d]=tx[d]+(t2[d]-tx[d])*f; } }
    V alb[3]={tx[0]*m->cor[0],tx[1]*m->cor[1],tx[2]*m->cor[2]},o[3];
    if(m->semluz){ for(int k=0;k<3;k++)o[k]=alb[k]*(1+m->emi); }
    else{ V ao=um; if(c->ao)ao=c->ao[A]*w0+c->ao[B]*w1+c->ao[C]*w2; V ndl=N[0]*q->L[0]+N[1]*q->L[1]+N[2]*q->L[2]; float cen=(m->rampa0+m->rampa1)*0.5f; V e=ndl-(1.f-ao)*0.42f; V rp=vsua(cen-0.022f,cen+0.022f,e),t1=rp;
      if(q->tem_sombra&&m->recebe>0){ MK pd=_mm512_mask_cmp_ps_mask(mk,rp,ze,_CMP_GT_OQ); if(pd){ V sh=vsua(0.36f,0.64f,vsombra(q,P,N,ndl,pd)); sh=1.f-(1.f-sh)*(m->recebe>0.5f?1.f:m->recebe); t1=rp*sh; } }
      for(int k=0;k<3;k++){ float amb=(q->chao[k]+q->ceu[k])*0.5f; V sd=alb[k]*(m->sombra[k]*amb),lt=alb[k]*q->lc[k]; o[k]=sd+(lt-sd)*t1; }
      if(m->spec>0){ V v0=q->cam[0]-P[0],v1=q->cam[1]-P[1],v2=q->cam[2]-P[2]; V vl=1.f/_mm512_sqrt_ps(v0*v0+v1*v1+v2*v2); V hx=v0*vl+q->L[0],hy=v1*vl+q->L[1],hz=v2*vl+q->L[2]; V hl=1.f/_mm512_sqrt_ps(hx*hx+hy*hy+hz*hz+1e-12f); V nh=(N[0]*hx+N[1]*hy+N[2]*hz)*hl; MK pd=_mm512_mask_cmp_ps_mask(mk,nh,_mm512_set1_ps(0.7f),_CMP_GT_OQ); if(pd){ V sp=vsua(0.50f,0.56f,vexp2(vlog2(_mm512_max_ps(nh,_mm512_set1_ps(0.01f)))*m->specpow))*((m->spec>1?0.75f:m->spec*0.75f)*t1); sp=_mm512_maskz_mov_ps(pd,sp); for(int k=0;k<3;k++)o[k]+=sp*(0.12f+0.80f*alb[k]); } }
      if(m->emi>0) for(int k=0;k<3;k++)o[k]+=alb[k]*m->emi; }
    size_t j=base+i; V zm=_mm512_maskz_loadu_ps(mk,Z[0]+j); for(int s=1;s<NS;s++)zm=_mm512_max_ps(zm,_mm512_maskz_loadu_ps(mk,Z[s]+j)); _mm512_mask_storeu_ps(PROF+j,mk,zm); _mm_mask_storeu_epi8(GRP+j,mk,_mm_set1_epi8((char)grp));
    // cor intercalada: 4 em 4
    __m512 r0=_mm512_unpacklo_ps(o[0],o[1]),r1=_mm512_unpackhi_ps(o[0],o[1]),r2=_mm512_unpacklo_ps(o[2],um),r3=_mm512_unpackhi_ps(o[2],um); __m512 q0=_mm512_shuffle_ps(r0,r2,0x44),q1=_mm512_shuffle_ps(r0,r2,0xee),q2=_mm512_shuffle_ps(r1,r3,0x44),q3=_mm512_shuffle_ps(r1,r3,0xee); __m512 a0=_mm512_shuffle_f32x4(q0,q1,0x88),a1=_mm512_shuffle_f32x4(q2,q3,0x88),a2=_mm512_shuffle_f32x4(q0,q1,0xdd),a3=_mm512_shuffle_f32x4(q2,q3,0xdd); float*cc=COR+j*4; int rn=r>16?16:r; __m512 z0=_mm512_shuffle_f32x4(a0,a1,0x88),z1=_mm512_shuffle_f32x4(a2,a3,0x88),z2=_mm512_shuffle_f32x4(a0,a1,0xdd),z3=_mm512_shuffle_f32x4(a2,a3,0xdd); __m512 zz[4]={z0,z1,z2,z3}; float bf[64] __attribute__((aligned(64))); 
    if(rn==16){ // ordem: cada linha de 128 bits = 1 pixel
      _mm512_store_ps(bf,o[0]); float gg[16] __attribute__((aligned(64))),bb[16] __attribute__((aligned(64))); _mm512_store_ps(gg,o[1]); _mm512_store_ps(bb,o[2]); for(int s=0;s<16;s++){cc[s*4]=bf[s];cc[s*4+1]=gg[s];cc[s*4+2]=bb[s];cc[s*4+3]=1;} (void)zz; }
    else{ float gg[16] __attribute__((aligned(64))),bb[16] __attribute__((aligned(64))); _mm512_store_ps(bf,o[0]); _mm512_store_ps(gg,o[1]); _mm512_store_ps(bb,o[2]); for(int s=0;s<rn;s++){cc[s*4]=bf[s];cc[s*4+1]=gg[s];cc[s*4+2]=bb[s];cc[s*4+3]=1;} }
    float n0[16] __attribute__((aligned(64))),n1[16] __attribute__((aligned(64))),n2[16] __attribute__((aligned(64))); _mm512_store_ps(n0,N[0]); _mm512_store_ps(n1,N[1]); _mm512_store_ps(n2,N[2]); float*nn=NOR+j*3; for(int s=0;s<rn;s++){nn[s*3]=n0[s];nn[s*3+1]=n1[s];nn[s*3+2]=n2[s];} }
  return 1;
}
static inline int igual(int y,int x,int id){ // quantos pixels seguidos sao todos do triangulo id
  size_t i=(size_t)y*W+x; int n=0; VI v=_mm512_set1_epi32(id); while(x+n<W){ int r=W-x-n; MK mk=r>=16?(MK)0xffff:(MK)((1u<<r)-1),g=mk; for(int s=0;s<NS&&g;s++) g=_mm512_mask_cmpeq_epi32_mask(g,_mm512_maskz_loadu_epi32(mk,ID[s]+i+n),v); if(g==mk&&r>=16){n+=16;continue;} n+=__builtin_ctz(~(unsigned)g); break; } return n;
}
#endif
float *IW=0; static float *SX=0,*SY=0; static float *HP=0; static int capV=0; static Tri*TR=0; static int capT=0; static int nTR=0;
static int *BN=0,*BI=0; static int capB=0;

#ifdef LARGO
// linha de um triangulo com recorte: testa so o alfa da textura. T = nivel ja escolhido
static inline void linha_corte(const Tri*t,const Mat*mt,const float*uv,const uint8_t*tx,int tw,int th,float py,float ox,int x0,int n,float*zr,int32_t*ir,float z,int id){
  const int A=t->v[0],B=t->v[1],C=t->v[2]; const float i0=IW[A],i1=IW[B],i2=IW[C]; const float e0=t->b[0]*py+t->c[0],e1=t->b[1]*py+t->c[1],e2=t->b[2]*py+t->c[2]; const float lim=mt->corte/(mt->cor[3]>1e-6f?mt->cor[3]:1e-6f)*255.f; const float fw=tw,fh=th,iwf=1.f/fw,ihf=1.f/fh; VI wt=_mm512_set1_epi32(tw),ht=_mm512_set1_epi32(th),ze=_mm512_setzero_si512(),um=_mm512_set1_epi32(1),vi=_mm512_set1_epi32(id); const int*b=(const int*)tx;
  for(int i=0;i<n;i+=16){ int r=n-i; MK mk=r>=16?(MK)0xffff:(MK)((1u<<r)-1); V st=PASSO16+(float)i; V vz=z+t->za*st; MK g=_mm512_mask_cmp_ps_mask(mk,vz,_mm512_maskz_loadu_ps(mk,zr+i),_CMP_GT_OQ); if(!g)continue; V px=st+(x0+ox);
    V w0=(t->a[0]*px+e0)*i0,w1=(t->a[1]*px+e1)*i1,w2=(t->a[2]*px+e2)*i2,iw=1.f/(w0+w1+w2); V u=(uv[2*A]*w0+uv[2*B]*w1+uv[2*C]*w2)*iw,v=(uv[2*A+1]*w0+uv[2*B+1]*w1+uv[2*C+1]*w2)*iw;
    V fx=u*fw-0.5f,fy=v*fh-0.5f; V lx=_mm512_floor_ps(fx),ly=_mm512_floor_ps(fy); V ax=fx-lx,ay=fy-ly; VI a0=_mm512_cvtps_epi32(lx-fw*_mm512_floor_ps(lx*iwf)),c0=_mm512_cvtps_epi32(ly-fh*_mm512_floor_ps(ly*ihf)); a0=_mm512_mask_mov_epi32(a0,_mm512_cmpge_epi32_mask(a0,wt)|_mm512_cmplt_epi32_mask(a0,ze),ze); c0=_mm512_mask_mov_epi32(c0,_mm512_cmpge_epi32_mask(c0,ht)|_mm512_cmplt_epi32_mask(c0,ze),ze); VI a1=_mm512_add_epi32(a0,um),c1=_mm512_add_epi32(c0,um); a1=_mm512_mask_mov_epi32(a1,_mm512_cmpge_epi32_mask(a1,wt),ze); c1=_mm512_mask_mov_epi32(c1,_mm512_cmpge_epi32_mask(c1,ht),ze);
    VI r0=_mm512_mullo_epi32(c0,wt),r1=_mm512_mullo_epi32(c1,wt); V p00=_mm512_cvtepi32_ps(_mm512_srli_epi32(_mm512_mask_i32gather_epi32(ze,g,_mm512_add_epi32(r0,a0),b,4),24)),p10=_mm512_cvtepi32_ps(_mm512_srli_epi32(_mm512_mask_i32gather_epi32(ze,g,_mm512_add_epi32(r0,a1),b,4),24)),p01=_mm512_cvtepi32_ps(_mm512_srli_epi32(_mm512_mask_i32gather_epi32(ze,g,_mm512_add_epi32(r1,a0),b,4),24)),p11=_mm512_cvtepi32_ps(_mm512_srli_epi32(_mm512_mask_i32gather_epi32(ze,g,_mm512_add_epi32(r1,a1),b,4),24));
    V al=(p00*(1.f-ax)+p10*ax)*(1.f-ay)+(p01*(1.f-ax)+p11*ax)*ay; g=_mm512_mask_cmp_ps_mask(g,al,_mm512_set1_ps(lim),_CMP_GE_OQ); if(g){_mm512_mask_storeu_ps(zr+i,g,vz);_mm512_mask_storeu_epi32(ir+i,g,vi);} }
}
#endif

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

#ifdef LARGO
typedef struct{ __m128 b[3],c[3],r[3],lo,hi,ox,oy; int s[3]; } Bordas;
static inline void bordas(const Tri*t,Bordas*e){ for(int k=0;k<3;k++){ float a=t->a[k]; e->s[k]=a>1e-12f?1:a<-1e-12f?-1:0; e->b[k]=_mm_set1_ps(t->b[k]); e->c[k]=_mm_set1_ps(t->c[k]); e->r[k]=_mm_set1_ps(e->s[k]?-1.f/a:0); } e->lo=_mm_set1_ps(t->x0); e->hi=_mm_set1_ps(t->x1); e->ox=_mm_setr_ps(PS[0][0],PS[1][0],PS[2][0],PS[3][0]); e->oy=_mm_setr_ps(PS[0][1],PS[1][1],PS[2][1],PS[3][1]); }
static inline int faixa4(const Bordas*e,int y,int*x0,int*x1){
  __m128 py=_mm_add_ps(_mm_set1_ps(y),e->oy),lo=e->lo,hi=e->hi; int fora=0;
  for(int k=0;k<3;k++){ __m128 c=_mm_fmadd_ps(e->b[k],py,e->c[k]); if(e->s[k]>0) lo=_mm_max_ps(lo,_mm_fmsub_ps(c,e->r[k],e->ox)); else if(e->s[k]<0) hi=_mm_min_ps(hi,_mm_fmsub_ps(c,e->r[k],e->ox)); else fora|=_mm_movemask_ps(_mm_cmplt_ps(c,_mm_setzero_ps())); }
  __m128i a=_mm_cvttps_epi32(_mm_ceil_ps(lo)),b=_mm_cvttps_epi32(_mm_floor_ps(hi)); int m=~(_mm_movemask_ps(_mm_castsi128_ps(_mm_cmpgt_epi32(a,b)))|fora)&15; if(m){_mm_storeu_si128((__m128i*)x0,a);_mm_storeu_si128((__m128i*)x1,b);} return m;
}
#endif
static inline int ruim(const float*v){ uint32_t b[3]; memcpy(b,v,12); return ((b[0]&0x7f800000u)==0x7f800000u)|((b[1]&0x7f800000u)==0x7f800000u)|((b[2]&0x7f800000u)==0x7f800000u); }
// modo: 0 = quadro completo sobre vazio; 1 = guarda como fundo; 2 = desenha por cima do fundo guardado
static double TF[8]; void r_tempos(double*o){for(int i=0;i<8;i++){o[i]=TF[i];TF[i]=0;}}
// triangulo que uma dobra virou do avesso: de costas pela ordem dos vertices, mas com as 3 normais ainda olhando para a camera.
// conta como frente e nao ganha casco de contorno (senao vira um pontinho preto no meio da roupa ou da mao)
static inline int dobra(const Quadro*q,const float*p,const float*n,const int32_t*v,float lim){
  for(int k=0;k<3;k++){ const float*a=p+3*v[k],*b=n+3*v[k]; float x=q->cam[0]-a[0],y=q->cam[1]-a[1],z=q->cam[2]-a[2]; if(x*b[0]+y*b[1]+z*b[2]<lim*sqrtf(x*x+y*y+z*z)) return 0; }
  return 1;
}
int r_quadro(const Quadro*q,int nv,const float*p,const float*n,const float*uv,const float*ao,int nt,const int32_t*tri,const int32_t*tm,const Mat*M,int modo){
  size_t NP=(size_t)W*H; double t_0=omp_get_wtime(),t_1;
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
  for(int i=0;i<nt;i++){ if(M[tm[i]].camada>0) continue; if(monta(q,M,tri[3*i],tri[3*i+1],tri[3*i+2],tm[i],0,TR+nop,0)){ if(!TR[nop].face&&M[tm[i]].dupla&&dobra(q,p,n,tri+3*i,.15f)) TR[nop].face=1; nop++; } if(faz_cont&&M[tm[i]].cont>0&&monta(q,M,tri[3*i],tri[3*i+1],tri[3*i+2],tm[i],1,TR+nop,nv)&&!dobra(q,p,n,tri+3*i,.30f)) nop++; }
  int nbl=nop; int maxcam=0; for(int i=0;i<nt;i++) if(M[tm[i]].camada>maxcam)maxcam=M[tm[i]].camada;
  for(int L=1;L<=maxcam;L++) for(int i=0;i<nt;i++) if(M[tm[i]].camada==L) nbl+=monta(q,M,tri[3*i],tri[3*i+1],tri[3*i+2],tm[i],0,TR+nbl,0);
  nTR=nbl; t_1=omp_get_wtime(); TF[0]+=t_1-t_0; t_0=t_1;
  // sombra
  if(q->tem_sombra){
    static float*SP=0; static int capS=0; if(nv>capS){capS=nv+1024;SP=realloc(SP,(size_t)capS*12);} const float*s=q->sm;
    #pragma omp parallel for schedule(static)
    for(int i=0;i<nv;i++){ float x=p[3*i],y=p[3*i+1],z=p[3*i+2]; SP[3*i]=s[0]*x+s[1]*y+s[2]*z+s[3];SP[3*i+1]=s[4]*x+s[5]*y+s[6]*z+s[7];SP[3*i+2]=s[8]*x+s[9]*y+s[10]*z+s[11]; }
    const int ps=omp_get_max_threads()>1?64:SM; int nb=(SM+ps-1)/ps;
    #pragma omp parallel for schedule(dynamic,1)
    for(int b=0;b<nb;b++){ int y0=b*ps,y1=y0+ps>SM?SM:y0+ps; for(size_t i=(size_t)y0*SM;i<(size_t)y1*SM;i++)SMZ[i]=-1e9f;
      for(int i=0;i<nt;i++){ if(!M[tm[i]].projeta)continue; const float*A=SP+3*tri[3*i],*B=SP+3*tri[3*i+1],*C=SP+3*tri[3*i+2]; float mn=fminf(A[1],fminf(B[1],C[1])),mx=fmaxf(A[1],fmaxf(B[1],C[1])); if(mx<y0||mn>y1)continue; sombra_tri(A,B,C,y0,y1); } }
  }
  t_1=omp_get_wtime(); TF[1]+=t_1-t_0; t_0=t_1;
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
#ifdef LARGO
      if(cut&&LARG){ const Tex*T=&TX[mt->tex]; float gx=(uv[2*t->v[0]]-uv[2*t->v[1]])*T->w,gy=(uv[2*t->v[0]+1]-uv[2*t->v[1]+1])*T->h; float dx=SX[t->v[0]]-SX[t->v[1]],dy=SY[t->v[0]]-SY[t->v[1]]; float r=sqrtf((gx*gx+gy*gy)/(dx*dx+dy*dy+1e-6f)); int k=r>1?(int)(log2f(r)):0; if(k>T->nl-1)k=T->nl-1;
        if(NS==4){ Bordas eb; bordas(t,&eb); int X0[4],X1[4]; for(int y=ya;y<=yb;y++){ int m4=faixa4(&eb,y,X0,X1); while(m4){ int s=__builtin_ctz(m4); m4&=m4-1; float ox=PS[s][0],py=y+PS[s][1]; int x0=X0[s],x1=X1[s]; linha_corte(t,mt,uv,T->l[k],T->lw[k],T->lh[k],py,ox,x0,x1-x0+1,Z[s]+(size_t)y*W+x0,ID[s]+(size_t)y*W+x0,t->za*(x0+ox)+t->zb*py+t->zc,BI[e]); } } }
        else for(int y=ya;y<=yb;y++) for(int s=0;s<NS;s++){ float ox=PS[s][0],py=y+PS[s][1]; int x0,x1; if(!faixa(t,py,ox,&x0,&x1))continue; linha_corte(t,mt,uv,T->l[k],T->lw[k],T->lh[k],py,ox,x0,x1-x0+1,Z[s]+(size_t)y*W+x0,ID[s]+(size_t)y*W+x0,t->za*(x0+ox)+t->zb*py+t->zc,BI[e]); }
        continue; }
      if(!cut&&LARG&&NS==4){ Bordas eb; bordas(t,&eb); int X0[4],X1[4]; const int id=BI[e]; const __m512 vd=_mm512_set1_ps(t->za); const __m512i vi=_mm512_set1_epi32(id);
        for(int y=ya;y<=yb;y++){ int m4=faixa4(&eb,y,X0,X1); size_t li=(size_t)y*W; while(m4){ int s=__builtin_ctz(m4); m4&=m4-1; int x0=X0[s],n=X1[s]-x0+1; float z=t->za*(x0+PS[s][0])+t->zb*(y+PS[s][1])+t->zc; float*zr=Z[s]+li+x0; int32_t*ir=ID[s]+li+x0;
            if(n<=16){ __mmask16 k=(__mmask16)((1u<<n)-1); __m512 vz=_mm512_fmadd_ps(vd,PASSO16,_mm512_set1_ps(z)); __mmask16 g=_mm512_mask_cmp_ps_mask(k,vz,_mm512_maskz_loadu_ps(k,zr),_CMP_GT_OQ); if(g){_mm512_mask_storeu_ps(zr,g,vz);_mm512_mask_storeu_epi32(ir,g,vi);} }
            else linha_z(zr,ir,n,z,t->za,id); } }
        continue; }
#endif
      for(int y=ya;y<=yb;y++) for(int s=0;s<NS;s++){ float ox=PS[s][0],py=y+PS[s][1]; int x0,x1; if(!faixa(t,py,ox,&x0,&x1))continue; float*zr=Z[s]+(size_t)y*W; int32_t*ir=ID[s]+(size_t)y*W; float z=t->za*(x0+ox)+t->zb*py+t->zc; int id=BI[e];
          if(!cut) linha_z(zr+x0,ir+x0,x1-x0+1,z,t->za,id);
          else for(int x=x0;x<=x1;x++,z+=t->za) if(z>zr[x]){ float px=x+ox; float w0=(t->a[0]*px+t->b[0]*py+t->c[0])*IW[t->v[0]],w1=(t->a[1]*px+t->b[1]*py+t->c[1])*IW[t->v[1]],w2=(t->a[2]*px+t->b[2]*py+t->c[2])*IW[t->v[2]]; float iw=1/(w0+w1+w2);
              float u=(uv[2*t->v[0]]*w0+uv[2*t->v[1]]*w1+uv[2*t->v[2]]*w2)*iw,v=(uv[2*t->v[0]+1]*w0+uv[2*t->v[1]+1]*w1+uv[2*t->v[2]+1]*w2)*iw; const Tex*T=&TX[mt->tex]; float gx=(uv[2*t->v[0]]-uv[2*t->v[1]])*T->w,gy=(uv[2*t->v[0]+1]-uv[2*t->v[1]+1])*T->h; float dx=SX[t->v[0]]-SX[t->v[1]],dy=SY[t->v[0]]-SY[t->v[1]]; float r=sqrtf((gx*gx+gy*gy)/(dx*dx+dy*dy+1e-6f)); int k=r>1?(int)(log2f(r)):0; if(k>T->nl-1)k=T->nl-1; float o[4]; lev(T,k,u,v,o); if(o[3]*mt->cor[3]>=mt->corte){zr[x]=z;ir[x]=id;} } }
    }
    double tc=omp_get_wtime();
    // cor
    float inv=1.f/NS;
    for(int y=by0;y<by1;y++) for(int x=0;x<W;x++){ size_t i=(size_t)y*W+x; int ids[NSMAX],c[NSMAX],k=0; float zm=0; int vaz=0;
#ifdef LARGO
        if(DES&&!modo&&LARG){ int id0=ID[0][i]; if(id0>=0&&x+5<W&&ID[0][i+5]==id0&&ID[NS-1][i]==id0){ int nr=igual(y,x,id0); if(nr>=5&&corrida(&cx,TR+id0,y,x,nr)){ x+=nr-1; continue; } } }
#endif
        for(int s=0;s<NS;s++){ int id=ID[s][i]; float z=Z[s][i]; if(z>zm)zm=z; if(id<0){vaz++;continue;} int j=0; for(;j<k;j++)if(ids[j]==id){c[j]++;break;} if(j==k){ids[k]=id;c[k++]=1;} }
        if(JUNTA&&k>1&&!modo){ // so junta quem divide um vertice (mesma textura, mesma curva): o resto continua separado
          for(int j=0;j<k-1;j++){ int m=j; for(int l=j+1;l<k;l++) if(c[l]>c[m])m=l; if(m!=j){int a=ids[j],b=c[j];ids[j]=ids[m];c[j]=c[m];ids[m]=a;c[m]=b;} }
          for(int j=0;j<k-1;j++){ const Tri*A=TR+ids[j]; for(int l=j+1;l<k;){ const Tri*B=TR+ids[l]; int v=A->mat==B->mat&&A->cont==B->cont&&A->face==B->face&&(A->v[0]==B->v[0]||A->v[0]==B->v[1]||A->v[0]==B->v[2]||A->v[1]==B->v[0]||A->v[1]==B->v[1]||A->v[1]==B->v[2]||A->v[2]==B->v[0]||A->v[2]==B->v[1]||A->v[2]==B->v[2]); if(v){ c[j]+=c[l]; k--; ids[l]=ids[k]; c[l]=c[k]; } else l++; } } }
        float o[4]={0,0,0,0},ld[3]={0,0,0},N[3]={0,0,0}; float best=0; int gr=0,perd=0;
        for(int j=0;j<k;j++){ float r[4],nn[3],l3[3]; sombreia(&cx,TR+ids[j],x+0.5f,y+0.5f,r,nn,modo==1?l3:0); if(ruim(r)|ruim(nn)){perd+=c[j];continue;} float w=c[j]*inv; for(int d=0;d<3;d++)o[d]+=r[d]*w; o[3]+=w; if(modo==1)for(int d=0;d<3;d++)ld[d]+=l3[d]*w; if(w>best){best=w;N[0]=nn[0];N[1]=nn[1];N[2]=nn[2];gr=M[TR[ids[j]].mat].pad;} }
        if(perd){ // conta que estourou (triangulo de lado, la no fundo): usa os outros pedacos do pixel ou o vizinho, nunca um numero quebrado
          if(best>0){ float g=(o[3]+perd*inv)/o[3]; for(int d=0;d<4;d++)o[d]*=g; } else if(x>0){ for(int d=0;d<3;d++){o[d]=COR[i*4-4+d];N[d]=NOR[i*3-3+d];} o[3]=perd*inv; gr=GRP[i-1]; } }
        GRP[i]=gr;
        if(modo==2&&vaz){ float w=vaz*inv; for(int d=0;d<3;d++)o[d]+=FCOR[i*4+d]*w; }
        COR[i*4]=o[0];COR[i*4+1]=o[1];COR[i*4+2]=o[2];COR[i*4+3]=o[3]; PROF[i]=zm; NOR[i*3]=N[0];NOR[i*3+1]=N[1];NOR[i*3+2]=N[2];
        if(modo==1){FLUZ[i*4]=ld[0];FLUZ[i*4+1]=ld[1];FLUZ[i*4+2]=ld[2];FLUZ[i*4+3]=0;} }
    tc=omp_get_wtime()-tc;
    #pragma omp atomic
    TF[3]+=tc;
    // camadas com transparencia
    if(e<e1){ float*tmp=calloc(cnt*4,4); while(e<e1){ int cam=M[TR[BI[e]].mat].camada; int mx0=W,mx1=-1,my0=by1,my1=by0-1;
        for(;e<e1&&M[TR[BI[e]].mat].camada==cam;e++){ const Tri*t=TR+BI[e]; int ya=t->y0>by0?t->y0:by0,yb=t->y1<by1-1?t->y1:by1-1; int atras=M[t->mat].fundo;
          for(int y=ya;y<=yb;y++) for(int x=t->x0;x<=t->x1;x++){ int cv=0; for(int s=0;s<NS;s++){ float px=x+PS[s][0],py=y+PS[s][1]; if(t->a[0]*px+t->b[0]*py+t->c[0]<0||t->a[1]*px+t->b[1]*py+t->c[1]<0||t->a[2]*px+t->b[2]*py+t->c[2]<=0)continue; float z=t->za*px+t->zb*py+t->zc; float zz=Z[s][(size_t)y*W+x]; if(z>=zz*(atras?0.955f:0.9994f))cv++; }
            if(!cv)continue; float r[4],nn[3]; sombreia(&cx,t,x+0.5f,y+0.5f,r,nn,0); float a=r[3]*cv*inv; if(a<=0.002f)continue; float*g=tmp+((size_t)(y-by0)*W+x)*4; g[0]+=r[0]*a;g[1]+=r[1]*a;g[2]+=r[2]*a;g[3]+=a; if(x<mx0)mx0=x; if(x>mx1)mx1=x; if(y<my0)my0=y; if(y>my1)my1=y; } }
        for(int y=my0;y<=my1;y++)for(int x=mx0;x<=mx1;x++){ float*g=tmp+((size_t)(y-by0)*W+x)*4; if(g[3]<=0)continue; float a=g[3]>1?1:g[3],f=a/g[3]; float*d=COR+((size_t)y*W+x)*4; for(int k=0;k<3;k++)d[k]=d[k]*(1-a)+g[k]*f; if(d[3]<a)d[3]=d[3]+(1-d[3])*a; g[0]=g[1]=g[2]=g[3]=0; } }
      free(tmp); }
  }
  t_1=omp_get_wtime(); TF[2]+=t_1-t_0;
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
#ifdef LARGO
  if(LARG&&!ao&&!(dof>0)&&fbl>0){ static int32_t LU4[4097]; static int f4=0; if(!f4){for(int i=0;i<=4096;i++)LU4[i]=LU[i];f4=1;} static int*IX=0; static float*FX=0; static int cW=0; if(cW!=W){ free(IX);free(FX);IX=malloc(W*4);FX=malloc(W*4);cW=W; for(int x=0;x<W;x++){ float fx=(x+.5f)*.25f-.5f; if(fx<0)fx=0; int ix=(int)fx; if(ix>w4-2)ix=w4-2; fx-=ix; if(fx>1)fx=1; IX[x]=ix*3;FX[x]=fx; } }
    #pragma omp parallel for schedule(dynamic,8)
    for(int y=0;y<H;y++){ float fy=(y+.5f)*.25f-.5f; if(fy<0)fy=0; int iy=(int)fy; if(iy>h4-2)iy=h4-2; fy-=iy; if(fy>1)fy=1; float rb[3*2048+16]; const float*pa=bl+(size_t)iy*w4*3,*pb=pa+w4*3; for(int k=0;k<w4*3;k++)rb[k]=pa[k]*(1-fy)+pb[k]*fy; const float dy=(y-H*.5f)/(H*.5f); const V um=_mm512_set1_ps(1),ze=_mm512_setzero_ps(); const VI pas=_mm512_setr_epi32(0,4,8,12,16,20,24,28,32,36,40,44,48,52,56,60);
      for(int x=0;x<W;x+=16){ int r=W-x; MK mk=r>=16?(MK)0xffff:(MK)((1u<<r)-1); size_t i=(size_t)y*W+x; VI ix=_mm512_maskz_loadu_epi32(mk,IX+x); V fx=_mm512_maskz_loadu_ps(mk,FX+x); V c[3]; for(int k=0;k<3;k++){ V q0=_mm512_mask_i32gather_ps(ze,mk,ix,rb+k,4),q1=_mm512_mask_i32gather_ps(ze,mk,ix,rb+3+k,4); c[k]=_mm512_mask_i32gather_ps(ze,mk,pas,COR+i*4+k,4)+(q0+(q1-q0)*fx)*fbl; }
        V dx=(PASSO16+(x-W*.5f))*(1.f/(W*.5f)); V v=1.f-vin*vlim((dx*dx+dy*dy-.35f)*(1/1.65f),ze,um); V g=c[0]*.3f+c[1]*.59f+c[2]*.11f; int32_t sa[3][16] __attribute__((aligned(64)));
        for(int k=0;k<3;k++){ V s=_mm512_max_ps((g+(c[k]-g)*sat)*exp*v*tinta[k],ze); MK al=_mm512_cmp_ps_mask(s,_mm512_set1_ps(.72f),_CMP_GT_OQ); if(al) s=_mm512_mask_mov_ps(s,al,.72f+.28f*(1.f-vexp2((s-.72f)*(-1.44269504f/.28f)))); VI q=_mm512_cvttps_epi32(vlim(s,ze,um)*4096.f); _mm512_store_si512(sa[k],_mm512_i32gather_epi32(q,LU4,4)); }
        int rn=r>16?16:r; uint8_t*oo=o+i*3; for(int s=0;s<rn;s++){oo[s*3]=sa[0][s];oo[s*3+1]=sa[1][s];oo[s*3+2]=sa[2][s];} } }
    return; }
#endif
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
#ifdef LARGO
  if(LARG){ static float*NS3=0,*ZZ=0; static size_t cN=0; if(n>cN){free(NS3);free(ZZ);NS3=aligned_alloc(64,(n*12+63+192)&~63ul);ZZ=aligned_alloc(64,(n*4+63+64)&~63ul);cN=n;} float*X_=NS3,*Y_=NS3+n,*Z_=NS3+2*n;
  #pragma omp parallel for schedule(static)
  for(size_t i=0;i<n;i++){ X_[i]=NOR[3*i];Y_[i]=NOR[3*i+1];Z_[i]=NOR[3*i+2]; ZZ[i]=PROF[i]>0?1.f/PROF[i]:1e3f; }
  int rP=(int)(rp*H/1080.f+0.5f),rF=(int)(rf*H/1080.f+0.5f); if(rP<1)rP=1; if(rF<1)rF=1; static const int D[4][2]={{1,0},{0,1},{1,1},{1,-1}}; const int mg=rP>rF?rP:rF; const V um=_mm512_set1_ps(1),ze=_mm512_setzero_ps(); const __m512i absm=_mm512_set1_epi32(0x7fffffff);
  #pragma omp parallel for schedule(dynamic,16)
  for(int y=0;y<H;y++){ float*er=E+(size_t)y*W; memset(er,0,W*4); if(y<mg||y>=H-mg)continue;
    for(int x=mg;x<W-mg;x+=16){ int r=W-mg-x; MK mk=r>=16?(MK)0xffff:(MK)((1u<<r)-1); size_t i=(size_t)y*W+x; V z=_mm512_maskz_loadu_ps(mk,ZZ+i); __m128i g8=_mm_maskz_loadu_epi8(mk,GRP+i); MK val=_mm512_mask_cmp_ps_mask(mk,_mm512_maskz_loadu_ps(mk,PROF+i),ze,_CMP_GT_OQ); MK pe=_mm_mask_cmpeq_epi8_mask(val,g8,_mm_set1_epi8(1)); V en=ze,ed=ze; if(!val)continue;
      for(int ps=0;ps<2;ps++){ MK ms=ps?pe:(MK)(val&~pe); float f=ps?fp:ff; if(!ms||f<=0)continue; int rr=ps?rP:rF; const float kt=ps?0.0068f:0.016f,kn=ps?0.45f:0.55f; V th=z*kt;
        for(int k=0;k<4;k++){ int dx=D[k][0]*rr,dy=D[k][1]*rr; if(k>1){dx=(dx*3+(dx>0?2:-2))/4;dy=(dy*3+(dy>0?2:-2))/4;} ptrdiff_t o=(ptrdiff_t)dy*W+dx; V za=_mm512_maskz_loadu_ps(ms,ZZ+i-o),zb=_mm512_maskz_loadu_ps(ms,ZZ+i+o); V d2=za+zb-2.f*z; V v=vlim((d2-th)/(th*0.8f),ze,um); ed=_mm512_mask_max_ps(ed,ms,ed,v);
          V da=_mm512_castsi512_ps(_mm512_and_si512(_mm512_castps_si512(za-z),absm)),db=_mm512_castsi512_ps(_mm512_and_si512(_mm512_castps_si512(zb-z),absm)); V t2=th*2.2f; MK q=_mm512_mask_cmp_ps_mask(ms,da,t2,_CMP_LT_OQ); q=_mm512_mask_cmp_ps_mask(q,db,t2,_CMP_LT_OQ); q=_mm_mask_cmpeq_epi8_mask(q,_mm_maskz_loadu_epi8(q,GRP+i-o),g8); q=_mm_mask_cmpeq_epi8_mask(q,_mm_maskz_loadu_epi8(q,GRP+i+o),g8);
          if(q){ V dt=_mm512_maskz_loadu_ps(q,X_+i-o)*_mm512_maskz_loadu_ps(q,X_+i+o)+_mm512_maskz_loadu_ps(q,Y_+i-o)*_mm512_maskz_loadu_ps(q,Y_+i+o)+_mm512_maskz_loadu_ps(q,Z_+i-o)*_mm512_maskz_loadu_ps(q,Z_+i+o); V w=vlim((kn-dt)*(1/0.35f),ze,um); en=_mm512_mask_max_ps(en,q,en,w); } } }
      V longe=_mm512_mask_mov_ps(vlim(1.35f-(z-3.f)*(1/14.f),_mm512_set1_ps(0.25f),um),pe,um); V fo=_mm512_mask_mov_ps(_mm512_set1_ps(ff),pe,_mm512_set1_ps(fp)); V e=_mm512_max_ps(ed,en*0.8f)*fo*longe; _mm512_mask_storeu_ps(er+x,val,_mm512_min_ps(_mm512_max_ps(e,ze),um)); } }
  // suaviza e aplica
  #pragma omp parallel for schedule(dynamic,16)
  for(int y=1;y<H-1;y++){ const float*a=E+(size_t)(y-1)*W,*b=E+(size_t)y*W,*c=E+(size_t)(y+1)*W; for(int x=1;x<W-1;x+=16){ int r=W-1-x; MK mk=r>=16?(MK)0xffff:(MK)((1u<<r)-1);
      #define L_(p) _mm512_maskz_loadu_ps(mk,(p))
      V e=(L_(b+x)*4.f+(L_(b+x-1)+L_(b+x+1)+L_(a+x)+L_(c+x))*2.f+(L_(a+x-1)+L_(a+x+1)+L_(c+x-1)+L_(c+x+1)))*(1/16.f);
      #undef L_
      MK q=_mm512_mask_cmp_ps_mask(mk,e,_mm512_set1_ps(0.004f),_CMP_GT_OQ); if(!q)continue; e=_mm512_min_ps(e*1.35f,um); float ev[16] __attribute__((aligned(64))); _mm512_store_ps(ev,e); while(q){ int s=__builtin_ctz(q); q&=q-1; float*co=COR+4*((size_t)y*W+x+s); float ee=ev[s]; for(int k=0;k<3;k++){ float t=co[k]*0.06f+(k==1?0.006f:0.011f); co[k]+=(t-co[k])*ee; } } } }
  return; }
#endif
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
