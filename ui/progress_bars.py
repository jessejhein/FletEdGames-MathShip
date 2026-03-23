"""
Progress bar components for MathShip.
"""

import flet as ft

from .theme import PALETTE


class HealthBar(ft.Row):
    """Three-segment e-paper health bar."""

    def __init__(self, health: int = 30) -> None:
        self._segments = [
            ft.Container(
                width=36,
                height=20,
                border=ft.border.all(2, PALETTE["black"]),
                bgcolor=PALETTE["light"],
            )
            for _ in range(3)
        ]
        super().__init__(
            controls=self._segments,
            spacing=4,
            alignment=ft.MainAxisAlignment.START,
        )
        self.set_health(health=health)

    def set_health(self, health: int) -> None:
        """Update segment fill based on current health."""
        filled_segments = max(0, min(3, health // 10))
        for index, segment in enumerate(self._segments, start=1):
            if index <= filled_segments:
                segment.bgcolor = PALETTE["mid"]
            else:
                segment.bgcolor = PALETTE["white"]


class FuelBar(ft.Column):
    """Fuel bar with stepped grayscale fill and countdown."""

    def __init__(self, fuel_seconds: float, fuel_max_seconds: float) -> None:
        self._label = ft.Text(
            value="FUEL 00:00",
            size=16,
            weight=ft.FontWeight.BOLD,
            color=PALETTE["black"],
        )
        self._segments = [
            ft.Container(
                width=18,
                height=15,
                bgcolor=PALETTE["light"],
                border_radius=0,
            )
            for _ in range(10)
        ]
        self._bar = ft.Row(controls=self._segments, spacing=2, tight=True)
        super().__init__(controls=[self._label, self._bar], spacing=4, tight=True)
        self.set_fuel(fuel_seconds=fuel_seconds, fuel_max_seconds=fuel_max_seconds)

    def set_fuel(self, fuel_seconds: float, fuel_max_seconds: float) -> None:
        """Update the bar and MM:SS label."""
        ratio = 0.0
        if fuel_max_seconds > 0:
            ratio = max(0.0, min(1.0, fuel_seconds / fuel_max_seconds))

        filled_segments = round(ratio * len(self._segments))
        total_seconds = max(0, int(fuel_seconds))
        minutes = total_seconds // 60
        seconds = total_seconds % 60
        self._label.value = f"FUEL {minutes:02d}:{seconds:02d}"

        for index, segment in enumerate(self._segments, start=1):
            if index <= filled_segments:
                segment.bgcolor = PALETTE["black"] if ratio > 0.2 else PALETTE["dark"]
            else:
                segment.bgcolor = PALETTE["light"]
