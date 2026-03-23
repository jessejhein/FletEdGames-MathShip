#!/usr/bin/env python3
"""
Hangman - E-Ink Edition

A clean, e-ink optimized Hangman game for kids built with Flet.

Usage:
    uv run flet run hangman.py           # Desktop app (recommended)
    uv run flet run --web hangman.py     # Web browser
    uv run flet run --android hangman.py # Android device (via Flet app)
    uv run flet run --ios hangman.py     # iOS device (via Flet app)
    uv run python hangman.py             # Direct execution (desktop app)
"""

import logging
import sys
from pathlib import Path
from typing import Optional

import flet as ft

from game import DIFFICULTIES, Game, GameState
from ui import (
    EINK_THEME,
    create_category_display,
    create_gallows_image,
    create_give_up_button,
    create_hint_display,
    create_letter_keyboard,
    create_message_display,
    create_new_game_button,
    create_word_display,
)

LOGGER = logging.getLogger(Path(__file__).stem)


def setup_logging(debug: bool = False) -> None:
    """
    Configure logging based on debug flag.

    Args:
        debug: If True, enable DEBUG level with detailed format.
    """
    loglevel = logging.DEBUG if debug else logging.INFO

    if debug:
        formatstr = (
            "%(asctime)s %(levelname)s [%(filename)s:%(lineno)d] "
            "%(name)s::%(funcName)s() -- %(message)s"
        )
    else:
        formatstr = "%(levelname)s: %(message)s"

    logging.basicConfig(level=loglevel, format=formatstr, stream=sys.stderr)


class HangmanApp:
    """
    Main application class for Hangman.

    Manages the Flet page and game state interactions.
    """

    def __init__(self, page: ft.Page):
        """
        Initialize the application.

        Args:
            page: The Flet page to render on.
        """
        self.logger = LOGGER.getChild("HangmanApp")
        self.page = page
        self.game: Optional[Game] = None
        self._pending_difficulty = "normal"
        self._pending_show_hint = True
        self.grey_out_tried_letters = True

        self._setup_page()
        self._create_controls()
        self._build_layout()
        self._show_new_game_dialog()

    def _setup_page(self) -> None:
        """Configure page settings for e-ink display."""
        self.page.title = "Hangman – E-Ink Edition"
        self.page.theme = EINK_THEME
        self.page.bgcolor = ft.Colors.WHITE
        self.page.padding = 16
        self.page.scroll = ft.ScrollMode.ADAPTIVE
        self.page.assets_dir = "assets"

    def _create_controls(self) -> None:
        """Create all UI controls."""
        self.img_gallows = create_gallows_image(0)
        self.txt_category = create_category_display("")
        self.txt_hint = create_hint_display("")
        self.txt_word = create_word_display("Tap New Game")
        self.txt_message = create_message_display()
        self.keyboard = create_letter_keyboard(on_letter_click=self._handle_guess)
        self.btn_new_game = create_new_game_button(on_click=self._handle_new_game)
        self.btn_give_up = create_give_up_button(on_click=self._handle_give_up)
        self.btn_give_up.visible = False
        self.rg_difficulty = ft.RadioGroup(
            value=self._pending_difficulty,
            content=ft.Column(
                [
                    ft.Radio(value="easy", label="EASY"),
                    ft.Radio(value="normal", label="NORMAL"),
                    ft.Radio(value="hard", label="HARD"),
                ],
                spacing=8,
                tight=True,
            ),
        )
        self.chk_show_hint = ft.Checkbox(label="Show hint", value=self._pending_show_hint)
        self.chk_grey_out_tried_letters = ft.Checkbox(
            label="Grey out letters tried",
            value=self.grey_out_tried_letters,
        )
        self._set_keyboard_enabled(is_enabled=False)

    def _create_game(self, difficulty: str, show_hint: bool) -> None:
        """
        Initialize the game logic.

        Args:
            difficulty: Difficulty bucket to use for word selection.
            show_hint: Whether to display a random hint.
        """
        self.game = Game(
            on_state_change=self._update_display,
            on_win=self._handle_win,
            on_lose=self._handle_lose,
            on_give_up=self._handle_give_up_complete,
            difficulty=difficulty,
            show_hint=show_hint,
        )
        self._update_display(self.game.state)

    def _build_layout(self) -> None:
        """Build the page layout."""
        self.page.add(
            ft.SafeArea(
                ft.Column(
                    [
                        ft.Text(
                            "Hangman",
                            size=44,
                            weight=ft.FontWeight.BOLD,
                            color=ft.Colors.BLACK,
                            text_align=ft.TextAlign.CENTER,
                        ),
                        self.img_gallows,
                        self.txt_category,
                        self.txt_hint,
                        ft.Container(
                            self.txt_word,
                            margin=ft.Margin.symmetric(vertical=24),
                        ),
                        ft.Container(
                            self.keyboard,
                            margin=ft.Margin.only(top=8),
                        ),
                        ft.Container(
                            self.txt_message,
                            margin=ft.Margin.only(top=20),
                        ),
                        ft.Container(
                            ft.Column(
                                [self.btn_new_game, self.btn_give_up],
                                horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                                spacing=12,
                            ),
                            margin=ft.Margin.only(top=24),
                        ),
                    ],
                    horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                    spacing=16,
                )
            )
        )

    def _handle_guess(self, letter: str, event: ft.ControlEvent) -> None:
        """
        Handle a letter guess from the keyboard.

        Args:
            letter: The guessed letter.
            event: The click event from the button.
        """
        if self.game is None:
            self.logger.warning("Guess attempted before a game was started")
            return

        self.logger.debug("Player guessed: %s", letter)

        self.game.guess(letter)

    def _handle_win(self) -> None:
        """Handle game win condition."""
        self.txt_message.value = "You won!"
        self.txt_message.update()
        self._set_keyboard_enabled(is_enabled=False)
        self._show_new_game_button()

    def _handle_lose(self) -> None:
        """Handle game lose condition."""
        if self.game is None:
            return

        self.txt_message.value = f"Game over – {self.game.state.secret_word}"
        self.txt_message.update()
        self._set_keyboard_enabled(is_enabled=False)
        self._show_new_game_button()

    def _handle_give_up(self, event: ft.ControlEvent) -> None:
        """
        Confirm whether the player wants to give up.

        Args:
            event: The click event.
        """
        if self.game is None:
            return

        dialog = ft.AlertDialog(
            modal=True,
            title=ft.Text("Give up?"),
            content=ft.Text("This will reveal the whole word and end the game."),
            actions=[
                ft.TextButton("Cancel", on_click=self._close_dialog),
                ft.TextButton("Give Up", on_click=self._confirm_give_up),
            ],
            actions_alignment=ft.MainAxisAlignment.END,
        )
        self.page.show_dialog(dialog)

    def _confirm_give_up(self, event: ft.ControlEvent) -> None:
        """
        Confirm the surrender action and end the game.

        Args:
            event: The click event.
        """
        self._close_dialog(event)
        if self.game is not None:
            self.game.give_up()

    def _close_dialog(self, event: ft.ControlEvent) -> None:
        """
        Close the active dialog.

        Args:
            event: The click event.
        """
        event.page.pop_dialog()
        event.page.update()

    def _handle_give_up_complete(self) -> None:
        """Handle the game ending because the player gave up."""
        if self.game is None:
            return

        self.txt_message.value = f"You gave up – {self.game.state.secret_word}"
        self.txt_message.update()
        self._set_keyboard_enabled(is_enabled=False)
        self._show_new_game_button()

    def _show_new_game_button(self) -> None:
        """Show the new game button after game ends."""
        self.btn_new_game.visible = True
        self.btn_give_up.visible = False
        self.btn_new_game.update()
        self.btn_give_up.update()

    def _handle_new_game(self, event: ft.ControlEvent) -> None:
        """
        Handle new game button click.

        Args:
            event: The click event.
        """
        self.logger.info("Opening new game selection")
        self._show_new_game_dialog()

    def _update_display(self, state: GameState) -> None:
        """
        Update the display based on current game state.

        Args:
            state: The current game state.
        """
        category_text = ""
        if state.category:
            category_text = f"\"{state.category}\""

        self.txt_category.value = category_text
        self.txt_hint.value = state.hint_text
        self.txt_word.value = state.display_word
        self.img_gallows.src = f"/gallows/stage_{state.wrong_guesses}.png"

        self.txt_category.update()
        self.txt_hint.update()
        self.txt_word.update()
        self.img_gallows.update()
        self._rebuild_keyboard()

    def _rebuild_keyboard(self) -> None:
        """Rebuild the keyboard with current guessed-letter state."""
        disabled_letters = set()
        if self.game is not None and self.grey_out_tried_letters:
            disabled_letters = set(self.game.state.guessed_letters)

        new_keyboard = create_letter_keyboard(
            on_letter_click=self._handle_guess,
            disabled_letters=disabled_letters,
        )

        keyboard_container = self.keyboard.parent
        self.keyboard = new_keyboard
        if keyboard_container:
            keyboard_container.content = new_keyboard
            keyboard_container.update()

    def _set_keyboard_enabled(self, is_enabled: bool) -> None:
        """
        Enable or disable all keyboard buttons.

        Args:
            is_enabled: Whether the keyboard buttons should be enabled.
        """
        for control in self.keyboard.controls:
            control.disabled = not is_enabled

        if self.keyboard.parent is not None:
            self.keyboard.update()

    def _show_new_game_dialog(self) -> None:
        """Open the new game setup dialog."""
        self.rg_difficulty.value = self._pending_difficulty
        self.chk_show_hint.value = self._pending_show_hint
        self.chk_grey_out_tried_letters.value = self.grey_out_tried_letters

        dialog = ft.AlertDialog(
            modal=True,
            title=ft.Text("New Game"),
            content=ft.Column(
                [
                    ft.Text("Difficulty"),
                    self.rg_difficulty,
                    self.chk_show_hint,
                    self.chk_grey_out_tried_letters,
                ],
                spacing=12,
                tight=True,
            ),
            actions=[
                ft.TextButton("Cancel", on_click=self._cancel_new_game_dialog),
                ft.TextButton("Start", on_click=self._confirm_new_game_dialog),
            ],
            actions_alignment=ft.MainAxisAlignment.END,
        )
        self.page.show_dialog(dialog)

    def _cancel_new_game_dialog(self, event: ft.ControlEvent) -> None:
        """
        Close the new game dialog without changing the current game.

        Args:
            event: The click event.
        """
        self._close_dialog(event)

    def _confirm_new_game_dialog(self, event: ft.ControlEvent) -> None:
        """
        Start a game using the selected new game options.

        Args:
            event: The click event.
        """
        selected_difficulty = self.rg_difficulty.value or "normal"
        if selected_difficulty not in DIFFICULTIES:
            selected_difficulty = "normal"

        show_hint = bool(self.chk_show_hint.value)
        grey_out_tried_letters = bool(self.chk_grey_out_tried_letters.value)
        self._pending_difficulty = selected_difficulty
        self._pending_show_hint = show_hint
        self.grey_out_tried_letters = grey_out_tried_letters

        self._close_dialog(event)
        self._start_selected_game(
            difficulty=selected_difficulty,
            show_hint=show_hint,
        )

    def _start_selected_game(self, difficulty: str, show_hint: bool) -> None:
        """
        Start a game with the selected setup.

        Args:
            difficulty: Difficulty bucket to use.
            show_hint: Whether to display a random hint.
        """
        self.txt_message.value = ""
        self.btn_new_game.visible = False
        self.btn_give_up.visible = True
        self._rebuild_keyboard()
        self._set_keyboard_enabled(is_enabled=True)

        if self.game is None:
            self._create_game(difficulty=difficulty, show_hint=show_hint)
        else:
            self.game.new_game(difficulty=difficulty, show_hint=show_hint)

        self.page.update()


def main(page: ft.Page) -> None:
    """
    Entry point for the Flet application.

    Args:
        page: The Flet page provided by the framework.
    """
    setup_logging(debug=False)
    HangmanApp(page)


if __name__ == "__main__":
    ft.run(main, assets_dir="assets", view=ft.AppView.FLET_APP)
