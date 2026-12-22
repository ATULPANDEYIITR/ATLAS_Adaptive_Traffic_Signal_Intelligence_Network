#include "atlas/controller.hpp"
#include <exception>
#include <iostream>
#include <limits>
#include <string>
namespace {
unsigned int parse_unsigned(const char* raw, const std::string& name) {
    const std::string text(raw);
    if (text.empty()) throw std::invalid_argument(name + " must be a non-negative integer");
    for (const char character : text) if (character < '0' || character > '9') throw std::invalid_argument(name + " must be a non-negative integer");
    const unsigned long long parsed = std::stoull(text);
    if (parsed > std::numeric_limits<unsigned int>::max()) throw std::invalid_argument(name + " is too large");
    return static_cast<unsigned int>(parsed);
}
int parse_queue(const char* raw, const std::string& name) {
    const unsigned int parsed = parse_unsigned(raw, name);
    if (parsed > static_cast<unsigned int>(std::numeric_limits<int>::max())) throw std::invalid_argument(name + " is too large");
    return static_cast<int>(parsed);
}
void print_usage() {
    std::cerr << "Usage: atlas_signal_cli <NS|EW> <north> <south> <east> <west> <green_elapsed_s> [min_green_s] [max_green_s]\n";
}
}
int main(int argc, char* argv[]) {
    if (argc < 7 || argc > 9) { print_usage(); return 2; }
    try {
        const std::string phase_argument(argv[1]);
        atlas::Phase phase;
        if (phase_argument == "NS") phase = atlas::Phase::NorthSouth;
        else if (phase_argument == "EW") phase = atlas::Phase::EastWest;
        else throw std::invalid_argument("phase must be NS or EW");
        const int north = parse_queue(argv[2], "north queue");
        const int south = parse_queue(argv[3], "south queue");
        const int east = parse_queue(argv[4], "east queue");
        const int west = parse_queue(argv[5], "west queue");
        const unsigned int elapsed = parse_unsigned(argv[6], "green elapsed time");
        const unsigned int minimum = argc >= 8 ? parse_unsigned(argv[7], "minimum green time") : 10U;
        const unsigned int maximum = argc >= 9 ? parse_unsigned(argv[8], "maximum green time") : 60U;
        const atlas::Decision decision = atlas::decide_next_phase(phase, north, south, east, west, elapsed, minimum, maximum);
        std::cout << "{\"action\":\"" << (decision.switch_required ? "SWITCH" : "HOLD")
                  << "\",\"current_phase\":\"" << atlas::phase_name(decision.current_phase)
                  << "\",\"next_phase\":\"" << atlas::phase_name(decision.next_phase)
                  << "\",\"reason\":\"" << decision.reason << "\"}\n";
        return 0;
    } catch (const std::exception& error) {
        std::cerr << "atlas_signal_cli: error: " << error.what() << '\n';
        return 2;
    }
}
