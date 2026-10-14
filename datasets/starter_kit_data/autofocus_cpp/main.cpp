#include <cstdint>
#include <cstdlib>
#include <iostream>

#include "solution.h"

int32_t RunMotor(uint32_t idx)
{
    int32_t sharpness;

    std::cout << idx << std::endl;
    if (!(std::cin >> sharpness)) {
        std::exit(EXIT_FAILURE);
    }
    return sharpness;
}

int main()
{
    uint32_t arrayLength;

    if (!(std::cin >> arrayLength)) {
        return EXIT_FAILURE;
    }
    if (FindPeak(arrayLength) != 0) {
        std::cerr << "The contestant function must return integer 0 on success. Move the motor to your chosen position before returning; do not return the position itself." << std::endl;
        std::cout << "ERROR INVALID_RETURN" << std::endl;
        return EXIT_FAILURE;
    }
    std::cout << "DONE" << std::endl;
    return EXIT_SUCCESS;
}
