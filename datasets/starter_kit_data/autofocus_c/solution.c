#include "solution.h"

/* Provided by main.c: moves the motor to idx and returns its sharpness. */
extern int32_t RunMotor(uint32_t idx);

/*
 * Simple example: scan right in steps of 10, stop once the sharpness falls
 * below half of the best value seen, then move back to the best position.
 * Return 0 on success, with the motor left at the chosen position.
 */
uint32_t FindPeak(uint32_t arrayLength)
{
    uint32_t step = 10;
    uint32_t index = 0;
    uint32_t bestIndex = 0;
    int32_t bestValue = RunMotor(0);

    while (index + step < arrayLength) {
        index += step;
        int32_t value = RunMotor(index);
        if (value > bestValue) {
            bestIndex = index;
            bestValue = value;
        } else if (value < bestValue / 2) {
            break;
        }
    }
    RunMotor(bestIndex);
    return 0;
}
