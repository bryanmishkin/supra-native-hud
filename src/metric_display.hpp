#ifndef SUPRA_METRIC_DISPLAY_HPP
#define SUPRA_METRIC_DISPLAY_HPP

namespace supra {
// A bounded presentation value, produced after source/age/unit validation.
// The default remains disabled so adding this type cannot enable a new feed.
struct MetricDisplayValue {
    char text[16], label[9];
    bool valid, enabled;
    MetricDisplayValue() : valid(false), enabled(false) {
        text[0] = 0;
        label[0] = 0;
    }
};
}
#endif
