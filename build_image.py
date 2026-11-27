import json
from datetime import date
from functools import lru_cache
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont


BASE_DIRECTORY = Path(__file__).resolve().parent
FONT_DIRECTORY = Path("/usr/share/fonts/truetype/dejavu")
CANVAS_SIZE = 1024
OUTER_MARGIN = 16
CARD_GAP = 16
CARD_WIDTH = 488
CARD_HEIGHT = 204
CARD_PADDING = 16
CARD_RIGHT_PADDING = 12
GRID_Y = 192
TEXT_WIDTH = CARD_WIDTH - CARD_PADDING - CARD_RIGHT_PADDING
TITLE = "27 November 2026"
PALETTE = {
    "navy": "#0E2A47",
    "gold": "#E8B84B",
    "ink": "#111827",
    "muted": "#475569",
    "paper": "#F1F5F9",
    "border": "#CBD5E1",
    "white": "#FFFFFF",
    "mist": "#BACDE0",
}
FONT_FILES = {
    "regular": "DejaVuSans.ttf",
    "bold": "DejaVuSans-Bold.ttf",
    "serif": "DejaVuSerif-Bold.ttf",
}
MEASUREMENTS = []
CARD_LAYOUTS = []


@lru_cache(maxsize=None)
def load_font(face, size):
    return ImageFont.truetype(str(FONT_DIRECTORY / FONT_FILES[face]), size)


def contains_rectangle(outer, inner):
    return (
        outer[0] <= inner[0] <= inner[2] <= outer[2]
        and outer[1] <= inner[1] <= inner[3] <= outer[3]
    )


class NewsPage:
    def __init__(self):
        self.image = Image.new("RGB", (CANVAS_SIZE, CANVAS_SIZE), PALETTE["white"])
        self.draw = ImageDraw.Draw(self.image)

    def fits_width(self, text, font, width):
        rectangle = self.draw.textbbox((0, 0), text, font=font, anchor="lt")
        left_edge = min(0, rectangle[0])
        right_edge = max(rectangle[2], self.draw.textlength(text, font=font))
        return right_edge - left_edge <= width

    def wrap(self, text, font, width):
        result = []
        words = []
        for word in text.split(" "):
            candidate = " ".join([*words, word])
            if words and not self.fits_width(candidate, font, width):
                result.append(" ".join(words))
                words = [word]
            else:
                words.append(word)
        if words:
            result.append(" ".join(words))
        assert " ".join(result) == text, ("Text preservation failed", text)
        return result

    def fit(self, text, face, maximum, minimum, width, line_limit):
        for size in range(maximum, minimum - 1, -1):
            font = load_font(face, size)
            lines = self.wrap(text, font, width)
            if len(lines) <= line_limit and all(
                self.fits_width(line, font, width) for line in lines
            ):
                return font, lines
        raise ValueError(f"Complete text cannot fit {line_limit} lines: {text}")

    def text(self, text, position, font, color, bounds, label, anchor="lt",
             card_bounds=None):
        if anchor == "lt":
            bearing = self.draw.textbbox((0, 0), text, font=font, anchor="lt")[0]
            position = (position[0] - min(0, bearing), position[1])
        rectangle = self.draw.textbbox(position, text, font=font, anchor=anchor)
        advance = self.draw.textlength(text, font=font)
        assert contains_rectangle(bounds, rectangle), (label, rectangle, bounds)
        assert advance <= bounds[2] - bounds[0], (label, advance, bounds)
        if anchor == "lt":
            assert position[0] + advance <= bounds[2], (label, position, advance)
        assert contains_rectangle((0, 0, CANVAS_SIZE, CANVAS_SIZE), bounds)
        if card_bounds is not None:
            assert contains_rectangle(card_bounds, bounds), (label, bounds)
        MEASUREMENTS.append({
            "label": label,
            "text": text,
            "position": position,
            "anchor": anchor,
            "font_path": str(font.path),
            "font_size": font.size,
            "bbox": rectangle,
            "bounds": bounds,
            "card_bounds": card_bounds,
            "advance": advance,
        })
        self.draw.text(position, text, font=font, fill=color, anchor=anchor)

    def masthead(self, news):
        self.draw.rectangle((0, 0, 1023, 167), fill=PALETTE["navy"])
        self.draw.rectangle((0, 168, 1023, 171), fill=PALETTE["gold"])
        bounds = (24, 16, 812, 156)
        for text, position, face, size, color, label in (
            (f"WORLD NEWS • {news['day'].upper()}", (36, 30), "bold", 21,
             "gold", "kicker"),
            (TITLE, (36, 66), "serif", 58, "white", "title"),
            ("The day's biggest stories, in one image", (36, 130), "regular",
             23, "mist", "subtitle"),
        ):
            self.text(text, position, load_font(face, size), PALETTE[color],
                      bounds, label)
        badge = (828, 34, 988, 132)
        self.draw.rounded_rectangle(badge, radius=12, outline=PALETTE["gold"],
                                    width=2)
        self.text("NOV", (908, 48), load_font("bold", 21), PALETTE["gold"],
                  badge, "badge month", anchor="mt")
        self.text("27", (908, 74), load_font("serif", 40), PALETTE["white"],
                  badge, "badge day", anchor="mt")

    def story_card(self, story, index):
        left = OUTER_MARGIN + (index % 2) * (CARD_WIDTH + CARD_GAP)
        top = GRID_Y + (index // 2) * (CARD_HEIGHT + CARD_GAP)
        card = (left, top, left + CARD_WIDTH, top + CARD_HEIGHT)
        self.draw.rounded_rectangle(card, radius=14, fill=PALETTE["white"],
                                    outline=PALETTE["border"], width=1)
        self.draw.rounded_rectangle((left, top, left + 8, card[3]), radius=4,
                                    fill=story["color"])
        tag_font = load_font("bold", 17)
        tag_width = int(self.draw.textlength(story["tag"], font=tag_font)) + 22
        chip = (left + CARD_PADDING, top + 16,
                left + CARD_PADDING + tag_width, top + 44)
        self.draw.rounded_rectangle(chip, radius=7, fill=story["color"])
        self.text(story["tag"], (chip[0] + 10, top + 23), tag_font,
                  PALETTE["white"], chip, f"story {index + 1} tag",
                  card_bounds=card)
        layout = {"tag": story["tag"], "bounds": card}
        sections = (
            ("headline", "bold", 25, 17, 2, 60, 30, 116, "ink"),
            ("summary", "regular", 19, 12, 3, 125, 25, 194, "muted"),
        )
        for section, face, maximum, minimum, limit, offset, leading, bottom, color in sections:
            font, lines = self.fit(story[section], face, maximum, minimum,
                                   TEXT_WIDTH, limit)
            bounds = (left + CARD_PADDING, top + offset,
                      card[2] - CARD_RIGHT_PADDING, top + bottom)
            previous_bottom = bounds[1]
            for line_index, text in enumerate(lines):
                position = (bounds[0], bounds[1] + line_index * leading)
                rectangle = self.draw.textbbox(position, text, font=font, anchor="lt")
                assert rectangle[1] >= previous_bottom, (story["tag"], section)
                previous_bottom = rectangle[3]
                self.text(text, position, font, PALETTE[color], bounds,
                          f"story {index + 1} {section}", card_bounds=card)
            layout[section] = {"size": font.size, "lines": lines,
                               "bottom_clearance": card[3] - previous_bottom}
        CARD_LAYOUTS.append(layout)

    def also_today(self, news):
        top = GRID_Y + CARD_HEIGHT * 3 + CARD_GAP * 2 + 16
        self.draw.rounded_rectangle((16, top, 1008, top + 100), radius=14,
                                    fill=PALETTE["paper"])
        bounds = (32, top + 8, 992, top + 96)
        self.text("ALSO TODAY", (32, top + 13), load_font("bold", 19),
                  PALETTE["navy"], bounds, "also heading")
        lines = [f"•  {text}" for text in news["also_today"]]
        for size in range(19, 12, -1):
            font = load_font("regular", size)
            if all(self.fits_width(text, font, bounds[2] - bounds[0]) for text in lines):
                break
        else:
            raise ValueError("The complete also-today lines do not fit")
        for index, text in enumerate(lines):
            self.text(text, (32, top + 36 + index * 20), font, PALETTE["ink"],
                      bounds, f"also story {index + 1}")

    def footer(self, sources):
        text = f"Sources: {' · '.join(sources)}  —  {TITLE}"
        self.text(text, (512, 978), load_font("regular", 17), PALETTE["muted"],
                  (24, 970, 1000, 1008), "footer", anchor="mt")


def build():
    news = json.loads((BASE_DIRECTORY / "news.json").read_text(encoding="utf-8"))
    assert (news["date"], news["day"]) == ("2026-11-27", "Friday")
    assert date.fromisoformat(news["date"]).weekday() == 4
    assert [story["tag"] for story in news["stories"]] == [
        "PAKISTAN", "POLAND", "NEW ZEALAND", "JAPAN", "FRANCE", "UK"
    ]
    assert [story["color"] for story in news["stories"]] == [
        "#15803D", "#1D4ED8", "#0F766E", "#7C3AED", "#B42318", "#B45309"
    ]
    assert len(news["also_today"]) == 3
    assert news["sources"] == ["Reuters", "AP", "AFP", "CNN"]
    MEASUREMENTS.clear()
    CARD_LAYOUTS.clear()
    page = NewsPage()
    page.masthead(news)
    for index, story in enumerate(news["stories"]):
        page.story_card(story, index)
    page.also_today(news)
    page.footer(news["sources"])
    destination = BASE_DIRECTORY / "entry.png"
    page.image.save(destination, format="PNG", optimize=True, compress_level=9)
    size = destination.stat().st_size
    assert page.image.size == (1024, 1024)
    assert size <= 1_048_576, size
    print(f"entry.png: 1024x1024, {size:,} bytes; {len(MEASUREMENTS)} lines checked")
    for layout in CARD_LAYOUTS:
        print(f"{layout['tag']}: headline {layout['headline']['size']}px / "
              f"{len(layout['headline']['lines'])} lines; "
              f"summary {layout['summary']['size']}px / "
              f"{len(layout['summary']['lines'])} lines; "
              f"bottom clearance {layout['summary']['bottom_clearance']}px")
    return destination


if __name__ == "__main__":
    build()
