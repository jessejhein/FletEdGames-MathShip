"""
Word list management for Hangman.

Loads words from a structured TOML file with category metadata and hints.
"""

import random
import tomllib
from dataclasses import dataclass
from functools import lru_cache
from pathlib import Path
from typing import List

WORDS_FILE = Path(__file__).resolve().parent.parent / "data" / "words.toml"
DIFFICULTIES = ["easy", "normal", "hard"]


@dataclass(frozen=True)
class WordEntry:
    """Represents a playable word and its metadata."""

    word: str
    category: str
    hints: tuple[str, ...]

    @property
    def length(self) -> int:
        """Return the word length."""
        return len(self.word)

    def random_hint(self) -> str:
        """Return a random hint for this entry."""
        return random.choice(self.hints)


def _get_difficulty_for_length(word_length: int) -> str:
    """Map word length to the legacy difficulty buckets."""
    if word_length <= 4:
        return "easy"
    if word_length <= 6:
        return "normal"
    return "hard"


def _validate_entry(raw_entry: dict) -> WordEntry:
    """
    Validate and normalize a word entry from TOML.

    Args:
        raw_entry: Raw word entry loaded from the data file.

    Returns:
        A validated WordEntry instance.

    Raises:
        ValueError: If the entry is missing required fields.
    """
    word = str(raw_entry.get("word", "")).strip().upper()
    category = str(raw_entry.get("category", "")).strip().lower()
    raw_hints = raw_entry.get("hints", [])
    hints = tuple(str(hint).strip() for hint in raw_hints if str(hint).strip())

    if not word:
        raise ValueError("Each word entry must define a word")
    if not category:
        raise ValueError("Each word entry must define a category")
    if not hints:
        raise ValueError("Each word entry must include at least one hint")

    return WordEntry(word=word, category=category, hints=hints)


@lru_cache(maxsize=1)
def _load_word_entries() -> tuple[WordEntry, ...]:
    """Load and cache all word entries from disk."""
    with WORDS_FILE.open("rb") as file_handle:
        data = tomllib.load(file_handle)

    return tuple(_validate_entry(raw_entry) for raw_entry in data.get("words", []))


CATEGORIES = sorted({entry.category for entry in _load_word_entries()})


def get_word_entries(
    difficulty: str = None,
    category: str = None,
    word_length: int = None,
) -> List[WordEntry]:
    """
    Get filtered word entries.

    Args:
        difficulty: Optional legacy difficulty filter ('easy', 'normal', 'hard').
        category: Optional category filter.
        word_length: Optional exact word length filter.

    Returns:
        List of word entries matching the filters.

    Raises:
        ValueError: If invalid difficulty or category is provided.
    """
    if difficulty and difficulty not in DIFFICULTIES:
        raise ValueError(
            f"Invalid difficulty: {difficulty}. Must be one of {DIFFICULTIES}"
        )
    if category and category not in CATEGORIES:
        raise ValueError(f"Invalid category: {category}. Must be one of {CATEGORIES}")
    if word_length is not None and word_length < 1:
        raise ValueError("word_length must be a positive integer")

    entries = []

    for entry in _load_word_entries():
        if category and entry.category != category:
            continue
        if word_length is not None and entry.length != word_length:
            continue
        if difficulty and _get_difficulty_for_length(entry.length) != difficulty:
            continue
        entries.append(entry)

    return entries


def get_word_list(
    difficulty: str = None,
    category: str = None,
    word_length: int = None,
) -> List[str]:
    """
    Get a filtered list of word strings.

    Args:
        difficulty: Optional legacy difficulty filter.
        category: Optional category filter.
        word_length: Optional exact word length filter.

    Returns:
        List of words matching the filters.
    """
    return [
        entry.word
        for entry in get_word_entries(
            difficulty=difficulty,
            category=category,
            word_length=word_length,
        )
    ]


def get_random_entry(
    difficulty: str = None,
    category: str = None,
    word_length: int = None,
) -> WordEntry:
    """
    Get a random word entry.

    Args:
        difficulty: Optional difficulty filter.
        category: Optional category filter.
        word_length: Optional exact word length filter.

    Returns:
        A random word entry matching the filters.

    Raises:
        ValueError: If no words match the provided filters.
    """
    entries = get_word_entries(
        difficulty=difficulty,
        category=category,
        word_length=word_length,
    )
    if not entries:
        raise ValueError("No words match the provided filters")

    return random.choice(entries)


def get_random_word(
    difficulty: str = None,
    category: str = None,
    word_length: int = None,
) -> str:
    """
    Get a random word string.

    Args:
        difficulty: Optional difficulty filter.
        category: Optional category filter.
        word_length: Optional exact word length filter.

    Returns:
        A random word matching the filters.
    """
    return get_random_entry(
        difficulty=difficulty,
        category=category,
        word_length=word_length,
    ).word
