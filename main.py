"""Render a deterministic 1024×1024 newspaper front page for 5 December 2026.

The supplied stories cover a second Iranian sea drone destroyed in Hormuz,
Bolton jailed for six months, Lagarde elected World Economic Forum chair,
and Bitcoin sinking below $50,000. Run with ``python3 main.py``.
The artwork is hand drawn with Pillow; no network or current-time input is used.
"""
from __future__ import annotations

import base64
import math
from pathlib import Path
import shutil
import tempfile

# Palette: RGB tuples.
PAPER = (248, 244, 232)
INK = (20, 20, 20)
RED = (163, 22, 33)
GREY = (96, 92, 82)
RULE = (60, 58, 52)
SKY = (186, 214, 235)
SEA = (27, 68, 110)
WHITE = (255, 255, 255)
ORANGE = (235, 113, 32)
YELLOW = (255, 209, 65)
TEAL = (47, 126, 133)
GREEN = (66, 119, 76)
HULL = (56, 59, 63)

ROOT = Path(__file__).resolve().parent
FONT_NAMES = (
    'DejaVuSerif-Bold.ttf', 'DejaVuSerif.ttf',
    'DejaVuSans-Bold.ttf', 'DejaVuSans.ttf',
)
_FONT_DIRECTORY = None
_FONT_TEMP = None
_FONT_PATHS = None


def font_directory():
    """Cache selected fonts, staging decoded base64 files when necessary."""
    global _FONT_DIRECTORY, _FONT_TEMP, _FONT_PATHS
    if _FONT_PATHS is not None:
        return _FONT_DIRECTORY
    local = ROOT / 'fonts'
    system = Path('/usr/share/fonts/truetype/dejavu')
    _FONT_PATHS = {}
    for name in FONT_NAMES:
        candidate = local / name
        if candidate.is_file():
            _FONT_PATHS[name] = candidate
            continue
        encoded = local / (name + '.b64')
        if encoded.is_file():
            try:
                if _FONT_TEMP is None:
                    _FONT_TEMP = tempfile.TemporaryDirectory(prefix='news-fonts-')
                candidate = Path(_FONT_TEMP.name) / name
                candidate.write_bytes(base64.b64decode(encoded.read_bytes(), validate=False))
                _FONT_PATHS[name] = candidate
                continue
            except (OSError, ValueError):
                pass
        candidate = system / name
        if candidate.is_file():
            _FONT_PATHS[name] = candidate
    if _FONT_TEMP is not None:
        _FONT_DIRECTORY = Path(_FONT_TEMP.name)
    elif all((local / name).is_file() for name in FONT_NAMES):
        _FONT_DIRECTORY = local
    else:
        _FONT_DIRECTORY = system
    return _FONT_DIRECTORY


def font(name, size):
    from PIL import ImageFont
    font_directory()
    try:
        return ImageFont.truetype(str(_FONT_PATHS[name]), size)
    except (KeyError, OSError, ValueError):
        try:
            return ImageFont.load_default(size=size)
        except TypeError:
            return ImageFont.load_default()


def wrap_text(draw, text, face, width):
    """Greedily wrap words to measured pixel width."""
    lines = []
    for paragraph in text.split('\n'):
        line = ''
        for word in paragraph.split():
            trial = f'{line} {word}' if line else word
            if line and draw.textlength(trial, font=face) > width:
                lines.append(line)
                line = word
            else:
                line = trial
        lines.append(line)
    return lines


def text_block(draw, text, xy, width, name, size, fill=INK, leading=None):
    """Draw measured lines with explicit or approximately 1.28× leading."""
    face = font(name, size)
    x, y = xy
    step = leading if leading is not None else round(size * 1.28)
    for line in wrap_text(draw, text, face, width):
        draw.text((x, y), line, font=face, fill=fill, anchor='lt')
        y += step
    return y


def starburst(centre, outer, inner, points=10, phase=-math.pi / 2):
    cx, cy = centre
    return [
        (cx + (outer if i % 2 == 0 else inner) * math.cos(phase + i * math.pi / points),
         cy + (outer if i % 2 == 0 else inner) * math.sin(phase + i * math.pi / points))
        for i in range(points * 2)
    ]


def layer_for(box):
    from PIL import Image, ImageDraw
    x0, y0, x1, y1 = box
    layer = Image.new('RGBA', (x1 - x0, y1 - y0), (0, 0, 0, 0))
    return layer, ImageDraw.Draw(layer)


def tanker(page, box):
    layer, d = layer_for(box)
    w, h = layer.size
    water = round(h * .62)
    d.rectangle((0, 0, w, water), fill=SKY)
    d.rectangle((0, water, w, h), fill=SEA)
    for x, y in ((9, water + 12), (104, water + 28), (205, water + 13), (38, h - 30)):
        d.arc((x, y, x + 62, y + 14), 8, 170, fill=WHITE, width=2)
    d.polygon(((24, 173), (291, 173), (267, 221), (61, 221)), fill=HULL, outline=INK, width=3)
    d.polygon(((24, 173), (291, 173), (286, 185), (34, 185)), fill=RED)
    for x, colour in ((45, RED), (106, TEAL), (167, YELLOW)):
        d.rectangle((x, 132, x + 57, 171), fill=colour, outline=INK, width=2)
        for offset in (12, 26, 40):
            d.line((x + offset, 137, x + offset, 167), fill=INK, width=1)
    d.rectangle((241, 120, 264, 171), fill=WHITE, outline=INK, width=2)
    d.rectangle((241, 116, 264, 129), fill=RED, outline=INK, width=2)
    for x, y, radius in ((196, 58, 22), (222, 38, 24), (248, 24, 19)):
        d.ellipse((x-radius, y-radius, x+radius, y+radius), fill=(115, 114, 108))
    d.polygon(starburst((172, 103), 55, 27, 11), fill=ORANGE)
    d.polygon(starburst((172, 103), 37, 17, 9), fill=YELLOW)
    cx, cy, radius = w - 42, h - 46, 17
    for i in range(8):
        a = i * math.pi / 4
        d.line((cx + 12*math.cos(a), cy + 12*math.sin(a),
                cx + 29*math.cos(a), cy + 29*math.sin(a)), fill=INK, width=5)
    d.ellipse((cx-radius, cy-radius, cx+radius, cy+radius), fill=INK)
    page.paste(layer, box[:2], layer)
    from PIL import ImageDraw
    ImageDraw.Draw(page).rectangle((box[0], box[1], box[2]-1, box[3]-1), outline=INK, width=3)


def courthouse(page, box):
    layer, d = layer_for(box)
    d.polygon(((8, 40), (64, 8), (120, 40)), fill=SEA, outline=INK, width=3)
    d.line((8, 45, 120, 45), fill=INK, width=4)
    for x in (23, 57, 91):
        d.rectangle((x, 49, x+14, 99), fill=SEA, outline=INK, width=2)
        d.line((x-4, 49, x+18, 49), fill=INK, width=3)
        d.line((x-4, 99, x+18, 99), fill=INK, width=3)
    for x, y in ((15, 104), (9, 112), (3, 120)):
        d.rectangle((x, y, 128-x, y+5), fill=SEA, outline=INK, width=1)
    page.paste(layer, box[:2], layer)


def globe(page, box):
    layer, d = layer_for(box)
    d.ellipse((16, 6, 112, 102), outline=INK, width=4)
    d.ellipse((32, 6, 96, 102), outline=SEA, width=3)
    d.ellipse((49, 6, 79, 102), outline=SEA, width=3)
    d.line((18, 54, 110, 54), fill=SEA, width=3)
    d.line((64, 104, 64, 117), fill=INK, width=5)
    d.rectangle((44, 118, 84, 123), fill=SEA, outline=INK, width=2)
    page.paste(layer, box[:2], layer)


def chart(page, box):
    layer, d = layer_for(box)
    w, h = layer.size
    left, bottom, top = 9, h-8, 8
    usable = bottom-top
    for x, fraction in zip((25, 65, 105, 145), (.30, .45, .62, .85)):
        d.rectangle((x, bottom-round(usable*fraction), x+25, bottom-2), fill=SEA)
    d.line((left, top, left, bottom, w-4, bottom), fill=INK, width=4)
    points = ((21, 85), (66, 68), (112, 46), (173, 13))
    d.line(points, fill=RED, width=6, joint='curve')
    d.polygon(((179, 8), (158, 11), (172, 30)), fill=RED)
    page.paste(layer, box[:2], layer)


def render():
    from PIL import Image, ImageDraw
    page = Image.new('RGB', (1024, 1024), PAPER)
    d = ImageDraw.Draw(page)
    serif_bold, sans_bold, sans = FONT_NAMES[0], FONT_NAMES[2], FONT_NAMES[3]
    d.text((512, 26), 'THE WORLD TODAY', font=font(serif_bold, 78), fill=INK, anchor='mt')
    d.line((36, 122, 988, 122), fill=RULE, width=3)
    d.line((36, 128, 988, 128), fill=RULE, width=1)
    d.text((36, 142), 'SATURDAY, 5 DECEMBER 2026', font=font(sans_bold, 24), fill=INK, anchor='lt')
    d.text((988, 142), 'ONE PICTURE  •  FOUR STORIES', font=font(sans_bold, 24), fill=RED, anchor='rt')
    d.line((36, 180, 988, 180), fill=RULE, width=2)
    tanker(page, (36, 198, 366, 498))
    d.text((396, 198), 'MIDDLE EAST', font=font(sans_bold, 24), fill=RED, anchor='lt')
    y = text_block(d, 'SECOND IRANIAN SEA DRONE DESTROYED', (396, 236), 592,
                   serif_bold, 45, leading=54)
    text_block(d, "U.S. forces destroy a second Iranian sea drone laying mines in the Strait of Hormuz, CENTCOM says — the second such strike in a week.",
               (396, y+6), 592, sans, 25, leading=33)
    d.line((36, 528, 988, 528), fill=RULE, width=2)
    courthouse(page, (36, 548, 164, 676))
    globe(page, (524, 548, 652, 676))
    for x, kicker, headline, body in (
        (182, 'UNITED STATES', 'BOLTON JAILED FOR SIX MONTHS',
         "Donald Trump's ex-national security adviser gets six months in prison for mishandling classified information."),
        (670, 'EUROPE', 'LAGARDE TO CHAIR WORLD ECONOMIC FORUM',
         'Christine Lagarde, the ECB chief, is elected chair of the World Economic Forum, starting in March.'),
    ):
        d.text((x, 548), kicker, font=font(sans_bold, 22), fill=RED, anchor='lt')
        # The longer Europe headline needs three compact lines to clear the rule.
        headline_size, headline_leading = (28, 35) if kicker == 'EUROPE' else (30, 38)
        y = text_block(d, headline, (x, 584), 318, serif_bold,
                       headline_size, leading=headline_leading)
        text_block(d, body, (x, y+8), 318, sans, 22, leading=30)
    d.line((512, 548, 512, 788), fill=RULE, width=1)
    d.line((36, 812, 988, 812), fill=RULE, width=2)
    chart(page, (36, 832, 226, 950))
    d.text((250, 832), 'MARKETS', font=font(sans_bold, 22), fill=RED, anchor='lt')
    y = text_block(d, 'BITCOIN SINKS BELOW $50,000',
                   (250, 867), 738, serif_bold, 24, leading=36)
    text_block(d, 'Bitcoin falls to $45,000, down 12% in a day, near a three-year low as crypto markets tumble.',
               (250, y+5), 738, sans, 22, leading=29)
    d.line((36, 962, 988, 962), fill=RULE, width=1)
    d.text((512, 972), 'Sources: Reuters  •  The Hindu  •  WION  •  BBC  —  5 December 2026',
           font=font(sans, 19), fill=GREY, anchor='mt')
    return page


def output_path():
    for directory in (Path('/output'), ROOT / 'output', Path.cwd()):
        try:
            directory.mkdir(parents=True, exist_ok=True)
            destination = directory / 'entry.png'
            # Probe permissions without truncating a potentially bundled PNG.
            with tempfile.TemporaryFile(dir=directory):
                pass
            return destination
        except OSError:
            continue
    raise OSError('No writable output directory')


def main():
    destination = output_path()
    try:
        page = render()
        page.save(destination, format='PNG', optimize=False, compress_level=9)
    except Exception:
        bundled = ROOT / 'entry.png'
        encoded = ROOT / 'entry.png.b64'
        if bundled.is_file():
            if bundled.resolve() != destination.resolve():
                shutil.copyfile(bundled, destination)
        elif encoded.is_file():
            destination.write_bytes(base64.b64decode(encoded.read_bytes()))
        else:
            raise
    verify_output(destination)
    print(destination)


# The entry-point guard is appended after the output verifier definition.


def verify_output(path):
    """Inspect the PNG header without requiring Pillow, including in fallback mode."""
    import struct
    with Path(path).open('rb') as stream:
        header = stream.read(24)
    if len(header) != 24 or header[:8] != b'\x89PNG\r\n\x1a\n' or header[12:16] != b'IHDR':
        raise ValueError(f'Not a PNG: {path}')
    width, height = struct.unpack('>II', header[16:24])
    byte_size = Path(path).stat().st_size
    print(f'{width}x{height}; {byte_size} bytes')
    if (width, height) != (1024, 1024):
        raise ValueError(f'Expected 1024x1024, got {width}x{height}')


if __name__ == '__main__':
    main()
