"""Local interactor for the Focus Hunter autofocus problem.

Usage: python interactor.py CASE_FILE_OR_DIR [...] -- COMMAND [ARG ...]

Runs COMMAND once per case, answers its motor queries over standard input and
output, and prints one JSON result per case followed by a summary.

Provided for illustration of the protocol and scoring; the evaluation platform
uses a different implementation.
"""

import json
import subprocess
import sys
import threading
from pathlib import Path

TIMEOUT_SECONDS = 10
MAX_QUERIES = 200


class SubmissionError(Exception):
    """The submission failed; the case scores 0."""


def score(target, positions):
    """Score the list of queried positions; see README.md for the rules."""
    final = positions[-1] if positions else 0
    search_cost = reversals = direction = 0
    previous = 0
    for position in [0] + positions:
        step = position - previous
        new_direction = (step > 0) - (step < 0)
        if new_direction and direction and new_direction != direction:
            reversals += 1
        direction = new_direction or direction
        search_cost += abs(step) + 1
        previous = position
    search_cost -= 1  # the starting position is not a query

    result = {
        "final_index": final,
        "target_index": target,
        "distance": abs(final - target),
        "query_count": len(positions),
        "search_cost": search_cost,
        "reversal_count": reversals,
        "rightmost_index": max([0] + positions),
        "redundant_steps": max(0, max([0] + positions) - target),
    }
    if (
        result["distance"] > 3
        or reversals >= 7
        or result["redundant_steps"] >= 200
        or len(positions) >= MAX_QUERIES
    ):
        result["score"] = 0
    else:
        result["score"] = max(
            0,
            3000
            - 200 * result["distance"]
            - search_cost
            - 30 * reversals
            - result["redundant_steps"],
        )
    return result


def play(process, values):
    """Answer the submission's queries and return the queried positions."""
    positions = []
    try:
        process.stdin.write(f"{len(values)}\n")
        process.stdin.flush()
        while True:
            message = process.stdout.readline().strip()
            if message == "DONE":
                break
            if not message:
                raise SubmissionError("submission exited before sending DONE")
            if message.startswith("ERROR"):
                raise SubmissionError(f"submission reported {message}")
            try:
                index = int(message)
            except ValueError:
                raise SubmissionError(
                    f"invalid protocol message {message!r}; write debug output to stderr"
                ) from None
            if not 0 <= index < len(values):
                raise SubmissionError(f"index {index} is outside 0..{len(values) - 1}")
            if len(positions) > MAX_QUERIES:
                raise SubmissionError("submission sent too many queries")
            positions.append(index)
            process.stdin.write(f"{values[index]}\n")
            process.stdin.flush()
        process.stdin.close()
    except OSError:
        raise SubmissionError("submission closed its input stream") from None
    if process.wait() != 0:
        raise SubmissionError(f"submission exited with status {process.returncode}")
    return positions


def run_case(command, path):
    """Run command on one case file and return its result dictionary."""
    length, target, *values = [int(v) for v in Path(path).read_text().split()]
    assert len(values) == length, f"{path} is malformed"
    process = subprocess.Popen(
        command, stdin=subprocess.PIPE, stdout=subprocess.PIPE, text=True
    )
    timer = threading.Timer(TIMEOUT_SECONDS, process.kill)
    timer.start()
    try:
        return score(target - 1, play(process, values))
    except SubmissionError as error:
        if not timer.is_alive():
            error = f"submission exceeded the {TIMEOUT_SECONDS} s time limit"
        return {"score": 0, "error": str(error)}
    finally:
        timer.cancel()
        process.kill()
        process.wait()


def main(args):
    if "--" not in args:
        sys.exit(__doc__)
    separator = args.index("--")
    command = args[separator + 1 :]
    paths = []
    for arg in args[:separator]:
        path = Path(arg)
        paths += sorted(path.rglob("*.txt")) if path.is_dir() else [path]

    total = 0
    for path in paths:
        result = run_case(command, path)
        total += result["score"]
        print(json.dumps({"case": str(path), **result}), flush=True)
    print(json.dumps({"total_score": total, "average_score": total / len(paths)}))


if __name__ == "__main__":
    main(sys.argv[1:])
