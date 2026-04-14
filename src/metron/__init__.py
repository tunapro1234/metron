"""
metron — Big Five personality census of deployed AI agent populations.

Install as `pymetron`, import as `metron`.

Measures the psychometric personality distribution of production AI agents
by administering the Mini-IPIP inventory to agents running their deployed
SOUL.md personas. Uses replicant for personality measurement infrastructure.
"""

from .collect import collect_souls, load_souls
from .survey import run_census, run_single
from .analyze import score_population, compare_to_humans

__version__ = "0.1.0"

__all__ = [
    "collect_souls",
    "load_souls",
    "run_census",
    "run_single",
    "score_population",
    "compare_to_humans",
]
