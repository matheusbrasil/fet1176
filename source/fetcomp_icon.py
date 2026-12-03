"""Original monochrome FETCOMP artwork for the two MS+ icon frames."""

import math

from PIL import ImageDraw


_GLYPHS = {
    "F": ("11111", "10000", "10000", "11110", "10000", "10000", "10000"),
    "E": ("11111", "10000", "10000", "11110", "10000", "10000", "11111"),
    "T": ("11111", "00100", "00100", "00100", "00100", "00100", "00100"),
    "C": ("01111", "10000", "10000", "10000", "10000", "10000", "01111"),
    "O": ("01110", "10001", "10001", "10001", "10001", "10001", "01110"),
    "M": ("10001", "11011", "10101", "10001", "10001", "10001", "10001"),
    "P": ("11110", "10001", "10001", "11110", "10000", "10000", "10000"),
}


def _bold_wordmark(draw, y, text, width, large):
    """Center the original bitmap letters with heavier stems and open counters."""
    column_widths = (2, 2, 2, 2, 2) if large else (1, 1, 1, 1, 1)
    row_heights = (2, 2, 2, 2, 2, 2, 2) if large else (2, 1, 1, 2, 1, 1, 2)
    tracking = 2
    glyph_width = sum(column_widths) + (0 if large else 1)
    total = len(text) * glyph_width + (len(text) - 1) * tracking
    left = (width - total) // 2
    for char in text:
        top = y
        for row, row_height in zip(_GLYPHS[char], row_heights):
            x = left
            for column, (pixel, column_width) in enumerate(zip(row, column_widths)):
                if pixel == "1":
                    extra_weight = not large and (char != "M" or column in (0, 4))
                    right = x + column_width - 1 + extra_weight
                    draw.rectangle((x, top, right, top + row_height - 1), fill=255)
                x += column_width
            top += row_height
        left += glyph_width + tracking


def _panel(draw, size, border):
    """Keep the rounded outer edge dark and the pixels beyond it light."""
    width, height = size
    draw.rectangle((0, 0, width - 1, height - 1), fill=0)
    draw.rectangle((border, border, width - border - 1, height - border - 1),
                   outline=255)
    for x in range(border):
        for y in range(border - x):
            for px in (x, width - 1 - x):
                for py in (y, height - 1 - y):
                    draw.point((px, py), fill=255)
    for x in (border, width - border - 1):
        for y in (border, height - border - 1):
            draw.point((x, y), fill=0)


def _knob(draw, x, y, radius):
    draw.ellipse((x - radius, y - radius, x + radius, y + radius), fill=255)
    half_slot = 1 if radius == 9 else 0
    draw.rectangle((x - half_slot, y - radius + 2, x + half_slot, y - 1),
                   fill=0)


def _meter(draw, window, radius):
    """Draw a static gain-reduction dial. Keep all marks inside the window."""
    left, top, right, bottom = window
    draw.rectangle(window, outline=255)
    cx = (left + right + 1) // 2
    cy = bottom - 4

    def dial_point(angle, length):
        radians = math.radians(angle)
        return (round(cx + length * math.cos(radians)),
                round(cy + length * math.sin(radians)))

    draw.line([dial_point(angle, radius) for angle in range(210, 331, 3)],
              fill=255, width=2)
    for angle in (210, 240, 270, 300, 330):
        draw.line((dial_point(angle, radius), dial_point(angle, radius - 4)),
                  fill=255)
    draw.line(((cx, cy), dial_point(290, radius - 6)), fill=255, width=2)
    draw.ellipse((cx - 2, cy - 2, cx + 2, cy + 2), fill=255)


def draw_icon(image, manifest):
    """Draw the FETCOMP face on the standard MS+ knob and border geometry."""
    large = image.size == (102, 128)
    if not large and image.size != (72, 97):
        raise ValueError(f"Unexpected FETCOMP icon size: {image.size}")

    draw = ImageDraw.Draw(image)
    _panel(draw, image.size, border=3 if large else 2)
    if large:
        draw.ellipse((46, 7, 55, 16), fill=255)
        for x in (16, 39, 62, 85):
            _knob(draw, x, 33, 9)
        _bold_wordmark(draw, 48, manifest["display"], image.width, large)
        _meter(draw, (10, 70, 91, 103), radius=27)
        draw.ellipse((42, 108, 59, 122), outline=255, width=2)
        draw.ellipse((48, 113, 53, 117), fill=255)
    else:
        draw.ellipse((31, 5, 39, 13), fill=255)
        for x in (11, 27, 43, 59):
            _knob(draw, x, 25, 6)
        _bold_wordmark(draw, 37, manifest["display"], image.width, large)
        _meter(draw, (8, 52, 63, 79), radius=21)
        draw.ellipse((29, 83, 42, 91), outline=255)
        draw.rectangle((34, 86, 37, 88), fill=255)
