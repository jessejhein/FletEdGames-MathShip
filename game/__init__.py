"""
Game module for MathShip.

Contains configuration, encounter, question, and state orchestration.
"""

from .config import (
    ANIMATION_SECONDS,
    ENCOUNTER_DELAYS,
    QUESTION_COUNTS,
    SECONDS_PER_QUESTION,
    GameConfig,
    GameLength,
    GameSpeed,
    QuestionType,
    CRATE_RULES,
)
from .core import Game
from .encounter import Encounter, EncounterKind, EncounterResolver
from .question_bank import Question, QuestionPool
from .state import GameState, GameStatus

__all__ = [
    "ANIMATION_SECONDS",
    "CRATE_RULES",
    "Encounter",
    "EncounterKind",
    "EncounterResolver",
    "ENCOUNTER_DELAYS",
    "Game",
    "GameConfig",
    "GameLength",
    "GameState",
    "GameStatus",
    "GameSpeed",
    "QUESTION_COUNTS",
    "Question",
    "QuestionPool",
    "QuestionType",
    "SECONDS_PER_QUESTION",
]
