"""Unit tests for habit_tracker.py"""

import json
import os
import tempfile
from datetime import date, timedelta

import pytest

# Ensure the project root is importable regardless of where pytest is run from
import sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from habit_tracker import (
    add_habit,
    check_habit,
    current_streak,
    list_habits,
    load_data,
    longest_streak,
    remove_habit,
    save_data,
)


# ---------------------------------------------------------------------------
# Fixtures
# ---------------------------------------------------------------------------

@pytest.fixture()
def empty_data():
    return {"habits": {}}


@pytest.fixture()
def data_with_habit():
    return {"habits": {"Exercise": {"completions": []}}}


# ---------------------------------------------------------------------------
# add_habit
# ---------------------------------------------------------------------------

class TestAddHabit:
    def test_adds_new_habit(self, empty_data):
        msg = add_habit(empty_data, "Read")
        assert "Read" in empty_data["habits"]
        assert "added" in msg.lower()

    def test_duplicate_returns_message(self, empty_data):
        add_habit(empty_data, "Read")
        msg = add_habit(empty_data, "Read")
        assert "already exists" in msg.lower()

    def test_completions_start_empty(self, empty_data):
        add_habit(empty_data, "Meditate")
        assert empty_data["habits"]["Meditate"]["completions"] == []


# ---------------------------------------------------------------------------
# remove_habit
# ---------------------------------------------------------------------------

class TestRemoveHabit:
    def test_removes_existing_habit(self, data_with_habit):
        msg = remove_habit(data_with_habit, "Exercise")
        assert "Exercise" not in data_with_habit["habits"]
        assert "removed" in msg.lower()

    def test_missing_habit_returns_message(self, empty_data):
        msg = remove_habit(empty_data, "Ghost")
        assert "not found" in msg.lower()


# ---------------------------------------------------------------------------
# check_habit
# ---------------------------------------------------------------------------

class TestCheckHabit:
    def test_check_adds_today(self, data_with_habit):
        today = date.today().isoformat()
        check_habit(data_with_habit, "Exercise")
        assert today in data_with_habit["habits"]["Exercise"]["completions"]

    def test_check_specific_date(self, data_with_habit):
        target = date(2025, 1, 1)
        check_habit(data_with_habit, "Exercise", for_date=target)
        assert "2025-01-01" in data_with_habit["habits"]["Exercise"]["completions"]

    def test_duplicate_check_returns_message(self, data_with_habit):
        check_habit(data_with_habit, "Exercise")
        msg = check_habit(data_with_habit, "Exercise")
        assert "already checked" in msg.lower()

    def test_check_unknown_habit(self, empty_data):
        msg = check_habit(empty_data, "Yoga")
        assert "not found" in msg.lower()

    def test_streak_mentioned_after_two_days(self, data_with_habit):
        yesterday = date.today() - timedelta(days=1)
        check_habit(data_with_habit, "Exercise", for_date=yesterday)
        msg = check_habit(data_with_habit, "Exercise")
        assert "streak" in msg.lower()


# ---------------------------------------------------------------------------
# current_streak
# ---------------------------------------------------------------------------

class TestCurrentStreak:
    def test_empty_completions(self):
        assert current_streak([]) == 0

    def test_single_today(self):
        assert current_streak([date.today().isoformat()]) == 1

    def test_consecutive_streak(self):
        today = date.today()
        dates = [(today - timedelta(days=i)).isoformat() for i in range(5)]
        assert current_streak(dates) == 5

    def test_broken_streak(self):
        today = date.today()
        # Gap: skip yesterday
        dates = [today.isoformat(), (today - timedelta(days=2)).isoformat()]
        assert current_streak(dates) == 1

    def test_no_entry_today(self):
        yesterday = (date.today() - timedelta(days=1)).isoformat()
        assert current_streak([yesterday]) == 0

    def test_duplicates_ignored(self):
        today = date.today().isoformat()
        assert current_streak([today, today, today]) == 1


# ---------------------------------------------------------------------------
# longest_streak
# ---------------------------------------------------------------------------

class TestLongestStreak:
    def test_empty(self):
        assert longest_streak([]) == 0

    def test_single(self):
        assert longest_streak(["2025-01-01"]) == 1

    def test_consecutive(self):
        dates = ["2025-01-01", "2025-01-02", "2025-01-03"]
        assert longest_streak(dates) == 3

    def test_broken(self):
        # 3 days, gap, 2 days
        dates = [
            "2025-01-01", "2025-01-02", "2025-01-03",
            "2025-01-10", "2025-01-11",
        ]
        assert longest_streak(dates) == 3

    def test_duplicates_ignored(self):
        dates = ["2025-01-01", "2025-01-01", "2025-01-02"]
        assert longest_streak(dates) == 2


# ---------------------------------------------------------------------------
# list_habits
# ---------------------------------------------------------------------------

class TestListHabits:
    def test_no_habits(self, empty_data):
        output = list_habits(empty_data)
        assert "no habits" in output.lower()

    def test_shows_habit_name(self, data_with_habit):
        output = list_habits(data_with_habit)
        assert "Exercise" in output

    def test_checked_today_shows_tick(self, data_with_habit):
        check_habit(data_with_habit, "Exercise")
        output = list_habits(data_with_habit)
        assert "✓" in output

    def test_not_checked_today_shows_cross(self, data_with_habit):
        output = list_habits(data_with_habit)
        assert "✗" in output


# ---------------------------------------------------------------------------
# save_data / load_data round-trip
# ---------------------------------------------------------------------------

class TestPersistence:
    def test_round_trip(self, tmp_path):
        path = str(tmp_path / "habits.json")
        original = {"habits": {"Run": {"completions": ["2025-06-01"]}}}
        save_data(original, path)
        loaded = load_data(path)
        assert loaded == original

    def test_load_missing_file_returns_empty(self, tmp_path):
        path = str(tmp_path / "nonexistent.json")
        result = load_data(path)
        assert result == {"habits": {}}
