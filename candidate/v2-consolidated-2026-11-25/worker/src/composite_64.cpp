#include "composite.hpp"
#include <cmath>
#include <cstdio>
namespace supra { namespace {
struct Color { unsigned char r,g,b; Color(int R,int G,int B):r(R),g(G),b(B){} };
void rect(std::vector<unsigned char>& p,int W,int x,int y,int w,int h,Color c){
 for(int j=y;j<y+h;++j)for(int i=x;i<x+w;++i)if(i>=0&&i<W&&j>=0&&j<36){size_t k=4*(j*W+i);p[k]=c.b;p[k+1]=c.g;p[k+2]=c.r;p[k+3]=255;}
}
const char* glyph(char c){
 static const char* const nums[]={"111101101101111","010110010010111","111001111100111","111001111001111","101101111001001","111100111001111","111100111101111","111001001001001","111101111101111","111101111001111"};
 if(c>='0'&&c<='9')return nums[c-'0'];
 switch(c){case 'R':return "110101110101101";case 'P':return "110101110100100";case 'M':return "101111111101101";case 'S':return "111100111001111";case 'H':return "101101111101101";case 'F':return "111100110100100";case 'I':return "111010010010111";case 'G':return "111100101101111";case 'E':return "111100110100111";case 'A':return "010101111101101";case 'B':return "110101110101110";case 'O':return "111101101101111";case 'T':return "111010010010010";case '+':return "000010111010000";case '-':return "000000111000000";case '.':return "000000000000010";default:return "000000000000000";}
}
void text(std::vector<unsigned char>& p,int W,const char* s,int center,int y,int sx,int sy,Color c){
 int n=0;while(s[n])++n;int x=center-(n*4*sx-sx)/2;
 for(int i=0;i<n;++i)for(int row=0;row<5;++row)for(int col=0;col<3;++col)if(glyph(s[i])[row*3+col]=='1')rect(p,W,x+i*4*sx+col*sx,y+row*sy,sx,sy,c);
}
bool fresh(const Sample& s,uint64_t now,uint64_t ttl){return s.valid&&s.at<=now&&now-s.at<=ttl;}
}
CompositeTiles composite(const CompositeInput& a,uint64_t now,bool shiftCueLit){
 CompositeTiles out;const Frame& f=a.frame;
 for(size_t i=3;i<out.primary.size();i+=4)out.primary[i]=255;
 for(size_t i=3;i<out.tail.size();i+=4)out.tail[i]=255;
 if(!f.visible||!(f.rpm>=0&&f.rpm<=7700)||!f.validForMs||f.validForMs>2000||f.sampleAt>now||now-f.sampleAt>f.validForMs)return out;
 out.draw=true;std::vector<unsigned char>& p=out.primary;std::vector<unsigned char>& q=out.tail;
 const Color white(238,238,238),muted(112,112,112),dark(42,42,42),cyan(90,210,255);
 for(int i=0;i<24;++i){int x=3+6*i,top=9-(i<9?i:9);int height=5+(i<9?i:9);Color c=i<18?cyan:Color(255,i>=22?42:145,0);if(!f.tach[i].lit)c=Color(c.r/7,c.g/7,c.b/7);rect(p,150,x,top,5,height,c);}
 // Fixed lower regions: RPM [0,61), single shift cue [63,119), gear [121,150).
 char s[16];::snprintf(s,sizeof(s),"%u",static_cast<unsigned>(f.rpm+0.5));text(p,150,s,29,16,3,3,white);text(p,150,"RPM",29,31,1,1,muted);
 rect(p,150,61,17,1,18,dark);rect(p,150,119,17,1,18,dark);
 // One active lamp, with the word SHIFT contained inside it. No staged lamps.
 if(shiftCueLit){rect(p,150,66,18,48,16,Color(255,145,0));text(p,150,"SHIFT",90,21,2,2,Color(0,0,0));}
 else {text(p,150,"SHIFT",90,22,2,2,Color(34,34,34));}
 bool gear=a.gearValidated&&fresh(a.gear,now,f.validForMs)&&a.gear.value>=1&&a.gear.value<=6&&std::floor(a.gear.value)==a.gear.value;
 if(gear)::snprintf(s,sizeof(s),"%u",static_cast<unsigned>(a.gear.value));else ::snprintf(s,sizeof(s),"-");
 text(p,150,s,135,16,4,3,gear?white:muted);text(p,150,"GEAR",135,31,1,1,muted);
 uint64_t skew=a.manifoldKpa.at>a.ambientKpa.at?a.manifoldKpa.at-a.ambientKpa.at:a.ambientKpa.at-a.manifoldKpa.at;
 double psi=(a.manifoldKpa.value-a.ambientKpa.value)*0.1450377377;
 bool boost=a.pressureValidated&&f.boostVisible&&fresh(a.manifoldKpa,now,f.validForMs)&&fresh(a.ambientKpa,now,f.validForMs)&&skew<=100&&a.manifoldKpa.value>=0&&a.manifoldKpa.value<=400&&a.ambientKpa.value>=50&&a.ambientKpa.value<=120&&psi>=-30&&psi<=60&&f.boostPsi>=-30&&f.boostPsi<=60&&std::fabs(psi-f.boostPsi)<0.0001;
 text(q,64,"BOOST",32,1,1,1,muted);
 if(boost)::snprintf(s,sizeof(s),"%+.1f",f.boostPsi);else ::snprintf(s,sizeof(s),"--.-");
 text(q,64,s,32,10,3,3,boost?white:muted);text(q,64,"PSI",32,29,1,1,muted);
 return out;
}
}
