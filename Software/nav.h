#include <stdint.h>
#include <math.h>
#include <string.h>
#define RAD 0.017453292519943295
typedef struct {int32_t lat,lon;} Point;
static int digit(char c){return c>='0'&&c<='9';}
static int hex(char c){return digit(c)?c-48:c>='A'&&c<='F'?c-55:-1;}
static int coord(char*s,char*h,int d,int32_t*out){
 int a=0,b=0,k=0;
 for(int i=0;i<d;i++){if(!digit(*s))return 0;a=a*10+*s++-48;}
 if(!digit(s[0])||!digit(s[1]))return 0;
 b=(s[0]-48)*10+s[1]-48;s+=2;
 if(*s=='.'){s++;while(digit(*s)){if(k<7){b=b*10+*s-48;k++;}s++;}}
 while(k++<7)b*=10;
 int max=d==2?90:180;
 if(*s||b>=600000000||a>max||(a==max&&b)||!h[0]||h[1])return 0;
 int neg=*h==(d==2?'S':'W');
 if(!neg&&*h!=(d==2?'N':'E'))return 0;
 *out=(a*10000000+(b+30)/60)*(neg?-1:1);return 1;
}
// 0 ignored, -1 explicit loss of fix, 1 valid
int rmc(char*s,Point*p){
 if(strlen(s)<12||*s!='$'||strncmp(s+3,"RMC,",4))return 0;
 char*q=s+1;int c=0;
 while(*q&&*q!='*')c^=*q++;
 if(!*q||strlen(q)!=3||hex(q[1])<0||hex(q[2])<0||c!=hex(q[1])*16+hex(q[2]))return 0;
 *q=0;char*f[14]={s};int k=1;
 for(q=s;*q&&k<14;q++)if(*q==','){*q=0;f[k++]=q+1;}
 if(k<8||strcmp(f[2],"A")||(k>12&&*f[12]=='N'))return -1;
 Point t;
 if(!coord(f[3],f[4],2,&t.lat)||!coord(f[5],f[6],3,&t.lon))return -1;
 *p=t;return 1;
}
static double wrap(double x){while(x>=360)x-=360;while(x<0)x+=360;return x;}
int sector(int deg){return (int)((wrap(deg)+22.5)/45)%8;}
int navigate(Point*p,Point*h,int*az){
 double a=p->lat*(RAD/1e7),b=h->lat*(RAD/1e7),d=((double)h->lon-p->lon)*(RAD/1e7);
 double x=sin((b-a)/2),y=sin(d/2),z=x*x+cos(a)*cos(b)*y*y;
 if(z>1)z=1;
 *az=(int)(wrap(atan2(sin(d)*cos(b),cos(a)*sin(b)-sin(a)*cos(b)*cos(d))/RAD)+.5)%360;
 return (int)(12742000*atan2(sqrt(z),sqrt(1-z))+.5);
}
__attribute__((noinline)) int arrival(int old,int m){return old?m<15:m<=10;}
double fuse(double last,double rate,double dt,double mag){
 double pred=last+rate*dt;
 return wrap(pred+dt/(.65+dt)*(wrap(mag-pred+180)-180));
}

