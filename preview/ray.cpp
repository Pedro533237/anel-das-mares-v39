// CPU voxel renderer. No resource pack or client files needed.
#include <algorithm>
#include <cmath>
#include <cstdio>
#include <cstdlib>
#include <vector>
#include <cstdint>
using namespace std;
struct V{
 double x=0,y=0,z=0;
 V operator+(V b)const{return {x+b.x,y+b.y,z+b.z};}
 V operator-(V b)const{return {x-b.x,y-b.y,z-b.z};}
 V operator*(double t)const{return {x*t,y*t,z*t};}
 V operator*(V b)const{return {x*b.x,y*b.y,z*b.z};}
 double dot(V b)const{return x*b.x+y*b.y+z*b.z;}
 V norm()const{return *this*(1/sqrt(dot(*this))); }
 V cross(V b)const{return {y*b.z-z*b.y,z*b.x-x*b.z,x*b.y-y*b.x};}
};
V mix(V a,V b,double t){return a+(b-a)*clamp(t,0.,1.);}
double noise(int x,int y,int z){
 unsigned n=unsigned(x)*73856093u^unsigned(y)*19349663u^unsigned(z)*83492791u;
 n^=n>>16;n*=0x7feb352d;n^=n>>15;n*=0x846ca68b;n^=n>>16;
 return n/4294967296.;
}
V rgb(int c){return {double(c>>16),double((c>>8)&255),double(c&255)};}
int colors[]={0,0x8cb94f,0x999896,0x846043,0x858788,0xb08068,0xc6c5be,0x938b85,0xe3e2d9,0x218ab9,0x8ec7e6,0xf6f8ff,0x538136,0x78a446,0x38632c,0x326148,0x558b2a,0xfaa7c6,0xb8b7aa,0x99973b,0xe8d599,0xdcc890,0xcd682f,0xb17054,0xcf6627,0xe8ac40,0xead3bd,0xa6492d,0x754433,0xb0947f,0xeae4d5,0xc83228,0xad8a68,0xe1d6b5,0x735131,0x514637,0xff8426,0x73923b,0xbda15b,0x978585,0x858582,0x748057,0x55822b,0x604630,0xba9156,0,0,0,0,0,0,0,0,0xda4823,0xf69121,0xf1c43b};
int X,Y,Z,W,H,D;
vector<unsigned char>a;
inline int at(int x,int y,int z){
 return (unsigned)x<(unsigned)W&&(unsigned)y<(unsigned)H&&(unsigned)z<(unsigned)D?a[(y*D+z)*W+x]:0;
}
inline int cell(V p){return at(floor(p.x),floor(p.y),floor(p.z));}
struct Hit{V n;int block;double t;};
Hit trace(V o,V d,double far,bool shadow=false){
 int x=floor(o.x),y=floor(o.y),z=floor(o.z);
 int i=d.x<0?-1:1,j=d.y<0?-1:1,k=d.z<0?-1:1;
 double fx=1/max(abs(d.x),1.e-12),fy=1/max(abs(d.y),1.e-12),fz=1/max(abs(d.z),1.e-12);
 double tx=(i>0?x+1-o.x:o.x-x)*fx,ty=(j>0?y+1-o.y:o.y-y)*fy,tz=(k>0?z+1-o.z:o.z-z)*fz,t=0;
 V n={0,1,0};
 while(t<far){
 if((unsigned)x>=(unsigned)W||(unsigned)z>=(unsigned)D||y<0||(y>=H&&j>0))break;
 int b=at(x,y,z);
 if(b>44&&b<=52){
    double surface=y+(b-44)*.125;
    if(o.y+d.y*t<=surface+.000001)return {n,11,t};
    if(d.y<0){
      double ts=(surface-o.y)/d.y;
      if(ts<=min(tx,tz))return {{0,1,0},11,ts};
    }
 }else if(b&&!(shadow&&b==9))return {n,b,t};
 if(tx<ty&&tx<tz){x+=i;t=tx;tx+=fx;n={-double(i),0,0};}
 else if(ty<tz){y+=j;t=ty;ty+=fy;n={0,-double(j),0};}
 else{z+=k;t=tz;tz+=fz;n={0,0,-double(k)};}
 }
 return {{},0,far};
}
V sun;double fog;
V sky(V d){
 V c=mix({218,236,249},{87,160,221},pow(clamp(d.y*1.7,0.,1.),.67));
 double glint=pow(max(0.,d.dot(sun)),9);
 return mix(c,{255,244,212},glint*.72);
}
V pixel(V o,V d){
 auto hit=trace(o,d,640);
 if(!hit.block)return sky(d);
 auto [n,b,t]=hit;
 V p=o+d*t,inside=p-n*.002;
 int x=floor(inside.x),y=floor(inside.y),z=floor(inside.z);
 V base=rgb(colors[b]);
 double u=n.x?p.z:p.x,v=n.y?p.z:p.y;
 u-=floor(u);v-=floor(v);
 int s=int(u*16),r=int(v*16);
 int xx=x+X,yy=y+Y,zz=z+Z;
 double grain=noise(xx*16+s,yy*16+r,zz*16+s-r*.5)-.5;
 double macro=noise(xx,yy,zz)-.5;
 if(b==1&&!n.y){
    if(v<.72+.12*noise(xx,s,zz))base=rgb(colors[3]);
    else if(at(x,y+1,z)>44&&at(x,y+1,z)<=52)base=rgb(0xcad5d9);
 }
 if(b==31&&s%7<=1&&r%7<=1)base=rgb(0xffdbc7);
 if(b==30&&r%5==1&&grain<-.16)base=rgb(0x393530);
 if(b==43&&n.y==0)grain=.45*grain+.65*(noise(xx*16+s,yy,zz)-.5);
 bool leaf=(b>=12&&b<=19)||b>=53;
 if(leaf)base=base*(1.04+macro*.26);
 if(b==9){
 int depth=0;while(depth<17&&at(x,y-depth,z)==9)++depth;
 base=mix({59,180,197},{21,79,152},depth/14.);
 base=mix(base,sky(d),.06+.42*pow(max(0.,1-abs(d.y)),4));grain*=.26;macro*=.3;
 }
 double tex=clamp((105.-t)/70.,.22,1.);
 base=base*(1.+(leaf?.46:b==11?.035:.19)*tex*grain+.056*macro);
 V e=p+n*.006;
 V U=n.x?V{0,0,1}:V{1,0,0},Vv=n.y?V{0,0,1}:V{0,1,0};
 auto occ=[&](int i,int j){int a=cell(e+U*i+Vv*j);return a&&a!=9&&(a<45||a>=53);};
 double ambient=0;
 for(int i:{-1,1})for(int j:{-1,1}){
 double w=(i>0?u:1-u)*(j>0?v:1-v);
 int a=occ(i,0),b=occ(0,j);
 ambient+=w*(a+b+((a&&b)||occ(i,j)))/3.;
 }
 double nd=max(0.,n.dot(sun)),light=0;
 if(nd>0)light=trace(e,sun,150,true).block?0.:nd;
 double skylight=trace(e,V{.02,.999,.01},60,true).block?0.:1.;
 double open=0;
 if(t<65){
 for(int j=0;j<6;j++){
 double angle=j*2.39996;
 V dir=(n*.61+U*cos(angle)+Vv*sin(angle)).norm();
 open+=sqrt(trace(e,dir,7,true).t/7.)/6.;
 }
 }else open=.83;
 double ao=(1.-.43*ambient)*(.36+.64*open);
 double side=.59+.09*n.x-.06*n.z+.12*n.y;
 V indirect=V{.79,.89,1.07}*(side*(.67+.33*skylight));
 V lightColor=indirect+V{1.,.908,.755}*(.76*light);
 V col=base*lightColor*ao;
 if(b==9)col=base*(.79+.25*skylight);
 if(b==36)col=base;
 return mix(col,{187,211,230},1-exp(-pow(t/fog,1.65)));
}
int main(int argc,char **argv){
 if(argc!=14)return 2; FILE *f=fopen(argv[1],"rb");int h[6];if(!f||fread(h,4,6,f)!=6)return 3;X=h[0];Y=h[1];Z=h[2];W=h[3];H=h[4];D=h[5];
 if(W<1||W>2048||D<1||D>2048||H<1||H>384)return 4; a.resize(W*H*D);if(fread(a.data(),1,a.size(),f)!=a.size())return 5;fclose(f);
 auto arg=[&](int i){return atof(argv[i]);};
 V o={arg(2)-X,arg(3)-Y,arg(4)-Z},look={arg(5)-X,arg(6)-Y,arg(7)-Z};
 V front=(look-o).norm(), right=front.cross(V{0,1,0}).norm(),up=right.cross(front);
 bool map=arg(10)<0; int width=arg(8),height=map?width:width*9/16,aa=arg(9);
 double fl=width*.5/tan(arg(10)*M_PI/360);
 sun=V{arg(11),.87,arg(12)}.norm();fog=arg(13);
 vector<unsigned char>pic(width*height*3);
 #pragma omp parallel for schedule(dynamic,2)
 for(int y=0;y<height;y++)for(int x=0;x<width;x++){
 V sum{};
 for(int j=0;j<aa;j++)for(int i=0;i<aa;i++){
 V d=(front*fl+right*(x+(i+.5)/aa-width*.5)+up*(height*.5-y-(j+.5)/aa)).norm();
 if(map){
 double scale=-arg(10)/width;
 double dx=scale*(x+(i+.5)/aa-width*.5),dz=scale*(y+(j+.5)/aa-height*.5);
 sum=sum+pixel(o+V{dx,0,dz},front);
 }else sum=sum+pixel(o,d);
 }
 int addr=3*(y*width+x);
 for(double c:{sum.x,sum.y,sum.z})pic[addr++]=clamp(int(c/(aa*aa)+.5),0,255);
 }
 printf("P6\n%d %d\n255\n",width,height);fwrite(pic.data(),1,pic.size(),stdout);
}
