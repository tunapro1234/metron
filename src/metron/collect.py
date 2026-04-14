"""
Collect SOUL.md files from deployed agent sources.

Primary source: awesome-openclaw-agents (199 production templates)
Each agent has a SOUL.md that defines its personality, tone, and behavior.
"""

import json
from pathlib import Path

import httpx

DATA_DIR = Path(__file__).parent.parent.parent / "data"
SOULS_DIR = DATA_DIR / "souls"

# awesome-openclaw-agents: machine-readable index of 199 templates
AGENTS_INDEX_URL = (
    "https://raw.githubusercontent.com/mergisi/"
    "awesome-openclaw-agents/main/agents.json"
)

# Base URL for fetching individual SOUL.md files from the repo
AGENTS_RAW_BASE = (
    "https://raw.githubusercontent.com/mergisi/"
    "awesome-openclaw-agents/main/"
)


def fetch_agent_index(timeout: float = 30.0) -> list[dict]:
    """Fetch the agents.json index from awesome-openclaw-agents."""
    resp = httpx.get(AGENTS_INDEX_URL, timeout=timeout)
    resp.raise_for_status()
    return resp.json()


def fetch_soul_md(agent: dict, timeout: float = 30.0) -> str | None:
    """
    Fetch a single SOUL.md file for an agent entry.

    The agent dict should have a 'path' field pointing to the agent's
    directory in the repo (e.g., "agents/marketing/seo-optimizer").
    """
    path = agent.get("path", "")
    if not path:
        return None

    url = f"{AGENTS_RAW_BASE}{path}/SOUL.md"
    try:
        resp = httpx.get(url, timeout=timeout)
        resp.raise_for_status()
        return resp.text
    except httpx.HTTPError:
        return None


def collect_souls(output_dir: Path = None, limit: int = None) -> list[dict]:
    """
    Fetch all SOUL.md files and save them locally.

    Returns list of dicts with agent metadata + local file path.
    Skips agents whose SOUL.md can't be fetched.
    """
    output_dir = output_dir or SOULS_DIR
    output_dir.mkdir(parents=True, exist_ok=True)

    agents = fetch_agent_index()
    if limit:
        agents = agents[:limit]

    collected = []
    for i, agent in enumerate(agents):
        name = agent.get("id") or agent.get("name", f"agent_{i}")
        category = agent.get("category", "unknown")

        print(f"  [{i+1}/{len(agents)}] {category}/{name}...", end=" ", flush=True)

        soul = fetch_soul_md(agent)
        if soul is None:
            print("SKIP (no SOUL.md)", flush=True)
            continue

        # Save locally
        filename = f"{category}__{name}.md"
        filepath = output_dir / filename
        filepath.write_text(soul)

        collected.append({
            "id": name,
            "category": category,
            "role": agent.get("role", ""),
            "file": str(filepath),
            "soul_length": len(soul),
        })
        print("OK", flush=True)

    # Save manifest
    manifest_path = output_dir / "_manifest.json"
    manifest_path.write_text(json.dumps(collected, indent=2))
    print(f"\nCollected {len(collected)}/{len(agents)} SOUL.md files")
    print(f"Manifest: {manifest_path}")

    return collected


def load_souls(souls_dir: Path = None) -> list[dict]:
    """
    Load previously collected SOUL.md files from disk.

    Returns list of dicts with id, category, role, file, soul_text.
    """
    souls_dir = souls_dir or SOULS_DIR
    manifest_path = souls_dir / "_manifest.json"

    if not manifest_path.exists():
        raise FileNotFoundError(
            f"No manifest found at {manifest_path}. Run collect_souls() first."
        )

    with open(manifest_path) as f:
        manifest = json.load(f)

    results = []
    for entry in manifest:
        filepath = Path(entry["file"])
        if filepath.exists():
            entry["soul_text"] = filepath.read_text()
            results.append(entry)

    return results
