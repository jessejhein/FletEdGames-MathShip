"""
Main layout container for MathShip.
"""

import flet as ft

from game import GameState, GameStatus
from game.config import GameLength, GameSpeed, QuestionType, build_config

from .encounter_view import EncounterView
from .progress_bars import FuelBar, HealthBar
from .question_panel import QuestionPanel
from .results_screen import ResultsScreen
from .ship_display import ShipDisplay
from .theme import PALETTE


class MainView(ft.Column):
    """Base game layout used across all phases."""

    def __init__(self, on_answer=None, on_play_again=None, on_start=None, on_abandon=None) -> None:
        default_config = build_config(
            length=GameLength.SPRINT,
            speed=GameSpeed.EASY,
            question_type=QuestionType.MULTIPLE_CHOICE,
            distractor_mode="easy",
            math_only_mode=False,
        )
        self.health_bar = HealthBar(health=30)
        self.fuel_bar = FuelBar(
            fuel_seconds=default_config.fuel_seconds,
            fuel_max_seconds=default_config.fuel_seconds,
        )
        self.ship_display = ShipDisplay(health=30)
        self._on_start = on_start
        self._on_abandon = on_abandon
        self.encounter_view = EncounterView()
        self._game_area_flash = ft.Container(expand=True, bgcolor=PALETTE["black"], opacity=0.0)
        self.countdown_text = ft.Text(
            value="",
            size=56,
            weight=ft.FontWeight.BOLD,
            color=PALETTE["black"],
            text_align=ft.TextAlign.CENTER,
        )
        self.countdown_overlay = ft.Container(
            content=ft.Column(
                controls=[self.countdown_text],
                alignment=ft.MainAxisAlignment.CENTER,
                horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                expand=True,
            ),
            expand=True,
            bgcolor=PALETTE["white"],
            visible=False,
        )
        self.feedback_text = ft.Text(
            value="",
            size=18,
            weight=ft.FontWeight.BOLD,
            color=PALETTE["dark"],
            text_align=ft.TextAlign.CENTER,
        )
        self.question_panel = QuestionPanel(on_answer=on_answer)
        self.results_screen = ResultsScreen(on_play_again=on_play_again)
        self.length_group = ft.RadioGroup(
            value=GameLength.SPRINT.value,
            content=ft.Column(
                controls=[
                    ft.Radio(
                        value=GameLength.SPRINT.value,
                        label="Micro (5)\nEmergency drill - rapid fire training",
                    ),
                    ft.Radio(
                        value=GameLength.DRILL.value,
                        label="Tiny (10)\nTactical strike - quick deployment",
                    ),
                    ft.Radio(
                        value=GameLength.SHORT.value,
                        label="Short (25)\nStandard patrol - standard engagement",
                    ),
                    ft.Radio(
                        value=GameLength.MEDIUM.value,
                        label="Medium (50)\nExtended operation - full mission",
                    ),
                    ft.Radio(
                        value=GameLength.LONG.value,
                        label="Long (100)\nMarathon cruise - endurance test",
                    ),
                ],
                spacing=8,
                tight=True,
            ),
        )
        self.speed_group = ft.RadioGroup(
            value=GameSpeed.TRAINEE.value,
            content=ft.Column(
                controls=[
                    ft.Radio(
                        value=GameSpeed.TRAINEE.value,
                        label="Trainee (20s)\nCadet clearance - fundamentals practice",
                    ),
                    ft.Radio(
                        value=GameSpeed.EASY.value,
                        label="Easy (12s)\nTraining wheels - learn the patterns",
                    ),
                    ft.Radio(
                        value=GameSpeed.MEDIUM.value,
                        label="Medium (6s)\nCombat ready - standard pressure",
                    ),
                    ft.Radio(
                        value=GameSpeed.HARD.value,
                        label="Hard (3s)\nRed alert - maximum intensity",
                    ),
                ],
                spacing=8,
                tight=True,
            ),
        )
        self.question_type_group = ft.RadioGroup(
            value=QuestionType.MULTIPLE_CHOICE.value,
            content=ft.Column(
                controls=[
                    ft.Row(
                        controls=[
                            ft.Radio(value=QuestionType.MULTIPLE_CHOICE.value, label="Multiple Choice"),
                            ft.Radio(value=QuestionType.FILL_IN_BLANK.value, label="Fill in Blank"),
                        ],
                        spacing=16,
                        wrap=True,
                    ),
                    ft.Text(
                        "Choose how you lock in your shot. Buttons are faster - typing builds recall.",
                        size=14,
                        color=PALETTE["dark"],
                        text_align=ft.TextAlign.CENTER,
                    ),
                ],
                spacing=6,
            ),
        )
        self.distractor_group = ft.RadioGroup(
            value="hard",
            content=ft.Column(
                controls=[
                    ft.Row(
                        controls=[
                            ft.Radio(value="easy", label="Close Distractors"),
                            ft.Radio(value="hard", label="Wide Distractors"),
                        ],
                        spacing=16,
                        wrap=True,
                    ),
                    ft.Text(
                        "Close: wrong answers look like typos. Wide: scattered values - true knowledge test.",
                        size=14,
                        color=PALETTE["dark"],
                        text_align=ft.TextAlign.CENTER,
                    ),
                ],
                spacing=6,
            ),
        )
        self.math_only_switch = ft.Switch(
            value=True,
            label="Math Only Mode",
            active_color=PALETTE["black"],
            inactive_thumb_color=PALETTE["mid"],
            inactive_track_color=PALETTE["light"],
        )
        self.abandon_button = ft.Button(
            "ABANDON SHIP",
            width=180,
            height=44,
            bgcolor=PALETTE["white"],
            color=PALETTE["black"],
            style=ft.ButtonStyle(side=ft.BorderSide(2, PALETTE["black"])),
            on_click=self._handle_abandon_click,
        )
        self.menu_panel = ft.Container(
            content=ft.Column(
                controls=[
                    ft.Text(
                        "Mission Setup",
                        size=30,
                        weight=ft.FontWeight.BOLD,
                        color=PALETTE["black"],
                        text_align=ft.TextAlign.CENTER,
                    ),
                    ft.Text(
                        "Grayscale-only drills for e-paper displays",
                        size=16,
                        color=PALETTE["dark"],
                        text_align=ft.TextAlign.CENTER,
                    ),
                    ft.Text("Mission Length", size=18, weight=ft.FontWeight.BOLD, color=PALETTE["black"]),
                    self.length_group,
                    ft.Text("Clock Speed", size=18, weight=ft.FontWeight.BOLD, color=PALETTE["black"]),
                    self.speed_group,
                    ft.Text("Answer Mode", size=18, weight=ft.FontWeight.BOLD, color=PALETTE["black"]),
                    self.question_type_group,
                    ft.Text("Distractors", size=18, weight=ft.FontWeight.BOLD, color=PALETTE["black"]),
                    self.distractor_group,
                    self.math_only_switch,
                    ft.Text(
                        "On: pure equations only. Off: mixed mission-flavored prompts and fact text.",
                        size=14,
                        color=PALETTE["dark"],
                        text_align=ft.TextAlign.CENTER,
                    ),
                    ft.Button(
                        "Start Mission",
                        width=180,
                        height=44,
                        bgcolor=PALETTE["black"],
                        color=PALETTE["white"],
                        style=ft.ButtonStyle(side=ft.BorderSide(2, PALETTE["black"])),
                        on_click=self._handle_start_click,
                    ),
                ],
                spacing=14,
                horizontal_alignment=ft.CrossAxisAlignment.CENTER,
            ),
            padding=24,
            width=520,
            border=ft.border.all(3, PALETTE["black"]),
            bgcolor=PALETTE["white"],
        )
        top_row = ft.Row(
            controls=[
                ft.Column(
                    controls=[
                        ft.Text("SHIELD", size=14, weight=ft.FontWeight.BOLD, color=PALETTE["black"]),
                        self.health_bar,
                    ],
                    spacing=6,
                    tight=True,
                ),
                self.fuel_bar,
            ],
            alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
        )
        game_scene = ft.Stack(
            controls=[
                ft.Column(
                    controls=[self.encounter_view, self.ship_display, self.feedback_text],
                    spacing=16,
                    horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                    alignment=ft.MainAxisAlignment.CENTER,
                ),
                self._game_area_flash,
                self.results_screen,
            ],
            expand=True,
        )
        self.game_area = ft.Container(
            content=game_scene,
            expand=True,
            border=ft.border.all(3, PALETTE["black"]),
            bgcolor=PALETTE["light"],
            padding=24,
        )
        self.play_area = ft.Column(
            controls=[
                top_row,
                self.game_area,
                self.question_panel,
                self.abandon_button,
            ],
            horizontal_alignment=ft.CrossAxisAlignment.CENTER,
            spacing=18,
            expand=True,
            visible=False,
        )
        main_content = ft.Column(
            controls=[
                ft.Text(
                    "MathShip",
                    size=44,
                    weight=ft.FontWeight.BOLD,
                    color=PALETTE["black"],
                    text_align=ft.TextAlign.CENTER,
                ),
                self.menu_panel,
                self.play_area,
            ],
            horizontal_alignment=ft.CrossAxisAlignment.CENTER,
            spacing=18,
            expand=True,
        )
        super().__init__(
            controls=[
                ft.Stack(
                    controls=[main_content, self.countdown_overlay],
                    expand=True,
                )
            ],
            horizontal_alignment=ft.CrossAxisAlignment.CENTER,
            spacing=0,
            expand=True,
        )

    def render_state(self, state: GameState) -> None:
        """Update all visible controls from the latest game state."""
        self.menu_panel.visible = False
        self.play_area.visible = True
        self.health_bar.set_health(health=state.health)
        self.fuel_bar.set_fuel(
            fuel_seconds=state.fuel_seconds,
            fuel_max_seconds=state.fuel_max_seconds,
        )
        self.ship_display.set_health(health=state.health)
        self._game_area_flash.opacity = 0.0
        self._game_area_flash.bgcolor = PALETTE["black"]
        self.game_area.bgcolor = PALETTE["light"]
        self.countdown_overlay.visible = state.status == GameStatus.COUNTDOWN
        self.countdown_text.value = state.countdown_label
        self.abandon_button.disabled = state.is_game_over

        fallback_text = "Scanning the lane..."
        if state.status == GameStatus.PLAYING:
            fallback_text = f"Next contact in {state.next_encounter_in:.0f}s"
        if (
            state.status == GameStatus.ANIMATING
            and state.current_encounter is not None
            and state.last_answer_correct is not None
        ):
            progress = 1.0
            if state.config.animation_seconds > 0:
                progress = 1.0 - (state.animation_timer / state.config.animation_seconds)

            if state.last_answer_correct and state.current_encounter.kind.value == "enemy":
                explosion_frames = ["<X>", "<*>", ". . ."]
                frame_index = min(len(explosion_frames) - 1, int(progress * len(explosion_frames)))
                self.encounter_view.show_effect(
                    glyph=explosion_frames[frame_index],
                    label="Alien Explosion",
                    summary="Target vaporized",
                    inverted=frame_index == 1,
                )
            elif not state.last_answer_correct:
                self.encounter_view.show_effect(
                    glyph="!!!",
                    label="Ship Hit",
                    summary=state.last_feedback or "Brace for impact",
                    inverted=True,
                )
                self._game_area_flash.opacity = 0.35 if progress < 0.6 else 0.15
            else:
                self.encounter_view.set_encounter(encounter=state.current_encounter, fallback_text=fallback_text)
        else:
            self.encounter_view.set_encounter(
                encounter=state.current_encounter,
                fallback_text=fallback_text,
            )

        if state.status == GameStatus.GAME_OVER_LOSE and state.game_over_reason == "Ship abandoned":
            self.encounter_view.show_effect(
                glyph="* BOOM *",
                label="Escape Failure",
                summary=state.last_feedback or "The ship detonated behind you",
                inverted=True,
            )
            self._game_area_flash.opacity = 0.5

        if state.current_question is not None and (
            self.question_panel.current_fact != state.current_question.fact
            or self.question_panel.current_prompt != state.current_question.question
        ):
            self.question_panel.set_question(
                question_text=state.current_question.question,
                options=list(state.current_question.options),
                answer=state.current_question.answer,
                fact=state.current_question.fact,
                question_type=state.config.question_type.value,
            )

        if state.status == GameStatus.PLAYING and state.current_question is None:
            self.question_panel.show_waiting("Stand by for the next encounter")
        elif state.status == GameStatus.COUNTDOWN:
            self.question_panel.show_waiting("Prepare for launch")
        elif (
            state.status == GameStatus.ANIMATING
            and state.selected_answer is not None
            and state.last_answer_correct is not None
        ):
            self.question_panel.show_feedback(
                selected_answer=state.selected_answer,
                is_correct=state.last_answer_correct,
            )
        elif state.status == GameStatus.GAME_OVER_WIN:
            self.question_panel.show_waiting("Mission complete")
        elif state.status == GameStatus.GAME_OVER_LOSE:
            self.question_panel.show_waiting(state.game_over_reason)

        if state.is_game_over:
            self.results_screen.set_result(state=state)
            self.feedback_text.value = state.last_feedback or state.game_over_reason
        elif state.status == GameStatus.COUNTDOWN:
            self.results_screen.hide()
            self.feedback_text.value = "Prepare for launch"
        else:
            self.results_screen.hide()
            self.feedback_text.value = (
                f"{state.last_feedback} | Correct {state.questions_correct}/{state.config.question_count}"
            )

    def show_menu(self) -> None:
        """Display the pre-game configuration screen."""
        self.menu_panel.visible = True
        self.play_area.visible = False
        self.results_screen.hide()

    def selected_length(self) -> GameLength:
        """Return the selected mission length."""
        return GameLength(self.length_group.value or GameLength.SPRINT.value)

    def selected_speed(self) -> GameSpeed:
        """Return the selected clock speed."""
        return GameSpeed(self.speed_group.value or GameSpeed.TRAINEE.value)

    def selected_question_type(self) -> QuestionType:
        """Return the selected question type."""
        selected_value = self.question_type_group.value or QuestionType.MULTIPLE_CHOICE.value
        return QuestionType(selected_value)

    def selected_distractor_mode(self) -> str:
        """Return the selected distractor difficulty."""
        return self.distractor_group.value or "hard"

    def selected_math_only_mode(self) -> bool:
        """Return whether prompt text should stay in strict fact format."""
        return bool(self.math_only_switch.value)

    def _handle_start_click(self, event: ft.ControlEvent) -> None:
        """Forward the start action to the application."""
        if self._on_start is not None:
            self._on_start()

    def _handle_abandon_click(self, event: ft.ControlEvent) -> None:
        """Forward the abandon action to the application."""
        if self._on_abandon is not None:
            self._on_abandon()
