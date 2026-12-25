// Motor de cenas de foguete do Infinito_X: malhas com aco, telhas, sombra do sol, ceu, chao, Terra, fogo e fumaca. So CPU.
#include <stdint.h>
#include <stdlib.h>
#include <stdio.h>
#include <string.h>
#include <math.h>
#include <omp.h>
#define NS 4
#define MAXM 512
#define MAXT 64
#define BANDA 36
#define PI 3.14159265f
typedef struct{int nv,nt; float*p,*n,*a; int32_t*t,*m;} Malha;
typedef struct{float cor[3],rug,metal,emi; int32_t tipo; float par[9];} Mat;            // 16 palavras
typedef struct{int32_t malha; float m[12]; float par[8]; int32_t semsombra,oculta,pad;} Inst; // 24 palavras
typedef struct{
  float cam[3],r[3],u[3],f[3],k,asp;
  float sol[3],csol[3],zen[3],hor[3],amb[3];
  float fogd,fogmax,tempo,exp;
  float sm[12],smtam; int32_t tem_sm,fundo,nluz;
  float luz[8][8];
  float nuv[12];          // altura, escala, cobertura, corte, dx, dz, forca, escala2, cobertura2, altura2, -, -
  float chao[16];         // tex perto(id), meia largura, cx, cz, tex longe(id), meia largura, cx, cz, brilho, mar(1), ondas, molhado...
  double terra[16];       // centro xyz, raio, matriz 3x3 (local->fixo), nuvem extra, brilho noite, atm
  int32_t ttex[8];        // dia, noite, nuvens, dia recorte, noite recorte
  float trec[8];          // recorte: lon0, lat1, lon1, lat0 (dia e noite iguais)
  float estrela;
} Quadro;
typedef struct{int w,h,nl,ch; uint8_t*l[16]; int lw[16],lh[16];} Tex;
static Malha ML[MAXM]; static int nML=0; static Mat MT[512]; static Tex TX[MAXT]; static int nTX=0;
static int W=0,H=0; static float *Z[NS]; static int32_t *ID[NS]; static float *COR,*PROF; static float *SMZ; static int SMN=0;
static float LIN[256]; static float *N2=0; static float *N3=0; // ruido 2D 1024 (4 oitavas) e 3D 64
#define N2S 1024
#define N3S 64
static const float SP[4][2]={{.375f,.125f},{.875f,.375f},{.125f,.625f},{.625f,.875f}};
static inline float cl(float x,float a,float b){return x<a?a:x>b?b:x;}
static inline float sat(float x){return x<0?0:x>1?1:x;}
static inline float suave(float a,float b,float x){x=sat((x-a)/(b-a)); return x*x*(3-2*x);}
static inline float dot3(const float*a,const float*b){return a[0]*b[0]+a[1]*b[1]+a[2]*b[2];}
static inline float mix(float a,float b,float t){return a+(b-a)*t;}
static inline uint32_t hs(uint32_t x){x^=x>>16;x*=0x7feb352d;x^=x>>15;x*=0x846ca68b;x^=x>>16;return x;}
static inline float h2(int x,int y){return (hs((uint32_t)x*73856093u^(uint32_t)y*19349663u)&0xffffff)/16777216.f;}
static inline float h3(int x,int y,int z){return (hs((uint32_t)x*73856093u^(uint32_t)y*19349663u^(uint32_t)z*83492791u)&0xffffff)/16777216.f;}
void e_ini(int w,int h){
  for(int i=0;i<256;i++){float c=i/255.f; LIN[i]=c<=.04045f?c/12.92f:powf((c+.055f)/1.055f,2.4f);}
  if(W){for(int s=0;s<NS;s++){free(Z[s]);free(ID[s]);} free(COR);free(PROF);}
  W=w;H=h; size_t n=(size_t)w*h; for(int s=0;s<NS;s++){Z[s]=aligned_alloc(64,(n*4+63)/64*64);ID[s]=aligned_alloc(64,(n*4+63)/64*64);} COR=aligned_alloc(64,(n*16+63)/64*64); PROF=aligned_alloc(64,(n*4+63)/64*64);
  if(!N2){ // ruido 2D que emenda nas bordas
    N2=malloc(N2S*N2S*4); 
    #pragma omp parallel for
    for(int y=0;y<N2S;y++)for(int x=0;x<N2S;x++){float s=0,a=.5f,t=0;for(int o=0;o<6;o++){int g=8<<o; float fx=x*(float)g/N2S,fy=y*(float)g/N2S; int ix=(int)fx,iy=(int)fy; float u=fx-ix,v=fy-iy; u=u*u*u*(u*(u*6-15)+10); v=v*v*v*(v*(v*6-15)+10); int x1=(ix+1)%g,y1=(iy+1)%g; float q=mix(mix(h3(ix,iy,o),h3(x1,iy,o),u),mix(h3(ix,y1,o),h3(x1,y1,o),u),v); s+=a*q;t+=a;a*=.55f;} N2[y*N2S+x]=s/t;}
    float mn=9,mx=-9; for(int i=0;i<N2S*N2S;i++){if(N2[i]<mn)mn=N2[i];if(N2[i]>mx)mx=N2[i];} for(int i=0;i<N2S*N2S;i++)N2[i]=(N2[i]-mn)/(mx-mn);
    N3=malloc(N3S*N3S*N3S*4);
    #pragma omp parallel for
    for(int z=0;z<N3S;z++)for(int y=0;y<N3S;y++)for(int x=0;x<N3S;x++){float s=0,a=.5f,t=0;for(int o=0;o<4;o++){int g=4<<o; float fx=x*(float)g/N3S,fy=y*(float)g/N3S,fz=z*(float)g/N3S; int ix=(int)fx,iy=(int)fy,iz=(int)fz; float u=fx-ix,v=fy-iy,w_=fz-iz; u=u*u*(3-2*u);v=v*v*(3-2*v);w_=w_*w_*(3-2*w_); float c[2]; for(int k=0;k<2;k++){int zz=(iz+k)%g+o*97; c[k]=mix(mix(h3(ix,iy,zz),h3((ix+1)%g,iy,zz),u),mix(h3(ix,(iy+1)%g,zz),h3((ix+1)%g,(iy+1)%g,zz),u),v);} s+=a*mix(c[0],c[1],w_);t+=a;a*=.5f;} N3[(z*N3S+y)*N3S+x]=s/t;}
  }
}
static inline float n2(float x,float y){x=(x-floorf(x))*N2S;y=(y-floorf(y))*N2S;int ix=(int)x,iy=(int)y;float u=x-ix,v=y-iy;ix&=N2S-1;iy&=N2S-1;int x1=(ix+1)&(N2S-1),y1=(iy+1)&(N2S-1);return mix(mix(N2[iy*N2S+ix],N2[iy*N2S+x1],u),mix(N2[y1*N2S+ix],N2[y1*N2S+x1],u),v);}
static inline float n3(float x,float y,float z){x=(x-floorf(x))*N3S;y=(y-floorf(y))*N3S;z=(z-floorf(z))*N3S;int ix=(int)x,iy=(int)y,iz=(int)z;float u=x-ix,v=y-iy,w=z-iz;ix&=63;iy&=63;iz&=63;int x1=(ix+1)&63,y1=(iy+1)&63,z1=(iz+1)&63;
#define A3(a,b,c) N3[((c)*N3S+(b))*N3S+(a)]
 return mix(mix(mix(A3(ix,iy,iz),A3(x1,iy,iz),u),mix(A3(ix,y1,iz),A3(x1,y1,iz),u),v),mix(mix(A3(ix,iy,z1),A3(x1,iy,z1),u),mix(A3(ix,y1,z1),A3(x1,y1,z1),u),v),w);}
float* e_cor(void){return COR;} float* e_prof(void){return PROF;}
int e_malha(int nv,const float*p,const float*n,const float*a,int nt,const int32_t*t,const int32_t*m){Malha*M=&ML[nML]; M->nv=nv;M->nt=nt; M->p=malloc(nv*12);memcpy(M->p,p,nv*12);M->n=malloc(nv*12);memcpy(M->n,n,nv*12);M->a=malloc(nv*16);memcpy(M->a,a,nv*16);M->t=malloc(nt*12);memcpy(M->t,t,nt*12);M->m=malloc(nt*4);memcpy(M->m,m,nt*4);return nML++;}
void e_mat(int i,const Mat*m){MT[i]=*m;}
int e_tex(const uint8_t*d,int w,int h,int ch){Tex*t=&TX[nTX]; t->ch=ch;t->w=w;t->h=h;t->nl=0; t->l[0]=malloc((size_t)w*h*ch);memcpy(t->l[0],d,(size_t)w*h*ch);t->lw[0]=w;t->lh[0]=h;t->nl=1;
  while((w>2||h>2)&&t->nl<15){int k=t->nl,nw=w>1?w/2:1,nh=h>1?h/2:1; uint8_t*o=malloc((size_t)nw*nh*ch),*s=t->l[k-1];
    #pragma omp parallel for
    for(int y=0;y<nh;y++)for(int x=0;x<nw;x++)for(int c=0;c<ch;c++){int x0=x*2,y0=y*2,x1=x0+1<w?x0+1:x0,y1=y0+1<h?y0+1:y0; o[((size_t)y*nw+x)*ch+c]=(s[((size_t)y0*w+x0)*ch+c]+s[((size_t)y0*w+x1)*ch+c]+s[((size_t)y1*w+x0)*ch+c]+s[((size_t)y1*w+x1)*ch+c]+2)/4;}
    t->l[k]=o;t->lw[k]=nw;t->lh[k]=nh;t->nl++;w=nw;h=nh;}
  return nTX++;}
static void tx(const Tex*t,float u,float v,float lod,int volta,float*o){ // bilinear nos dois niveis
  lod=cl(lod,0,t->nl-1.001f); int l0=(int)lod; float fl=lod-l0; float tmp[2][4];
  for(int k=0;k<2;k++){int l=l0+k; if(l>=t->nl)l=t->nl-1; int w=t->lw[l],h=t->lh[l]; float x=u*w-.5f,y=v*h-.5f; float fx=floorf(x),fy=floorf(y); int ix=(int)fx,iy=(int)fy; float a=x-fx,b=y-fy; int x0,x1,y0,y1;
    if(volta){x0=((ix%w)+w)%w;x1=(x0+1)%w;}else{x0=ix<0?0:ix>=w?w-1:ix;x1=ix+1<0?0:ix+1>=w?w-1:ix+1;} y0=iy<0?0:iy>=h?h-1:iy;y1=iy+1<0?0:iy+1>=h?h-1:iy+1;
    const uint8_t*d=t->l[l]; int c=t->ch; for(int q=0;q<c;q++){float A=LIN[d[((size_t)y0*w+x0)*c+q]],B=LIN[d[((size_t)y0*w+x1)*c+q]],C=LIN[d[((size_t)y1*w+x0)*c+q]],D=LIN[d[((size_t)y1*w+x1)*c+q]]; tmp[k][q]=mix(mix(A,B,a),mix(C,D,a),b);} for(int q=c;q<4;q++)tmp[k][q]=1; if(fl<.01f){memcpy(tmp[1],tmp[0],16);break;}}
  for(int q=0;q<4;q++)o[q]=mix(tmp[0][q],tmp[1][q],fl);}

// ---------------------------------------------------------------- ceu
static float SOMBNUV=1;
static void ceu(const Quadro*q,const float*d,float rug,float*o){
  float y=d[1],mu=dot3(d,q->sol); float yy=y<0?0:y; float g=powf(yy,.42f+.25f*rug); for(int c=0;c<3;c++)o[c]=mix(q->hor[c],q->zen[c],g);
  if(y<0){float k=sat(-y*4/(0.25f+rug)); for(int c=0;c<3;c++)o[c]=mix(o[c],q->amb[c],k);}
  float m=sat(mu); float m4=m*m;m4*=m4; float m32=m4*m4;m32*=m32; m32*=m32; float hz=powf(1-sat(fabsf(y)),6); 
  for(int c=0;c<3;c++)o[c]+=q->csol[c]*(.055f*m4+.10f*m32*(1-rug)+.05f*hz*m4);
}
static void ceu_fundo(const Quadro*q,const float*ro,const float*d,float*o){
  ceu(q,d,0,o); float mu=dot3(d,q->sol);
  for(int cam=0;cam<2;cam++){ float alt=cam?q->nuv[9]:q->nuv[0],esc=cam?q->nuv[7]:q->nuv[1],cob=cam?q->nuv[8]:q->nuv[2]; if(cob<=0||alt<=0) continue; float dy=alt-ro[1]; if(dy*d[1]<=1e-4f) continue; float t=dy/d[1]; if(t<0) continue; 
    float px=(ro[0]+d[0]*t+q->nuv[4]*(1+cam*.4f)),pz=(ro[2]+d[2]*t+q->nuv[5]*(1+cam*.4f)); float s=1/esc; float a,b;
    if(!cam){a=n2(px*s,pz*s)*.62f+n2(px*s*3.1f+.37f,pz*s*3.1f+.11f)*.28f+n2(px*s*9.3f,pz*s*9.3f)*.10f;} else {a=n2(px*s*.35f,pz*s*1.6f)*.6f+n2(px*s*1.3f+.2f,pz*s*4.2f)*.4f;}
    float dens=suave(1-cob,1-cob+q->nuv[3]*(cam?2.2f:1.f),a); float longe=exp2f(-t/(cam?46000.f:17000.f)); dens*=longe*sat(fabsf(d[1])*14);
    if(dens<=.002f) continue; b=!cam?n2(px*s-q->sol[0]*.05f,pz*s-q->sol[2]*.05f)*.62f+n2((px*s-q->sol[0]*.05f)*3.1f+.37f,(pz*s-q->sol[2]*.05f)*3.1f+.11f)*.28f:a; float luz=sat(.55f+(a-b)*3.2f); float prata=powf(sat(mu),12)*.9f;
    float al=dens*q->nuv[6]*(cam?.55f:1.f); for(int c=0;c<3;c++){float col=q->csol[c]*(.30f+.30f*luz+prata*(1-dens*.6f))+q->zen[c]*.55f+q->hor[c]*.18f; o[c]=mix(o[c],col,sat(al));}}
  float ds=mu-.99994f; if(mu>.9985f){float g=suave(.99990f,.99997f,mu); for(int c=0;c<3;c++)o[c]+=q->csol[c]*(g*38.f+.9f*suave(.9985f,1.f,mu));} (void)ds;
}
static inline float sombra(const Quadro*q,const float*p,float bias){ if(!q->tem_sm) return 1; const float*m=q->sm; float x=m[0]*p[0]+m[1]*p[1]+m[2]*p[2]+m[3],y=m[4]*p[0]+m[5]*p[1]+m[6]*p[2]+m[7],z=m[8]*p[0]+m[9]*p[1]+m[10]*p[2]+m[11]+bias; if(x<3||y<3||x>=SMN-4||y>=SMN-4) return 1;
  float s=0; static const float K[8][2]={{-.9f,-.3f},{.3f,-.9f},{.9f,.3f},{-.3f,.9f},{-.45f,.35f},{.35f,.45f},{.45f,-.35f},{-.35f,-.45f}}; for(int k=0;k<8;k++){float X=x+K[k][0]*1.9f,Y=y+K[k][1]*1.9f; int ix=(int)X,iy=(int)Y; s+=SMZ[(size_t)iy*SMN+ix]>z?0:1;} return s*.125f;}
static void luzes(const Quadro*q,const float*p,const float*n,float*o){ o[0]=o[1]=o[2]=0; for(int i=0;i<q->nluz;i++){const float*l=q->luz[i]; float v[3]={l[0]-p[0],l[1]-p[1],l[2]-p[2]}; float d2=dot3(v,v),d=sqrtf(d2)+1e-4f; float nl=n?sat((dot3(n,v)/d+.25f)/1.25f):.6f; float k=nl/(d2/(l[6]*l[6])+1); for(int c=0;c<3;c++)o[c]+=l[3+c]*k;}}

// ---------------------------------------------------------------- Terra vista do alto
static void terra(const Quadro*q,const float*ro,const float*d,float*o,float*dist){
  const double*T=q->terra; double ox=ro[0]-T[0],oy=ro[1]-T[1],oz=ro[2]-T[2],R=T[3]; double r2=ox*ox+oy*oy+oz*oz,b=ox*d[0]+oy*d[1]+oz*d[2],c=r2-R*R,dl=b*b-c; o[0]=o[1]=o[2]=0; *dist=1e12f;
  const float*S=q->sol; float atm=(float)T[15];
  if(dl>0&&b<0){ double t=-b-sqrt(dl); if(t>0){ *dist=(float)t; double hx=(ox+d[0]*t)/R,hy=(oy+d[1]*t)/R,hz=(oz+d[2]*t)/R; float n[3]={(float)hx,(float)hy,(float)hz}; const double*M=T+4; double ex=M[0]*hx+M[1]*hy+M[2]*hz,ey=M[3]*hx+M[4]*hy+M[5]*hz,ez=M[6]*hx+M[7]*hy+M[8]*hz; float lat=(float)asin(ez<-1?-1:ez>1?1:ez),lon=(float)atan2(ey,ex); float la=lat*180/PI,lo=lon*180/PI; float cv=-dot3(n,d); cv=cv<.03f?.03f:cv; float pe=(float)t*2/(q->k*H); // metros por pixel
      float u=lo/360+.5f,v=.5f-la/180; float dia[4],noi[4]={0,0,0,1},nu[4]={0}; 
      float mpp=pe/sqrtf(cv); const Tex*A=&TX[q->ttex[0]]; float lod=log2f(mpp/(40075000.f/A->w)+1e-6f); int rec=0; const float*rc=q->trec; if((q->ttex[3]>=0||q->ttex[4]>=0)&&lo>rc[0]&&lo<rc[2]&&la<rc[1]&&la>rc[3]) rec=1;
      tx(A,u,v,lod,1,dia); if(rec&&q->ttex[3]>=0){const Tex*B=&TX[q->ttex[3]]; float ur=(lo-rc[0])/(rc[2]-rc[0]),vr=(rc[1]-la)/(rc[1]-rc[3]); float bo=fminf(fminf(ur,1-ur),fminf(vr,1-vr)); float d2[4]; tx(B,ur,vr,log2f(mpp/((rc[2]-rc[0])*111320.f*cosf(lat)/B->w)+1e-6f),0,d2); float k=suave(0,.04f,bo); for(int z=0;z<3;z++)dia[z]=mix(dia[z],d2[z],k);}
      if(q->ttex[1]>=0){const Tex*N=&TX[q->ttex[1]]; tx(N,u,v,log2f(mpp/(40075000.f/N->w)+1e-6f)-1.f,1,noi); if(rec&&q->ttex[4]>=0){const Tex*B=&TX[q->ttex[4]]; float ur=(lo-rc[0])/(rc[2]-rc[0]),vr=(rc[1]-la)/(rc[1]-rc[3]); float bo=fminf(fminf(ur,1-ur),fminf(vr,1-vr)); float d2[4]; tx(B,ur,vr,log2f(mpp/((rc[2]-rc[0])*111320.f*cosf(lat)/B->w)+1e-6f)-1.6f,0,d2); float k=suave(0,.04f,bo); for(int z=0;z<3;z++)noi[z]=mix(noi[z],d2[z],k);}}
      float nuvem=0; if(q->ttex[2]>=0){const Tex*N=&TX[q->ttex[2]]; tx(N,u+(float)T[13],v,log2f(mpp/(40075000.f/N->w)+1e-6f),1,nu); float det=n2(lo*.9f,la*.9f)*.55f+n2(lo*4.1f,la*4.1f)*.30f+n2(lo*17.f,la*17.f)*.15f; float base=sqrtf(nu[0]); float pd=mix(det,.5f,sat(mpp/9000-.2f)); nuvem=sat(base*1.35f*(.35f+1.3f*pd)-.13f); nuvem=suave(.02f,.75f,nuvem);}
      float nl=dot3(n,S),luz=suave(-.10f,.22f,nl)*sat(nl*1.1f+.12f),oce=sat((dia[2]-dia[0]*1.05f)*9)*sat(1.6f-dia[1]*14);
      float h[3]={S[0]-d[0],S[1]-d[1],S[2]-d[2]}; float hl=1/sqrtf(dot3(h,h)); float nh=sat(dot3(n,h)*hl); float gl=oce*(1-nuvem)*(powf(nh,60)*.55f+powf(nh,600)*2.2f)*sat(nl*4+.2f);
      float tar=suave(.30f,-.02f,nl); float ts[3]={1.f,mix(1,.62f,tar),mix(1,.36f,tar)}; float noite=suave(.02f,-.14f,nl)*(float)T[14];
      for(int z=0;z<3;z++){float sup=dia[z]*1.15f*q->csol[z]*luz*ts[z]+gl*q->csol[z]*ts[z]; float nb=(.80f*luz+.012f)*q->csol[z]*ts[z]; float x=mix(sup,nb,nuvem); float cid=z==0?noi[0]:z==1?noi[1]*.86f:noi[2]*.62f; cid=cid*cid*2.6f+cid*.35f; x+=cid*noite*(1-nuvem*.75f); float lu=(dia[z]*.9f*(1-nuvem)+.55f*nuvem)*(z==0?.0190f:z==1?.0255f:.0440f) /* luar: a Lua estava quase cheia naquela noite */; o[z]=x+((z==2?.0030f:.0012f)+lu)*noite;}
      float ca=1-expf(-atm*.085f/cv); float az[3]={.20f,.42f,1.0f}; float ls=suave(-.16f,.30f,nl); for(int z=0;z<3;z++){float a=ca*(z==0?.62f:z==1?.82f:1.f); float cor=mix(az[z],z==0?1.f:z==1?.50f:.22f,tar*.75f)*q->csol[z]*.62f*ls; o[z]=o[z]*(1-a)+cor*a;}
      return; }}
  // so ceu: estrelas e a faixa azul do ar
  { float e=0,co[3]={0,0,0}; float px=2/(q->k*H); for(int k=0;k<2;k++){float N_=k?150.f:70.f; float p[3]={d[0]*N_,d[1]*N_,d[2]*N_}; int ix=(int)floorf(p[0]),iy=(int)floorf(p[1]),iz=(int)floorf(p[2]); float r=h3(ix+500,iy+500,iz+500+k*7919); if(r>(k?.955f:.93f)){ float c[3]={ix+.5f+.5f*(h3(ix,iy,iz+17)-.5f),iy+.5f+.5f*(h3(ix,iy,iz+27)-.5f),iz+.5f+.5f*(h3(ix,iy,iz+47)-.5f)}; float l=1/sqrtf(dot3(c,c)+1e-6f); float v[3]={d[0]-c[0]*l,d[1]-c[1]*l,d[2]-c[2]*l}; float d2=dot3(v,v)/(px*px); float m=powf(h3(ix,iy,iz+37),9)*(k?1.2f:3.4f)+.05f; float g=m*expf(-d2/.62f); float t=h3(ix,iy,iz+57); e+=g; co[0]+=g*(t>.7f?1.15f:t<.25f?.82f:1);co[1]+=g*.97f;co[2]+=g*(t<.25f?1.25f:t>.7f?.75f:1);}} for(int z=0;z<3;z++)o[z]+=co[z]*q->estrela*1.6f; }
  double tm=-b; double mx=ox+d[0]*tm,my=oy+d[1]*tm,mz=oz+d[2]*tm; double rm=sqrt(mx*mx+my*my+mz*mz); double alt=(tm>0?rm:sqrt(r2))-R; if(alt<260000){ float n[3]={(float)(mx/rm),(float)(my/rm),(float)(mz/rm)}; if(tm<=0){double rr=sqrt(r2);n[0]=ox/rr;n[1]=oy/rr;n[2]=oz/rr;} float nl=dot3(n,S); float x=(float)alt/1000; float dens=expf(-x/9.5f)*.95f+expf(-x/26.f)*.20f; float ls=suave(-.20f,.20f,nl); float tar=suave(.20f,-.10f,nl); float bx=sat(x/34); for(int z=0;z<3;z++){float cz=mix(z==0?.72f:z==1?.88f:1.f,z==0?.10f:z==1?.30f:1.f,bx); float cq=mix(z==0?1.f:z==1?.52f:.20f,z==0?.22f:z==1?.34f:.85f,sat(x/26)); o[z]+=mix(cz,cq,tar)*dens*ls*q->csol[z]*atm*.85f;}}
  if(alt<130000&&tm>0){ float n[3]={(float)(mx/rm),(float)(my/rm),(float)(mz/rm)}; float x=(float)alt/1000; float no=suave(.05f,-.18f,dot3(n,S)); float g=expf(-powf((x-94)/5.5f,2))*.034f+expf(-x/14.f)*.030f; o[0]+=g*.55f*no*(float)T[14];o[1]+=g*1.0f*no*(float)T[14];o[2]+=g*(x<60?1.5f:.55f)*no*(float)T[14]; }
  float mu=dot3(d,S); if(mu>.99f){float g=suave(.999955f,.99998f,mu); for(int z=0;z<3;z++)o[z]+=q->csol[z]*(g*60+.6f*powf(sat((mu-.99f)*100),24));}
}
// ---------------------------------------------------------------- chao plano (base, praia, mar)
static void chao(const Quadro*q,const float*ro,const float*d,float t,float*o){
  float p[3]={ro[0]+d[0]*t,0,ro[2]+d[2]*t}; float cv=fabsf(d[1])+1e-3f; float mpp=t*2/(q->k*H)/sqrtf(cv); float a[4]={.2f,.2f,.2f,1},b[4]={.2f,.2f,.2f,0}; const float*C=q->chao; float agua=0;
  if(C[4]>=0){const Tex*T=&TX[(int)C[4]]; float u=(p[0]-C[6])/(2*C[5])+.5f,v=(p[2]-C[7])/(2*C[5])+.5f; tx(T,u,v,log2f(mpp/(2*C[5]/T->w)+1e-6f),0,a); float f=n2(p[0]*.0021f,p[2]*.0021f)*.5f+n2(p[0]*.011f,p[2]*.011f)*.5f; float k=1+(f-.5f)*.55f*sat(1.5f-mpp/40); for(int z=0;z<3;z++)a[z]*=k;}
  if(C[0]>=0){const Tex*T=&TX[(int)C[0]]; float u=(p[0]-C[2])/(2*C[1])+.5f,v=(p[2]-C[3])/(2*C[1])+.5f; float bo=fminf(fminf(u,1-u),fminf(v,1-v)); if(bo>0){tx(T,u,v,log2f(mpp/(2*C[1]/T->w)+1e-6f),0,b); float k=suave(0,.10f,bo); for(int z=0;z<4;z++)a[z]=mix(a[z],b[z],k);} }
  agua=1-a[3]; float gr=n2(p[0]*.021f,p[2]*.021f)*.45f+n2(p[0]*.09f,p[2]*.09f)*.35f+n2(p[0]*.47f,p[2]*.47f)*.20f; float kg=1+(gr-.5f)*.85f*sat(1.25f-mpp*.55f); float n[3]={0,1,0}; float som=sombra(q,p,.35f); float lz[3]; luzes(q,p,n,lz); float nl=sat(q->sol[1]);
  float seca[3]; for(int z=0;z<3;z++)seca[z]=a[z]*kg*(q->csol[z]*nl*som*.95f+q->zen[z]*.62f+q->hor[z]*.16f+lz[z]);
  if(agua>.01f){ // agua: ondas pequenas de verdade; de longe elas viram aspereza (reflexo borrado), nao manchas
    float e=C[10], mar=suave(-60,40,p[0]-430); float am=mix(.10f,.34f,mar)*e; float k1=sat(1.4f-mpp*.55f),k2=sat(1.4f-mpp*2.6f),k3=sat(1.5f-mpp*.05f); float tt=q->tempo;
    float ax=(n2(p[0]*.0031f+tt*.0020f,p[2]*.0052f)-.5f)*.55f*k3*mar+(n2(p[0]*.0113f+tt*.0060f,p[2]*.0187f-tt*.0031f)-.5f)*k1+(n2(p[0]*.047f-tt*.019f,p[2]*.071f+tt*.013f)-.5f)*.8f*k2;
    float az=(n2(p[0]*.0036f+.41f,p[2]*.0047f+tt*.0016f)-.5f)*.40f*k3*mar+(n2(p[0]*.0143f+.27f,p[2]*.0121f+tt*.0052f)-.5f)*.8f*k1+(n2(p[0]*.053f+.63f,p[2]*.061f-tt*.017f)-.5f)*.7f*k2;
    float wn[3]={ax*am,1,az*am}; float l=1/sqrtf(dot3(wn,wn)); for(int z=0;z<3;z++)wn[z]*=l; float dn=dot3(d,wn); float rf[3]={d[0]-2*dn*wn[0],d[1]-2*dn*wn[1],d[2]-2*dn*wn[2]}; float br=am*(1-.45f*k1); rf[1]=fabsf(rf[1])*(1-br)+br*.55f; l=1/sqrtf(dot3(rf,rf)); for(int z=0;z<3;z++)rf[z]*=l; float cs=sat(-dn); cs=mix(cs,1,br*.35f); float fr=.02f+.98f*powf(1-cs,5); float sk[3]; ceu(q,rf,.25f,sk); float mu=sat(dot3(rf,q->sol)); float pw=mix(260,26,sat(br*3.2f)); float gl=(powf(mu,pw)*mix(3.2f,.55f,sat(br*3.2f))+powf(mu,9)*.05f)*som;
    for(int z=0;z<3;z++){float fundo=a[z]*(q->csol[z]*nl*.42f*som+q->zen[z]*.55f+lz[z]*.5f); float w=fundo*(1-fr)+sk[z]*fr+gl*q->csol[z]*.6f*(.25f+fr*3); seca[z]=mix(seca[z],w,sat(agua));}}
  float fg=(1-expf(-t/q->fogd))*q->fogmax; float hd[3]={d[0],.015f,d[2]}; float hl=1/sqrtf(dot3(hd,hd)); for(int z=0;z<3;z++)hd[z]*=hl; float hc[3]; ceu(q,hd,0,hc); for(int z=0;z<3;z++)o[z]=mix(seca[z],hc[z],fg);
}
static void fundo(const Quadro*q,const float*ro,const float*d,float*o,float*dist){
  if(q->fundo==1){terra(q,ro,d,o,dist);return;} if(q->fundo==2){o[0]=q->hor[0];o[1]=q->hor[1];o[2]=q->hor[2];*dist=1e12f;return;}
  if(d[1]<-1e-5f&&ro[1]>0){float t=-ro[1]/d[1]; if(t<400000){*dist=t; chao(q,ro,d,t,o);return;}}
  *dist=1e12f; ceu_fundo(q,ro,d,o);
}
// reflexo do mundo na chapa de aco
static void reflexo(const Quadro*q,const float*p,const float*r,float rug,float*o){
  if(q->fundo==1){ // no espaco: Terra embaixo, preto em cima
    const float*S=q->sol; double up[3]={p[0]-q->terra[0],p[1]-q->terra[1],p[2]-q->terra[2]}; double l=sqrt(up[0]*up[0]+up[1]*up[1]+up[2]*up[2]); float U[3]={(float)(up[0]/l),(float)(up[1]/l),(float)(up[2]/l)}; float y=dot3(r,U); float hz=-sqrtf(fmaxf(0,1-(float)(q->terra[3]*q->terra[3]/(l*l)))); float k=suave(hz+.10f+rug*.35f,hz-.10f-rug*.35f,y); float nl=dot3(U,S); float ls=suave(-.18f,.25f,nl+ (y-hz)*.12f); float az[3]={.20f,.30f,.44f}; float bri=expf(-fabsf(y-hz)*16)*.8f; for(int z=0;z<3;z++)o[z]=(az[z]*k+ (z==0?.35f:z==1?.55f:1.f)*bri*.55f)*ls*q->csol[z]+.004f; return; }
  ceu(q,r,rug,o); if(q->nuv[2]>0&&r[1]>.02f){float t=1200/r[1]; float a=n2((p[0]+r[0]*t)/6000.f,(p[2]+r[2]*t)/6000.f); float k=suave(1-q->nuv[2],1.05f,a)*.6f*sat(r[1]*5); for(int z=0;z<3;z++)o[z]=mix(o[z],q->csol[z]*.45f+q->hor[z]*.4f,k*(1-rug*.5f));}
}
#define LINHA(v,per,larg,fw) ({float _x=(v)/(per); _x=fabsf(_x-floorf(_x)-.5f); _x=(.5f-_x)*(per); sat(((larg)*.5f+(fw)*.5f-_x)/(fw))*fminf(1,(larg)/(fw));})
static void hexa(float x,float y,float s,int*ix,int*iy,float*borda){ // hexagono de lado a lado s
  float a=x/s,b=y/(s*.8660254f); int r0=(int)floorf(b); float best=9,b2=9; int bi=0,bj=0; for(int j=r0;j<=r0+1;j++){float off=(j&1)?.5f:0; int i=(int)floorf(a-off+.5f); for(int k=i-1;k<=i+1;k++){float dx=(a-(k+off))*s,dy=(b-j)*s*.8660254f; float d=dx*dx+dy*dy; if(d<best){b2=best;best=d;bi=k;bj=j;}else if(d<b2)b2=d;}} *ix=bi;*iy=bj;*borda=(sqrtf(b2)-sqrtf(best))*.5f;}
static void pintar(const Quadro*q,const Mat*m,const Inst*I,const float*p,float*n,const float*a,const float*v,float dist,float*o,float*alfa){
  // a[0]=u (m em volta), a[1]=altura (m), a[2]=oclusao, a[3]=extra ; v = direcao do olhar
  float fw=dist*2/(q->k*H); float nv=-dot3(n,v); if(nv<0){n[0]=-n[0];n[1]=-n[1];n[2]=-n[2];nv=-nv;} nv=nv<.02f?.02f:nv; const float*S=q->sol; float som=sombra(q,p,.05f+.02f*fw); float oc=a[2]; float cor[3]={m->cor[0],m->cor[1],m->cor[2]}; float rug=m->rug,met=m->metal; float emi[3]={0,0,0}; *alfa=1;
  if(m->tipo==1){ // aco inox com aneis soldados
    float ger=m->par[0]>0?m->par[0]:1.83f; float an=floorf(a[1]/ger); float w1=n2(a[0]*.021f+an*.37f,a[1]*.035f+an*.11f)-.5f,w2=n2(a[0]*.055f+an*.7f+.3f,a[1]*.05f)-.5f; float tg[3]={-n[2],0,n[0]}; float tl=1/sqrtf(tg[0]*tg[0]+tg[2]*tg[2]+1e-6f); float am=.050f*sat(1.3f-fw*1.2f); for(int z=0;z<3;z++)n[z]+=tg[z]*tl*w1*am; n[1]+=w2*am*.9f; float l=1/sqrtf(dot3(n,n)); for(int z=0;z<3;z++)n[z]*=l; nv=-dot3(n,v);nv=nv<.02f?.02f:nv;
    float sol=LINHA(a[1],ger,.028f,fw); float ch=h2((int)an,17)*.10f; float mancha=n2(a[0]*.05f,a[1]*.012f)*.6f+n2(a[0]*.21f,a[1]*.04f)*.4f; float k=(.93f+ch)*(.86f+.28f*mancha)*(1-.55f*sol); for(int z=0;z<3;z++)cor[z]*=k; rug=m->rug+.10f*mancha+.25f*sol;
    if(I->par[6]>0){ const Tex*Tq=&TX[(int)I->par[6]-1]; float uu=.5f-(a[0]-m->par[1])/m->par[3],vv=.5f-(a[1]-m->par[2])/m->par[4]; if(uu>0&&uu<1&&vv>0&&vv<1){float t[4]; tx(Tq,uu,vv,log2f(fw/(m->par[3]/Tq->w)+1e-6f),0,t); float al=t[3]*.94f; for(int z=0;z<3;z++)cor[z]=mix(cor[z],t[z],al); met=mix(met,0,al); rug=mix(rug,.5f,al);} }
    float fre=I->par[0]*sat(n2(a[0]*.02f+.3f,a[1]*.011f)*1.3f+n2(a[0]*.13f,a[1]*.05f)*.55f-.42f); if(fre>0){float g=sat(fre*1.6f); for(int z=0;z<3;z++)cor[z]=mix(cor[z],z==2?.86f:.80f,g); met=mix(met,0,g); rug=mix(rug,.95f,g);}
    float ful=I->par[1]*sat(expf(-fmaxf(a[1]-I->par[2],0)/fmaxf(I->par[3],1))*(1.15f+.9f*(n2(a[0]*.04f,a[1]*.015f)-.5f))); if(ful>0){ful=sat(ful); for(int z=0;z<3;z++)cor[z]*=mix(1,z==0?.26f:z==1?.21f:.17f,ful); rug=mix(rug,.75f,ful);} }
  else if(m->tipo==2){ // telhas pretas hexagonais
    float s=.295f; int ix,iy; float bo; float det=sat(1.6f-fw*7); hexa(a[0],a[1],s,&ix,&iy,&bo); float r=h2(ix+311,iy+77),r2=h2(ix+5,iy+901); float tom=mix(1,.62f+.85f*r,det); float gap=1-sat((bo-.006f)/(fw*.75f+.004f)); gap*=fminf(1,.012f/(fw+.004f)+.12f)*sat(2.2f-fw*8); for(int z=0;z<3;z++)cor[z]=mix(cor[z]*tom,cor[z]*.35f,gap); rug=mix(m->rug,m->rug*(.7f+.6f*r2),det); n[0]+=(r-.5f)*.045f*det;n[1]+=(r2-.5f)*.045f*det; float l=1/sqrtf(dot3(n,n)); for(int z=0;z<3;z++)n[z]*=l;
    float gr=n2(a[0]*.05f,a[1]*.05f); for(int z=0;z<3;z++)cor[z]*=.75f+.5f*gr; int solta=0; if(I->par[5]>0&&det>0){ if((ix==(int)m->par[1]&&iy==(int)m->par[2])||(ix==(int)m->par[3]&&iy==(int)m->par[4])) solta=1; } if(solta&&gap<.6f){cor[0]=.62f;cor[1]=.60f;cor[2]=.57f;rug=.6f;}
    if(I->par[4]>0){float q_=I->par[4]*(.72f+.5f*gr)*(1-.55f*gap)*(solta?1.7f:1)*sat(oc*1.0f); float T=q_>1.25f?1.25f:q_; T*=1-.5f*sat(.5f-.5f*a[3]); emi[0]=2.5f*T*T*(.25f+.75f*T);emi[1]=1.05f*T*T*T*(.12f+.88f*T);emi[2]=.34f*T*T*T*T*T;} }
  else if(m->tipo==3){ // sino do motor: por dentro acende
    float ac=I->par[6]; float de=m->par[0]; if(de>.5f){float g=ac*(.35f+.65f*sat(a[3])); emi[0]=m->par[1]*g;emi[1]=m->par[2]*g;emi[2]=m->par[3]*g;} else {float bz=sat(a[3]); for(int z=0;z<3;z++)cor[z]*=.8f+.5f*bz; emi[0]=I->par[7]*1.6f*bz*bz;emi[1]=I->par[7]*.42f*bz*bz;emi[2]=I->par[7]*.08f*bz*bz;} }
  else if(m->tipo==4){ float k=m->emi*I->par[7]; for(int z=0;z<3;z++)o[z]=m->cor[z]*k; return; }
  else if(m->tipo==5){ // textura
    float t[4]; tx(&TX[(int)m->par[0]],a[0],a[1],log2f(fw/(m->par[1])+1e-6f),0,t); for(int z=0;z<3;z++)cor[z]*=t[z]; *alfa=t[3]; if(m->emi>0)for(int z=0;z<3;z++)emi[z]=cor[z]*m->emi; }
  else if(m->tipo==6){ float k=.75f+.5f*n2(a[0]*.13f+p[0]*.05f,a[1]*.11f+p[2]*.05f); for(int z=0;z<3;z++)cor[z]*=k; }
  else if(m->tipo==7){ // agua de rio: anda, faz onda e espuma. a = (m ao longo, m de lado, 0 na margem..1 no meio, agitacao)
    float tt=q->tempo, vel=I->par[0], amp=I->par[1], esp=I->par[2], esc=I->par[4]>0?I->par[4]:1.f; float T=6.f; float ag=sat(a[3]); float sx=0,sz=0,fo=0,fg=0;
    float k1=sat(1.5f-fw*.10f),k2=sat(1.5f-fw*.55f),k3=sat(1.4f-fw*2.4f);
    for(int k=0;k<2;k++){ float ph=tt/T+.5f*k; ph-=floorf(ph); float w=1-fabsf(2*ph-1); float d=vel*(.45f+.55f*sat(a[2]*1.5f))*(ph-.5f)*T; float u=(a[0]-d)*esc+k*37.7f,v=a[1]*esc+k*19.3f; {float w1=n2(u*.0013f+.2f,v*.0017f+.9f)-.5f,w2=n2(u*.0016f+.6f,v*.0012f+.4f)-.5f; u+=w1*150;v+=w2*150;}
      sx+=w*((n2(u*.0042f,v*.0061f)-.5f)*1.0f*k1+(n2(u*.017f+.31f,v*.023f+.11f)-.5f)*.9f*k1+(n2(u*.061f+.7f,v*.079f)-.5f)*.8f*k2+(n2(u*.21f,v*.27f+.4f)-.5f)*.6f*k3);
      sz+=w*((n2(u*.0047f+.5f,v*.0056f+.2f)-.5f)*1.0f*k1+(n2(u*.015f+.81f,v*.026f+.51f)-.5f)*.9f*k1+(n2(u*.057f+.2f,v*.083f+.3f)-.5f)*.8f*k2+(n2(u*.19f+.6f,v*.29f)-.5f)*.6f*k3);
      float e1=n2(u*.0065f+.13f,v*.021f+.77f),e2=n2(u*.027f,v*.071f+.3f),e3=n2(u*.11f+.5f,v*.19f); float ld=sat(1.35f-fw*.22f); fo+=w*(e1*.46f+(e2*.34f+e3*.20f)*ld+.27f*(1-ld)); fg+=w*(e2*.5f+e3*.5f);}
    float am=amp*(.55f+1.5f*ag); float t1[3]={sx*am,1,sz*am}; float l=1/sqrtf(dot3(t1,t1)); float N[3]={t1[0]*l,t1[1]*l,t1[2]*l};
    float lim=.80f-.42f*ag-.16f*esp; float mg=expf(-a[2]*9.f)*(.35f+.65f*ag); lim-=.20f*mg; float foam=suave(lim-.06f,lim+.26f,fo); foam=sat(foam*(.35f+.9f*ag+.8f*mg+.35f*esp)); foam=fmaxf(foam,sat((ag-.55f)*2.6f)*(.45f+.55f*sat(fg*1.5f))); {float w1=n2(a[0]*.0021f+.3f-tt*vel*.0004f,a[1]*.0031f+.6f); float wx=(a[0]-tt*vel*.5f)*.0060f+(w1-.5f)*1.6f,wz=a[1]*.0125f+(w1-.5f)*2.4f; float r1=1-fabsf(2*n2(wx,wz)-1); float r2=n2(a[0]*.09f-tt*vel*.045f,a[1]*.11f); float lace=suave(.955f-.02f*esp,.992f,r1+.030f*(r2-.5f))*suave(.46f,.66f,n2(a[0]*.0017f-tt*vel*.0008f+.7f,a[1]*.0043f)); foam=fmaxf(foam,lace*.62f*sat(.35f+esp)*(.55f+.45f*r2)*sat(1.6f-fw*.18f));}
    float dn=dot3(v,N); float rf[3]={v[0]-2*dn*N[0],v[1]-2*dn*N[1],v[2]-2*dn*N[2]}; float br=sat(am*(1.25f-k2)*.9f+.02f); rf[1]=fabsf(rf[1])*(1-br*.5f)+br*.28f; l=1/sqrtf(dot3(rf,rf)); for(int z=0;z<3;z++)rf[z]*=l; float cs=sat(-dn); cs=mix(cs,1,br*.45f); float fr=.02f+.98f*powf(1-cs,5); fr*=.80f; float sk[3]; reflexo(q,p,rf,.22f,sk); if(I->par[5]>0&&rf[2]*I->par[6]>0){ /* paredao/margem refletidos: escurece o reflexo baixo */ float kk=sat(1-rf[1]/I->par[5])*.62f; for(int z=0;z<3;z++)sk[z]=mix(sk[z],q->amb[z]*.45f,kk);} 
    float mu=sat(dot3(rf,S)); float pw=mix(420,30,sat(br*2.6f)); float gl=(powf(mu,pw)*mix(3.4f,.5f,sat(br*2.6f))+powf(mu,10)*.05f)*som*(1-foam);
    float nls=sat(S[1]); float barro=I->par[3]; float cb[3]={mix(cor[0],.315f,barro),mix(cor[1],.170f,barro),mix(cor[2],.076f,barro)}; float raso=expf(-a[2]*14.f)*.30f; float vt=1+(fo-.5f)*.55f; float lz2[3]; luzes(q,p,N,lz2);
    for(int z=0;z<3;z++){ float c0=cb[z]*vt*(1+raso); float x=c0*(q->csol[z]*nls*.62f*som+q->zen[z]*.45f+q->hor[z]*.22f+lz2[z]*.7f); x=x*(1-fr)+sk[z]*fr+gl*q->csol[z]*.20f*(.22f+fr*3)+lz2[z]*fr*1.2f; float cf=(z==0?.80f:z==1?.78f:.74f)*mix(1.f,z==0?.93f:z==1?.80f:.63f,barro*.85f); float fl=cf*(.34f+.98f*sat((fg-.30f)*2.1f)*(.55f+.9f*fo))*(q->csol[z]*(.35f+.65f*sat(dot3(N,S)))*som*.72f+q->zen[z]*.55f+q->hor[z]*.30f+lz2[z]); o[z]=mix(x,fl,foam); }
    if(q->fogd>0){float g=(1-expf(-dist/q->fogd))*q->fogmax; float hd[3]={v[0],fmaxf(v[1],.015f),v[2]}; float hc[3]; ceu(q,hd,.3f,hc); for(int z=0;z<3;z++)o[z]=mix(o[z],hc[z],g);} return; }
  else if(m->tipo==8||m->tipo==11){ // terreno: capim, mata, terra roxa, basalto. a = (rocha, mata, oclusao, terra)
    float h1=n2(p[0]*.0019f,p[2]*.0019f),h2_=n2(p[0]*.0083f+.3f,p[2]*.0083f+.1f),h3_=n2(p[0]*.037f,p[2]*.037f),h4=n2(p[0]*.17f+.2f,p[2]*.17f),h5=n2(p[0]*.71f,p[2]*.71f+.4f); float l4=sat(1.5f-fw*1.1f),l5=sat(1.5f-fw*4.5f); h4=mix(.5f,h4,l4);h5=mix(.5f,h5,l5);
    float cap[3]={mix(.105f,.190f,h2_),mix(.165f,.230f,h2_),mix(.045f,.070f,h3_)}; float mat_[3]={mix(.022f,.060f,h3_),mix(.052f,.105f,h3_),mix(.016f,.030f,h4)}; float ter[3]={mix(.235f,.330f,h3_),mix(.098f,.140f,h3_),mix(.046f,.066f,h4)}; float cam=n2(p[1]*.052f+h2_*.10f,(p[0]+p[2])*.0016f),fis=n2((p[0]-p[2])*.045f,p[1]*.013f),gr=n2((p[0]+p[2])*.09f,p[1]*.21f); {float ing=sat((n[1]-.55f)*3.f); float f1=n2(p[0]*.043f+.2f,p[2]*.031f+h2_*.4f),f2=n2(p[0]*.13f+f1*.5f,p[2]*.11f),f3=n2(p[0]*.37f+.6f,p[2]*.33f); cam=mix(cam,f1,ing);fis=mix(fis,f2,ing);gr=mix(gr,mix(.5f,f3,l4),ing);} float rb=.55f+.65f*(cam*.5f+fis*.3f+gr*.2f); rb*=mix(1,.62f+.76f*n2(p[0]*.31f+p[2]*.07f,p[1]*.63f+p[2]*.29f),l4); float roc[3]={.150f*rb*1.35f,.122f*rb*1.35f,.100f*rb*1.35f};
    float km=m->tipo==11?1.f:sat(a[1]*1.25f+(h3_-.5f)*.9f*(a[1]>.02f)), kr=sat(a[0]*1.3f+(h3_-.5f)*.5f*(a[0]>.03f)), kt=sat(a[3]+(h2_-.5f)*.4f*(a[3]>.02f)); km*=(1-kr); float br=(.80f+.40f*h4)*(.86f+.28f*h5)*(.85f+.3f*h1);
    for(int z=0;z<3;z++){float c=mix(cap[z],mat_[z],km); c=mix(c,ter[z],kt*(1-km)); c=mix(c,roc[z],kr); cor[z]=c*br*m->cor[z];}
    float bx=(n2(p[0]*.055f+.31f,p[2]*.055f)-.5f)*1.5f*km*l4+(n2(p[0]*.19f+.7f,p[2]*.19f)-.5f)*(.35f+1.5f*km)*l4+(n2((p[0]+p[2])*.23f,p[1]*.31f)-.5f)*1.1f*kr*l4, bz=(n2(p[0]*.055f,p[2]*.055f+.63f)-.5f)*1.5f*km*l4+(n2(p[0]*.19f,p[2]*.19f+.27f)-.5f)*(.35f+1.5f*km)*l4+(n2((p[0]-p[2])*.21f+.5f,p[1]*.29f)-.5f)*1.1f*kr*l4; n[0]+=bx*.55f;n[2]+=bz*.55f; float l=1/sqrtf(dot3(n,n)); for(int z=0;z<3;z++)n[z]*=l; oc*=mix(1,.55f+.9f*n2(p[0]*.075f,p[2]*.075f+.2f),km*l4); oc=sat(oc);
    float na=I->par[0]; if(I->par[1]>0){float w=sat(1-(p[1]-na)/I->par[1]); float w2=sat(1-(p[1]-na)/(I->par[1]*.35f)); for(int z=0;z<3;z++)cor[z]=mix(cor[z],ter[z]*.75f,w*.55f*(1-kr*.7f)); for(int z=0;z<3;z++)cor[z]*=1-.55f*w2; rug=mix(rug,.35f,w2*.7f);} rug=fmaxf(rug,.35f); nv=-dot3(n,v); nv=nv<.02f?.02f:nv; }
  else if(m->tipo==9){ // concreto velho de barragem: a[0],a[1] em metros
    float l=sat(1.5f-fw*.9f); float es=n2(a[0]*.021f,a[1]*.0031f),es2=n2(a[0]*.083f+.4f,a[1]*.0071f+.2f),g1=n2(a[0]*.009f+.3f,a[1]*.009f),g2=n2(a[0]*.31f,a[1]*.31f); float k=.70f+.42f*g1+.26f*(es-.5f)*2*.7f+.18f*(es2-.5f)*2*.6f; k*=mix(1,.88f+.24f*g2,l); float esc=sat((es2*.6f+es*.4f-.56f)*4.f)*m->par[2]; k*=1-.42f*esc;
    float li=LINHA(a[1],2.5f,.10f,fw); float ju=m->par[0]>0?LINHA(a[0],m->par[0],.22f,fw):0; k*=1-.22f*li-.40f*ju; for(int z=0;z<3;z++)cor[z]*=k*mix(1,z==0?.96f:z==1?.92f:.82f,esc); float na=I->par[0]; if(I->par[1]>0){float w=sat(1-(p[1]-na)/I->par[1]); for(int z=0;z<3;z++)cor[z]*=1-.5f*w; rug=mix(rug,.4f,w);} }
  else if(m->tipo==10){ // agua descendo a calha: a = (m de lado, m ao longo, dist da parede, brancura)
    float tt=q->tempo,vel=I->par[0]; float u=a[0],w=a[1]-vel*tt; float l=sat(1.5f-fw*.8f),l0=sat(1.4f-fw*.16f); float s1=n2(u*.030f,w*.0036f),s2=n2(u*.115f+.3f,w*.0095f+.1f),s3=n2(u*.37f+.6f,w*.031f),s4=n2(u*.9f,w*.09f); s4=mix(.5f,s4,l); s3=mix(.5f,s3,l0); float s=s1*.30f+s2*.32f+s3*.24f+s4*.14f; float b=sat(a[3]); float br=sat(suave(.62f-.50f*b,.86f-.44f*b,s+.16f*b)); 
    n[0]+=(s2-.5f)*.55f+(s3-.5f)*.5f*l0; n[2]+=(s3-.5f)*.35f; float ln=1/sqrtf(dot3(n,n)); for(int z=0;z<3;z++)n[z]*=ln; float barro=I->par[3]; float df=sat(dot3(n,S)*.75f+.25f)*som; for(int z=0;z<3;z++){ float ba=mix(z==0?.11f:z==1?.16f:.14f,z==0?.26f:z==1?.175f:.095f,barro); float bc=(z==0?.86f:z==1?.84f:.80f)*mix(1,z==0?.985f:z==1?.93f:.83f,barro); float c=mix(ba,bc*(.62f+.62f*s),br); o[z]=c*(q->csol[z]*df*.78f+q->zen[z]*.50f+q->hor[z]*.30f)+(1-br)*sat(dot3(n,S))*.05f*q->csol[z]; } *alfa=1;
    if(q->fogd>0){float g=(1-expf(-dist/q->fogd))*q->fogmax; float hd[3]={v[0],fmaxf(v[1],.015f),v[2]}; float hc[3]; ceu(q,hd,.3f,hc); for(int z=0;z<3;z++)o[z]=mix(o[z],hc[z],g);} return; }
  float nl=dot3(n,S); float dif=sat(nl)*som; float amb[3]; float up=n[1]*.5f+.5f; if(q->fundo==1){double e[3]={p[0]-q->terra[0],p[1]-q->terra[1],p[2]-q->terra[2]};double L=sqrt(e[0]*e[0]+e[1]*e[1]+e[2]*e[2]); float U[3]={(float)(e[0]/L),(float)(e[1]/L),(float)(e[2]/L)}; float dn=.5f-.5f*dot3(n,U); float ls=suave(-.18f,.25f,dot3(U,S)); amb[0]=.20f*dn*ls*q->csol[0]+.006f;amb[1]=.28f*dn*ls*q->csol[1]+.007f;amb[2]=.40f*dn*ls*q->csol[2]+.010f;} else for(int z=0;z<3;z++)amb[z]=mix(q->amb[z],q->zen[z]*.75f+q->hor[z]*.25f,up)*.95f;
  float lz[3]; luzes(q,p,n,lz); float r[3]={v[0]+2*nv*n[0],v[1]+2*nv*n[1],v[2]+2*nv*n[2]}; float env[3]; reflexo(q,p,r,rug,env); float h[3]={S[0]-v[0],S[1]-v[1],S[2]-v[2]}; float hl=1/sqrtf(dot3(h,h)+1e-9f); float nh=sat(dot3(n,h)*hl),vh=sat(-dot3(v,h)*hl); float al=rug*rug+.002f,a2=al*al; float dd=nh*nh*(a2-1)+1; float D=a2/(PI*dd*dd); float vis=.25f/(mix(sat(nl),1,al*.5f)*mix(nv,1,al*.5f)+1e-3f); float fr=powf(1-vh,5),fe=powf(1-nv,5)*(1-rug*.6f);
  float lzr[3]; {float rn[3]={r[0],r[1],r[2]}; luzes(q,p,rn,lzr);} float ocs=sat(oc+.15f);
  for(int z=0;z<3;z++){float f0=mix(.04f,cor[z],met); float F=f0+(1-f0)*fr,Fe=f0+(fmaxf(1-rug,f0)-f0)*fe; float df=cor[z]*(1-met); float spec=fminf(D*vis,40.f)*sat(nl)*som*F; o[z]=df*(q->csol[z]*dif+amb[z]*oc+lz[z])+spec*q->csol[z]+(env[z]*ocs+lzr[z]*.55f)*Fe+emi[z]+m->emi*cor[z]*(m->tipo==5?0:1);}
  if(q->fundo==0&&q->fogd>0){float fg=(1-expf(-dist/q->fogd))*q->fogmax; if(fg>.003f){float hd[3]={v[0],fmaxf(v[1],.015f),v[2]}; float hc[3]; ceu(q,hd,.3f,hc); for(int z=0;z<3;z++)o[z]=mix(o[z],hc[z],fg);}}
}
// ---------------------------------------------------------------- malhas -> tela
typedef struct{float x[3],y[3],iw[3]; int32_t v[3]; int32_t inst,mat; int x0,x1,y0,y1;} Tri;
typedef struct{float w[3],n[3],a[4]; float c[3];} Vt; // mundo, normal, atributos, camera
static Tri*TR=0; static int nTR=0,cTR=0; static Vt*VT=0; static int cVT=0;
static void lado(float*Zs,int32_t*Is,const Tri*t,int ti,int s,int y0,int y1){
  float X[3],Y[3]; for(int i=0;i<3;i++){X[i]=t->x[i]-SP[s][0];Y[i]=t->y[i]-SP[s][1];} float ar=(X[1]-X[0])*(Y[2]-Y[0])-(X[2]-X[0])*(Y[1]-Y[0]); if(fabsf(ar)<1e-7f) return; float ia=1/ar; // e_i(x,y) afim
  float ax[3],ay[3],ac[3]; for(int i=0;i<3;i++){int j=(i+1)%3,k=(i+2)%3; ax[i]=(Y[j]-Y[k])*ia; ay[i]=(X[k]-X[j])*ia; ac[i]=(X[j]*Y[k]-X[k]*Y[j])*ia;}
  float zx=ax[0]*t->iw[0]+ax[1]*t->iw[1]+ax[2]*t->iw[2],zy=ay[0]*t->iw[0]+ay[1]*t->iw[1]+ay[2]*t->iw[2],zc=ac[0]*t->iw[0]+ac[1]*t->iw[1]+ac[2]*t->iw[2];
  for(int y=y0;y<=y1;y++){ float lo=t->x0,hi=t->x1; int ok=1; for(int i=0;i<3;i++){float c=ay[i]*y+ac[i]; if(ax[i]>1e-12f){float l=-c/ax[i]; if(l>lo)lo=l;} else if(ax[i]<-1e-12f){float l=-c/ax[i]; if(l<hi)hi=l;} else if(c<0){ok=0;break;}} if(!ok) continue; int a=(int)ceilf(lo),b=(int)floorf(hi); if(a>b) continue; float zz=zy*y+zc; float*z=Zs+(size_t)y*W; int32_t*id=Is+(size_t)y*W;
    #pragma omp simd
    for(int x=a;x<=b;x++){float v=zz+zx*x; int g=v>z[x]; z[x]=g?v:z[x]; id[x]=g?ti:id[x];}}
}
static void sombra_malha(const Quadro*q,const Inst*I,int nI){ size_t n=(size_t)SMN*SMN; 
  #pragma omp parallel for
  for(int y=0;y<SMN;y++)for(int x=0;x<SMN;x++)SMZ[(size_t)y*SMN+x]=-1e30f; (void)n;
  for(int i=0;i<nI;i++){ if(I[i].semsombra||I[i].oculta) continue; const Malha*M=&ML[I[i].malha]; const float*m=I[i].m; const float*s=q->sm; float c[12]; for(int r=0;r<3;r++)for(int k=0;k<4;k++)c[r*4+k]=s[r*4]*m[k]+s[r*4+1]*m[4+k]+s[r*4+2]*m[8+k]+(k==3?s[r*4+3]:0); float*P=malloc(M->nv*12);
    #pragma omp parallel for
    for(int v=0;v<M->nv;v++){const float*p=M->p+v*3; for(int r=0;r<3;r++)P[v*3+r]=c[r*4]*p[0]+c[r*4+1]*p[1]+c[r*4+2]*p[2]+c[r*4+3];}
    #pragma omp parallel for schedule(dynamic,1)
    for(int bd=0;bd<16;bd++){int Y0=SMN*bd/16,Y1=SMN*(bd+1)/16-1; for(int t=0;t<M->nt;t++){const float*A=P+M->t[t*3]*3,*B=P+M->t[t*3+1]*3,*C=P+M->t[t*3+2]*3; float my=fminf(A[1],fminf(B[1],C[1])),My=fmaxf(A[1],fmaxf(B[1],C[1])); if(My<Y0||my>Y1) continue; float mx=fminf(A[0],fminf(B[0],C[0])),Mx=fmaxf(A[0],fmaxf(B[0],C[0])); if(Mx<0||mx>=SMN) continue; float ar=(B[0]-A[0])*(C[1]-A[1])-(C[0]-A[0])*(B[1]-A[1]); if(fabsf(ar)<1e-9f) continue; float ia=1/ar; int y0=(int)fmaxf(ceilf(my-.5f),Y0),y1=(int)fminf(floorf(My-.5f),Y1);
        float ax=(B[1]-C[1])*ia,ay=(C[0]-B[0])*ia,ac=(B[0]*C[1]-C[0]*B[1])*ia,bx=(C[1]-A[1])*ia,by=(A[0]-C[0])*ia,bc=(C[0]*A[1]-A[0]*C[1])*ia; for(int y=y0;y<=y1;y++){float Yc=y+.5f; float a0=ay*Yc+ac,b0=by*Yc+bc; float lo=mx,hi=Mx; 
          float cx[3]={ax,bx,-ax-bx},cc[3]={a0,b0,1-a0-b0}; int ok=1; for(int k=0;k<3;k++){if(cx[k]>1e-12f){float l=-cc[k]/cx[k];if(l>lo)lo=l;}else if(cx[k]<-1e-12f){float l=-cc[k]/cx[k];if(l<hi)hi=l;}else if(cc[k]<0){ok=0;break;}} if(!ok) continue; int x0=(int)fmaxf(ceilf(lo-.5f),0),x1=(int)fminf(floorf(hi-.5f),SMN-1); float zx=ax*A[2]+bx*B[2]+(-ax-bx)*C[2],z0=a0*A[2]+b0*B[2]+(1-a0-b0)*C[2]; float*z=SMZ+(size_t)y*SMN; for(int x=x0;x<=x1;x++){float v=z0+zx*(x+.5f); if(v>z[x])z[x]=v;}}}}
    free(P);}
}
static uint64_t HS=0;
int e_quadro(const Quadro*q,const Inst*I,int nI){
  if(q->tem_sm){int n=(int)q->smtam; if(n!=SMN){free(SMZ);SMN=n;SMZ=aligned_alloc(64,(size_t)n*n*4);HS=0;} uint64_t h=1469598103934665603ULL; const unsigned char*b=(const unsigned char*)q->sm; for(size_t i=0;i<sizeof(q->sm);i++)h=(h^b[i])*1099511628211ULL; for(int i=0;i<nI;i++){if(I[i].semsombra||I[i].oculta)continue; b=(const unsigned char*)&I[i].m; h=(h^(uint64_t)(I[i].malha+1))*1099511628211ULL; for(size_t k=0;k<sizeof(I[i].m);k++)h=(h^b[k])*1099511628211ULL;} if(h!=HS){sombra_malha(q,I,nI);HS=h;}}
  int tv=0,tt=0; for(int i=0;i<nI;i++){if(I[i].oculta)continue;tv+=ML[I[i].malha].nv;tt+=ML[I[i].malha].nt;} if(tv+tt*2>cVT){cVT=(tv+tt*2)*5/4+1024;VT=realloc(VT,(size_t)cVT*sizeof(Vt));} if(tt*2>cTR){cTR=tt*5/2+1024;TR=realloc(TR,(size_t)cTR*sizeof(Tri));}
  nTR=0; int bv=0,ext=tv; const float PX=.5f*W,PY=.5f*H; const float kx=q->k/q->asp,ky=q->k;
  for(int i=0;i<nI;i++){ if(I[i].oculta) continue; const Malha*M=&ML[I[i].malha]; const float*m=I[i].m;
    #pragma omp parallel for
    for(int v=0;v<M->nv;v++){const float*p=M->p+v*3,*n=M->n+v*3; Vt*o=&VT[bv+v]; for(int r=0;r<3;r++){o->w[r]=m[r*4]*p[0]+m[r*4+1]*p[1]+m[r*4+2]*p[2]+m[r*4+3]; o->n[r]=m[r*4]*n[0]+m[r*4+1]*n[1]+m[r*4+2]*n[2];} memcpy(o->a,M->a+v*4,16); float d[3]={o->w[0]-q->cam[0],o->w[1]-q->cam[1],o->w[2]-q->cam[2]}; o->c[0]=dot3(d,q->r)*kx;o->c[1]=dot3(d,q->u)*ky;o->c[2]=dot3(d,q->f);}
    const float pr=.015f; for(int t=0;t<M->nt;t++){ int id[4]; int n=0; int a=M->t[t*3]+bv,b=M->t[t*3+1]+bv,c=M->t[t*3+2]+bv; float za=VT[a].c[2],zb=VT[b].c[2],zc=VT[c].c[2]; if(za<pr&&zb<pr&&zc<pr) continue; if(za>=pr&&zb>=pr&&zc>=pr){id[0]=a;id[1]=b;id[2]=c;n=3;} else {int in[3]={a,b,c}; for(int k=0;k<3;k++){int A=in[k],B=in[(k+1)%3]; float zA=VT[A].c[2],zB=VT[B].c[2]; if(zA>=pr)id[n++]=A; if((zA>=pr)!=(zB>=pr)){float s=(pr-zA)/(zB-zA); Vt*o=&VT[ext]; for(int z=0;z<sizeof(Vt)/4;z++)((float*)o)[z]=mix(((float*)&VT[A])[z],((float*)&VT[B])[z],s); id[n++]=ext++;}}}
      for(int k=1;k+1<n;k++){Tri*T=&TR[nTR]; int vv[3]={id[0],id[k],id[k+1]}; float mx=1e9,Mx=-1e9,my=1e9,My=-1e9; for(int z=0;z<3;z++){const Vt*V=&VT[vv[z]]; float iw=1/V->c[2]; T->iw[z]=iw; T->x[z]=PX+V->c[0]*iw*PX;T->y[z]=PY-V->c[1]*iw*PY; T->v[z]=vv[z]; if(T->x[z]<mx)mx=T->x[z];if(T->x[z]>Mx)Mx=T->x[z];if(T->y[z]<my)my=T->y[z];if(T->y[z]>My)My=T->y[z];} if(Mx<0||mx>W||My<0||my>H) continue; T->x0=(int)fmaxf(mx-1,0);T->x1=(int)fminf(Mx+1,W-1);T->y0=(int)fmaxf(my-1,0);T->y1=(int)fminf(My+1,H-1); T->inst=i;T->mat=M->m[t]; nTR++;}}
    bv+=M->nv; }
  int nb=(H+BANDA-1)/BANDA; int*cab=calloc(nb+1,4); for(int t=0;t<nTR;t++)for(int b=TR[t].y0/BANDA;b<=TR[t].y1/BANDA;b++)cab[b+1]++; for(int b=0;b<nb;b++)cab[b+1]+=cab[b]; int*lst=malloc((size_t)(cab[nb]+1)*4),*pos=malloc(nb*4); memcpy(pos,cab,nb*4); for(int t=0;t<nTR;t++)for(int b=TR[t].y0/BANDA;b<=TR[t].y1/BANDA;b++)lst[pos[b]++]=t;
  const float tx_=q->asp/q->k,ty_=1/q->k;
  #pragma omp parallel for schedule(dynamic,1)
  for(int b=0;b<nb;b++){ int Y0=b*BANDA,Y1=Y0+BANDA-1; if(Y1>=H)Y1=H-1; size_t o0=(size_t)Y0*W,nn=(size_t)(Y1-Y0+1)*W; for(int s=0;s<NS;s++){memset(Z[s]+o0,0,nn*4);for(size_t i=0;i<nn;i++)ID[s][o0+i]=-1;}
    for(int j=cab[b];j<cab[b+1];j++){const Tri*T=&TR[lst[j]]; int y0=T->y0>Y0?T->y0:Y0,y1=T->y1<Y1?T->y1:Y1; for(int s=0;s<NS;s++)lado(Z[s],ID[s],T,lst[j],s,y0,y1);}
    // agua e ceu lisos: pinta em xadrez e completa pela media dos vizinhos, no sentido em que mudam menos
    uint8_t cl_[BANDA][4096]; for(int y=Y0;y<=Y1;y++)for(int x=0;x<W;x++){ size_t i=(size_t)y*W+x; int32_t a0=ID[0][i]; if(a0<0){cl_[y-Y0][x]=(ID[1][i]<0&&ID[2][i]<0&&ID[3][i]<0)?1:0; continue;} int tp=MT[TR[a0].mat].tipo; if(tp!=7&&tp!=8&&tp!=10){cl_[y-Y0][x]=0;continue;} int in=TR[a0].inst; int ok=1; for(int s=1;s<NS;s++){int32_t k=ID[s][i]; if(k<0||TR[k].inst!=in){ok=0;break;}} if(ok){for(int s=1;s<NS;s++)ID[s][i]=a0; cl_[y-Y0][x]=tp==8?0:tp;} else cl_[y-Y0][x]=0; }
    #define VIZ(X_,Y_) ((X_)>=0&&(X_)<W&&(Y_)>=Y0&&(Y_)<=Y1&&cl_[(Y_)-Y0][X_]==k0)
    for(int ps=0;ps<2;ps++)for(int y=Y0;y<=Y1;y++)for(int x=0;x<W;x++){ size_t i=(size_t)y*W+x; int k0=cl_[y-Y0][x]; int pula=k0&&((x+y)&1)&&VIZ(x-1,y)&&VIZ(x+1,y)&&VIZ(x,y-1)&&VIZ(x,y+1); if(pula!=ps) continue; if(pula){float*o=COR+i*4; const float*e=o-4,*d_=o+4,*c_=o-(size_t)W*4,*b_=o+(size_t)W*4; float wh=fabsf(c_[1]-b_[1])+1e-4f,wv=fabsf(e[1]-d_[1])+1e-4f,t=.5f/(wh+wv); for(int z=0;z<4;z++)o[z]=((e[z]+d_[z])*wh+(c_[z]+b_[z])*wv)*t; PROF[i]=.5f*(PROF[i-1]+PROF[i+1]); continue;}
      float acc[3]={0,0,0}; float pf=1e12f; int feito=0; int32_t ids[4]={ID[0][i],ID[1][i],ID[2][i],ID[3][i]}; float nx=(x+.5f)/PX-1,ny=1-(y+.5f)/PY; float d[3]; for(int z=0;z<3;z++)d[z]=q->f[z]+q->r[z]*nx*tx_+q->u[z]*ny*ty_; float dl=sqrtf(dot3(d,d)); float di=1/dl; float dn[3]={d[0]*di,d[1]*di,d[2]*di};
      for(int s=0;s<NS;s++){ if(feito>>s&1) continue; int cnt=0; for(int k=s;k<NS;k++)if(ids[k]==ids[s]){feito|=1<<k;cnt++;} float c[3],al=1; if(ids[s]<0){float ds; fundo(q,q->cam,dn,c,&ds); if(ds<pf&&cnt==NS)pf=ds; else if(ds<pf&&pf>1e11f)pf=ds;}
        else{ const Tri*T=&TR[ids[s]]; float X=x+.5f,Y=y+.5f; if(cnt<NS){X=x+SP[s][0];Y=y+SP[s][1];} float ar=(T->x[1]-T->x[0])*(T->y[2]-T->y[0])-(T->x[2]-T->x[0])*(T->y[1]-T->y[0]); float l1=((X-T->x[0])*(T->y[2]-T->y[0])-(T->x[2]-T->x[0])*(Y-T->y[0]))/ar,l2=((T->x[1]-T->x[0])*(Y-T->y[0])-(X-T->x[0])*(T->y[1]-T->y[0]))/ar; l1=cl(l1,0,1);l2=cl(l2,0,1-l1); float l0=1-l1-l2; float w0=l0*T->iw[0],w1=l1*T->iw[1],w2=l2*T->iw[2]; float si=1/(w0+w1+w2); w0*=si;w1*=si;w2*=si; const Vt*A=&VT[T->v[0]],*B=&VT[T->v[1]],*C=&VT[T->v[2]]; float p[3],n[3],a[4]; for(int z=0;z<3;z++){p[z]=A->w[z]*w0+B->w[z]*w1+C->w[z]*w2;n[z]=A->n[z]*w0+B->n[z]*w1+C->n[z]*w2;} for(int z=0;z<4;z++)a[z]=A->a[z]*w0+B->a[z]*w1+C->a[z]*w2; float nl=1/sqrtf(dot3(n,n)+1e-12f); for(int z=0;z<3;z++)n[z]*=nl; float dp[3]={p[0]-q->cam[0],p[1]-q->cam[1],p[2]-q->cam[2]}; float ds=sqrtf(dot3(dp,dp)); float vv[3]={dp[0]/ds,dp[1]/ds,dp[2]/ds}; pintar(q,&MT[T->mat],&I[T->inst],p,n,a,vv,ds,c,&al); if(al<.999f){float f[3],dd; fundo(q,q->cam,dn,f,&dd); for(int z=0;z<3;z++)c[z]=mix(f[z],c[z],al);} if(ds<pf)pf=ds; }
        float w=cnt/(float)NS; for(int z=0;z<3;z++)acc[z]+=fminf(c[z],60.f)*w; }
      float*o=COR+i*4; o[0]=acc[0];o[1]=acc[1];o[2]=acc[2]; int cob=0; for(int s=0;s<NS;s++)cob+=ids[s]>=0; o[3]=cob*.25f; PROF[i]=pf; }
  }
  free(cab);free(lst);free(pos); return nTR;
}
// ---------------------------------------------------------------- fogo do motor (jato gaussiano)
typedef struct{float o[3],d[3],r0,abre,comp,inten,nucleo[3],borda[3],passo,mach,nesc,vel,sem,ruido,chato,frio;} Pluma; // 24
static inline float elev(float b,float c){return c==1.f?b:c==1.25f?b*sqrtf(sqrtf(b)):c==.5f?sqrtf(b):powf(b,c);}
void e_plumas(const Quadro*q,const Pluma*PL,int n){
  const float tx_=q->asp/q->k,ty_=1/q->k;
  for(int i=0;i<n;i++){ const Pluma*P=&PL[i]; if(P->inten<=0) continue; float x0=1e9,x1=-1e9,y0=1e9,y1=-1e9; int tudo=0; for(int k=0;k<=28;k++){float s=P->comp*3.2f*k*k/784.f; float R=(P->r0+P->abre*s)*2.6f; float w[3]={P->o[0]+P->d[0]*s-q->cam[0],P->o[1]+P->d[1]*s-q->cam[1],P->o[2]+P->d[2]*s-q->cam[2]}; float z=dot3(w,q->f); if(z<R*.6f+.3f){ if(z>-R) tudo=1; continue;} float px=(dot3(w,q->r)/z/tx_*.5f+.5f)*W,py=(.5f-dot3(w,q->u)/z/ty_*.5f)*H,pr=R/z/ty_*.5f*H*1.1f; if(px-pr<x0)x0=px-pr;if(px+pr>x1)x1=px+pr;if(py-pr<y0)y0=py-pr;if(py+pr>y1)y1=py+pr;} if(tudo){x0=0;y0=0;x1=W;y1=H;} int X0=(int)cl(x0,0,W),X1=(int)cl(x1,0,W),Y0=(int)cl(y0,0,H),Y1=(int)cl(y1,0,H); if(X1<=X0||Y1<=Y0) continue;
    float w0[3]={q->cam[0]-P->o[0],q->cam[1]-P->o[1],q->cam[2]-P->o[2]}; float e0=dot3(P->d,w0);
    #pragma omp parallel for schedule(dynamic,16)
    for(int y=Y0;y<Y1;y++)for(int x=X0;x<X1;x++){ float nx=(x+.5f)/W*2-1,ny=1-(y+.5f)/H*2; float d[3]; for(int z=0;z<3;z++)d[z]=q->f[z]+q->r[z]*nx*tx_+q->u[z]*ny*ty_; float dl=1/sqrtf(dot3(d,d)); for(int z=0;z<3;z++)d[z]*=dl; float b=dot3(d,P->d),d0=dot3(d,w0); float den=1-b*b; float kd=suave(.03f,.36f,den); /* jato apontado para a camera: sem mancha, para nao riscar aro */ if(den<.004f)den=.004f; float t=(b*e0-d0)/den,s=(e0-b*d0)/den; if(s<0){s=0;t=-d0;} if(t<=0) continue; float v[3]; for(int z=0;z<3;z++)v[z]=w0[z]+t*d[z]-s*P->d[z]; float R=P->r0+P->abre*s; float ax=dot3(v,P->d); float b2=(dot3(v,v)-ax*ax*(s>0?1:.0f))/(R*R); if(b2>7) continue; float cort=sat((7-b2)*.2857f); cort=cort*cort*(3-2*cort); /* a borda do brilho morre em zero, sem circulo */ float pz=PROF[(size_t)y*W+x]; float oc=sat((pz-t)/(R*.9f)+.55f); if(oc<=0) continue;
      float fr=sat(s/(P->comp*.35f)); float sc=s/P->comp; float A=expf(-sc*sqrtf(sqrtf(sc))); { float bm=b2*(1-.8f*P->ruido*fr); if(bm<0)bm=0; if(P->inten*A*cort*expf(-elev(bm,P->chato))*(1+1.3f*P->ruido)*(1+3*P->mach)<.0005f*sqrtf(den+.03f)) continue; } float lat=(d[0]*P->d[1]-d[1]*P->d[0])*v[2]+(d[1]*P->d[2]-d[2]*P->d[1])*v[0]+(d[2]*P->d[0]-d[0]*P->d[2])*v[1]; lat/=R; int vac=P->abre>.1f; float se=vac?P->nesc*2.3f*logf(1+s/(P->nesc*.9f)):P->abre>1e-3f?P->r0/P->abre*logf(1+P->abre*s/P->r0):s; /* as manchas crescem junto com a largura do jato */ float ns=se/P->nesc-P->vel*q->tempo*(vac?.35f:1.f); float nz; if(vac) nz=n2(ns*.17f+P->sem,lat*.24f+P->sem*1.7f)*.44f+n2(ns*.055f+P->sem*2.1f,lat*.62f+.3f)*.40f+n2(ns*.52f,lat*.95f+P->sem)*.16f; /* no vacuo o gas se abre: as manchas crescem com a distancia e viram raios */ else nz=n2(ns*.23f+P->sem,lat*.16f+P->sem*1.7f)*.6f+n2(ns*.71f+P->sem,lat*.41f+.3f)*.3f+n2(ns*1.9f,lat*1.1f+P->sem)*.1f; float k=1+kd*P->ruido*(nz-.5f)*2.4f*(.25f+.75f*fr)*(vac?1.f:1.f-.92f*sat((fabsf(lat)-.75f)*1.5f)); /* na atmosfera o brilho de fora e liso, sem riscos */ b2*=1+kd*P->ruido*(n2(ns*.37f+.5f,lat*.3f+P->sem)-.5f)*1.6f*fr;
      if(P->mach>0){float c=.5f+.5f*cosf(2*PI*s/P->passo-1.2f); A*=1+P->mach*expf(-s/(P->passo*5))*c*c*c*expf(-b2*3.5f)*3;} float g=expf(-elev(b2,P->chato))*cort; float I=P->inten*A*g*fmaxf(k,0)*oc/sqrtf(den+.03f); float nuc=expf(-b2*2.2f)*expf(-s/(P->comp*.9f)); float az=P->frio*expf(-s/(P->r0*3)); float*o=COR+((size_t)y*W+x)*4; o[0]+=I*(mix(P->borda[0],P->nucleo[0],nuc)*(1-az)+az*.42f); o[1]+=I*(mix(P->borda[1],P->nucleo[1],nuc)*(1-az)+az*.46f); o[2]+=I*(mix(P->borda[2],P->nucleo[2],nuc)*(1-az)+az*1.05f); }
  }
}
// ---------------------------------------------------------------- fumaca e nuvem (tufos com luz de seis lados)
#define SPN 24
#define SPR 160
static float*SPT=0; // [SPN][SPR][SPR][8]: alfa, dir, esq, cima, baixo, frente, tras, -
void e_sprites(void){ if(SPT) return; SPT=aligned_alloc(64,(size_t)SPN*SPR*SPR*32); const int D=96,R=SPR;
  #pragma omp parallel for schedule(dynamic,1)
  for(int k=0;k<SPN;k++){ float*rho=malloc((size_t)R*R*D*4),*tx1=malloc((size_t)R*R*D*4),*tx2=malloc((size_t)R*R*D*4),*ty1=malloc((size_t)R*R*D*4),*ty2=malloc((size_t)R*R*D*4),*tz1=malloc((size_t)R*R*D*4),*tz2=malloc((size_t)R*R*D*4); float sx=k*.137f,sy=k*.291f,sz=k*.413f; const float dx=2.f/R,dz=2.f/D; float BL[9][4]; for(int b=0;b<9;b++){ float th=6.2832f*h3(k,b,501),ph=acosf(2*h3(k,b,502)-1),rr=(b<2?.16f:.56f)*cbrtf(.15f+.85f*h3(k,b,503)); float rb=b<2?mix(.44f,.54f,h3(k,b,504)):mix(.22f,.40f,h3(k,b,504)); if(rr+rb>.97f) rr=.97f-rb; BL[b][0]=rr*sinf(ph)*cosf(th);BL[b][1]=rr*sinf(ph)*sinf(th)*.92f;BL[b][2]=rr*cosf(ph)*.8f;BL[b][3]=rb; }
#define IX(x,y,z) (((size_t)(z)*R+(y))*R+(x))
    for(int z=0;z<D;z++)for(int y=0;y<R;y++)for(int x=0;x<R;x++){float X=(x+.5f)*dx-1,Y=(y+.5f)*dx-1,Zz=(z+.5f)*dz-1; float r=sqrtf(X*X+Y*Y+Zz*Zz); float v=0; if(r<1){ float wx=(n3(X*.21f+sz+.31f,Y*.21f+sx,Zz*.21f+sy)-.5f)*.30f,wy=(n3(X*.21f+sy,Y*.21f+sz+.47f,Zz*.21f+sx)-.5f)*.30f,wz=(n3(X*.21f+sx,Y*.21f+sy,Zz*.21f+sz+.71f)-.5f)*.30f; float xx=X+wx,yy=Y+wy,zz=Zz+wz; float a=n3(xx*.17f+sx,yy*.17f+sy,zz*.17f+sz),b=n3(xx*.40f+sy,yy*.40f+sz,zz*.40f+sx),c=n3(xx*.95f+sz,yy*.95f+sx,zz*.95f+sy),e=n3(xx*2.1f+sx,yy*2.1f+sz,zz*2.1f+sy); a=1-fabsf(2*a-1)*1.9f;b=1-fabsf(2*b-1)*1.9f;c=1-fabsf(2*c-1)*1.9f;e=1-fabsf(2*e-1)*1.9f; float f=a*.46f+b*.30f+c*.16f+e*.08f; float base=0,sm=0; for(int b=0;b<9;b++){float ex=xx*.76f-BL[b][0],ey=yy*.76f-BL[b][1],ez=zz*.76f-BL[b][2]; float q_=1-sqrtf(ex*ex+ey*ey+ez*ez)/BL[b][3]; if(q_>0){base=fmaxf(base,q_);sm+=q_*q_;}} base=.55f*base+.45f*fminf(1,sqrtf(sm)); v=suave(-.02f,.62f,base*1.75f+(f-.60f)*2.1f-.30f)*sat(base*6)*sat((1-r)*6); } rho[IX(x,y,z)]=v;}
    const float K=4.6f; for(int z=0;z<D;z++)for(int y=0;y<R;y++){float s=0;for(int x=R-1;x>=0;x--){s+=rho[IX(x,y,z)]*dx;tx1[IX(x,y,z)]=expf(-K*s);}s=0;for(int x=0;x<R;x++){s+=rho[IX(x,y,z)]*dx;tx2[IX(x,y,z)]=expf(-K*s);}}
    for(int z=0;z<D;z++)for(int x=0;x<R;x++){float s=0;for(int y=0;y<R;y++){s+=rho[IX(x,y,z)]*dx;ty1[IX(x,y,z)]=expf(-K*s);}s=0;for(int y=R-1;y>=0;y--){s+=rho[IX(x,y,z)]*dx;ty2[IX(x,y,z)]=expf(-K*s);}} // y=0 em cima
    for(int y=0;y<R;y++)for(int x=0;x<R;x++){float s=0;for(int z=0;z<D;z++){s+=rho[IX(x,y,z)]*dz;tz1[IX(x,y,z)]=expf(-K*s);}s=0;for(int z=D-1;z>=0;z--){s+=rho[IX(x,y,z)]*dz;tz2[IX(x,y,z)]=expf(-K*s);}} // z=0 na frente
    for(int y=0;y<R;y++)for(int x=0;x<R;x++){float T=1,L[6]={0};for(int z=0;z<D;z++){float r=rho[IX(x,y,z)]; if(r<=0)continue; float a=1-expf(-r*dz*7.f); float w=T*a; size_t i=IX(x,y,z); L[0]+=w*tx1[i];L[1]+=w*tx2[i];L[2]+=w*ty1[i];L[3]+=w*ty2[i];L[4]+=w*tz1[i];L[5]+=w*tz2[i]; T*=1-a;} float al=1-T; float*o=SPT+(((size_t)k*R+y)*R+x)*8; o[0]=al; for(int c=0;c<6;c++)o[1+c]=al>1e-4f?L[c]/al:.5f; o[7]=al>=.9975f?6.f:-logf(1-al);} /* [7] = espessura: tufo ralo fica macio na borda, em vez de virar bolha */
    free(rho);free(tx1);free(tx2);free(ty1);free(ty2);free(tz1);free(tz2);} }
typedef struct{float p[3],r,rot,alfa,cor[3],calor,spr,lum;} Tufo; // 12
typedef struct{float z;int i;} Ord; static int cmpo(const void*a,const void*b){float d=((Ord*)a)->z-((Ord*)b)->z;return d<0?-1:d>0;}
void e_tufos(const Quadro*q,const Tufo*T,int n,float ksombra,float ksol,float kceu,float det){ if(n<=0) return; e_sprites(); Ord*O=malloc(n*sizeof(Ord)); int m=0; const float tx_=q->asp/q->k,ty_=1/q->k; for(int i=0;i<n;i++){ if(T[i].alfa<=.003f) continue; float w[3]={T[i].p[0]-q->cam[0],T[i].p[1]-q->cam[1],T[i].p[2]-q->cam[2]}; float z=dot3(w,q->f); if(z<T[i].r*.12f+.2f) continue; float x=dot3(w,q->r)/z/tx_,y=dot3(w,q->u)/z/ty_,r=T[i].r/z/ty_; if(fabsf(y)>1+r||fabsf(x)>1+r/q->asp) continue; O[m].z=z;O[m++].i=i;} qsort(O,m,sizeof(Ord),cmpo);
  typedef struct{float x,y,r,c,s,al,ds,z,rm;const float*sp;float C[6][3];int y0,y1,x0,x1;} PP; PP*P=malloc((m+1)*sizeof(PP)); const float*S=q->sol;
  #pragma omp parallel for schedule(dynamic,16)
  for(int j=0;j<m;j++){ const Tufo*t=&T[O[j].i]; PP*o=&P[j]; float tau=0; if(ksombra>0)for(int k=0;k<n;k++){ if(k==O[j].i||T[k].alfa<=.003f) continue; float d[3]={T[k].p[0]-t->p[0],T[k].p[1]-t->p[1],T[k].p[2]-t->p[2]}; float a=dot3(d,S); if(a<=0) continue; float p2=dot3(d,d)-a*a; float R=T[k].r*.80f; if(p2>R*R*4) continue; tau+=T[k].alfa*expf(-p2/(R*R))*sat(a/(t->r*.5f)); } float Ts=expf(-tau*ksombra); 
    float w[3]={t->p[0]-q->cam[0],t->p[1]-q->cam[1],t->p[2]-q->cam[2]}; float z=O[j].z; o->z=z;o->rm=t->r;o->x=(dot3(w,q->r)/z/tx_*.5f+.5f)*W;o->y=(.5f-dot3(w,q->u)/z/ty_*.5f)*H;o->r=t->r/z/ty_*.5f*H; o->c=cosf(t->rot);o->s=sinf(t->rot);o->al=t->alfa*suave(.25f,1.3f,z/t->r); o->ds=powf(fminf(1.f,o->al/.80f),2.1f); if(o->al<.80f) o->al=.80f; int sp=((int)t->spr)%SPN; o->sp=SPT+(size_t)sp*SPR*SPR*8; o->y0=(int)cl(floorf(o->y-o->r),0,H);o->y1=(int)cl(ceilf(o->y+o->r),0,H);o->x0=(int)cl(floorf(o->x-o->r),0,W);o->x1=(int)cl(ceilf(o->x+o->r),0,W);
    float som=q->tem_sm?.25f+.75f*sombra(q,t->p,2.f):1; memset(o->C,0,sizeof(o->C)); 
#define SOMA(dir,cr,cg,cb) {float lx=dot3(dir,q->r),ly=dot3(dir,q->u),lz=-dot3(dir,q->f); float X=lx*o->c-ly*o->s,Y=lx*o->s+ly*o->c; float ww[6]={X>0?X*X:0,X<0?X*X:0,Y>0?Y*Y:0,Y<0?Y*Y:0,lz>0?lz*lz:0,lz<0?lz*lz:0}; for(int e=0;e<6;e++){o->C[e][0]+=ww[e]*(cr);o->C[e][1]+=ww[e]*(cg);o->C[e][2]+=ww[e]*(cb);}}
    float mu=-dot3(S,w)/sqrtf(dot3(w,w)); float fase=1+1.6f*powf(sat(-mu),6); float ks=ksol*Ts*som*fase; SOMA(S,q->csol[0]*ks,q->csol[1]*ks,q->csol[2]*ks);
    float up[3]={0,1,0},dn[3]={0,-1,0}; float ta=.35f+.65f*sqrtf(Ts); if(q->fundo==1){for(int z_=0;z_<3;z_++)up[z_]=(float)(t->p[z_]-q->terra[z_])/(float)q->terra[3],dn[z_]=-up[z_];} float kc=kceu*ta; for(int e=0;e<6;e++)for(int z_=0;z_<3;z_++)o->C[e][z_]+=kc*(q->zen[z_]*.30f+q->hor[z_]*.10f); SOMA(up,q->zen[0]*kc*.8f,q->zen[1]*kc*.8f,q->zen[2]*kc*.8f); SOMA(dn,q->amb[0]*kc*.6f,q->amb[1]*kc*.6f,q->amb[2]*kc*.6f);
    for(int i=0;i<q->nluz;i++){const float*l=q->luz[i]; float v[3]={l[0]-t->p[0],l[1]-t->p[1],l[2]-t->p[2]}; float d2=dot3(v,v),id=1/sqrtf(d2+.01f); for(int z_=0;z_<3;z_++)v[z_]*=id; float k=l[7]/(d2/(l[6]*l[6])+1); SOMA(v,l[3]*k,l[4]*k,l[5]*k); for(int e=0;e<6;e++)for(int z_=0;z_<3;z_++)o->C[e][z_]+=l[3+z_]*k*.18f;}
    for(int e=0;e<6;e++)for(int z_=0;z_<3;z_++)o->C[e][z_]=o->C[e][z_]*t->cor[z_]+(z_==0?1.f:z_==1?.36f:.07f)*t->calor*(e==3?1.6f:.7f); for(int e=0;e<6;e++)for(int z_=0;z_<3;z_++)o->C[e][z_]*=t->lum; }
  #pragma omp parallel for schedule(dynamic,1)
  for(int bd=0;bd<(H+15)/16;bd++){ int Y0=bd*16,Y1=Y0+16>H?H:Y0+16; float ac[16][1]; (void)ac; float*A=calloc((size_t)W*16,16); for(int j=0;j<m;j++){ const PP*o=&P[j]; int a=o->y0>Y0?o->y0:Y0,b=o->y1<Y1?o->y1:Y1; if(a>=b) continue; float ir=1/o->r; float zs=1/(o->rm*.9f); float dk=det*sat((o->r-90)/220.f); for(int y=a;y<b;y++){ float v=(y+.5f-o->y)*ir; float h=1-v*v; if(h<=0) continue; h=sqrtf(h)*o->r; int xa=(int)fmaxf(o->x-h,o->x0),xb=(int)fminf(o->x+h,o->x1); for(int x=xa;x<xb;x++){ float*O_=A+((size_t)(y-Y0)*W+x)*4; if(O_[3]>.985f) continue; float u=(x+.5f-o->x)*ir; float pz=PROF[(size_t)y*W+x]; float so=sat((pz-o->z)*zs+.5f); if(so<=0) continue; float su=(u*o->c+v*o->s)*.5f+.5f,sv=(-u*o->s+v*o->c)*.5f+.5f; float X=su*SPR-.5f,Y=sv*SPR-.5f; if(X<0)X=0;if(Y<0)Y=0;if(X>SPR-1.01f)X=SPR-1.01f;if(Y>SPR-1.01f)Y=SPR-1.01f; int ix=(int)X,iy=(int)Y; float fx=X-ix,fy=Y-iy; const float*s0=o->sp+((size_t)iy*SPR+ix)*8,*s1=s0+SPR*8; float w00=(1-fx)*(1-fy),w01=fx*(1-fy),w10=(1-fx)*fy,w11=fx*fy; float L[8]; for(int c=0;c<8;c++)L[c]=s0[c]*w00+s0[8+c]*w01+s1[c]*w10+s1[8+c]*w11; float al=L[0]; if(al<=.002f) continue; if(dk>0){float nd=n2(su*.83f+o->sp[3]*3,sv*.83f)*.5f+n2(su*2.3f,sv*2.3f+.2f)*.5f; al=sat(al-(1-al)*dk*(nd)*1.1f); for(int c=1;c<7;c++)L[c]*=1+dk*(nd-.5f)*.5f;} if(o->ds<.999f){ float rr=1-u*u-v*v; if(rr<0) rr=0; float qd=mix(rr*rr*1.7f,1,o->ds*o->ds); al=1-expf(-L[7]*o->ds*(al/L[0])*qd); } /* fumaca rala morre macia, sem borda de bolha */ al*=o->al*so; float k=al*(1-O_[3]); float r=0,g=0,bb=0; for(int c=0;c<6;c++){r+=L[1+c]*o->C[c][0];g+=L[1+c]*o->C[c][1];bb+=L[1+c]*o->C[c][2];} O_[0]+=r*k;O_[1]+=g*k;O_[2]+=bb*k;O_[3]+=k; }}}
    for(int y=Y0;y<Y1;y++)for(int x=0;x<W;x++){const float*O_=A+((size_t)(y-Y0)*W+x)*4; if(O_[3]<=0) continue; float*c=COR+((size_t)y*W+x)*4; for(int z=0;z<3;z++)c[z]=c[z]*(1-O_[3])+O_[z]; } free(A);}
  free(O);free(P);
}
// ---------------------------------------------------------------- acabamento
void e_reduz(const float*src,int w,int h,int f,float lim,float*o){ int nw=w/f,nh=h/f; 
  #pragma omp parallel for
  for(int y=0;y<nh;y++)for(int x=0;x<nw;x++){float s[3]={0,0,0}; for(int j=0;j<f;j++)for(int i=0;i<f;i++){const float*c=src+(((size_t)y*f+j)*w+x*f+i)*4; float l=fmaxf(c[0],fmaxf(c[1],c[2])); float k=l>lim?(l-lim)/l:0; float mx=l>30?30/l:1; k*=mx; s[0]+=c[0]*k;s[1]+=c[1]*k;s[2]+=c[2]*k;} float n=1.f/(f*f); float*q=o+((size_t)y*nw+x)*3; q[0]=s[0]*n;q[1]=s[1]*n;q[2]=s[2]*n;}}
static uint8_t GM[4097]; static int gmok=0;
void e_final(const float*src,const float*bl,int bw,int bh,float exp_,float kb,float vin,float grao,int sem,float sat_,float con,uint8_t*out){ if(!gmok){for(int i=0;i<=4096;i++){float x=i/4096.f; float s=x<=.0031308f?12.92f*x:1.055f*powf(x,1/2.4f)-.055f; GM[i]=(uint8_t)(s*255+.5f);} gmok=1;}
  #pragma omp parallel for schedule(static)
  for(int y=0;y<H;y++){ uint32_t rs=hs((uint32_t)(y*7919+sem*104729+13)); for(int x=0;x<W;x++){ const float*c=src+((size_t)y*W+x)*4; float b[3]={0,0,0}; if(bl){float X=(x+.5f)*bw/W-.5f,Y=(y+.5f)*bh/H-.5f; X=cl(X,0,bw-1.001f);Y=cl(Y,0,bh-1.001f); int ix=(int)X,iy=(int)Y; float u=X-ix,v=Y-iy; const float*p=bl+((size_t)iy*bw+ix)*3,*p2=p+bw*3; for(int z=0;z<3;z++)b[z]=mix(mix(p[z],p[3+z],u),mix(p2[z],p2[3+z],u),v);} 
      float nx=(x+.5f)/W*2-1,ny=(y+.5f)/H*2-1; float vg=1-vin*(nx*nx*.62f+ny*ny*.38f); float o[3]; for(int z=0;z<3;z++){float k=(c[z]+b[z]*kb)*exp_*vg; k=k*(2.51f*k+.03f)/(k*(2.43f*k+.59f)+.14f); o[z]=sat(k);} float l=.2126f*o[0]+.7152f*o[1]+.0722f*o[2]; rs=rs*1664525u+1013904223u; float g=((rs>>8)&0xffff)/65536.f-.5f; g*=grao*(1-l*.6f); for(int z=0;z<3;z++){float k=l+(o[z]-l)*sat_; k=k+con*(k-.18f)*(1-k)*k*2.2f+g; out[((size_t)y*W+x)*3+z]=GM[(int)(sat(k)*4096)];} } } }
float* e_spt(void){e_sprites();return SPT;}
