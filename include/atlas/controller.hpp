#ifndef ATLAS_CONTROLLER_HPP
#define ATLAS_CONTROLLER_HPP

#include <cmath>
#include <stdexcept>
#include <string>

namespace atlas {

enum class Phase { NorthSouth, EastWest };

struct Decision {
    Phase current_phase;
    Phase next_phase;
    bool switch_required;
    std::string reason;
};

inline const char* phase_name(Phase phase) {
    if (phase == Phase::NorthSouth) return "NS";
    if (phase == Phase::EastWest) return "EW";
    throw std::invalid_argument("phase is invalid");
}

inline Decision decide_next_phase(
    Phase current_phase,
    int north_queue,
    int south_queue,
    int east_queue,
    int west_queue,
    unsigned int green_elapsed_seconds,
    unsigned int min_green_seconds = 10,
    unsigned int max_green_seconds = 60,
    double switch_threshold = 1.2
) {
    if (current_phase != Phase::NorthSouth && current_phase != Phase::EastWest) {
        throw std::invalid_argument("current phase is invalid");
    }
    if (north_queue < 0 || south_queue < 0 || east_queue < 0 || west_queue < 0) {
        throw std::invalid_argument("queue lengths must be non-negative");
    }
    if (min_green_seconds == 0 || max_green_seconds < min_green_seconds) {
        throw std::invalid_argument("green timing limits are invalid");
    }
    if (!std::isfinite(switch_threshold) || switch_threshold <= 1.0 || switch_threshold > 10.0) {
        throw std::invalid_argument("switch threshold must be finite and in (1.0, 10.0]");
    }

    const long long current_demand = current_phase == Phase::NorthSouth
        ? static_cast<long long>(north_queue) + south_queue
        : static_cast<long long>(east_queue) + west_queue;
    const long long opposing_demand = current_phase == Phase::NorthSouth
        ? static_cast<long long>(east_queue) + west_queue
        : static_cast<long long>(north_queue) + south_queue;
    const Phase next_phase = current_phase == Phase::NorthSouth
        ? Phase::EastWest
        : Phase::NorthSouth;

    if (green_elapsed_seconds < min_green_seconds) {
        return {current_phase, current_phase, false, "minimum_green_not_reached"};
    }
    if (green_elapsed_seconds >= max_green_seconds) {
        return {current_phase, next_phase, true, "maximum_green_reached"};
    }
    if (static_cast<double>(opposing_demand) > static_cast<double>(current_demand) * switch_threshold) {
        return {current_phase, next_phase, true, "opposing_demand_higher"};
    }
    return {current_phase, current_phase, false, "current_phase_retained"};
}

}  // namespace atlas

#endif  // ATLAS_CONTROLLER_HPP
