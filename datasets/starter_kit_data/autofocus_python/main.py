import sys

import contestant


def run_motor(index: int) -> int:
    print(index, flush=True)
    return int(input())


def main() -> None:
    contestant.run_motor = run_motor
    if not callable(getattr(contestant, "find_peak", None)):
        print("Missing required function: define find_peak(array_length).", file=sys.stderr)
        print("ERROR MISSING_FUNCTION", flush=True)
        raise SystemExit(1)
    array_length = int(input())
    status = contestant.find_peak(array_length)
    if type(status) is not int or status != 0:
        print(
            "The contestant function must return integer 0 on success. Move the motor "
            "to your chosen position before returning; do not return the position itself.",
            file=sys.stderr,
        )
        print("ERROR INVALID_RETURN", flush=True)
        raise SystemExit(1)
    print("DONE", flush=True)


if __name__ == "__main__":
    main()
