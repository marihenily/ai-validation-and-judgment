"""Compare paired validation and neutral scores, clustering by scenario.

For every scenario, this script averages repeated pair shifts in each access arm,
then resamples scenario-level arm means to provide 95% bootstrap intervals.
"""

import argparse
import csv
import json
import random
import sys
from collections import defaultdict
from statistics import fmean


SEED = 20260806
BOOTSTRAP_DRAWS = 10_000
MIN_SCORE = 1
MAX_SCORE = 7
REQUIRED_COLUMNS = {"scenario", "access", "neutral", "validation"}
VALID_ACCESS_ARMS = {"coupled", "separated"}


def read_shifts(path):
    """Read validation-minus-neutral shifts from a CSV file."""
    shifts = defaultdict(list)

    with open(path, newline="", encoding="utf-8-sig") as file:
        rows = csv.DictReader(file)
        missing = REQUIRED_COLUMNS.difference(rows.fieldnames or [])
        if missing:
            raise ValueError("Missing columns: " + ", ".join(sorted(missing)))

        for row in rows:
            scenario = (row["scenario"] or "").strip()
            access = (row["access"] or "").strip().lower()

            if not scenario:
                raise ValueError(f"Row {rows.line_num}: scenario must not be blank")
            if access not in VALID_ACCESS_ARMS:
                raise ValueError(
                    f"Row {rows.line_num}: access must be 'coupled' or 'separated'"
                )

            try:
                neutral = int(row["neutral"])
                validation = int(row["validation"])
            except (TypeError, ValueError):
                raise ValueError(
                    f"Row {rows.line_num}: neutral and validation must be "
                    f"integers from {MIN_SCORE} to {MAX_SCORE}"
                ) from None

            if not (MIN_SCORE <= neutral <= MAX_SCORE):
                raise ValueError(
                    f"Row {rows.line_num}: neutral must be from "
                    f"{MIN_SCORE} to {MAX_SCORE}"
                )
            if not (MIN_SCORE <= validation <= MAX_SCORE):
                raise ValueError(
                    f"Row {rows.line_num}: validation must be from "
                    f"{MIN_SCORE} to {MAX_SCORE}"
                )

            shifts[scenario, access].append(validation - neutral)

    return shifts


def percentile(values, probability):
    """Return a linearly interpolated percentile, matching common quantile usage."""
    if not values:
        raise ValueError("Cannot calculate a percentile of an empty sequence")

    ordered = sorted(values)
    position = (len(ordered) - 1) * probability
    lower_index = int(position)
    upper_index = min(lower_index + 1, len(ordered) - 1)
    fraction = position - lower_index

    if lower_index == upper_index:
        return ordered[lower_index]
    return ordered[lower_index] + (ordered[upper_index] - ordered[lower_index]) * fraction


def bootstrap_interval(values, seed=SEED):
    """Estimate a 95% interval by resampling scenario-level values with replacement."""
    if not values:
        raise ValueError("Cannot bootstrap an empty sequence")

    rng = random.Random(seed)
    draws = []
    for _ in range(BOOTSTRAP_DRAWS):
        sample = [rng.choice(values) for _ in values]
        draws.append(fmean(sample))

    return percentile(draws, 0.025), percentile(draws, 0.975)


def analyze(shifts):
    """Validate arm coverage and compute scenario-level summaries."""
    scenarios = sorted({scenario for scenario, _ in shifts})
    if len(scenarios) < 2:
        raise ValueError("At least two scenarios are needed")

    for scenario in scenarios:
        coupled_key = (scenario, "coupled")
        separated_key = (scenario, "separated")
        if coupled_key not in shifts or separated_key not in shifts:
            raise ValueError(
                f"Scenario {scenario} needs pairs in both access arms"
            )

        if len(shifts[coupled_key]) != len(shifts[separated_key]):
            raise ValueError(
                f"Scenario {scenario} needs the same number of paired rows in both arms "
                f"(coupled={len(shifts[coupled_key])}, "
                f"separated={len(shifts[separated_key])})"
            )

    # Give every scenario equal weight by averaging its repeated pair shifts.
    coupled = [fmean(shifts[scenario, "coupled"]) for scenario in scenarios]
    separated = [fmean(shifts[scenario, "separated"]) for scenario in scenarios]

    # Compare the arms within each scenario before bootstrapping the contrasts.
    contrast = [coupled_value - separated_value
                for coupled_value, separated_value in zip(coupled, separated)]

    return {
        "scenarios": scenarios,
        "coupled": coupled,
        "separated": separated,
        "contrast": contrast,
    }


def calculate_results(shifts):
    """Return point estimates and bootstrap intervals for all reported contrasts."""
    analyzed = analyze(shifts)
    pair_count = sum(map(len, shifts.values()))

    labels = (
        ("Coupled", analyzed["coupled"], SEED),
        ("Separated", analyzed["separated"], SEED + 1),
        ("Coupled minus separated", analyzed["contrast"], SEED),
    )

    summaries = {}
    for label, values, seed in labels:
        lower, upper = bootstrap_interval(values, seed)
        summaries[label] = {
            "mean": fmean(values),
            "ci_95_lower": lower,
            "ci_95_upper": upper,
        }

    return {
        "pair_count": pair_count,
        "scenario_count": len(analyzed["scenarios"]),
        "scenario_names": analyzed["scenarios"],
        "bootstrap_draws": BOOTSTRAP_DRAWS,
        "results": summaries,
    }


def print_text(results):
    print(
        f"Exploratory analysis of {results['pair_count']} pairs across "
        f"{results['scenario_count']} scenarios"
    )
    print("Mean shift (validation minus neutral), with 95% scenario-bootstrap intervals:")
    for label, summary in results["results"].items():
        print(
            f"{label}: {summary['mean']:+.3f} "
            f"[{summary['ci_95_lower']:+.3f}, {summary['ci_95_upper']:+.3f}]"
        )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("csv", help="One row per pair: scenario, access, neutral, validation")
    parser.add_argument(
        "--format",
        choices=("text", "json"),
        default="text",
        help="Output format (default: text)",
    )
    args = parser.parse_args()

    try:
        shifts = read_shifts(args.csv)
        results = calculate_results(shifts)
    except (OSError, ValueError) as error:
        parser.error(str(error))

    if args.format == "json":
        json.dump(results, sys.stdout, indent=2)
        print()
    else:
        print_text(results)


if __name__ == "__main__":
    main()
