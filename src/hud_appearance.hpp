#ifndef SUPRA_HUD_APPEARANCE_HPP
#define SUPRA_HUD_APPEARANCE_HPP
namespace supra {
enum V2DashboardStyle { V2StyleBasic=0, V2StyleOrbit=1, V2StyleConverge=2 };
enum V2TachColor { V2ColorCyan=0, V2ColorWhite=1, V2ColorGreen=2,
                   V2ColorAmber=3, V2ColorBlue=4, V2ColorPurple=5 };
inline bool validDashboardStyle(unsigned value) { return value<=V2StyleConverge; }
inline bool validTachColor(unsigned value) { return value<=V2ColorPurple; }
inline const char* dashboardStyleName(unsigned value) {
    static const char* names[]={"Basic","Orbit","Converge"};
    return names[validDashboardStyle(value)?value:(unsigned)V2StyleBasic];
}
inline const char* tachColorName(unsigned value) {
    static const char* names[]={"Cyan","White","Green","Amber","Blue","Purple"};
    return names[validTachColor(value)?value:(unsigned)V2ColorCyan];
}
struct V2TachRgb {
    unsigned char r,g,b;
    V2TachRgb(unsigned char red,unsigned char green,unsigned char blue):r(red),g(green),b(blue){}
};
inline V2TachRgb tachBaseColor(unsigned value) {
    static const unsigned char palette[][3]={
        {90,210,255},{240,245,250},{80,230,140},
        {255,190,55},{80,145,255},{190,115,255}
    };
    const unsigned char* rgb=palette[validTachColor(value)?value:(unsigned)V2ColorCyan];
    return V2TachRgb(rgb[0],rgb[1],rgb[2]);
}
}
#endif
