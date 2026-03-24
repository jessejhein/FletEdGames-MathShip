"""
Results screen component for MathShip.
"""

from collections.abc import Callable

import flet as ft

from game import GameState, GameStatus

from .theme import PALETTE


class ResultsScreen(ft.Container):
    """Mission summary overlay for win and lose outcomes."""

    def __init__(self, on_play_again: Callable[[], None] | None = None) -> None:
        self._on_play_again = on_play_again
        self.visible = False
        self._header = ft.Text(
            value="MISSION COMPLETE",
            size=30,
            weight=ft.FontWeight.BOLD,
            color=PALETTE["white"],
            text_align=ft.TextAlign.CENTER,
        )
        self._subheader = ft.Text(
            value="",
            size=16,
            color=PALETTE["white"],
            text_align=ft.TextAlign.CENTER,
        )
        self._stats = ft.Text(
            value="",
            size=16,
            color=PALETTE["white"],
            text_align=ft.TextAlign.CENTER,
        )
        self._play_again = ft.Button(
            "Play Again",
            width=150,
            height=44,
            bgcolor=PALETTE["white"],
            color=PALETTE["black"],
            style=ft.ButtonStyle(side=ft.BorderSide(2, PALETTE["white"])),
            on_click=self._handle_play_again,
        )
        super().__init__(
            content=ft.Column(
                controls=[self._header, self._subheader, self._stats, self._play_again],
                spacing=14,
                horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                alignment=ft.MainAxisAlignment.CENTER,
            ),
            padding=24,
            bgcolor=PALETTE["black"],
            border=ft.border.all(4, PALETTE["mid"]),
            alignment=ft.Alignment(0, 0),
        )
        self.visible = False

    def set_result(self, state: GameState) -> None:
        """Populate the overlay from final game state."""
        self.visible = True
        if state.status == GameStatus.GAME_OVER_WIN:
            self._header.value = "MISSION COMPLETE"
            self._subheader.value = state.last_feedback or "Warp lane clear. Returning home."
            self.border = ft.border.all(4, PALETTE["mid"])
        elif state.game_over_reason == "Ship abandoned":
            self._header.value = "ABANDONED SHIP"
            self._subheader.value = state.last_feedback or "The hull was left to detonate."
            self.border = ft.border.all(4, PALETTE["light"])
        elif state.game_over_reason == "Out of fuel":
            self._header.value = "OUT OF FUEL"
            self._subheader.value = state.last_feedback or "Hope you packed snacks for the long drift home."
            self.border = ft.border.all(4, PALETTE["light"])
        else:
            self._header.value = "CRITICAL FAILURE"
            self._subheader.value = state.last_feedback or "Hull integrity collapsed under pressure."
            self.border = ft.border.all(4, PALETTE["dark"])

        time_left = max(0, int(state.fuel_seconds))
        minutes = time_left // 60
        seconds = time_left % 60
        stats_lines = [
            f"Time remaining: {minutes:02d}:{seconds:02d}",
            f"Correct answers: {state.questions_correct}",
            f"Wrong answers: {state.questions_wrong}",
            f"Accuracy: {state.accuracy:.0f}%",
            f"Best streak: {state.best_streak}",
        ]
        if state.average_correct_answer_time is not None:
            stats_lines.append(f"Avg response: {state.average_correct_answer_time:.1f}s")
        self._stats.value = "\n".join(stats_lines)

    def hide(self) -> None:
        """Hide the overlay."""
        self.visible = False

    def _handle_play_again(self, event: ft.ControlEvent) -> None:
        """Dispatch the play-again action."""
        if self._on_play_again is not None:
            self._on_play_again()
