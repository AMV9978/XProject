#!/usr/bin/env python3
"""Daily Habit Tracker – a simple CLI app to build and maintain daily habits."""

import argparse
import json
import os
import sys
from datetime import date, timedelta

DATA_FILE = os.path.join(os.path.dirname(__file__), "habits.json")


# ---------------------------------------------------------------------------
# Data helpers
# ---------------------------------------------------------------------------

def load_data(path: str = DATA_FILE) -> dict:
    """Load habit data from *path*, returning an empty structure if missing."""
    if os.path.exists(path):
        with open(path, "r", encoding="utf-8") as fh:
            return json.load(fh)
    return {"habits": {}}


def save_data(data: dict, path: str = DATA_FILE) -> None:
    """Persist habit data to *path*."""
    with open(path, "w", encoding="utf-8") as fh:
        json.dump(data, fh, indent=2)


# ---------------------------------------------------------------------------
# Core logic
# ---------------------------------------------------------------------------

def add_habit(data: dict, name: str) -> str:
    """Register a new habit.  Returns a status message."""
    if name in data["habits"]:
        return f"Habit '{name}' already exists."
    data["habits"][name] = {"completions": []}
    return f"Habit '{name}' added. Keep it up every day!"


def remove_habit(data: dict, name: str) -> str:
    """Delete a habit and all its history.  Returns a status message."""
    if name not in data["habits"]:
        return f"Habit '{name}' not found."
    del data["habits"][name]
    return f"Habit '{name}' removed."


def check_habit(data: dict, name: str, for_date: date | None = None) -> str:
    """Mark a habit as completed for *for_date* (defaults to today)."""
    if name not in data["habits"]:
        return f"Habit '{name}' not found. Add it first with: add \"{name}\""
    target = (for_date or date.today()).isoformat()
    completions: list = data["habits"][name]["completions"]
    if target in completions:
        return f"'{name}' already checked for {target}. Nice consistency!"
    completions.append(target)
    streak = current_streak(completions)
    msg = f"✓ '{name}' checked for {target}."
    if streak > 1:
        msg += f" You're on a {streak}-day streak! 🔥"
    return msg


def current_streak(completions: list[str]) -> int:
    """Return the current consecutive-day streak from a list of ISO date strings."""
    if not completions:
        return 0
    sorted_dates = sorted(set(completions), reverse=True)
    today = date.today()
    streak = 0
    expected = today
    for ds in sorted_dates:
        d = date.fromisoformat(ds)
        if d == expected:
            streak += 1
            expected -= timedelta(days=1)
        elif d < expected:
            break
    return streak


def longest_streak(completions: list[str]) -> int:
    """Return the longest consecutive-day streak ever recorded."""
    if not completions:
        return 0
    sorted_dates = sorted(set(completions))
    best = 1
    current = 1
    for i in range(1, len(sorted_dates)):
        prev = date.fromisoformat(sorted_dates[i - 1])
        curr = date.fromisoformat(sorted_dates[i])
        if (curr - prev).days == 1:
            current += 1
            best = max(best, current)
        else:
            current = 1
    return best


def list_habits(data: dict) -> str:
    """Return a formatted summary of all habits and their streaks."""
    if not data["habits"]:
        return "No habits tracked yet. Add one with: add \"<habit name>\""
    today = date.today().isoformat()
    lines = [f"{'Habit':<30} {'Streak':>7}  {'Best':>5}  {'Today':>6}"]
    lines.append("-" * 55)
    for name, info in sorted(data["habits"].items()):
        completions = info["completions"]
        streak = current_streak(completions)
        best = longest_streak(completions)
        done_today = "✓" if today in completions else "✗"
        lines.append(f"{name:<30} {streak:>7}  {best:>5}  {done_today:>6}")
    return "\n".join(lines)


# ---------------------------------------------------------------------------
# CLI
# ---------------------------------------------------------------------------

def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="habit_tracker",
        description="Daily Habit Tracker – build habits one day at a time.",
    )
    sub = parser.add_subparsers(dest="command", required=True)

    p_add = sub.add_parser("add", help="Add a new habit")
    p_add.add_argument("name", help="Name of the habit")

    p_remove = sub.add_parser("remove", help="Remove a habit and its history")
    p_remove.add_argument("name", help="Name of the habit")

    p_check = sub.add_parser("check", help="Mark a habit as done today")
    p_check.add_argument("name", help="Name of the habit")
    p_check.add_argument(
        "--date",
        dest="for_date",
        default=None,
        help="Override date (YYYY-MM-DD), defaults to today",
    )

    sub.add_parser("list", help="List all habits with streak info")

    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)

    data = load_data()

    if args.command == "add":
        print(add_habit(data, args.name))
    elif args.command == "remove":
        print(remove_habit(data, args.name))
    elif args.command == "check":
        for_date = date.fromisoformat(args.for_date) if args.for_date else None
        print(check_habit(data, args.name, for_date))
    elif args.command == "list":
        print(list_habits(data))

    save_data(data)
    return 0


if __name__ == "__main__":
    sys.exit(main())
