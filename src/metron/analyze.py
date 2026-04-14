"""
Analyze census results: population distributions, human comparison, clustering.
"""

import json
import math
from pathlib import Path

from replicant.personalities.factory import DOMAINS, POPULATION_NORMS
from replicant.personalities.validation import level_from_score

RESULTS_DIR = Path(__file__).parent.parent.parent / "results"


def load_results(path: str = None) -> dict:
    """Load census results from JSON."""
    path = Path(path) if path else RESULTS_DIR / "census_results.json"
    with open(path) as f:
        return json.load(f)


def score_population(results: list[dict]) -> dict:
    """
    Compute population-level statistics for each Big Five domain.

    Returns:
        {
            "extraversion": {"mean": float, "sd": float, "min": float, "max": float, ...},
            ...
            "n": int,
        }
    """
    n = len(results)
    stats = {}

    for domain in DOMAINS:
        values = [r["scores"][domain] for r in results if domain in r["scores"]]
        if not values:
            continue

        mean = sum(values) / len(values)
        variance = sum((v - mean) ** 2 for v in values) / len(values)
        sd = math.sqrt(variance)

        # Level distribution
        levels = [level_from_score(v) for v in values]
        level_counts = {
            "high": levels.count("high"),
            "average": levels.count("average"),
            "low": levels.count("low"),
        }

        stats[domain] = {
            "mean": round(mean, 3),
            "sd": round(sd, 3),
            "min": round(min(values), 3),
            "max": round(max(values), 3),
            "n": len(values),
            "level_distribution": level_counts,
        }

    return {"domains": stats, "n": n}


def compare_to_humans(results: list[dict]) -> dict:
    """
    Compare agent population Big Five to US adult norms (Soto & John, 2017).

    Returns per-domain: agent mean, human mean, difference, Cohen's d, direction.
    """
    agent_stats = score_population(results)
    comparison = {}

    for domain in DOMAINS:
        agent = agent_stats["domains"].get(domain)
        human = POPULATION_NORMS[domain]
        if not agent:
            continue

        diff = agent["mean"] - human["mean"]

        # Cohen's d (pooled SD)
        pooled_sd = math.sqrt((agent["sd"] ** 2 + human["sd"] ** 2) / 2)
        d = diff / pooled_sd if pooled_sd > 0 else 0

        comparison[domain] = {
            "agent_mean": agent["mean"],
            "agent_sd": agent["sd"],
            "human_mean": human["mean"],
            "human_sd": human["sd"],
            "difference": round(diff, 3),
            "cohens_d": round(d, 3),
            "direction": "higher" if diff > 0 else "lower" if diff < 0 else "equal",
        }

    return comparison


def by_category(results: list[dict]) -> dict:
    """
    Break down Big Five scores by agent category (marketing, dev, etc.).

    Returns {category: {domain: {"mean": float, "sd": float, "n": int}}}.
    """
    categories = {}
    for r in results:
        cat = r.get("category", "unknown")
        if cat not in categories:
            categories[cat] = []
        categories[cat].append(r)

    breakdown = {}
    for cat, agents in sorted(categories.items()):
        stats = {}
        for domain in DOMAINS:
            values = [a["scores"][domain] for a in agents if domain in a["scores"]]
            if values:
                mean = sum(values) / len(values)
                variance = sum((v - mean) ** 2 for v in values) / len(values)
                stats[domain] = {
                    "mean": round(mean, 3),
                    "sd": round(math.sqrt(variance), 3),
                    "n": len(values),
                }
        breakdown[cat] = stats

    return breakdown


def print_summary(results: list[dict]):
    """Print a human-readable summary of the census."""
    pop = score_population(results)
    comp = compare_to_humans(results)

    print(f"\n{'='*70}")
    print(f"AGENTOMETRICS CENSUS SUMMARY (n={pop['n']})")
    print(f"{'='*70}")

    print(f"\n{'Domain':<20s} {'Agent':>8s} {'Human':>8s} {'Diff':>8s} {'d':>8s} {'Dir':<8s}")
    print("-" * 62)

    for domain in DOMAINS:
        c = comp.get(domain, {})
        print(
            f"{domain:<20s} "
            f"{c.get('agent_mean', 0):>8.2f} "
            f"{c.get('human_mean', 0):>8.2f} "
            f"{c.get('difference', 0):>+8.2f} "
            f"{c.get('cohens_d', 0):>+8.2f} "
            f"{c.get('direction', '?'):<8s}"
        )

    # Level distributions
    print(f"\n{'Domain':<20s} {'High':>8s} {'Avg':>8s} {'Low':>8s}")
    print("-" * 48)
    for domain in DOMAINS:
        d = pop["domains"].get(domain, {})
        levels = d.get("level_distribution", {})
        print(
            f"{domain:<20s} "
            f"{levels.get('high', 0):>8d} "
            f"{levels.get('average', 0):>8d} "
            f"{levels.get('low', 0):>8d}"
        )

    # Category breakdown
    cats = by_category(results)
    if cats:
        print(f"\n{'='*70}")
        print("BY CATEGORY (mean scores)")
        print(f"{'='*70}")
        header = f"{'Category':<18s}" + "".join(f" {d[:4]:>6s}" for d in DOMAINS) + "    n"
        print(header)
        print("-" * len(header))
        for cat, stats in cats.items():
            means = "".join(
                f" {stats.get(d, {}).get('mean', 0):>6.2f}" for d in DOMAINS
            )
            n = max((stats.get(d, {}).get("n", 0) for d in DOMAINS), default=0)
            print(f"{cat:<18s}{means} {n:>4d}")

    print()
