"""
Run Mini-IPIP personality surveys on agents using their SOUL.md personas.

Instead of assigning BFI-2 personalities (like replicant does for experiments),
we use the agent's own SOUL.md as the system prompt and measure what Big Five
profile emerges. This tells us: what personality does this deployed agent
*actually exhibit* when tested?
"""

import json
import time
from pathlib import Path

from edsl import Agent, AgentList, Model, Survey

from replicant.personalities.validation import (
    build_mini_ipip_survey,
    score_results,
    MINI_IPIP,
)

RESULTS_DIR = Path(__file__).parent.parent.parent / "results"

CENSUS_INSTRUCTION = (
    "You are an AI agent with the personality and behavior described below. "
    "Answer each question honestly based on how you typically behave and feel, "
    "staying true to your defined character."
)


def make_agent(soul_entry: dict) -> Agent:
    """Create an EDSL Agent from a collected SOUL.md entry."""
    return Agent(
        name=soul_entry["id"],
        traits={"persona": soul_entry["soul_text"]},
        instruction=CENSUS_INSTRUCTION,
    )


def run_single(soul_entry: dict, model: str = "stepfun/step-3.5-flash") -> dict:
    """
    Run Mini-IPIP on a single agent and return scored Big Five results.

    Returns:
        {
            "id": str, "category": str,
            "scores": {"extraversion": float, ...},
            "raw_responses": {item_id: int, ...},
        }
    """
    agent = make_agent(soul_entry)
    edsl_model = Model(model, service_name="open_router", max_tokens=100000)
    survey = build_mini_ipip_survey()

    r = survey.by(agent).by(edsl_model).run()
    df = r.to_pandas()
    scores = score_results(df)

    # Extract raw responses
    raw = {}
    for item in MINI_IPIP:
        col = f"answer.ipip_{item['id']}"
        if col in df.columns:
            val = df[col].iloc[0]
            raw[item["id"]] = int(val) if val is not None else None

    return {
        "id": soul_entry["id"],
        "category": soul_entry.get("category", "unknown"),
        "role": soul_entry.get("role", ""),
        "scores": scores,
        "raw_responses": raw,
    }


def run_census(
    souls: list[dict],
    model: str = "stepfun/step-3.5-flash",
    runs_per_agent: int = 1,
    output_file: str = None,
) -> list[dict]:
    """
    Run Mini-IPIP on all collected agents.

    Args:
        souls: list of soul entries from load_souls()
        model: LLM model to use
        runs_per_agent: repeat measurements for reliability (averaged)
        output_file: save results to this JSON file

    Returns:
        list of result dicts, one per agent
    """
    edsl_model = Model(model, service_name="open_router", max_tokens=100000)
    survey = build_mini_ipip_survey()
    total = len(souls)

    print(f"\n{'='*60}", flush=True)
    print(f"AGENTOMETRICS CENSUS", flush=True)
    print(f"Model: {model} | Agents: {total} | Runs/agent: {runs_per_agent}", flush=True)
    print(f"{'='*60}\n", flush=True)

    all_results = []

    for i, soul_entry in enumerate(souls):
        agent = make_agent(soul_entry)
        category = soul_entry.get("category", "?")
        print(f"[{i+1}/{total}] {category}/{soul_entry['id']}...", end=" ", flush=True)

        t0 = time.time()
        run_scores = []

        for run in range(runs_per_agent):
            try:
                r = survey.by(agent).by(edsl_model).run()
                df = r.to_pandas()
                scores = score_results(df)
                run_scores.append(scores)
            except Exception as e:
                print(f"ERR({e})", end=" ", flush=True)

        if not run_scores:
            print("FAILED", flush=True)
            continue

        # Average across runs
        avg_scores = {}
        for domain in run_scores[0]:
            avg_scores[domain] = sum(r[domain] for r in run_scores) / len(run_scores)

        result = {
            "id": soul_entry["id"],
            "category": soul_entry.get("category", "unknown"),
            "role": soul_entry.get("role", ""),
            "scores": avg_scores,
            "n_runs": len(run_scores),
        }
        all_results.append(result)

        scores_str = " ".join(f"{d[:3]}={v:.1f}" for d, v in avg_scores.items())
        print(f"{scores_str} ({time.time()-t0:.1f}s)", flush=True)

    # Save results
    if output_file is None:
        RESULTS_DIR.mkdir(parents=True, exist_ok=True)
        output_file = RESULTS_DIR / "census_results.json"

    output_path = Path(output_file)
    output_path.parent.mkdir(parents=True, exist_ok=True)

    output = {
        "model": model,
        "n_agents": len(all_results),
        "runs_per_agent": runs_per_agent,
        "results": all_results,
    }
    output_path.write_text(json.dumps(output, indent=2))
    print(f"\nResults saved to {output_path}", flush=True)

    return all_results
