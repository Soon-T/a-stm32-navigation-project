#define REG(a) (*(volatile uint32_t*)(a))
#define A 0x40010800
#define B 0x40010c00
#define U 0x40013800
static volatile uint32_t ms,head,tail;
static char rx[512];
void tick(void){ms++;}
void uart(void){
 unsigned sr=REG(U);
 if(sr&0x2f){
  char c=(char)REG(U+4);unsigned k=(head+1)&511;
  if((sr&0x20)&&!(sr&15)&&k!=tail){rx[head]=c;head=k;}
 }
}
extern void __main(void);
void Reset(void){__main();}
__attribute__((section("VECTORS"),used)) void (*const vectors[54])(void)={
 [0]=(void(*)(void))0x20005000,[1]=Reset,[15]=tick,[53]=uart};
static void wait(unsigned t){unsigned a=ms;while(ms-a<t){}}
static void init(void){
 REG(0x40021018)|=(1<<14)|13;
 REG(A+12)|=7;
 REG(A)=0x22444888;
 REG(B+12)|=192;REG(B)=(REG(B)&0xffffff)|0x66000000;
 REG(U+8)=833;REG(U+12)=0x2024;
 REG(0xe000e104)=32;
 REG(0xe000e014)=7999;REG(0xe000e018)=0;REG(0xe000e010)=7;
 wait(120);
}
static void bus(int clk,int dat){
 REG(B+16)=(clk?64:64<<16)|(dat?128:128<<16);
 for(int i=0;i<6;i++)__asm volatile("nop");
}
static int bit(int v){
 bus(0,v);bus(1,v);int x=REG(B+8)&128;bus(0,v);return !!x;
}
static int send(int b){for(int m=128;m;m>>=1)bit(b&m);return !bit(1);}
static int start(int a){bus(0,1);bus(1,1);bus(1,0);bus(0,0);return send(a);}
static void stop(void){bus(0,0);bus(1,0);bus(1,1);}
static int wr(int a,int r,int v){int ok=start(a*2)&&send(r)&&send(v);stop();return ok;}
static int rd(int a,int r,uint8_t*b,int n){
 int ok=start(a*2)&&send(r)&&start(a*2+1);
 if(ok)while(n--){int x=0;for(int i=0;i<8;i++)x=x*2+bit(1);*b++=(uint8_t)x;bit(!n);}
 stop();return ok;
}
static int oledAddr=60;
static void cmd(int v){wr(oledAddr,0,v);}
static void oled(void){
 if(!wr(60,0,0xae)&&wr(61,0,0xae))oledAddr=61;
 uint8_t s[]={0xae,0xd5,0x80,0xa8,63,0xd3,0,0x40,0x8d,20,0x20,2,0xa1,0xc8,0xda,18,0x81,127,0xd9,0xf1,0xdb,0x40,0xa4,0xa6,0xaf};
 for(unsigned i=0;i<sizeof s;i++)cmd(s[i]);
}
static uint8_t buf[1024];
static void flush(void){
 for(int j=0;j<8;j++){
 cmd(176+j);cmd(0);cmd(16);start(oledAddr<<1);send(64);
 for(int i=0;i<128;i++)send(buf[j*128+i]);
 stop();}
}
static void pixel(int x,int y){if((unsigned)x<128&&(unsigned)y<64)buf[x+128*(y>>3)]|=1<<(y&7);}
static void line(int x,int y,int u,int v){
 for(int i=0;i<=64;i++)pixel(x+(u-x)*i/64,y+(v-y)*i/64);
}
static void arrow(int s){
 static const int t[]={0,12,17,12,0,-12,-17,-12};
 int x=t[s],y=-t[(s+2)%8],a=100,b=36;
 for(int i=-1;i<=1;i++){
 line(a-x+i,b-y,a+x+i,b+y);
 for(int j=-1;j<=1;j+=2)line(a+x+i,b+y,a+x/3+j*y/2+i,b+y/3-j*x/2);
 }}
static void label(int x,int y,char*s){
 static const uint8_t f[][5]={
 {62,81,73,69,62},{0,66,127,64,0},{98,81,73,73,70},{34,65,73,73,54},{24,20,18,127,16},{39,69,69,69,57},{60,74,73,73,48},{1,113,9,5,3},{54,73,73,73,54},{6,73,73,41,30},
 {126,9,9,9,126},{127,73,73,73,54},{62,65,65,65,34},{127,65,65,34,28},{127,73,73,73,65},{127,9,9,9,1},{62,65,73,73,122},{127,8,8,8,127},{0,65,127,65,0},{32,64,65,63,1},{127,8,20,34,65},{127,64,64,64,64},{127,2,12,2,127},{127,4,8,16,127},{62,65,65,65,62},{127,9,9,9,6},{62,65,81,33,94},{127,9,25,41,70},{70,73,73,73,49},{1,1,127,1,1},{63,64,64,64,63},{31,32,64,32,31},{127,32,24,32,127},{99,20,8,20,99},{3,4,120,4,3},{97,81,73,69,67},{8,8,8,8,8},{0,96,96,0,0},{0}};
 for(;*s&&x<=123;x+=6,s++){
 int k=digit(*s)?*s-48:*s>='A'&&*s<='Z'?*s-55:*s=='-'?36:*s=='.'?37:38;
 for(int i=0;i<5;i++)buf[y*128+x+i]=f[k][i];}
}
static void num(int x,int y,int a,int dp){
 char b[18],*s=b+17;*s=0;int neg=a<0;if(neg)a=-a;
 int i=0;do{*--s=(char)(48+a%10);a/=10;if(++i==dp)*--s='.';}while(a||i<=dp);
 if(neg)*--s='-';label(x,y,s);
}
#define F 0x40022000
typedef struct{int magic,home;Point p;int ox,oy,sx,sy,trim;uint32_t sum;} Config;
static Config cfg;
static uint32_t checksum(Config*c){
 uint32_t v=0;for(unsigned i=0;i<sizeof(Config)-4;i++)v=v*31+((uint8_t*)c)[i];return v;
}
static Config *const rom=(Config*)0x0800fc00;
static int save(void){
 cfg.magic=0x331085;cfg.sum=checksum(&cfg);
 REG(F+4)=0x45670123;REG(F+4)=0xcdef89ab;
 REG(F+12)=52;REG(F+16)=2;REG(F+20)=(uint32_t)rom;REG(F+16)=66;
 while(REG(F+12)&1){}
 REG(F+16)=1;
 for(unsigned i=0;i<sizeof cfg;i+=2){
 uint16_t half;memcpy(&half,(uint8_t*)&cfg+i,2);
 *(volatile uint16_t*)(0x0800fc00u+i)=half;
 while(REG(F+12)&1){}
 }
 REG(F+16)=128;return !memcmp(&cfg,rom,sizeof cfg);
}

