"""
Core game orchestration for MathShip.
"""

import logging
import json
import random
import time
from dataclasses import dataclass
from pathlib import Path
from typing import Callable, Optional

from .config import GameConfig
from .encounter import EncounterKind, EncounterResolver
from .question_bank import QuestionPool
from .state import GameState, GameStatus

LOGGER = logging.getLogger(Path(__file__).stem)
COUNTDOWN_SECONDS = 4.0
MESSAGES_FILE = Path(__file__).resolve().parent.parent / "data" / "messages.json"


@dataclass(frozen=True)
class WeightedMessage:
    """Single weighted feedback message."""

    text: str
    weight: int


class MessageBank:
    """Loads weighted event messages and selects them randomly."""

    def __init__(self, rng: random.Random | None = None) -> None:
        self.rng = rng or random.Random()
        self._messages = self._load_messages()

    def pick(self, event: str, fallback: str) -> str:
        """Return a weighted message for the requested event."""
        logger = LOGGER.getChild("MessageBank").getChild("pick")
        candidates = self._messages.get(event, ())
        if not candidates:
            logger.debug("No weighted messages configured for event %s", event)
            return fallback

        return self.rng.choices(
            population=[message.text for message in candidates],
            weights=[message.weight for message in candidates],
            k=1,
        )[0]

    def _load_messages(self) -> dict[str, tuple[WeightedMessage, ...]]:
        """Load the weighted message catalog from disk."""
        logger = LOGGER.getChild("MessageBank").getChild("_load_messages")
        with MESSAGES_FILE.open("r", encoding="utf-8") as file_handle:
            raw_data = json.load(file_handle)

        loaded_messages: dict[str, tuple[WeightedMessage, ...]] = {}
        for event_name, raw_messages in raw_data.items():
            loaded_messages[event_name] = tuple(
                WeightedMessage(
                    text=str(message["text"]),
                    weight=max(1, int(message["weight"])),
                )
                for message in raw_messages
            )

        logger.info("Loaded weighted messages for %d events", len(loaded_messages))
        return loaded_messages


class Game:
    """Coordinates a MathShip session."""

    def __init__(
        self,
        config: GameConfig,
        on_state_change: Optional[Callable[[GameState], None]] = None,
    ) -> None:
        self.logger = LOGGER.getChild("Game")
        self.on_state_change = on_state_change
        self._rng = random.Random()
        self._resolver = EncounterResolver(rng=self._rng)
        self._message_bank = MessageBank(rng=self._rng)
        self.config = config
        self.state = self._build_state(config=config)

    def _build_state(self, config: GameConfig) -> GameState:
        """Create a fresh state object."""
        return GameState(
            config=config,
            fuel_seconds=config.fuel_seconds,
            fuel_max_seconds=config.fuel_seconds,
            question_pool=QuestionPool(config=config, rng=self._rng),
            status=GameStatus.COUNTDOWN,
            countdown_seconds_remaining=COUNTDOWN_SECONDS,
        )

    def notify(self) -> None:
        """Emit the latest state snapshot."""
        if self.on_state_change is not None:
            self.on_state_change(self.state)

    def new_game(self, config: GameConfig | None = None) -> None:
        """Start a fresh run."""
        if config is not None:
            self.config = config
        self.state = self._build_state(config=self.config)
        self.notify()

    def tick(self, delta_seconds: float) -> None:
        """Advance the simulation clock."""
        if self.state.is_game_over:
            return

        if self.state.status == GameStatus.COUNTDOWN:
            self.state.countdown_seconds_remaining = max(
                0.0,
                self.state.countdown_seconds_remaining - delta_seconds,
            )
            if self.state.countdown_seconds_remaining == 0:
                self._finish_countdown()
            self.notify()
            return

        self.state.fuel_seconds = max(0.0, self.state.fuel_seconds - delta_seconds)
        if self.state.fuel_seconds <= 0:
            self._lose(
                reason="Out of fuel",
                message_event="lose_fuel",
                fallback="Fuel exhausted. You drift in silence.",
            )
            return

        if self.state.status == GameStatus.ANIMATING:
            self.state.animation_timer = max(0.0, self.state.animation_timer - delta_seconds)
            if self.state.animation_timer == 0:
                self._finish_animation()
            self.notify()
            return

        if self.state.status == GameStatus.QUESTION:
            self.notify()
            return

        if self.state.status == GameStatus.PLAYING:
            self.state.next_encounter_in = max(0.0, self.state.next_encounter_in - delta_seconds)
            if self.state.next_encounter_in == 0:
                self._spawn_encounter()
            self.notify()

    def submit_answer(self, answer: int) -> None:
        """Resolve the active encounter using the submitted answer."""
        if self.state.status != GameStatus.QUESTION:
            return
        if self.state.current_question is None or self.state.current_encounter is None:
            return

        question = self.state.current_question
        encounter = self.state.current_encounter
        is_correct = answer == question.answer
        self.state.selected_answer = answer
        self.state.last_answer_correct = is_correct

        if is_correct:
            if self.state.question_start_time is not None:
                elapsed = time.monotonic() - self.state.question_start_time
                self.state.correct_answer_times.append(elapsed)
            self.state.questions_correct += 1
            self.state.current_streak += 1
            self.state.best_streak = max(self.state.best_streak, self.state.current_streak)
            self.state.last_feedback = self._apply_correct_outcome(kind=encounter.kind)
        else:
            self.state.current_streak = 0
            self.state.last_feedback = self._apply_wrong_outcome(kind=encounter.kind, question=question)

        self.state.encounters_resolved += 1
        if not self.state.is_game_over:
            self.state.status = GameStatus.ANIMATING
            self.state.animation_timer = self.config.animation_seconds
        self.notify()

    def abandon_ship(self) -> None:
        """End the run immediately with an abandoned-ship loss."""
        if self.state.is_game_over or self.state.status == GameStatus.MENU:
            return

        self.state.last_answer_correct = False
        self._lose(
            reason="Ship abandoned",
            message_event="lose_abandon",
            fallback="Self-destruct armed. The ship blooms into scrap.",
        )

    def _spawn_encounter(self) -> None:
        """Draw the next encounter and question."""
        if self.state.question_pool is None:
            return

        question = self.state.question_pool.draw()
        if question is None:
            self._win()
            return

        self.state.current_encounter = self._resolver.next_encounter(state=self.state)
        if self.state.current_encounter.kind == EncounterKind.HEALTH_CRATE:
            self.state.health_crate_spawned = True

        self.state.current_question = question
        self.state.status = GameStatus.QUESTION
        self.state.last_feedback = ""
        self.state.last_answer_correct = None
        self.state.selected_answer = None
        self.state.question_start_time = time.monotonic()

    def _finish_countdown(self) -> None:
        """Start live gameplay after the opening countdown."""
        self.state.status = GameStatus.PLAYING
        self.state.next_encounter_in = min(1.0, self.config.encounter_delay_min)

    def _apply_correct_outcome(self, kind: EncounterKind) -> str:
        """Apply a correct-answer outcome and return feedback."""
        if kind == EncounterKind.HEALTH_CRATE:
            self.state.health = min(30, self.state.health + 10)
            return self._message_bank.pick(
                event="crate_collected",
                fallback="Shield crate secured",
            )
        if kind == EncounterKind.FUEL_CRATE:
            self.state.fuel_seconds += 10
            return self._message_bank.pick(
                event="crate_collected",
                fallback="Fuel pod collected",
            )
        return self._message_bank.pick(event="enemy_destroyed", fallback="Enemy destroyed")

    def _apply_wrong_outcome(self, kind: EncounterKind, question) -> str:
        """Apply a wrong-answer outcome and return feedback."""
        if self.state.question_pool is not None:
            self.state.question_pool.recycle(question=question)

        if kind == EncounterKind.ENEMY:
            self.state.questions_wrong += 1
            self.state.health = max(0, self.state.health - 10)
            if self.state.health == 0 or self.state.questions_wrong >= 3:
                self._lose(
                    reason="Hull failure",
                    message_event="lose_hull",
                    fallback="Hull breach. The ship comes apart around you.",
                )
                return self.state.last_feedback

            return self._message_bank.pick(event="damage_taken", fallback="Direct hit")

        return self._message_bank.pick(event="crate_missed", fallback="Crate missed")

    def _finish_animation(self) -> None:
        """Transition from feedback animation to the next state."""
        if self.state.is_game_over:
            return
        if self.state.questions_correct >= self.config.question_count:
            self._win()
            return

        self.state.current_question = None
        self.state.current_encounter = None
        self.state.question_start_time = None
        self.state.status = GameStatus.PLAYING
        self.state.next_encounter_in = self._resolver.next_delay(
            delay_min=self.config.encounter_delay_min,
            delay_max=self.config.encounter_delay_max,
        )

    def _win(self) -> None:
        """Finish the run as a win."""
        self.state.status = GameStatus.GAME_OVER_WIN
        self.state.game_over_reason = "Mission complete"
        self.state.last_feedback = self._message_bank.pick(event="win", fallback="Mission complete")
        self.notify()

    def _lose(
        self,
        reason: str,
        message_event: str | None = None,
        fallback: str = "Systems failed",
    ) -> None:
        """Finish the run as a loss."""
        self.state.status = GameStatus.GAME_OVER_LOSE
        self.state.game_over_reason = reason
        if message_event is not None:
            self.state.last_feedback = self._message_bank.pick(event=message_event, fallback=fallback)
        elif not self.state.last_feedback:
            self.state.last_feedback = fallback
        self.notify()
