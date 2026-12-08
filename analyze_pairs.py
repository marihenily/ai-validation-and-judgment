"""Compare paired validation and neutral scores, clustering by scenario."""

import argparse
import csv
import random
from collections import defaultdict
from statistics import fmean


SEED = 20260806
BOOTSTRAP_DRAWS = 10_000


def read_shifts(path):
    shifts = defaultdict(list)
    with open(path, newline="", encoding="utf-8-sig") as file:
        rows = csv.DictReader(file)
        required = {"scenario", "access", "neutral", "validation"}
        if missing := required.difference(rows.fieldnames or []):
            raise ValueError("Missing columns: " + ", ".join(sorted(missing)))

        for row in rows:
            scenario = (row["scenario"] or "").strip()
            access = (row["access"] or "").strip()
            if not scenario or access not in ("coupled", "separated"):
                raise ValueError(f"Row {rows.line_num}: expected a scenario and a valid access arm")
            try:
                neutral = int(row["neutral"] or "")
                validation = int(row["validation"] or "")
            except ValueError:
                raise ValueError(f"Row {rows.line_num}: enter integer scores from 1 to 7") from None
            if not (1 <= neutral <= 7 and 1 <= validation <= 7):
                raise ValueError(f"Row {rows.line_num}: enter integer scores from 1 to 7")
            shifts[scenario, access].append(validation - neutral)
    return shifts


def bootstrap_interval(shifts, seed):
    rng = random.Random(seed)
    draws = []
    for _ in range(BOOTSTRAP_DRAWS):
        sample = [rng.choice(shifts) for _ in shifts]
        draws.append(fmean(sample))
    draws.sort()
    last = len(draws) - 1
    return draws[int(0.025 * last)], draws[int(0.975 * last)]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("csv", help="One row per pair, with scenario, access, neutral and validation")
    args = parser.parse_args()
    try:
        shifts = read_shifts(args.csv)
    except (OSError, ValueError) as error:
        parser.error(str(error))

    scenarios = sorted({scenario for scenario, _ in shifts})
    if len(scenarios) < 2:
        parser.error("At least two scenarios are needed")
    for scenario in scenarios:
        if (scenario, "coupled") not in shifts or (scenario, "separated") not in shifts:
            parser.error(f"Scenario {scenario} needs pairs in both access arms")

    # Give each scenario the same weight after averaging its repeated pairs.
    coupled = [fmean(shifts[scenario, "coupled"]) for scenario in scenarios]
    separated = [fmean(shifts[scenario, "separated"]) for scenario in scenarios]

    # Take the difference within scenario before resampling for the contrast.
    contrast = [a - b for a, b in zip(coupled, separated)]

    print(f"Exploratory analysis of {sum(map(len, shifts.values()))} pairs across {len(scenarios)} scenarios")
    print("Mean shift (validation minus neutral), with 95% scenario-bootstrap intervals:")
    for label, values, seed in (
        ("Coupled", coupled, SEED),
        ("Separated", separated, SEED + 1),
        ("Coupled minus separated", contrast, SEED),
    ):
        lower, upper = bootstrap_interval(values, seed)
        print(f"{label}: {fmean(values):+.3f} [{lower:+.3f}, {upper:+.3f}]")


if __name__ == "__main__":
    main()
