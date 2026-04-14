"""
CLI entry point for metron.

Usage:
    # Step 1: Collect SOUL.md files
    metron collect
    metron collect --limit 10          # just first 10 for testing

    # Step 2: Run personality survey
    metron survey
    metron survey --model stepfun/step-3.5-flash --runs 3

    # Step 3: Analyze results
    metron analyze
    metron analyze --compare-humans

    # All-in-one
    metron run --limit 10
"""

import argparse
import sys

from .collect import collect_souls, load_souls
from .survey import run_census
from .analyze import load_results, print_summary, compare_to_humans, score_population


def cmd_collect(args):
    print("Collecting SOUL.md files...\n")
    collect_souls(limit=args.limit)


def cmd_survey(args):
    souls = load_souls()
    if args.limit:
        souls = souls[:args.limit]
    run_census(
        souls,
        model=args.model,
        runs_per_agent=args.runs,
    )


def cmd_analyze(args):
    data = load_results(args.input)
    results = data["results"]
    print_summary(results)

    if args.compare_humans:
        comp = compare_to_humans(results)
        print("\nDetailed human comparison:")
        for domain, c in comp.items():
            print(f"  {domain}: d={c['cohens_d']:+.2f} ({c['direction']})")


def cmd_run(args):
    """Collect + survey + analyze in one go."""
    print("=== COLLECT ===\n")
    collected = collect_souls(limit=args.limit)

    print("\n=== SURVEY ===\n")
    souls = load_souls()
    if args.limit:
        souls = souls[:args.limit]
    results = run_census(
        souls,
        model=args.model,
        runs_per_agent=args.runs,
    )

    print("\n=== ANALYZE ===\n")
    print_summary(results)


def main():
    parser = argparse.ArgumentParser(
        prog="metron",
        description="metron: Big Five personality census of deployed AI agents",
    )
    sub = parser.add_subparsers(dest="command")

    # collect
    p_collect = sub.add_parser("collect", help="Fetch SOUL.md files from sources")
    p_collect.add_argument("--limit", type=int, default=None, help="Max agents to fetch")

    # survey
    p_survey = sub.add_parser("survey", help="Run Mini-IPIP on collected agents")
    p_survey.add_argument("--model", default="stepfun/step-3.5-flash")
    p_survey.add_argument("--runs", type=int, default=1, help="Runs per agent")
    p_survey.add_argument("--limit", type=int, default=None)

    # analyze
    p_analyze = sub.add_parser("analyze", help="Analyze census results")
    p_analyze.add_argument("--input", default=None, help="Results JSON path")
    p_analyze.add_argument("--compare-humans", action="store_true")

    # run (all-in-one)
    p_run = sub.add_parser("run", help="Collect + survey + analyze")
    p_run.add_argument("--model", default="stepfun/step-3.5-flash")
    p_run.add_argument("--runs", type=int, default=1)
    p_run.add_argument("--limit", type=int, default=None)

    args = parser.parse_args()

    commands = {
        "collect": cmd_collect,
        "survey": cmd_survey,
        "analyze": cmd_analyze,
        "run": cmd_run,
    }

    if args.command in commands:
        commands[args.command](args)
    else:
        parser.print_help()
        sys.exit(1)


if __name__ == "__main__":
    main()
