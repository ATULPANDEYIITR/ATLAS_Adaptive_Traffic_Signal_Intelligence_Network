#include "atlas/controller.hpp"
#include <iostream>
#include <stdexcept>
#include <string>
namespace {
void require(bool condition, const std::string& message) { if (!condition) throw std::runtime_error(message); }
void test_minimum_green_is_respected() {
    const auto decision = atlas::decide_next_phase(atlas::Phase::NorthSouth, 1, 1, 100, 100, 5, 10, 60);
    require(!decision.switch_required, "controller switched before minimum green");
    require(decision.next_phase == atlas::Phase::NorthSouth, "minimum green changed the phase");
}
void test_opposing_demand_requests_switch() {
    const auto decision = atlas::decide_next_phase(atlas::Phase::NorthSouth, 10, 10, 30, 30, 20, 10, 60);
    require(decision.switch_required, "higher opposing demand did not request a switch");
    require(decision.next_phase == atlas::Phase::EastWest, "wrong next phase selected");
    require(decision.reason == "opposing_demand_higher", "wrong decision reason");
}
void test_maximum_green_forces_switch() {
    const auto decision = atlas::decide_next_phase(atlas::Phase::EastWest, 0, 0, 100, 100, 60, 10, 60);
    require(decision.switch_required, "maximum green did not force a switch");
    require(decision.next_phase == atlas::Phase::NorthSouth, "wrong phase after maximum green");
    require(decision.reason == "maximum_green_reached", "wrong maximum-green reason");
}
void test_invalid_queue_is_rejected() {
    bool rejected = false;
    try { (void)atlas::decide_next_phase(atlas::Phase::NorthSouth, -1, 0, 0, 0, 10); }
    catch (const std::invalid_argument&) { rejected = true; }
    require(rejected, "negative queue length was accepted");
}
}
int main() {
    try {
        test_minimum_green_is_respected();
        test_opposing_demand_requests_switch();
        test_maximum_green_forces_switch();
        test_invalid_queue_is_rejected();
        std::cout << "All C++ controller tests passed.\n";
        return 0;
    } catch (const std::exception& error) {
        std::cerr << "C++ controller test failure: " << error.what() << '\n';
        return 1;
    }
}
