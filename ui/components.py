"""
UI components for Hangman.

Provides reusable Flet controls for the game interface.
"""

from pathlib import Path

import flet as ft

from .theme import BUTTON_SIZE, CATEGORY_STYLE, HINT_STYLE, WORD_STYLE, EINK_BUTTON_STYLE

LOGGER = Path(__file__).stem


def create_letter_keyboard(
    on_letter_click: callable,
    disabled_letters: set = None,
) -> ft.Row:
    """
    Create an on-screen letter keyboard.

    Args:
        on_letter_click: Callback function receiving (letter, event).
        disabled_letters: Set of letters to disable (already guessed).

    Returns:
        A Row containing letter buttons.
    """
    if disabled_letters is None:
        disabled_letters = set()

    letters = "ABCDEFGHIJKLMNOPQRSTUVWXYZ"
    buttons = []

    for char in letters:
        disabled = char in disabled_letters
        btn = ft.Button(
            char,
            disabled=disabled,
            width=BUTTON_SIZE,
            height=BUTTON_SIZE,
            bgcolor=ft.Colors.GREY_300 if disabled else EINK_BUTTON_STYLE["bgcolor"],
            color=ft.Colors.GREY_700 if disabled else EINK_BUTTON_STYLE["color"],
            style=ft.ButtonStyle(
                alignment=ft.Alignment(0, 0),
                padding=0,
                shape=ft.RoundedRectangleBorder(radius=8),
                side=ft.BorderSide(
                    color=ft.Colors.GREY_500 if disabled else ft.Colors.BLACK,
                    width=3,
                ),
            ),
            on_click=lambda e, c=char: on_letter_click(c, e),
        )
        buttons.append(btn)

    return ft.Row(
        controls=buttons,
        wrap=True,
        alignment=ft.MainAxisAlignment.CENTER,
        spacing=8,
        run_spacing=8,
    )


def create_word_display(word_str: str) -> ft.Text:
    """
    Create a text display for the current word state.

    Args:
        word_str: The word to display (with underscores for unguessed letters).

    Returns:
        A Text control styled for e-ink display.
    """
    return ft.Text(
        value=word_str,
        size=WORD_STYLE["size"],
        weight=WORD_STYLE["weight"],
        color=WORD_STYLE["color"],
        text_align=ft.TextAlign.CENTER,
    )


def create_gallows_image(stage: int, width: int = 220, height: int = 360) -> ft.Image:
    """
    Create an image control for the gallows.

    Args:
        stage: The current wrong guess count (0-7).
        width: Image width in pixels.
        height: Image height in pixels.

    Returns:
        An Image control pointing to the appropriate gallows stage.
    """
    return ft.Image(
        src=f"/gallows/stage_{stage}.png",
        width=width,
        height=height,
        fit=ft.BoxFit.CONTAIN,
    )


def create_message_display(text: str = "") -> ft.Text:
    """
    Create a message display for win/lose announcements.

    Args:
        text: Initial message text.

    Returns:
        A Text control for messages.
    """
    return ft.Text(
        value=text,
        size=28,
        weight=ft.FontWeight.BOLD,
        color=ft.Colors.BLACK,
        text_align=ft.TextAlign.CENTER,
    )


def create_category_display(text: str = "") -> ft.Text:
    """
    Create a category display beneath the gallows.

    Args:
        text: Initial category label.

    Returns:
        A Text control for the current category.
    """
    return ft.Text(
        value=text,
        size=CATEGORY_STYLE["size"],
        weight=CATEGORY_STYLE["weight"],
        color=CATEGORY_STYLE["color"],
        text_align=ft.TextAlign.CENTER,
    )


def create_hint_display(text: str = "") -> ft.Text:
    """
    Create an italicized hint display.

    Args:
        text: Initial hint text.

    Returns:
        A Text control for the current hint.
    """
    return ft.Text(
        value=text,
        size=HINT_STYLE["size"],
        color=HINT_STYLE["color"],
        italic=True,
        text_align=ft.TextAlign.CENTER,
    )


def create_new_game_button(on_click: callable) -> ft.Button:
    """
    Create a 'New Game' button.

    Args:
        on_click: Callback for button click.

    Returns:
        A Button for starting a new game.
    """
    return ft.Button(
        "New Game",
        on_click=on_click,
        width=150,
        height=50,
        bgcolor=ft.Colors.WHITE,
        color=ft.Colors.BLACK,
        style=ft.ButtonStyle(
            shape=ft.RoundedRectangleBorder(radius=8),
            side=ft.BorderSide(color=ft.Colors.BLACK, width=3),
        ),
    )


def create_give_up_button(on_click: callable) -> ft.Button:
    """
    Create a 'Give Up' button.

    Args:
        on_click: Callback for button click.

    Returns:
        A Button for surrendering the current game.
    """
    return ft.Button(
        "Give Up",
        on_click=on_click,
        width=150,
        height=50,
        bgcolor=ft.Colors.WHITE,
        color=ft.Colors.BLACK,
        style=ft.ButtonStyle(
            shape=ft.RoundedRectangleBorder(radius=8),
            side=ft.BorderSide(color=ft.Colors.BLACK, width=3),
        ),
    )
