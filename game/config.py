"""
Configuration models for MathShip.
"""

from dataclasses import dataclass
from enum import Enum


class GameLength(str, Enum):
    """Supported question-count presets."""

    SPRINT = "5"
    DRILL = "10"
    SHORT = "25"
    MEDIUM = "50"
    LONG = "100"


class GameSpeed(str, Enum):
    """Supported countdown pressure presets."""

    TRAINEE = "trainee"
    EASY = "easy"
    MEDIUM = "medium"
    HARD = "hard"


class QuestionType(str, Enum):
    """Supported answer input modes."""

    MULTIPLE_CHOICE = "multiple_choice"
    FILL_IN_BLANK = "fill_in_blank"


@dataclass(frozen=True)
class GameConfig:
    """Runtime configuration for a play session."""

    length: GameLength
    speed: GameSpeed
    question_count: int
    seconds_per_question: int
    fuel_seconds: int
    encounter_delay_min: float
    encounter_delay_max: float
    animation_seconds: float
    question_type: QuestionType = QuestionType.MULTIPLE_CHOICE
    distractor_mode: str = "easy"
    math_only_mode: bool = False
    allow_crates: bool = True


QUESTION_COUNTS = {
    GameLength.SPRINT: 5,
    GameLength.DRILL: 10,
    GameLength.SHORT: 25,
    GameLength.MEDIUM: 50,
    GameLength.LONG: 100,
}

SECONDS_PER_QUESTION = {
    GameSpeed.TRAINEE: 20,
    GameSpeed.EASY: 12,
    GameSpeed.MEDIUM: 6,
    GameSpeed.HARD: 3,
}

ENCOUNTER_DELAYS = {
    GameSpeed.TRAINEE: (1.2, 1.8),
    GameSpeed.EASY: (0.8, 1.2),
    GameSpeed.MEDIUM: (0.5, 0.8),
    GameSpeed.HARD: (0.25, 0.45),
}

ANIMATION_SECONDS = {
    GameSpeed.TRAINEE: 1.5,
    GameSpeed.EASY: 1.2,
    GameSpeed.MEDIUM: 1.0,
    GameSpeed.HARD: 0.8,
}

CRATE_RULES = {
    GameLength.SPRINT: False,
    GameLength.DRILL: False,
    GameLength.SHORT: True,
    GameLength.MEDIUM: True,
    GameLength.LONG: True,
}


def build_config(
    length: GameLength,
    speed: GameSpeed,
    question_type: QuestionType,
    distractor_mode: str,
    math_only_mode: bool,
) -> GameConfig:
    """Create a session config from menu selections."""
    question_count = QUESTION_COUNTS[length]
    seconds_per_question = SECONDS_PER_QUESTION[speed]
    encounter_delay_min, encounter_delay_max = ENCOUNTER_DELAYS[speed]
    return GameConfig(
        length=length,
        speed=speed,
        question_count=question_count,
        seconds_per_question=seconds_per_question,
        fuel_seconds=question_count * seconds_per_question,
        encounter_delay_min=encounter_delay_min,
        encounter_delay_max=encounter_delay_max,
        animation_seconds=ANIMATION_SECONDS[speed],
        question_type=question_type,
        distractor_mode=distractor_mode,
        math_only_mode=math_only_mode,
        allow_crates=CRATE_RULES[length],
    )
