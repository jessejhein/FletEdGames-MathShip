"""
Question panel component for MathShip.
"""

from collections.abc import Callable

import flet as ft

from .theme import PALETTE


class QuestionPanel(ft.Container):
    """Reusable question prompt with multiple-choice or fill-in controls."""

    def __init__(self, on_answer: Callable[[int], None] | None = None) -> None:
        self.on_answer = on_answer
        self._locked = False
        self._current_fact = ""
        self._current_prompt = ""
        self._correct_answer: int | None = None
        self._selected_answer: int | None = None
        self._question_text = ft.Text(
            value="Tap Start to begin",
            size=24,
            weight=ft.FontWeight.BOLD,
            color=PALETTE["black"],
            text_align=ft.TextAlign.CENTER,
        )
        self._feedback_text = ft.Text(
            value="",
            size=16,
            color=PALETTE["dark"],
            text_align=ft.TextAlign.CENTER,
        )
        self._buttons: list[ft.Button] = []
        self._button_row = ft.Row(
            controls=[],
            alignment=ft.MainAxisAlignment.CENTER,
            spacing=8,
            wrap=True,
        )
        self._entry = ft.TextField(
            width=160,
            text_align=ft.TextAlign.CENTER,
            keyboard_type=ft.KeyboardType.NUMBER,
            visible=False,
        )
        self._submit_button = ft.Button(
            "Submit",
            width=80,
            height=40,
            visible=False,
            bgcolor=PALETTE["white"],
            color=PALETTE["black"],
            style=ft.ButtonStyle(side=ft.BorderSide(2, PALETTE["black"])),
            on_click=self._submit_fill_in_blank,
        )
        super().__init__(
            content=ft.Column(
                controls=[
                    self._question_text,
                    self._button_row,
                    ft.Row(
                        controls=[self._entry, self._submit_button],
                        alignment=ft.MainAxisAlignment.CENTER,
                        spacing=8,
                    ),
                    self._feedback_text,
                ],
                horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                spacing=12,
            ),
            padding=16,
            border=ft.border.all(3, PALETTE["black"]),
            bgcolor=PALETTE["white"],
            width=420,
        )

    def set_question(
        self,
        question_text: str,
        options: list[int] | tuple[int, ...],
        answer: int,
        fact: str = "",
        question_type: str = "multiple_choice",
    ) -> None:
        """Load a new question into the panel."""
        self._current_fact = fact
        self._current_prompt = question_text
        self._question_text.value = question_text
        self._correct_answer = answer
        self._selected_answer = None
        self._locked = False
        self._feedback_text.value = ""
        self.bgcolor = PALETTE["white"]
        self.border = ft.border.all(3, PALETTE["black"])
        self._entry.value = ""
        self._entry.visible = question_type == "fill_in_blank"
        self._submit_button.visible = question_type == "fill_in_blank"
        self._build_option_buttons(options=list(options), visible=question_type == "multiple_choice")

    def show_feedback(self, selected_answer: int, is_correct: bool) -> None:
        """Lock the panel and highlight the chosen answer."""
        self._selected_answer = selected_answer
        self._locked = True
        self._feedback_text.value = "Alien destroyed" if is_correct else "Incoming damage"
        self.bgcolor = PALETTE["light"] if is_correct else PALETTE["dark"]
        self.border = ft.border.all(3, PALETTE["black"])
        self._question_text.color = PALETTE["black"] if is_correct else PALETTE["white"]
        self._feedback_text.color = PALETTE["black"] if is_correct else PALETTE["white"]
        self._apply_button_styles()

    def show_waiting(self, message: str) -> None:
        """Show a neutral waiting message with no active buttons."""
        self._current_fact = ""
        self._current_prompt = ""
        self._locked = True
        self._question_text.value = message
        self._question_text.color = PALETTE["black"]
        self._feedback_text.value = ""
        self._feedback_text.color = PALETTE["dark"]
        self.bgcolor = PALETTE["white"]
        self.border = ft.border.all(3, PALETTE["black"])
        self._entry.visible = False
        self._submit_button.visible = False
        self._buttons = []
        self._button_row.controls = []
        self._button_row.visible = False

    @property
    def current_fact(self) -> str:
        """Return the currently loaded fact key."""
        return self._current_fact

    @property
    def current_prompt(self) -> str:
        """Return the currently loaded prompt text."""
        return self._current_prompt

    def _build_option_buttons(self, options: list[int], visible: bool) -> None:
        """Create or replace option buttons."""
        self._buttons = []
        self._button_row.controls = []
        self._button_row.visible = visible
        if not visible:
            return

        for option in options:
            button = ft.Button(
                str(option),
                width=80,
                height=40,
                bgcolor=PALETTE["white"],
                color=PALETTE["black"],
                style=ft.ButtonStyle(
                    side=ft.BorderSide(2, PALETTE["black"]),
                    shape=ft.RoundedRectangleBorder(radius=4),
                    padding=0,
                ),
                on_click=lambda event, value=option: self._handle_multiple_choice(value=value),
            )
            button.data = option
            self._buttons.append(button)
            self._button_row.controls.append(button)

    def _handle_multiple_choice(self, value: int) -> None:
        """Process a multiple-choice click."""
        if self._locked:
            return
        is_correct = value == self._correct_answer
        self.show_feedback(selected_answer=value, is_correct=is_correct)
        if self.on_answer is not None:
            self.on_answer(value)

    def _submit_fill_in_blank(self, event: ft.ControlEvent) -> None:
        """Submit the fill-in answer."""
        if self._locked or self._correct_answer is None:
            return
        try:
            value = int(self._entry.value or "0")
        except ValueError:
            self._feedback_text.value = "Enter a number"
            if self.page is not None:
                self.update()
            return

        is_correct = value == self._correct_answer
        self.show_feedback(selected_answer=value, is_correct=is_correct)
        if self.on_answer is not None:
            self.on_answer(value)
        if self.page is not None:
            self.update()

    def _apply_button_styles(self) -> None:
        """Apply grayscale feedback styles to all buttons."""
        for button in self._buttons:
            value = int(button.data)
            bgcolor = PALETTE["white"]
            color = PALETTE["black"]
            if self._selected_answer == value:
                if value == self._correct_answer:
                    bgcolor = PALETTE["black"]
                    color = PALETTE["white"]
                else:
                    bgcolor = PALETTE["dark"]
                    color = PALETTE["white"]
            elif self._locked and value == self._correct_answer:
                bgcolor = PALETTE["mid"]

            button.bgcolor = bgcolor
            button.color = color
