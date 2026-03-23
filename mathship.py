#!/usr/bin/env python3
"""
MathShip - E-Ink Edition.

Usage:
    uv run flet run mathship.py
    uv run flet run --web mathship.py
    uv run flet run --android mathship.py
    uv run python mathship.py
"""

import logging
import sys
import asyncio
from pathlib import Path

import flet as ft

from game import Game
from game.config import build_config
from ui import EINK_THEME, MainView

LOGGER = logging.getLogger(Path(__file__).stem)


def setup_logging(debug: bool = False) -> None:
    """Configure process logging."""
    loglevel = logging.DEBUG if debug else logging.INFO
    formatstr = "%(levelname)s: %(message)s"
    if debug:
        formatstr = (
            "%(asctime)s %(levelname)s [%(filename)s:%(lineno)d] "
            "%(name)s::%(funcName)s() -- %(message)s"
        )

    logging.basicConfig(level=loglevel, format=formatstr, stream=sys.stderr)


class MathShipApp:
    """Phase 1 shell app."""

    def __init__(self, page: ft.Page) -> None:
        self.logger = LOGGER.getChild("MathShipApp")
        self.page = page
        self.view = MainView(
            on_answer=self._handle_answer,
            on_play_again=self._handle_play_again,
            on_start=self._handle_start,
            on_abandon=self._handle_abandon,
        )
        self.game = None
        self._setup_page()
        self._build_layout()
        self.view.show_menu()
        self.page.update()
        self.page.run_task(self._tick_loop)

    def _setup_page(self) -> None:
        """Configure the Flet page."""
        self.page.title = "MathShip - E-Ink Edition"
        self.page.theme = EINK_THEME
        self.page.bgcolor = ft.Colors.WHITE
        self.page.padding = 16
        self.page.scroll = ft.ScrollMode.ADAPTIVE
        self.page.assets_dir = "assets"

    def _build_layout(self) -> None:
        """Build the initial placeholder layout."""
        self.page.add(ft.SafeArea(self.view))

    def _update_display(self, state) -> None:
        """Render the latest game state."""
        self.view.render_state(state=state)
        self.page.update()

    def _handle_answer(self, answer: int) -> None:
        """Forward selected answers to the game core."""
        if self.game is not None:
            self.game.submit_answer(answer=answer)

    def _handle_play_again(self) -> None:
        """Restart the current game mode."""
        if self.game is not None:
            self.game.new_game()

    def _handle_abandon(self) -> None:
        """Trigger an immediate abandoned-ship loss."""
        if self.game is not None:
            self.game.abandon_ship()

    def _handle_start(self) -> None:
        """Create and start a run from the menu selections."""
        config = build_config(
            length=self.view.selected_length(),
            speed=self.view.selected_speed(),
            question_type=self.view.selected_question_type(),
            distractor_mode=self.view.selected_distractor_mode(),
            math_only_mode=self.view.selected_math_only_mode(),
        )
        if self.game is None:
            self.game = Game(config=config, on_state_change=self._update_display)
            self.game.notify()
        else:
            self.game.new_game(config=config)

    async def _tick_loop(self) -> None:
        """Drive low-refresh-rate gameplay updates."""
        while True:
            await asyncio.sleep(0.5)
            if self.game is not None:
                self.game.tick(delta_seconds=0.5)


def main(page: ft.Page) -> None:
    """Run the app."""
    setup_logging(debug=False)
    MathShipApp(page)


if __name__ == "__main__":
    # Allow command-line override for web mode
    if "--web" in sys.argv:
        # Web mode on all interfaces (LAN + Tailscale accessible)
        ft.run(
            main,
            assets_dir="assets",
            view=ft.AppView.WEB_BROWSER,
            host="0.0.0.0",
            port=8550,
        )
    else:
        ft.run(main, assets_dir="assets", view=ft.AppView.FLET_APP)
