#!/usr/bin/env python3
"""
Generate placeholder gallows images for Hangman.

Creates 8 PNG files (stage_0.png through stage_7.png) with e-ink friendly
black lines on white background.
"""

from pathlib import Path
from PIL import Image, ImageDraw

WIDTH = 220
HEIGHT = 360
LINE_WIDTH = 6
BACKGROUND = "white"
LINE_COLOR = "black"


def draw_gallows_base(draw: ImageDraw.ImageDraw) -> None:
    """Draw the base gallows structure (always visible)."""
    draw.line(
        [(20, HEIGHT - 20), (100, HEIGHT - 20)], fill=LINE_COLOR, width=LINE_WIDTH
    )
    draw.line([(60, HEIGHT - 20), (60, 40)], fill=LINE_COLOR, width=LINE_WIDTH)
    draw.line([(60, 40), (160, 40)], fill=LINE_COLOR, width=LINE_WIDTH)
    draw.line([(160, 40), (160, 70)], fill=LINE_COLOR, width=LINE_WIDTH)


def draw_head(draw: ImageDraw.ImageDraw) -> None:
    """Draw the head."""
    r = 25
    draw.ellipse(
        [(160 - r, 70), (160 + r, 70 + 2 * r)],
        outline=LINE_COLOR,
        width=LINE_WIDTH,
    )


def draw_body(draw: ImageDraw.ImageDraw) -> None:
    """Draw the body."""
    draw.line([(160, 120), (160, 200)], fill=LINE_COLOR, width=LINE_WIDTH)


def draw_left_arm(draw: ImageDraw.ImageDraw) -> None:
    """Draw the left arm."""
    draw.line([(160, 140), (120, 170)], fill=LINE_COLOR, width=LINE_WIDTH)


def draw_right_arm(draw: ImageDraw.ImageDraw) -> None:
    """Draw the right arm."""
    draw.line([(160, 140), (200, 170)], fill=LINE_COLOR, width=LINE_WIDTH)


def draw_left_leg(draw: ImageDraw.ImageDraw) -> None:
    """Draw the left leg."""
    draw.line([(160, 200), (120, 260)], fill=LINE_COLOR, width=LINE_WIDTH)


def draw_right_leg(draw: ImageDraw.ImageDraw) -> None:
    """Draw the right leg."""
    draw.line([(160, 200), (200, 260)], fill=LINE_COLOR, width=LINE_WIDTH)


PARTS = [
    draw_head,
    draw_body,
    draw_left_arm,
    draw_right_arm,
    draw_left_leg,
    draw_right_leg,
]


def generate_gallows_image(stage: int, output_path: Path) -> None:
    """
    Generate a gallows image for the given stage.

    Args:
        stage: The number of wrong guesses (0-7).
        output_path: Path to save the PNG file.
    """
    img = Image.new("RGB", (WIDTH, HEIGHT), BACKGROUND)
    draw = ImageDraw.Draw(img)

    draw_gallows_base(draw)

    for i in range(min(stage, len(PARTS))):
        PARTS[i](draw)

    img.save(output_path, "PNG")
    print(f"Generated: {output_path}")


def main() -> None:
    """Generate all 8 gallows stage images."""
    output_dir = Path(__file__).parent / "assets" / "gallows"
    output_dir.mkdir(parents=True, exist_ok=True)

    for stage in range(8):
        output_path = output_dir / f"stage_{stage}.png"
        generate_gallows_image(stage, output_path)

    print(f"\nGenerated 8 images in {output_dir}")


if __name__ == "__main__":
    main()
