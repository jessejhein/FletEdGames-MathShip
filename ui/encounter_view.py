"""
Encounter display component for MathShip.
"""

import flet as ft

from game import Encounter

from .theme import PALETTE


class EncounterView(ft.Container):
    """Displays the current enemy or crate."""

    def __init__(self) -> None:
        self._glyph = ft.Text(
            value="...",
            size=36,
            weight=ft.FontWeight.BOLD,
            color=PALETTE["black"],
            text_align=ft.TextAlign.CENTER,
        )
        self._label = ft.Text(
            value="Scanning",
            size=18,
            weight=ft.FontWeight.BOLD,
            color=PALETTE["black"],
            text_align=ft.TextAlign.CENTER,
        )
        self._summary = ft.Text(
            value="No encounter active",
            size=14,
            color=PALETTE["dark"],
            text_align=ft.TextAlign.CENTER,
        )
        super().__init__(
            content=ft.Column(
                controls=[self._glyph, self._label, self._summary],
                spacing=6,
                horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                alignment=ft.MainAxisAlignment.CENTER,
            ),
            width=220,
            height=120,
            padding=12,
            border=ft.border.all(2, PALETTE["black"]),
            bgcolor=PALETTE["white"],
        )

    def set_encounter(self, encounter: Encounter | None, fallback_text: str = "Scanning the lane...") -> None:
        """Update the displayed encounter."""
        if encounter is None:
            self._glyph.value = "..."
            self._label.value = fallback_text
            self._summary.value = "Stand by"
            self.bgcolor = PALETTE["white"]
            self._glyph.color = PALETTE["black"]
            self._label.color = PALETTE["black"]
            self._summary.color = PALETTE["dark"]
            return

        self._glyph.value = encounter.glyph
        self._label.value = encounter.label
        self._summary.value = encounter.summary
        self.bgcolor = PALETTE["light"]
        self._glyph.color = PALETTE["black"]
        self._label.color = PALETTE["black"]
        self._summary.color = PALETTE["dark"]

    def show_effect(self, glyph: str, label: str, summary: str, inverted: bool = False) -> None:
        """Display a temporary feedback state."""
        self._glyph.value = glyph
        self._label.value = label
        self._summary.value = summary
        self.bgcolor = PALETTE["black"] if inverted else PALETTE["white"]
        text_color = PALETTE["white"] if inverted else PALETTE["black"]
        summary_color = PALETTE["light"] if inverted else PALETTE["dark"]
        self._glyph.color = text_color
        self._label.color = text_color
        self._summary.color = summary_color
