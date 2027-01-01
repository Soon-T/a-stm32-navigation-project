__asm(".global __initial_sp\n.equ __initial_sp, 0x20005000");
#include <stdlib.h>
#include "nav.h"
#include "io.h"
static Point here,anchor;
static int valid,moving,arrived,dist,az,cal,page,magok,imuok,err;
static unsigned fixTime,moveTime,magTime,alarmTime;
static double yaw,bias;
static int leftX,rightX,leftY,rightY;
static char utc[9]="-- -- --";
// Walking profile. Reject isolated large jumps, require a second nearby fix.
static int accept(Point p){
 static Point candidate;
 static unsigned pending,when;
 int tmp;
 if(valid&&ms-fixTime<=3500){
  int m=navigate(&p,&here,&tmp);
  if(m>20+(int)((ms-fixTime)/125)){
   if(!pending||ms-when>3000||navigate(&p,&candidate,&tmp)>12){
    pending=1;candidate=p;when=ms;return 0;
   }
  }else if(m<12&&fabs((double)p.lon-here.lon)<1.8e9){
   p.lat=here.lat+(p.lat-here.lat)/2;
   p.lon=here.lon+(p.lon-here.lon)/2;
  }
 }
 here=p;pending=0;return 1;
}
static void gps(void){
 static char s[120];static int k;
 while(tail!=head){
 char c=rx[tail];tail=(tail+1)&511;
 if(c=='$')k=0;
 if(c=='\r'||c=='\n'){
 s[k]=0;k=0;Point raw;int rc=rmc(s,&raw);
 if(rc<0)valid=0;
 if(rc>0&&accept(raw)){
 for(int j=0;j<6;j++)utc[j+j/2]=digit(s[7+j])?s[7+j]:'-';
 int tmp;
 if(!valid||navigate(&here,&anchor,&tmp)>=6){anchor=here;moveTime=ms;}
 valid=1;fixTime=ms;
 if(cfg.home){
 dist=navigate(&here,&cfg.p,&az);
 int a=arrival(arrived,dist);
 if(a&&!arrived)alarmTime=ms;
 arrived=a;
 }}
 }else if(k<119)s[k++]=c;
 }
 if(ms-fixTime>3500)valid=0;
 if(!valid)arrived=0;
 moving=ms-moveTime<30000;
}
static int16_t le(uint8_t*p){return (int16_t)((p[1]<<8)|p[0]);}
static int mag16(const uint8_t *p){return ((int)p[0]<<8)+p[1]-32768;}
static void sensors(void){
 for(int i=0;i<9;i++)bit(1);stop();
 // MEMSIC MMC5983MA. 7-bit I2C address 0x30. Automatic set/reset, 50 Hz.
 wr(0x30,0x0A,0x80);wait(30);
 wr(0x30,0x09,0x20);wr(0x30,0x0A,0);wr(0x30,0x0B,0x0C);
 wr(0x6A,0x12,0x44);wr(0x6A,0x10,0x40);wr(0x6A,0x11,0x40); // BDU + IF_INC, 104 Hz
 wait(120);uint8_t b[2];int sum=0;
 for(int i=0;i<80;i++){if(rd(0x6A,0x26,b,2))sum+=le(b);wait(10);}
 bias=sum*.00875/80;
}
static void sample(void){
 static unsigned last;unsigned now=ms;
 double dt=(now-last)*.001;last=now;
 uint8_t b[14];
 imuok=rd(0x6A,0x0f,b,1)&&b[0]==0x6a&&rd(0x6A,0x26,b,8);
 if(imuok&&(abs(le(b+2))>5600||abs(le(b+4))>5600||le(b+6)<13000)){magok=0;return;}
 double rate=imuok?bias-le(b)*.00875:0;
 if(!rd(0x30,0x2F,b,1)||b[0]!=0x30||!rd(0x30,8,b,1)||!(b[0]&1)||!rd(0x30,0,b,6)){
 if(ms-magTime>500)magok=0;return;}
 int x=mag16(b),y=mag16(b+2);
 if(cal){
 if(x<leftX)leftX=x;if(x>rightX)rightX=x;
 if(y<leftY)leftY=y;if(y>rightY)rightY=y;return;}
 if(!cfg.sx||!cfg.sy){magok=0;return;}
 double a=(x-cfg.ox)/(double)cfg.sx,c=(y-cfg.oy)/(double)cfg.sy;
 if(a*a+c*c<.25||a*a+c*c>2.25){magok=0;return;}
 // X points forward, Y left, Z up.
 double m=wrap(atan2(c,a)/RAD+cfg.trim);
 yaw=magok&&dt<.5?fuse(yaw,rate,dt,m):m;magok=1;magTime=now;
}
static void key(int k){
 if(k==2&&page==2&&!cal){if(--cfg.trim<=-180)cfg.trim=180;return;}
 if(k==2){
 if(!cal){cal=1;magok=0;leftX=leftY=32767;rightX=rightY=-32768;}
 else if(rightX-leftX>200&&rightY-leftY>200){
 cfg.ox=(leftX+rightX)/2;cfg.oy=(leftY+rightY)/2;
 cfg.sx=(rightX-leftX)/2;cfg.sy=(rightY-leftY)/2;
 cal=0;err=!save();}
 return;}
 if(cal){if(k==1)cal=0;return;}
 if(k==1){if(page==2)err=!save();page=(page+1)%3;return;}
 if(page==2){if(++cfg.trim>180)cfg.trim=-179;return;}
 if(valid){cfg.p=here;cfg.home=1;arrived=1;dist=0;az=0;alarmTime=ms-2000;err=!save();}
}
static void show(void){
 memset(buf,0,sizeof buf);
 cmd(0x81);cmd(moving||cal?150:25);
 label(0,0,valid?"GPS OK":"NO FIX");label(56,0,imuok?"IMU":"---");label(88,0,magok?"MAG":"---");
 if(cal){
 label(0,2,"TURN FLAT 360");label(0,4,"SPAN");
 num(36,4,rightX-leftX,0);num(80,4,rightY-leftY,0);label(0,6,"CAL SAVE PAGE CANCEL");
 }else if(page==2){
 label(0,2,"TRUE NORTH OFFSET");num(0,4,cfg.trim,0);label(0,6,"SET UP CAL DN PAGE OK");
 }else if(page){
 if(valid){label(0,2,"LAT");num(30,2,here.lat,7);label(0,4,"LON");num(30,4,here.lon,7);}
 if(valid){label(0,7,"UTC");label(30,7,utc);}label(0,6,"HDG");if(magok)num(30,6,(int)yaw,0);
 }else if(!valid)label(0,3,"WAIT GPS OUTDOORS");
 else if(!cfg.home)label(0,3,"HOLD SET FOR HOME");
 else{
 label(0,2,"M");num(12,2,dist,0);
 if(arrived)label(0,4,"NEAR HOME");
 else if(magok){label(0,4,"BRG");num(30,4,az,0);arrow(sector(az-(int)(yaw+.5)));}
 else label(0,4,cfg.sx?"CHECK MAG OR LEVEL":"PRESS CAL");
 label(0,6,moving?"ACTIVE":"DIM");}
 if(err)label(0,7,"FLASH ERROR");
 flush();
}
static void diagnostics(void){
 unsigned last=ms-500;
 for(;;){
  gps();
  unsigned keys=(~REG(A+8))&7;
  REG(A+16)=(keys&1)?128:128<<16;
  REG(0x40000420)=(keys&4)?1:0;
  if(ms-last>=300){
   last=ms;uint8_t b[6];
   int imu=rd(106,15,b,1)&&b[0]==106;
   int mag=rd(0x30,0x2F,b,1)&&b[0]==0x30&&rd(0x30,0,b,6);
   memset(buf,0,sizeof buf);
   label(0,0,"RETURN V3 TEST");
   label(0,1,imu?"IMU ID OK":"IMU ID FAIL");
   label(0,2,mag?"MAG XY":"MAG READ FAIL");
   if(mag){num(42,2,mag16(b),0);num(84,2,mag16(b+2),0);}
   label(0,3,valid?"GPS FIX":"GPS NO FIX");
   label(0,4,"RX INDEX");num(60,4,head,0);
   label(0,5,"KEYS");num(42,5,keys,0);
   label(0,6,"SET LED   CAL BEEP");
   label(0,7,"REBOOT TO EXIT");flush();
  }
  __asm volatile("wfi");
 }
}
int main(void){
 init();int testMode=!(REG(A+8)&2);
 REG(0x4002101c)|=2; // TIM3 CH1, PA6, 4 kHz piezo
 REG(A)=(REG(A)&0xf0ffffff)|0x0a000000;
 REG(0x4000042c)=1999;REG(0x40000434)=1000;
 REG(0x40000418)=0x60;REG(0x40000400)=1;
 memcpy(&cfg,rom,sizeof cfg);
 if(cfg.magic!=0x331085||cfg.sum!=checksum(&cfg))memset(&cfg,0,sizeof cfg);
 oled();label(0,2,"KEEP STILL");flush();sensors();if(testMode)diagnostics();
 unsigned ts=0,ui=0,down=0;int held=-1,fired=0;
 for(;;){
 gps();unsigned now=ms;
 int k=(~REG(A+8))&7;k=k==1?0:k==2?1:k==4?2:-1;
 if(k!=held){held=k;down=now;fired=0;}
 if(k>=0&&!fired&&now-down>=(k==0&&page!=2?1100:45)){
 key(k);fired=1;moveTime=ms;ui=now-2000;}
 if(ms-ts>=40){ts=ms;sample();}
 int buzz=arrived&&valid&&ms-alarmTime<1400&&(ms-alarmTime)%450<200;
 REG(A+16)=arrived&&valid?128:128<<16;
 REG(0x40000420)=buzz?1:0;
 if(ms-ui>=(moving||cal?350:1500)){ui=ms;show();}
 __asm volatile("wfi");
 }}




