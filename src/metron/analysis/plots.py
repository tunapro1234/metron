"""
Visualization for census results.

Requires: pip install agentometrics-census[analysis]
"""

from pathlib import Path

FIGURES_DIR = Path(__file__).parent.parent.parent.parent / "paper" / "figures"


def plot_domain_distributions(results: list[dict], output_dir: Path = None):
    """Histogram of Big Five scores across the agent population."""
    import matplotlib.pyplot as plt
    from replicant.personalities.factory import DOMAINS, POPULATION_NORMS

    output_dir = output_dir or FIGURES_DIR
    output_dir.mkdir(parents=True, exist_ok=True)

    fig, axes = plt.subplots(1, 5, figsize=(20, 4), sharey=True)

    for ax, domain in zip(axes, DOMAINS):
        values = [r["scores"][domain] for r in results if domain in r["scores"]]
        human = POPULATION_NORMS[domain]

        ax.hist(values, bins=15, range=(1, 5), alpha=0.7, color="steelblue",
                edgecolor="white", label="Agents")
        ax.axvline(human["mean"], color="red", linestyle="--", linewidth=2,
                   label=f"Human mean ({human['mean']:.1f})")

        mean = sum(values) / len(values) if values else 0
        ax.axvline(mean, color="steelblue", linestyle="-", linewidth=2,
                   label=f"Agent mean ({mean:.1f})")

        ax.set_title(domain.capitalize())
        ax.set_xlabel("Score (1-5)")
        ax.set_xlim(1, 5)
        if ax == axes[0]:
            ax.set_ylabel("Count")
            ax.legend(fontsize=8)

    fig.suptitle("Big Five Personality Distribution: Deployed AI Agents vs. Human Norms",
                 fontsize=14, y=1.02)
    plt.tight_layout()

    path = output_dir / "domain_distributions.png"
    fig.savefig(path, dpi=150, bbox_inches="tight")
    plt.close()
    print(f"Saved: {path}")


def plot_radar_by_category(results: list[dict], output_dir: Path = None):
    """Radar chart of mean Big Five per agent category."""
    import matplotlib.pyplot as plt
    import numpy as np
    from replicant.personalities.factory import DOMAINS

    output_dir = output_dir or FIGURES_DIR
    output_dir.mkdir(parents=True, exist_ok=True)

    # Group by category
    categories = {}
    for r in results:
        cat = r.get("category", "unknown")
        categories.setdefault(cat, []).append(r)

    # Only plot categories with 3+ agents
    categories = {k: v for k, v in categories.items() if len(v) >= 3}

    angles = np.linspace(0, 2 * np.pi, len(DOMAINS), endpoint=False).tolist()
    angles += angles[:1]

    fig, ax = plt.subplots(figsize=(8, 8), subplot_kw=dict(polar=True))

    for cat, agents in sorted(categories.items()):
        means = []
        for domain in DOMAINS:
            vals = [a["scores"][domain] for a in agents if domain in a["scores"]]
            means.append(sum(vals) / len(vals) if vals else 3.0)
        means += means[:1]
        ax.plot(angles, means, "o-", label=f"{cat} (n={len(agents)})", markersize=4)

    ax.set_xticks(angles[:-1])
    ax.set_xticklabels([d.capitalize() for d in DOMAINS])
    ax.set_ylim(1, 5)
    ax.set_title("Big Five by Agent Category", pad=20)
    ax.legend(loc="upper right", bbox_to_anchor=(1.3, 1.1), fontsize=8)

    path = output_dir / "radar_by_category.png"
    fig.savefig(path, dpi=150, bbox_inches="tight")
    plt.close()
    print(f"Saved: {path}")


def plot_agent_vs_human(results: list[dict], output_dir: Path = None):
    """Bar chart comparing agent and human population means."""
    import matplotlib.pyplot as plt
    import numpy as np
    from replicant.personalities.factory import DOMAINS, POPULATION_NORMS

    output_dir = output_dir or FIGURES_DIR
    output_dir.mkdir(parents=True, exist_ok=True)

    agent_means = []
    human_means = []
    agent_sds = []
    human_sds = []

    for domain in DOMAINS:
        vals = [r["scores"][domain] for r in results if domain in r["scores"]]
        mean = sum(vals) / len(vals) if vals else 3.0
        var = sum((v - mean) ** 2 for v in vals) / len(vals) if vals else 0
        agent_means.append(mean)
        agent_sds.append(var ** 0.5)
        human_means.append(POPULATION_NORMS[domain]["mean"])
        human_sds.append(POPULATION_NORMS[domain]["sd"])

    x = np.arange(len(DOMAINS))
    width = 0.35

    fig, ax = plt.subplots(figsize=(10, 5))
    ax.bar(x - width/2, agent_means, width, yerr=agent_sds, label="Agents",
           color="steelblue", alpha=0.8, capsize=4)
    ax.bar(x + width/2, human_means, width, yerr=human_sds, label="Humans (US norms)",
           color="coral", alpha=0.8, capsize=4)

    ax.set_xticks(x)
    ax.set_xticklabels([d.capitalize() for d in DOMAINS])
    ax.set_ylabel("Mean Score (1-5)")
    ax.set_ylim(1, 5)
    ax.legend()
    ax.set_title("Agent Population vs. Human Norms: Big Five Means")

    path = output_dir / "agent_vs_human.png"
    fig.savefig(path, dpi=150, bbox_inches="tight")
    plt.close()
    print(f"Saved: {path}")
