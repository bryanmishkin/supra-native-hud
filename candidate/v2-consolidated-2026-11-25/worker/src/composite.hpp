#ifndef SUPRA_COMPOSITE_HPP
#define SUPRA_COMPOSITE_HPP
#include "hud_core.hpp"
#include <vector>
#ifndef SUPRA_TAIL_WIDTH
#define SUPRA_TAIL_WIDTH 68
#endif
#if SUPRA_TAIL_WIDTH != 68 && SUPRA_TAIL_WIDTH != 64
#error Unexpected tail width
#endif
namespace supra {
struct CompositeInput {
    Frame frame;
    Sample gear, manifoldKpa, ambientKpa;
    bool gearValidated, pressureValidated;
    CompositeInput():gearValidated(false),pressureValidated(false){}
};
struct CompositeTiles {
    std::vector<unsigned char> primary, tail;
    bool draw;
    CompositeTiles():primary(150*36*4,0),tail(SUPRA_TAIL_WIDTH*36*4,0),draw(false){}
};
// Renderer only; draw=false requires the existing owned-graph withdrawal.
// Blank image data is NOT an acknowledgement of resource removal.
CompositeTiles composite(const CompositeInput&, uint64_t now, bool shiftCueLit=false);
}
#endif
