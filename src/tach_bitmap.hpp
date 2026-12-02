#ifndef SUPRA_TACH_BITMAP_HPP
#define SUPRA_TACH_BITMAP_HPP
#include "hud_core.hpp"
#include <vector>
namespace supra {
// Exact live-negotiated bitmap geometry. Opaque BGRA, ready for RLE32.
std::vector<unsigned char> tachBitmap(const Frame& frame);
// Optional S2000-inspired layout; color projection requires vehicle validation.
std::vector<unsigned char> tachBitmapSport(const Frame& frame);
// V2 offline candidate in the existing 150x36 canvas. No live source selection.
// Unavailable boost is rendered as dashes, never as a synthetic live value.
std::vector<unsigned char> tachBitmapV2(const Frame& frame);
// Externally rendered 230x36 candidate. Values require validated fresh inputs.
struct V2WideOptions {
    enum ShiftMode { Steady, Flash };
    ShiftMode shiftMode; bool menu, simulated, performanceValidated, gearValidated;
    uint64_t nowMs; Sample horsepower, torqueLbFt, gear;
    V2WideOptions():shiftMode(Steady),menu(false),simulated(false),performanceValidated(false),gearValidated(false),nowMs(0){}
};
std::vector<unsigned char> tachBitmapV2Wide(const Frame& frame,const V2WideOptions& options);
std::vector<unsigned char> tachBitmapV2Wide(const Frame& frame);
}
#endif
