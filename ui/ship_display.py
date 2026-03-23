"""
Ship display component for MathShip.
"""

import flet as ft

from .theme import PALETTE

SHIP_ART = {
    3: ["   /\\   ", " _/##\\_ ", "<_####_>", "  /##\\  ", "  /__\\  "],
    2: ["   /\\   ", " _/##\\_ ", "<_##x#_>", "  /#x\\  ", "  /__\\  "],
    1: ["   /\\   ", " _/#x\\_ ", "<_x##x_>", "  /x#\\  ", "  /__\\  "],
    0: ["   /\\   ", " _/xx\\_ ", "<_xxxx_>", "  /xx\\  ", "  /__\\  "],
}


class ShipDisplay(ft.Container):
    """Central grayscale ship illustration."""

    def __init__(self, health: int = 30) -> None:
        self._title = ft.Text(
            value="MATHSHIP",
            size=20,
            weight=ft.FontWeight.BOLD,
            color=PALETTE["black"],
            text_align=ft.TextAlign.CENTER,
        )
        self._art = ft.Text(
            value="",
            size=18,
            font_family="monospace",
            color=PALETTE["black"],
            text_align=ft.TextAlign.CENTER,
        )
        self._status = ft.Text(
            value="Systems nominal",
            size=14,
            color=PALETTE["dark"],
            text_align=ft.TextAlign.CENTER,
        )
        super().__init__(
            content=ft.Column(
                controls=[self._title, self._art, self._status],
                spacing=8,
                horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                alignment=ft.MainAxisAlignment.CENTER,
            ),
            width=280,
            height=260,
            padding=16,
            border=ft.border.all(3, PALETTE["black"]),
            bgcolor=PALETTE["white"],
        )
        self.set_health(health=health)

    def set_health(self, health: int) -> None:
        """Update ship art based on remaining health."""
        level = max(0, min(3, health // 10))
        self._art.value = "\n".join(SHIP_ART[level])
        if level == 3:
            self._status.value = "Systems nominal"
        elif level == 2:
            self._status.value = "Hull scratched"
        elif level == 1:
            self._status.value = "Severe damage"
        else:
            self._status.value = "Critical failure"
