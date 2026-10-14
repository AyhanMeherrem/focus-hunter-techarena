#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>

#include "solution.h"

int32_t RunMotor(uint32_t idx)
{
    int32_t sharpness;

    printf("%u\n", idx);
    fflush(stdout);
    if (scanf("%d", &sharpness) != 1) {
        exit(EXIT_FAILURE);
    }
    return sharpness;
}

int main(void)
{
    uint32_t arrayLength;

    if (scanf("%u", &arrayLength) != 1) {
        return EXIT_FAILURE;
    }
    if (FindPeak(arrayLength) != 0) {
        fprintf(stderr, "The contestant function must return integer 0 on success. Move the motor to your chosen position before returning; do not return the position itself.\n");
        printf("ERROR INVALID_RETURN\n");
        fflush(stdout);
        return EXIT_FAILURE;
    }
    printf("DONE\n");
    fflush(stdout);
    return EXIT_SUCCESS;
}
