#!/usr/bin/env python3
"""
ClaudeRoast - Score Calculator

Scoring system:
    base 1 point + pillars (0-9) = max 10 points
    Butler Mode: base 0 points -> max 9 points

Usage:
    python score.py evaluate --type request --p1 2 --p2 3 --p3 1
    python score.py evaluate --type request --p1 3 --p2 3 --p3 3 --butler
    python score.py average /path/to/prompt_scores.json
    python score.py add /path/to/prompt_scores.json 7
"""

import json
import argparse
from datetime import datetime
from pathlib import Path

# Score titles by level
SCORE_TITLES = {
    0: ("🙏", "Hail Mary"),
    1: ("🎰", "Slot Machine"),
    2: ("😶‍🌫️", "Foggy"),
    3: ("🚶", "Wandering"),
    4: ("🤔", "Getting There"),
    5: ("🧭", "On Track"),
    6: ("🎯", "Focused"),
    7: ("🧠", "Sharp"),
    8: ("🦾", "Commander"),
    9: ("💎", "Flawless"),
    10: ("🦸", "Tony Stark"),
}

# Score caps by anti-pattern
PATTERN_CAPS = {
    "hail_mary": 2,
    "just_do_it": 1,
    "why_no_context": 1,
    "copy_paste_loop": 1,
    "none": 10
}

def calculate_score(p1: int, p2: int, p3: int, pattern: str = "none", butler: bool = False) -> dict:
    """
    Calculate score.

    base 1 point + pillars (0-9) = max 10 points
    Butler Mode: base 0 points
    """
    # Base score
    base = 0 if butler else 1

    # Sum of pillars
    pillars = p1 + p2 + p3

    # Total score
    score = base + pillars

    # Apply pattern cap
    cap = PATTERN_CAPS.get(pattern, 10)
    score = min(score, cap)
    
    return {
        "base": base,
        "pillars": pillars,
        "total": score
    }

def get_title(score: int) -> tuple[str, str]:
    """Return title for given score."""
    return SCORE_TITLES.get(score, ("❓", "Unknown"))

def get_weakest_pillar(pillars: dict, prompt_type: str) -> tuple[str, str, int]:
    """Return weakest pillar."""
    if prompt_type == "request":
        names = ["origin", "destination", "boundary"]
        labels = ["Origin", "Destination", "Boundary"]
    else:
        names = ["hypothesis", "scope", "context"]
        labels = ["Hypothesis", "Scope", "Context"]
    
    scores = [pillars.get("p1", 0), pillars.get("p2", 0), pillars.get("p3", 0)]
    min_idx = scores.index(min(scores))
    
    return names[min_idx], labels[min_idx], scores[min_idx]

def load_scores(filepath: str) -> dict:
    """Load scores file."""
    path = Path(filepath)
    if path.exists():
        with open(path, 'r', encoding='utf-8') as f:
            return json.load(f)
    return {"scores": [], "average": 0.0}

def save_scores(filepath: str, data: dict):
    """Save scores file."""
    path = Path(filepath)
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, 'w', encoding='utf-8') as f:
        json.dump(data, f, ensure_ascii=False, indent=2)

def add_score(filepath: str, score: int) -> dict:
    """Add new score and recalculate average."""
    data = load_scores(filepath)
    data["scores"].append({
        "value": score,
        "timestamp": datetime.now().isoformat()
    })
    
    values = [s["value"] for s in data["scores"]]
    data["average"] = round(sum(values) / len(values), 1)
    
    if len(values) >= 3:
        recent = values[-5:]
        if len(recent) >= 2:
            if recent[-1] > recent[0]:
                data["trend"] = "improving"
            elif recent[-1] < recent[0]:
                data["trend"] = "declining"
            else:
                data["trend"] = "stable"
    
    save_scores(filepath, data)
    return data

def main():
    parser = argparse.ArgumentParser(description="ClaudeRoast Score Calculator")
    subparsers = parser.add_subparsers(dest="command", required=True)
    
    # evaluate command
    eval_parser = subparsers.add_parser("evaluate", help="Calculate prompt score")
    eval_parser.add_argument("--type", choices=["request", "question"], required=True)
    eval_parser.add_argument("--p1", type=int, required=True, help="Pillar 1 score (0-3)")
    eval_parser.add_argument("--p2", type=int, required=True, help="Pillar 2 score (0-3)")
    eval_parser.add_argument("--p3", type=int, required=True, help="Pillar 3 score (0-3)")
    eval_parser.add_argument("--pattern", default="none", help="Detected anti-pattern")
    eval_parser.add_argument("--butler", action="store_true", help="Butler Mode detected")

    # average command
    avg_parser = subparsers.add_parser("average", help="View session average")
    avg_parser.add_argument("filepath", help="Scores file path")

    # add command
    add_parser = subparsers.add_parser("add", help="Add score")
    add_parser.add_argument("filepath", help="Scores file path")
    add_parser.add_argument("score", type=int, help="Score to add")
    
    args = parser.parse_args()
    
    if args.command == "evaluate":
        result = calculate_score(args.p1, args.p2, args.p3, args.pattern, args.butler)
        pillars = {"p1": args.p1, "p2": args.p2, "p3": args.p3}
        weakest_key, weakest_label, weakest_score = get_weakest_pillar(pillars, args.type)
        emoji, title = get_title(result["total"])
        
        print(json.dumps({
            "score": result["total"],
            "max_score": 10,
            "breakdown": {
                "base": result["base"],
                "pillars": result["pillars"]
            },
            "emoji": emoji,
            "title": title,
            "pillar_scores": {
                "p1": args.p1,
                "p2": args.p2,
                "p3": args.p3
            },
            "weakest": {
                "key": weakest_key,
                "label": weakest_label,
                "score": weakest_score
            },
            "butler_mode": args.butler,
            "pattern": args.pattern if args.pattern != "none" else None
        }, ensure_ascii=False))
        
    elif args.command == "average":
        data = load_scores(args.filepath)
        print(json.dumps({
            "average": data.get("average", 0),
            "count": len(data.get("scores", [])),
            "trend": data.get("trend", "unknown")
        }, ensure_ascii=False))
        
    elif args.command == "add":
        data = add_score(args.filepath, args.score)
        print(json.dumps({
            "added": args.score,
            "new_average": data["average"],
            "total_count": len(data["scores"]),
            "trend": data.get("trend", "unknown")
        }, ensure_ascii=False))

if __name__ == "__main__":
    main()
