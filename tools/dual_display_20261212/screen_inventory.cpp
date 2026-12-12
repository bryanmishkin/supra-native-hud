// Native Screen prerequisite check. No window creation or pixel writes.
#include <stdio.h>
#include "native_screen.hpp"
int main() {
    setvbuf(stdout, 0, _IONBF, 0);
    puts("DUAL_SCREEN_INVENTORY_BEGIN no_window_created=1");
    kombi::pip::corrected_screen::ScreenOutput output = {0,0,0,0,"",0,0};
    bool supported = output.inspect(0);
    bool closed = output.close();
    printf("DUAL_SCREEN_INVENTORY_END supported=%u context_released=%u\n",
           unsigned(supported), unsigned(closed));
    return supported && closed ? 0 : 43;
}
