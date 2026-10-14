# TechArena France 2026 Optical: Focus Hunter

An autofocus motor must find the position of maximum image sharpness. Your
program moves the motor by querying positions and reading back their sharpness,
and must finish parked on the main peak while keeping the motor travel low.

## Starters

Each `autofocus_*` folder contains a short example algorithm. Edit only the
contestant file. The other files connect your code to the interactor.

| Language | Contestant file | Implement | Motor call |
| --- | --- | --- | --- |
| C | `autofocus_c/solution.c` | `uint32_t FindPeak(uint32_t arrayLength)` | `int32_t RunMotor(uint32_t idx)` |
| C++ | `autofocus_cpp/solution.cpp` | `uint32_t FindPeak(uint32_t arrayLength)` | `int32_t RunMotor(uint32_t idx)` |
| Java | `autofocus_java/Solution.java` | `static int findPeak(int arrayLength)` | `Main.runMotor(int index)` |
| Python | `autofocus_python/contestant.py` | `find_peak(array_length)` | `run_motor(index)` |

The motor call moves the motor to a zero-based index and returns the sharpness
there. Your function must return 0 with the motor left at your chosen position.
Write any debugging output to standard error: standard output is used to talk
to the interactor.

## Running locally

`interactor.py` plays the motor and computes the score. It is provided for
illustration, to show the protocol and the scoring rules. The evaluation
platform uses a different implementation, so error handling and limits may
differ in edge cases. It needs Python 3.14 and nothing else. From this folder:

```sh
python interactor.py usecase -- python autofocus_python/main.py

gcc -O2 -std=c11 -o autofocus_c/main autofocus_c/main.c autofocus_c/solution.c
python interactor.py usecase -- autofocus_c/main

g++ -O2 -std=c++17 -o autofocus_cpp/main autofocus_cpp/main.cpp autofocus_cpp/solution.cpp
python interactor.py usecase -- autofocus_cpp/main

javac autofocus_java/Main.java autofocus_java/Solution.java
python interactor.py usecase -- java -cp autofocus_java Main
```

Pass case files or directories before `--`. The interactor prints one JSON line
per case, then the total and average score:

```json
{"case": "usecase/case15.txt", "final_index": 80, "target_index": 79, "distance": 1, "query_count": 13, "search_cost": 153, "reversal_count": 1, "rightmost_index": 110, "redundant_steps": 31, "score": 2586}
{"total_score": 2586, "average_score": 2586.0}
```

A failing submission (invalid index, unexpected output, crash, or more than 10
seconds) scores zero, with an `error` field explaining why.

## Scoring

The motor starts at index 0, and its final position (`final_index`) is your
answer. `target_index` is the main peak. The output fields correspond to these
terms in the problem statement:

- `distance` (distance in steps): distance between the final position and the
  main peak.
- `query_count` (search steps): number of motor calls.
- `search_cost` (total search cost): one per motor call plus the total distance
  moved.
- `reversal_count` (oscillation count): number of changes in movement
  direction.
- `rightmost_index`: the rightmost index the motor reached.
- `redundant_steps` (overshoot distance): `rightmost_index` minus the main peak
  index, or 0 if the motor never went past the peak.

The score is zero if `distance` exceeds 3, or if `reversal_count` reaches 7,
`redundant_steps` reaches 200, or `query_count` reaches 200. Otherwise:

```text
score = max(0, 3000 - 200 * distance - search_cost
                  - 30 * reversal_count - redundant_steps)
```

## Test case format

A case file contains whitespace-separated integers: the array length, the
position of the peak (counted from 1 as the starting index), then the sharpness
values.
