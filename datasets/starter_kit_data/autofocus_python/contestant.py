"""Contestant solution for the Focus Hunter autofocus problem.

`run_motor(index)` is injected by main.py: it moves the motor to index and
returns the sharpness there. `find_peak` must return 0 with the motor left at
the chosen position.
"""


def find_peak(array_length):
    # Simple example: scan right in steps of 10, stop once the sharpness falls
    # below half of the best value seen, then move back to the best position.
    step = 10
    index = 0
    best_index, best_value = 0, run_motor(0)

    while index + step < array_length:
        index += step
        value = run_motor(index)
        if value > best_value:
            best_index, best_value = index, value
        elif value < best_value // 2:
            break
    run_motor(best_index)
    return 0
