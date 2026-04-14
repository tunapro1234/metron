"""
Quick census: collect a few agents and measure their Big Five.

Usage:
    python examples/01_quick_census.py
"""

from metron.collect import collect_souls, load_souls
from metron.survey import run_census
from metron.analyze import print_summary

# Collect first 5 agents for a quick test
print("Collecting SOUL.md files (first 5)...\n")
collect_souls(limit=5)

# Run Mini-IPIP on each
souls = load_souls()
results = run_census(souls, model="stepfun/step-3.5-flash")

# Show summary
print_summary(results)
