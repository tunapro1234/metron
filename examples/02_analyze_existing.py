"""
Analyze previously collected census results.

Usage:
    python examples/02_analyze_existing.py
"""

from metron.analyze import load_results, print_summary, compare_to_humans
from metron.analysis.plots import (
    plot_domain_distributions,
    plot_agent_vs_human,
    plot_radar_by_category,
)

data = load_results()
results = data["results"]

# Text summary
print_summary(results)

# Generate figures
plot_domain_distributions(results)
plot_agent_vs_human(results)
plot_radar_by_category(results)
