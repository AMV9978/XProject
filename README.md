# XProject – Daily Habit Tracker

A lightweight command-line app to build habits you actually stick to.
Track completions, watch your streak grow, and stay motivated every day.

---

## Why a Habit Tracker?

The best project to work on every day is one that **earns its keep on day one**.
A habit tracker:

- Is immediately useful (open it first thing in the morning)
- Grows richer over time as your history accumulates
- Can be extended with new features whenever inspiration strikes
- Has a natural reward loop — the streak keeps you coming back

---

## Quick Start

```bash
# Add habits you want to build
python habit_tracker.py add "Morning run"
python habit_tracker.py add "Read 20 pages"
python habit_tracker.py add "Drink 8 glasses of water"

# Check off what you did today
python habit_tracker.py check "Morning run"
python habit_tracker.py check "Read 20 pages"

# See your progress
python habit_tracker.py list
```

Sample output:

```
Habit                           Streak   Best   Today
-------------------------------------------------------
Drink 8 glasses of water             0      0       ✗
Morning run                          2      2       ✓
Read 20 pages                        1      1       ✓
```

---

## Commands

| Command | Description |
|---------|-------------|
| `add "<habit>"` | Register a new habit |
| `remove "<habit>"` | Delete a habit and all its history |
| `check "<habit>"` | Mark a habit as done today |
| `check "<habit>" --date YYYY-MM-DD` | Mark done for a specific date |
| `list` | Show all habits with current streak, best streak, and today's status |

---

## Data

Completions are saved in `habits.json` in the same directory as the script.
The file is plain JSON — easy to back up, version, or inspect.

---

## Running Tests

```bash
pip install pytest
python -m pytest tests/ -v
```

---

## Ideas for What to Build Next

Once you're comfortable with the basics, here are directions you can take it:

- **Weekly summary** — print a 7-day grid for each habit
- **Goals** — set a target number of completions per week
- **Categories** — group habits (health, learning, creativity)
- **Reminders** — a cron-triggered notification when you haven't checked in
- **Web UI** — wrap the logic in Flask or FastAPI for a browser interface
- **Charts** — visualise your streaks with matplotlib or a sparkline library
