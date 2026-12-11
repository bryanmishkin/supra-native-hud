// Offline native menu observation and one-shot HMI application restart only.
// All settings are still written by the production native callbacks via knob
// input. Never use this instrumented library in a vehicle package.
#define SUPRA_REHEARSAL_RESTART_STYLE 9
#include "v23_menu_rehearsal.cpp"
