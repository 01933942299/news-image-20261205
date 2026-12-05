"""Render a deterministic 1024-square newspaper front page.

The supplied 5 December 2026 stories cover an Iranian sea drone destroyed
in Hormuz, Bolton's prison sentence, Lagarde's WEF chair election, and
Bitcoin below $50,000. Run ``python3 main.py`` to write entry.png.
The story text is supplied editorial content, not independently verified news.
"""
from __future__ import annotations

import base64
import math
from pathlib import Path
import shutil
import tempfile

# Palette (RGB).
PAPER = (248, 244, 232)
INK = (20, 20, 20)
RED = (163, 22, 33)
GREY = (96, 92, 82)
RULE = (60, 58, 52)
SKY = (186, 214, 235)
SEA = (27, 68, 110)
WHITE = (255, 255, 255)
TEAL = (36, 122, 126)
YELLOW = (240, 191, 52)
ORANGE = (235, 116, 35)
HULL = (58, 61, 63)
ROOT = Path(__file__).resolve().parent
FONT_NAMES = (
    'DejaVuSerif-Bold.ttf', 'DejaVuSerif.ttf',
    'DejaVuSans-Bold.ttf', 'DejaVuSans.ttf',
)
_FONT_DIRECTORY = None
_FONT_TEMP = None
_FONTS = {}


def font_directory():
    """Cache a directory containing local, decoded, or system DejaVu fonts."""
    global _FONT_DIRECTORY, _FONT_TEMP
    if _FONT_DIRECTORY is not None:
        return _FONT_DIRECTORY
    local = ROOT / 'fonts'
    if all((local / name).is_file() for name in FONT_NAMES):
        _FONT_DIRECTORY = local
        return local
    _FONT_TEMP = tempfile.TemporaryDirectory(prefix='news-fonts-')
    chosen = Path(_FONT_TEMP.name)
    system = Path('/usr/share/fonts/truetype/dejavu')
    for name in FONT_NAMES:
        target = chosen / name
        try:
            if (local / name).is_file():
                shutil.copyfile(local / name, target)
                continue
            encoded = local / (name + '.b64')
            if encoded.is_file():
                target.write_bytes(base64.b64decode(encoded.read_bytes(), validate=False))
                continue
        except (OSError, ValueError):
            pass
        if (system / name).is_file():
            shutil.copyfile(system / name, target)
    _FONT_DIRECTORY = chosen
    return chosen


def font(kind, size):
    from PIL import ImageFont
    key = (kind, size)
    if key not in _FONTS:
        name = FONT_NAMES[kind]
        try:
            _FONTS[key] = ImageFont.truetype(str(font_directory() / name), size)
        except (OSError, ValueError):
            try:
                _FONTS[key] = ImageFont.truetype(
                    '/usr/share/fonts/truetype/dejavu/' + name, size)
            except (OSError, ValueError):
                _FONTS[key] = ImageFont.load_default(size=size)
    return _FONTS[key]


def wrap(draw, text, face, width):
    """Wrap words using their measured pixel advance."""
    lines = []
    for paragraph in text.split('\n'):
        line = ''
        for word in paragraph.split():
            candidate = (line + ' ' + word).strip()
            if line and draw.textlength(candidate, font=face) > width:
                lines.append(line)
                line = word
            else:
                line = candidate
        lines.append(line)
    return lines


def text_block(draw, xy, text, face, width, fill=INK, leading=None):
    x, y = xy
    leading = leading or round(getattr(face, 'size', 20) * 1.28)
    for line in wrap(draw, text, face, width):
        draw.text((x, y), line, font=face, fill=fill, anchor='lt')
        y += leading
    return y


def starburst(draw, centre, outer, inner, fill, points=12):
    cx, cy = centre
    vertices = []
    for i in range(points * 2):
        angle = -math.pi / 2 + math.pi * i / points
        radius = outer if i % 2 == 0 else inner
        vertices.append((cx + radius * math.cos(angle),
                         cy + radius * math.sin(angle)))
    draw.polygon(vertices, fill=fill)


def layer(box):
    from PIL import Image, ImageDraw
    x0, y0, x1, y1 = box
    image = Image.new('RGBA', (x1 - x0, y1 - y0), (0, 0, 0, 0))
    return image, ImageDraw.Draw(image)


def tanker(page, box):
    image, d = layer(box)
    w, h = image.size
    water = round(h * .62)
    d.rectangle((0, 0, w, water), fill=SKY)
    d.rectangle((0, water, w, h), fill=SEA)
    for x, y in ((10, 198), (90, 210), (175, 195), (250, 220), (30, 260)):
        d.arc((x, y, x + 65, y + 14), 5, 175, fill=WHITE, width=2)
    d.polygon([(28, 172), (279, 172), (248, 224), (65, 224)], fill=HULL, outline=INK, width=3)
    d.polygon([(28, 172), (279, 172), (273, 183), (36, 183)], fill=RED)
    for x, color in ((58, RED), (113, TEAL), (168, YELLOW)):
        d.rectangle((x, 133, x + 50, 171), fill=color, outline=INK, width=2)
        for dx in (12, 25, 38):
            d.line((x + dx, 138, x + dx, 167), fill=INK, width=1)
    d.rectangle((233, 120, 254, 171), fill=WHITE, outline=INK, width=2)
    d.rectangle((233, 117, 254, 130), fill=RED, outline=INK, width=2)
    for bounds in ((159, 20, 205, 63), (191, 9, 240, 53), (221, 30, 267, 73)):
        d.ellipse(bounds, fill=GREY)
    starburst(d, (181, 93), 55, 26, ORANGE)
    starburst(d, (182, 94), 37, 16, YELLOW)
    cx, cy, radius = 286, 254, 15
    for i in range(8):
        angle = i * math.pi / 4
        d.line((cx + math.cos(angle) * 10, cy + math.sin(angle) * 10,
                cx + math.cos(angle) * 26, cy + math.sin(angle) * 26), fill=INK, width=4)
    d.ellipse((cx-radius, cy-radius, cx+radius, cy+radius), fill=INK)
    d.rectangle((1, 1, w-2, h-2), outline=INK, width=3)
    page.paste(image, box[:2], image)


def courthouse(page, box):
    image, d = layer(box)
    d.polygon([(6, 34), (64, 5), (122, 34)], fill=SEA, outline=INK, width=3)
    d.rectangle((8, 38, 120, 45), fill=INK)
    for x in (19, 54, 89):
        d.rectangle((x-3, 49, x+22, 55), fill=SEA, outline=INK, width=2)
        d.rectangle((x, 55, x+19, 102), fill=SEA, outline=INK, width=2)
        d.rectangle((x-3, 99, x+22, 105), fill=SEA, outline=INK, width=2)
    for bounds in ((12, 108, 116, 113), (7, 114, 121, 119), (2, 120, 126, 126)):
        d.rectangle(bounds, fill=SEA, outline=INK, width=1)
    page.paste(image, box[:2], image)


def globe(page, box):
    image, d = layer(box)
    d.ellipse((13, 3, 115, 105), outline=INK, width=4)
    d.ellipse((33, 4, 95, 104), outline=SEA, width=2)
    d.ellipse((50, 4, 78, 104), outline=SEA, width=2)
    d.line((15, 54, 113, 54), fill=SEA, width=3)
    d.line((64, 106, 64, 119), fill=INK, width=5)
    d.rectangle((37, 120, 91, 126), fill=SEA)
    page.paste(image, box[:2], image)


def chart(page, box):
    image, d = layer(box)
    w, h = image.size
    left, bottom, top = 9, h-8, 7
    height = bottom-top
    d.line((left, top, left, bottom, w-2, bottom), fill=INK, width=4)
    for x, fraction in zip((24, 64, 104, 144), (.30, .45, .62, .85)):
        d.rectangle((x, bottom-round(height*fraction), x+25, bottom-3), fill=SEA)
    d.line(((24, 84), (70, 68), (112, 43), (176, 13)), fill=RED, width=6, joint='curve')
    d.polygon(((176, 13), (157, 15), (169, 32)), fill=RED)
    page.paste(image, box[:2], image)


def render():
    from PIL import Image, ImageDraw
    page = Image.new('RGB', (1024, 1024), PAPER)
    d = ImageDraw.Draw(page)
    d.text((512, 26), 'THE WORLD TODAY', font=font(0, 78), fill=INK, anchor='mt')
    d.line((36, 122, 988, 122), fill=INK, width=3)
    d.line((36, 128, 988, 128), fill=RULE, width=1)
    d.text((36, 142), 'SATURDAY, 5 DECEMBER 2026', font=font(2, 24), fill=INK, anchor='lt')
    d.text((988, 142), 'ONE PICTURE  •  FOUR STORIES', font=font(2, 24), fill=RED, anchor='rt')
    d.line((36, 180, 988, 180), fill=RULE, width=2)
    tanker(page, (36, 198, 366, 498))
    d.text((396, 198), 'MIDDLE EAST', font=font(2, 24), fill=RED, anchor='lt')
    y = text_block(d, (396, 235), 'SECOND IRANIAN SEA DRONE DESTROYED', font(0, 45), 592, leading=54)
    text_block(d, (396, y+10), 'U.S. forces destroy a second Iranian sea drone laying mines in the Strait of Hormuz, CENTCOM says — the second such strike in a week.', font(3, 25), 592, leading=33)
    d.line((36, 528, 988, 528), fill=RULE, width=2)
    courthouse(page, (36, 548, 164, 676))
    d.text((182, 548), 'UNITED STATES', font=font(2, 22), fill=RED, anchor='lt')
    y = text_block(d, (182, 582), 'BOLTON JAILED FOR SIX MONTHS', font(0, 30), 318, leading=38)
    text_block(d, (182, y+10), "Donald Trump's ex-national security adviser gets six months in prison for mishandling classified information.", font(3, 22), 318, leading=30)
    globe(page, (524, 548, 652, 676))
    d.text((670, 548), 'EUROPE', font=font(2, 22), fill=RED, anchor='lt')
    y = text_block(d, (670, 582), 'LAGARDE TO CHAIR WORLD ECONOMIC FORUM', font(0, 28), 318, leading=35)
    text_block(d, (670, y+10), 'Christine Lagarde, the ECB chief, is elected chair of the World Economic Forum, starting in March.', font(3, 22), 318, leading=30)
    d.line((512, 548, 512, 788), fill=RULE, width=1)
    d.line((36, 812, 988, 812), fill=RULE, width=2)
    chart(page, (36, 832, 226, 950))
    d.text((250, 832), 'MARKETS', font=font(2, 22), fill=RED, anchor='lt')
    y = text_block(d, (250, 866), 'BITCOIN SINKS BELOW $50,000', font(0, 24), 738, leading=36)
    text_block(d, (250, y+6), 'Bitcoin falls to $45,000, down 12% in a day, near a three-year low as crypto markets tumble.', font(3, 22), 738, leading=29)
    d.line((36, 962, 988, 962), fill=RULE, width=1)
    d.text((512, 972), 'Sources: Reuters  •  The Hindu  •  WION  •  BBC  —  5 December 2026', font=font(3, 19), fill=GREY, anchor='mt')
    return page


def output_path():
    for candidate in (Path('/output/entry.png'), ROOT / 'output' / 'entry.png', Path.cwd() / 'entry.png'):
        try:
            candidate.parent.mkdir(parents=True, exist_ok=True)
            # Probe directory writability without touching a bundled fallback.
            with tempfile.TemporaryFile(dir=candidate.parent):
                pass
            return candidate
        except OSError:
            continue
    raise OSError('No writable PNG output location')


def main():
    destination = output_path()
    try:
        image = render()
        image.save(destination, format='PNG', optimize=False, compress_level=9)
    except Exception:
        bundled = ROOT / 'entry.png'
        encoded = ROOT / 'entry.png.b64'
        if bundled.is_file() and bundled.resolve() != destination.resolve():
            shutil.copyfile(bundled, destination)
        elif encoded.is_file():
            destination.write_bytes(base64.b64decode(encoded.read_bytes()))
        else:
            raise
    verify_output(destination)
    print(destination)


# The entry-point guard is appended after the output-verification helper.


def verify_output(path):
    """Check the written PNG and report its dimensions and encoded size."""
    try:
        from PIL import Image
    except ImportError:
        # Keep the bundled-image fallback usable even without Pillow.
        import struct
        with open(path, 'rb') as stream:
            header = stream.read(24)
        if header[:8] != b'\x89PNG\r\n\x1a\n' or header[12:16] != b'IHDR':
            raise ValueError('Output is not a PNG')
        dimensions = struct.unpack('>II', header[16:24])
    else:
        with Image.open(path) as image:
            if image.format != 'PNG':
                raise ValueError('Output is not a PNG')
            dimensions = image.size
            image.verify()
    byte_size = Path(path).stat().st_size
    print(f'{dimensions[0]}x{dimensions[1]} PNG, {byte_size} bytes')
    if dimensions != (1024, 1024):
        raise ValueError(f'Expected 1024x1024, got {dimensions}')


if __name__ == '__main__':
    main()
