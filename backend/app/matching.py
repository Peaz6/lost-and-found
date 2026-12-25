"""Score how likely a lost post and a found post are the same item."""
import re
from datetime import date

MATCH_THRESHOLD = 60
STOP_WORDS = {"a", "an", "the", "and", "or", "of", "with", "in", "on", "my", "it", "is"}


def keywords(text: str) -> set[str]:
    return {w for w in re.findall(r"[a-z0-9]+", text.lower()) if len(w) > 2 and w not in STOP_WORDS}


def score(lost: dict, found: dict) -> int:
    points = 0
    if lost["category"] == found["category"]:
        points += 40
    if lost["place"] == found["place"]:
        points += 30
    days = (found["event_date"] - lost["event_date"]).days
    if -1 <= days <= 7:
        points += 20
    shared = keywords(lost["title"] + " " + lost["description"]) & keywords(found["title"] + " " + found["description"])
    points += min(len(shared) * 5, 20)
    return points
