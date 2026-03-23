"""
Encounter models and spawn logic for MathShip.
"""

import random
from dataclasses import dataclass
from enum import Enum
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from .state import GameState


class EncounterKind(str, Enum):
    """Encounter categories."""

    ENEMY = "enemy"
    HEALTH_CRATE = "health_crate"
    FUEL_CRATE = "fuel_crate"


@dataclass(frozen=True)
class Encounter:
    """Single encounter description."""

    kind: EncounterKind
    label: str
    glyph: str
    summary: str


class EncounterResolver:
    """Weighted encounter selection based on current game state."""

    def __init__(self, rng: random.Random | None = None) -> None:
        self.rng = rng or random.Random()

    def next_encounter(self, state: "GameState") -> Encounter:
        """Choose the next encounter with an approximately 5% crate rate."""
        crate_spawn_rate = 0.05
        if not state.config.allow_crates:
            return self._build(kind=EncounterKind.ENEMY)

        if self.rng.random() >= crate_spawn_rate:
            return self._build(kind=EncounterKind.ENEMY)

        if not state.health_crate_spawned and state.health <= 20:
            if self.rng.random() < 0.5:
                return self._build(kind=EncounterKind.HEALTH_CRATE)

        return self._build(kind=EncounterKind.FUEL_CRATE)

    def next_delay(self, delay_min: float, delay_max: float) -> float:
        """Return the delay until the next encounter."""
        return self.rng.uniform(delay_min, delay_max)

    def _build(self, kind: EncounterKind) -> Encounter:
        """Create an encounter payload."""
        if kind == EncounterKind.HEALTH_CRATE:
            return Encounter(
                kind=kind,
                label="Shield Crate",
                glyph="[+]",
                summary="Patch the hull",
            )
        if kind == EncounterKind.FUEL_CRATE:
            return Encounter(
                kind=kind,
                label="Fuel Pod",
                glyph="[=]",
                summary="Recover 10 seconds",
            )
        enemy = self.rng.choice(
            [
                ("Alien Scout", "<X>", "One hit threat"),
                ("Raider Drone", "<#>", "Direct collision damage"),
                ("Void Mite", "<*>", "Fast-moving target"),
            ]
        )
        return Encounter(kind=kind, label=enemy[0], glyph=enemy[1], summary=enemy[2])
