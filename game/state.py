"""
State models for MathShip.
"""

from dataclasses import dataclass, field
from enum import Enum, auto
from typing import Optional

from .config import GameConfig
from .encounter import Encounter
from .question_bank import Question, QuestionPool


class GameStatus(Enum):
    """High-level game flow states."""

    MENU = auto()
    COUNTDOWN = auto()
    PLAYING = auto()
    QUESTION = auto()
    ANIMATING = auto()
    GAME_OVER_WIN = auto()
    GAME_OVER_LOSE = auto()


@dataclass
class GameState:
    """Mutable game state snapshot."""

    config: GameConfig
    fuel_seconds: float
    fuel_max_seconds: float
    health: int = 30
    questions_correct: int = 0
    questions_wrong: int = 0
    current_question: Optional[Question] = None
    question_pool: Optional[QuestionPool] = None
    current_encounter: Optional[Encounter] = None
    status: GameStatus = GameStatus.MENU
    encounters_resolved: int = 0
    next_encounter_in: float = 0.0
    animation_timer: float = 0.0
    health_crate_spawned: bool = False
    last_feedback: str = ""
    last_answer_correct: Optional[bool] = None
    selected_answer: Optional[int] = None
    current_streak: int = 0
    best_streak: int = 0
    game_over_reason: str = ""
    countdown_seconds_remaining: float = 0.0
    question_start_time: Optional[float] = None
    correct_answer_times: list[float] = field(default_factory=list)

    @property
    def health_segments(self) -> int:
        """Return the number of filled health segments."""
        return max(0, min(3, self.health // 10))

    @property
    def fuel_ratio(self) -> float:
        """Return current fuel as a normalized ratio."""
        if self.fuel_max_seconds <= 0:
            return 0.0
        return max(0.0, min(1.0, self.fuel_seconds / self.fuel_max_seconds))

    @property
    def accuracy(self) -> float:
        """Return answer accuracy percentage."""
        attempts = self.questions_correct + self.questions_wrong
        if attempts == 0:
            return 0.0
        return (self.questions_correct / attempts) * 100.0

    @property
    def is_game_over(self) -> bool:
        """Return whether the run is over."""
        return self.status in {GameStatus.GAME_OVER_WIN, GameStatus.GAME_OVER_LOSE}

    @property
    def countdown_label(self) -> str:
        """Return the current countdown overlay label."""
        if self.status != GameStatus.COUNTDOWN:
            return ""

        if self.countdown_seconds_remaining > 3.0:
            return "3"
        if self.countdown_seconds_remaining > 2.0:
            return "2"
        if self.countdown_seconds_remaining > 1.0:
            return "1"
        return "GO!"

    @property
    def average_correct_answer_time(self) -> Optional[float]:
        """Return the mean response time for correct answers."""
        if not self.correct_answer_times:
            return None
        return sum(self.correct_answer_times) / len(self.correct_answer_times)
