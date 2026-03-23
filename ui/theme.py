"""
Grayscale theme constants for MathShip.
"""

import flet as ft

PALETTE = {
    "black": "#000000",
    "dark": "#404040",
    "mid": "#808080",
    "light": "#C0C0C0",
    "white": "#FFFFFF",
}

EINK_THEME = ft.Theme(
    color_scheme_seed=ft.Colors.BLACK,
    visual_density=ft.VisualDensity.COMFORTABLE,
)
