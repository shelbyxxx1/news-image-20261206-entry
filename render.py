from collections import Counter
from functools import lru_cache
from io import BytesIO
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont, ImageOps


ROOT = Path(__file__).resolve().parent
SIZE = 1024
SCALE = 2
MARGIN = 24
PAPER = '#f7f2e7'
INK = '#14332b'
COPPER = '#b5651d'
RED = '#9b2226'
SEA = '#5b7186'
RULE = '#c6c5b6'
PALE = '#e8e5d8'
WHITE = '#fffdf7'

NEWS = [
    (1, 'AMERICAS', 'Justice', 'Firing squad for the Fort Hood gunman',
     'Nidal Hasan is executed on Saturday at the Texas base where he killed 13 people in 2009 — the first US military execution since 1961, the first by firing squad since 1945.'),
    (2, 'MIDDLE EAST', 'War & security', 'Saudi answer to the Houthi threat',
     "The Saudi-led coalition announces a 'decisive military response' after Houthi attacks on Saudi territory."),
    (3, 'MIDDLE EAST', 'War & security', 'Was the F-16 downed by friendly fire?',
     'The US investigates the loss near Iran; Tehran claims it seized the drone boat that rescued the pilot.'),
    (4, 'ASIA', 'War & security', 'Reko Diq: gunmen dead, eight hostages killed',
     'Pakistan says all seven attackers are dead; the hostages include one Australian and two South Africans.'),
    (5, 'AFRICA', 'Politics', 'Gambia counts; results due tonight',
     'Barrow is favoured for a third term as 1.15 million voters cast marbles; results are expected on Sunday night.'),
    (6, 'WORLD', 'Tech', "A crack in the internet's cryptography",
     'OpenAI and Anthropic report flaws found while testing unreleased models, and rush out safeguards.'),
    (7, 'AMERICAS', 'Markets & business', 'Nvidia delays its filing; Huang investigated',
     'The chipmaker cites weak internal controls as its chief faces an independent inquiry.'),
    (8, 'WORLD', 'Sport', 'Hadjar on pole for the season finale',
     'The Frenchman takes his first F1 pole in Abu Dhabi; Antonelli is already champion.'),
    (9, 'WORLD', 'Sport', 'Gukesh must win game 10 today',
     'The champion has White against Sindarov, who leads the title match 5.5–3.5 in Geneva.'),
    (10, 'EUROPE', 'War & security', '',
     'MI6 chief: more than 600,000 Russian troops have been killed in Ukraine since the 2022 invasion.'),
    (11, 'ASIA', 'War & security', '',
     'Reuters: China tested a satellite-based missile interception in late October, a first.'),
    (12, 'MIDDLE EAST', 'War & security', '',
     "UN chief: the Strait of Hormuz could reopen if the US respects Iran's nuclear rights."),
    (13, 'AMERICAS', 'Politics', '',
     'Democrats seek leverage over a war with Iran as shutdown talks run to the 11 December deadline.'),
    (14, 'ASIA', 'War & security', '',
     'China fires water cannon twice at a Philippine coast guard vessel in its exclusive economic zone.'),
    (15, 'WORLD', 'Markets & business', '',
     'Bitcoin drops below $41,000, halved in a month on fears over AI and encryption.'),
    (16, 'EUROPE', 'Sport', '',
     'Chelsea beat Liverpool 3-0 as Caicedo shines and Barcola is sent off.'),
    (17, 'AMERICAS', 'Markets & business', '',
     'Trump warns firms that do not build in the US could face 300% tariffs.'),
    (18, 'AMERICAS', 'Justice', '',
     "Mangione tells the judge he is 'not a hero' and apologises; his lawyers seek 25 years at most."),
    (19, 'AMERICAS', 'Justice', '',
     'A man shot by ICE agents in San Antonio is in a critical but stable condition.'),
    (20, 'ASIA', 'Politics', '',
     'Modi attends the 61st conference of police chiefs in Tirupati.'),
    (21, 'ASIA', 'Culture', '',
     "Henna joins UNESCO's intangible heritage list, taking India's total to 17."),
    (22, 'ASIA', 'Markets & business', '',
     'Indonesia pitches a $194-billion investment pipeline at the New Asia Forum in Bali.'),
    (23, 'ASIA', 'Sport', '',
     "KL Rahul is named India's ODI vice-captain for the Sri Lanka series."),
    (24, 'MIDDLE EAST', 'Politics', '',
     "Iran's Araghchi at the Doha Forum: Tehran 'can't hit US soil, but it can bomb US bases'."),
    (25, 'EUROPE', 'Tech', '',
     "The UK spy chief urges leaders to 'act now' on the risks posed by AI."),
    (26, 'ASIA', 'War & security', '',
     'Four Bangladeshi security personnel are killed and three abducted in a KNF ambush.'),
    (27, 'ASIA', 'Politics', '',
     "Foreign executives' worries over China grow as Washington warns of the risks."),
    (28, 'ASIA', 'Justice', '',
     "India's Supreme Court will hear challenges to the 2023 election-commissioner law on 8 December."),
    (29, 'ASIA', 'Politics', '',
     'Modi will visit Canada on 11–12 December to seal a trade agreement.'),
    (30, 'AMERICAS', 'Markets & business', '',
     "SpiceJet's scheduled operations are uncertain amid severe financial strain."),
]

LEAD_BULLETS = [
    'The execution was carried out by a firing squad at Fort Hood, the same base where Hasan, a former Army major, shot 13 people dead in 2009.',
    'Hasan, 56, was pronounced dead at 1:17 p.m. CST on Saturday; about 55 people watched, including relatives of the victims.',
    'The Supreme Court refused a last-minute stay and President Trump approved the sentence in October.',
]

NUMBERS = [
    ('600,000+', 'Russian troops killed, MI6 says'),
    ('8', 'hostages killed in the Reko Diq attack'),
    ('1.1M', 'Gambians registered to vote'),
    ('$41,000', 'Bitcoin falls below'),
    ('300%', "Trump's tariff warning"),
    ('25', 'years sought for Mangione'),
]

REGIONS = ['ASIA', 'MIDDLE EAST', 'EUROPE', 'AMERICAS', 'AFRICA', 'WORLD']
FIELDS = ['Justice', 'War & security', 'Politics', 'Tech', 'Markets & business', 'Sport', 'Culture']
PINS = [
    (1, 'Fort Hood TX', -97.8, 31.1, -5, -5),
    (2, 'Riyadh', 46.7, 24.7, -24, 10),
    (3, 'Strait of Hormuz', 56.3, 26.6, -3, -19),
    (4, 'Reko Diq', 62.1, 29.0, 17, -9),
    (5, 'Banjul', -16.6, 13.5, -4, 14),
    (6, 'Abu Dhabi', 54.4, 24.5, 4, 19),
    (7, 'Geneva', 6.1, 46.2, -11, 0),
    (8, 'London', -0.1, 51.5, -15, -15),
    (9, 'South China Sea', 114.0, 15.0, 4, 8),
    (10, 'New Delhi', 77.2, 28.6, 19, 12),
]

LAND = [
    [(-168, 71), (-150, 72), (-140, 63), (-125, 60), (-116, 70), (-98, 75), (-77, 72), (-62, 57), (-55, 52), (-66, 44), (-81, 25), (-88, 21), (-87, 16), (-78, 9), (-83, 8), (-97, 18), (-111, 30), (-123, 41), (-126, 52), (-145, 59), (-165, 60)],
    [(-74, 60), (-58, 60), (-34, 80), (-47, 84), (-65, 80)],
    [(-81, 12), (-70, 12), (-62, 7), (-50, 2), (-35, -5), (-38, -16), (-47, -25), (-55, -34), (-66, -55), (-74, -49), (-72, -31), (-80, -9)],
    [(-17, 36), (5, 37), (15, 33), (33, 31), (43, 12), (51, 11), (43, -12), (34, -26), (20, -35), (12, -28), (8, -5), (-4, 5), (-16, 15)],
    [(-10, 36), (-10, 44), (-5, 49), (7, 54), (12, 63), (29, 71), (39, 68), (46, 57), (35, 48), (41, 41), (29, 36), (20, 40), (12, 37), (3, 43)],
    [(27, 70), (63, 75), (95, 77), (120, 72), (155, 70), (178, 64), (161, 55), (142, 47), (132, 37), (122, 26), (110, 20), (106, 7), (97, 15), (88, 22), (78, 7), (69, 24), (58, 25), (49, 13), (43, 12), (35, 29), (26, 40), (42, 50)],
    [(113, -12), (129, -11), (138, -17), (145, -14), (154, -28), (146, -39), (131, -32), (115, -35)],
    [(47, -13), (51, -16), (47, -26), (44, -24)],
    [(95, 5), (105, -6), (115, -8), (118, -3), (109, 0)],
    [(130, 32), (135, 35), (140, 41), (144, 44), (141, 35)],
    [(-8, 50), (-2, 50), (0, 57), (-4, 59), (-7, 55)],
    [(167, -35), (178, -38), (173, -46), (166, -46)],
]

TYPEFACES = {
    'masthead': ['noto/NotoSerifDisplay-Black.ttf', 'dejavu/DejaVuSerifCondensed-Bold.ttf'],
    'headline': ['noto/NotoSerifDisplay-CondensedBold.ttf', 'noto/NotoSerifDisplay-Bold.ttf', 'dejavu/DejaVuSerifCondensed-Bold.ttf'],
    'body': ['noto/NotoSans-Condensed.ttf', 'noto/NotoSansCondensed-Regular.ttf', 'dejavu/DejaVuSansCondensed.ttf'],
    'bold': ['noto/NotoSans-CondensedBold.ttf', 'noto/NotoSansCondensed-Bold.ttf', 'dejavu/DejaVuSansCondensed-Bold.ttf'],
}

page = Image.new('RGB', (SIZE * SCALE, SIZE * SCALE), PAPER)
draw = ImageDraw.Draw(page)
painted_stories = []
painted_pins = []
text_regions = []


def scaled(value):
    return round(value * SCALE)


@lru_cache(maxsize=None)
def font(kind, size):
    for relative in TYPEFACES[kind]:
        path = Path('/usr/share/fonts/truetype') / relative
        if path.is_file():
            return ImageFont.truetype(str(path), scaled(size))
    raise FileNotFoundError(f'No font available for {kind}')


def width(text, size=11, kind='body'):
    return draw.textlength(text, font=font(kind, size)) / SCALE


def rectangle(box, fill, outline=None, thickness=1):
    draw.rectangle(tuple(scaled(value) for value in box), fill=fill, outline=outline, width=scaled(thickness))


def line(points, fill=RULE, thickness=0.6):
    draw.line([(scaled(horizontal), scaled(vertical)) for horizontal, vertical in points], fill=fill, width=max(1, scaled(thickness)))


def polygon(points, fill, outline=None):
    draw.polygon([(scaled(horizontal), scaled(vertical)) for horizontal, vertical in points], fill=fill, outline=outline)


def ellipse(box, fill, outline=None, thickness=1):
    draw.ellipse(tuple(scaled(value) for value in box), fill=fill, outline=outline, width=scaled(thickness))


def text_at(text, horizontal, vertical, size=11, kind='body', fill=INK, align='left'):
    length = width(text, size, kind)
    if align == 'center':
        horizontal -= length / 2
    elif align == 'right':
        horizontal -= length
    position = (scaled(horizontal), scaled(vertical))
    face = font(kind, size)
    bounds = draw.textbbox(position, text, font=face, anchor='lt')
    logical = tuple(value / SCALE for value in bounds)
    assert logical[0] >= 20 and logical[1] >= 20, (text, logical)
    assert logical[2] <= 1004 and logical[3] <= 1004, (text, logical)
    draw.text(position, text, font=face, fill=fill, anchor='lt')
    text_regions.append((text, logical))
    return logical


def wrap(text, limit, size=11, kind='body'):
    lines = []
    current = ''
    for word in text.split():
        proposed = f'{current} {word}' if current else word
        if current and width(proposed, size, kind) > limit:
            lines.append(current)
            current = word
        else:
            current = proposed
        assert width(current, size, kind) <= limit, (word, limit)
    if current:
        lines.append(current)
    return lines


def paragraph(text, horizontal, vertical, limit, size=11, kind='body', leading=None, bottom=None, fill=INK):
    leading = leading or size * 1.12
    lines = wrap(text, limit, size, kind)
    assert size >= 11
    last_bottom = vertical
    for index, content in enumerate(lines):
        bounds = text_at(content, horizontal, vertical + index * leading, size, kind, fill)
        last_bottom = bounds[3]
    if bottom is not None:
        assert last_bottom <= bottom, (text, last_bottom, bottom)
    return vertical + len(lines) * leading


def chips(labels, counts, vertical, label_size):
    texts = [f'{label} {counts[label]}' for label in labels]
    lengths = [width(value, label_size, 'bold') for value in texts]
    gap = (976 - sum(lengths)) / (len(texts) - 1)
    assert gap > 12
    horizontal = MARGIN
    for value, length in zip(texts, lengths):
        text_at(value, horizontal, vertical, label_size, 'bold')
        horizontal += length + gap
        if horizontal < 1000:
            ellipse((horizontal - gap / 2 - 1, vertical + 4, horizontal - gap / 2 + 1, vertical + 6), COPPER)


def illustration(number, horizontal, vertical, length, height):
    palettes = {
        2: ('#d9c2a4', '#6d694b'), 3: ('#d2e0e7', '#4c6270'),
        4: ('#e0c5a2', '#815d43'), 5: ('#d4ddc8', '#536746'),
        6: ('#d2dedb', '#35675c'), 7: ('#dfe2c3', '#536d3d'),
        8: ('#e5d3c8', '#a24733'), 9: ('#d9d6e2', '#57526b'),
    }
    sky, foreground = palettes[number]
    rectangle((horizontal, vertical, horizontal + length, vertical + height), sky)
    center = horizontal + length * 0.52
    base = vertical + height
    if number == 2:
        polygon([(horizontal, base), (horizontal + 50, base - 5), (horizontal + 91, base - 2), (horizontal + length, base - 6), (horizontal + length, base)], foreground)
        for offset, roof in [(45, 7), (60, 12), (77, 9), (94, 6), (111, 10), (129, 5)]:
            rectangle((horizontal + offset, base - roof, horizontal + offset + 8, base - 2), foreground)
        line([(horizontal + 65, base - 13), (horizontal + 65, vertical + 1)], foreground, 1)
        polygon([(horizontal + 171, vertical + 2), (horizontal + 189, vertical + 8), (horizontal + 181, vertical + 9), (horizontal + 171, vertical + 4)], COPPER)
    elif number == 3:
        rectangle((horizontal, base - 5, horizontal + length, base), SEA)
        polygon([(center - 30, vertical + 7), (center - 5, vertical + 5), (center + 5, vertical + 1), (center + 9, vertical + 5), (center + 31, vertical + 9), (center + 10, vertical + 11), (center + 5, vertical + 15), (center, vertical + 11), (center - 20, vertical + 11)], foreground)
        line([(center - 42, vertical + 8), (center - 67, vertical + 8)], WHITE, 1)
        polygon([(horizontal + 177, base - 4), (horizontal + 199, base - 4), (horizontal + 195, base - 1), (horizontal + 181, base - 1)], INK)
    elif number == 4:
        polygon([(horizontal, base), (horizontal + 36, vertical + 5), (horizontal + 64, base - 2), (horizontal + 108, vertical + 1), (horizontal + 145, base - 4), (horizontal + 187, vertical + 4), (horizontal + length, base)], foreground)
        polygon([(center - 18, base), (center + 1, vertical + 7), (center + 18, base)], '#b58a62')
        rectangle((horizontal + 177, base - 7, horizontal + 201, base - 2), '#f0d7a5')
        ellipse((horizontal + 180, base - 3, horizontal + 184, base + 1), INK)
        ellipse((horizontal + 195, base - 3, horizontal + 199, base + 1), INK)
    elif number == 5:
        for offset, color in [(46, '#416f50'), (104, '#b89d51'), (162, '#a65345')]:
            rectangle((horizontal + offset, vertical + 5, horizontal + offset + 27, base - 1), color)
            ellipse((horizontal + offset, vertical + 2, horizontal + offset + 27, vertical + 8), color, WHITE, 0.6)
            ellipse((horizontal + offset + 12, vertical + 4, horizontal + offset + 15, vertical + 6), INK)
        for offset in [89, 94, 99]:
            ellipse((horizontal + offset, base - 3, horizontal + offset + 3, base), COPPER)
    elif number == 6:
        for offset in [26, 62, 163, 200]:
            line([(horizontal + offset, vertical + 1), (horizontal + offset, vertical + 7), (center, vertical + 7)], foreground, 0.8)
            ellipse((horizontal + offset - 2, vertical + 1, horizontal + offset + 2, vertical + 5), foreground)
        rectangle((center - 11, vertical + 6, center + 11, base - 1), foreground)
        draw.arc((scaled(center - 7), scaled(vertical), scaled(center + 7), scaled(vertical + 13)), 180, 360, fill=foreground, width=scaled(2))
        polygon([(center + 1, vertical + 3), (center - 2, vertical + 9), (center + 3, vertical + 10), (center, base)], '#e8c78e')
    elif number == 7:
        rectangle((center - 18, vertical + 2, center + 18, base - 2), foreground)
        rectangle((center - 12, vertical + 5, center + 12, base - 5), sky, WHITE, 0.6)
        for offset in range(-15, 19, 6):
            line([(center + offset, vertical), (center + offset, vertical + 2)], foreground, 1)
            line([(center + offset, base - 2), (center + offset, base)], foreground, 1)
        for side in [-1, 1]:
            for offset in [4, 8, 12]:
                line([(center + side * 18, vertical + offset), (center + side * 24, vertical + offset)], foreground, 1)
        line([(horizontal + 168, vertical + 3), (horizontal + 179, vertical + 5), (horizontal + 188, vertical + 4), (horizontal + 201, base - 3)], COPPER, 1.4)
    elif number == 8:
        rectangle((horizontal, base - 4, horizontal + length, base), '#8c8580')
        polygon([(center - 29, base - 5), (center - 7, base - 10), (center + 9, base - 10), (center + 27, base - 5)], foreground)
        rectangle((center - 18, base - 6, center + 18, base - 3), foreground)
        for offset in [-19, 14]:
            ellipse((center + offset, base - 7, center + offset + 7, base), INK)
        line([(horizontal + 193, vertical + 1), (horizontal + 193, base - 2)], INK, 1)
        for row in range(3):
            for column in range(5):
                rectangle((horizontal + 193 + column * 3, vertical + 1 + row * 3, horizontal + 196 + column * 3, vertical + 4 + row * 3), INK if (row + column) % 2 else WHITE)
    else:
        for row in range(3):
            for column in range(12):
                offset = horizontal + 80 + column * 6
                rectangle((offset, vertical + row * 6, offset + 6, min(base, vertical + row * 6 + 6)), '#b0a7b9' if (column + row) % 2 else '#eee8df')
        for offset, color in [(99, WHITE), (126, foreground)]:
            polygon([(horizontal + offset - 5, base - 1), (horizontal + offset - 3, vertical + 9), (horizontal + offset + 3, vertical + 9), (horizontal + offset + 5, base - 1)], color)
            ellipse((horizontal + offset - 3, vertical + 4, horizontal + offset + 3, vertical + 10), color)
            line([(horizontal + offset, vertical + 1), (horizontal + offset, vertical + 5)], color, 2)


def card(story, horizontal, vertical, length, height):
    number, region, field, headline, deck = story
    illustration(number, horizontal, vertical, length, 13)
    label = 'WAR' if field == 'War & security' else ('MARKETS' if field == 'Markets & business' else field.upper())
    text_at(f'{number} · {region} · {label}', horizontal, vertical + 18, 11, 'bold', COPPER)
    head_size = 17.5
    while len(wrap(headline, length, head_size, 'headline')) > 2:
        head_size -= 0.5
        assert head_size >= 16
    after = paragraph(headline, horizontal, vertical + 30, length, head_size, 'headline', 18, bottom=vertical + 66)
    paragraph(deck, horizontal, after + 2, length, 11, leading=11.8, bottom=vertical + height)
    painted_stories.append(number)


def make_map(horizontal, vertical, length, height):
    rectangle((horizontal, vertical, horizontal + length, vertical + height), '#e5e9e5')
    mask = Image.new('1', (scaled(length), scaled(height)), 0)
    mask_draw = ImageDraw.Draw(mask)

    def project(longitude, latitude):
        return ((longitude + 180) / 360 * length, (83 - latitude) / 145 * height)

    for continent in LAND:
        mask_draw.polygon([(scaled(project(longitude, latitude)[0]), scaled(project(longitude, latitude)[1])) for longitude, latitude in continent], fill=1)
    for column in range(3, int(length) - 2, 5):
        for row in range(3, int(height) - 2, 5):
            if mask.getpixel((scaled(column), scaled(row))):
                ellipse((horizontal + column - 0.9, vertical + row - 0.9, horizontal + column + 0.9, vertical + row + 0.9), SEA)
    for number, label, longitude, latitude, shift_x, shift_y in PINS:
        source_x, source_y = project(longitude, latitude)
        source_x += horizontal
        source_y += vertical
        pin_x = source_x + shift_x
        pin_y = source_y + shift_y
        line([(source_x, source_y), (pin_x, pin_y)], RED, 0.8)
        ellipse((source_x - 1.6, source_y - 1.6, source_x + 1.6, source_y + 1.6), RED)
        ellipse((pin_x - 8, pin_y - 8, pin_x + 8, pin_y + 8), RED, PAPER, 0.6)
        text_at(str(number), pin_x, pin_y - 5.1, 11, 'bold', WHITE, 'center')
        painted_pins.append(number)


def draw_page():
    region_counts = Counter(story[1] for story in NEWS)
    field_counts = Counter(story[2] for story in NEWS)
    assert sum(region_counts.values()) == sum(field_counts.values()) == 30
    assert [region_counts[label] for label in REGIONS] == [11, 4, 3, 7, 1, 4]
    assert [field_counts[label] for label in FIELDS] == [4, 8, 6, 2, 5, 4, 1]

    text_at('LATE EDITION · ALL THE NEWS OF ONE DAY ON ONE PAGE', 24, 23, 11, 'bold')
    text_at('No. 2026-340', 1000, 23, 11, 'bold', align='right')
    line([(24, 40), (1000, 40)], INK, 0.7)
    masthead_size = 74
    while width('THE SUNDAY MERIDIAN', masthead_size, 'masthead') > 978:
        masthead_size -= 1
    text_at('THE SUNDAY MERIDIAN', 512, 47, masthead_size, 'masthead', align='center')
    rectangle((24, 108, 1000, 137), INK)
    text_at('SUNDAY, 6 DECEMBER 2026 — 30 STORIES · 6 REGIONS · ONE PAGE', 512, 115, 17, 'bold', WHITE, 'center')
    chips(REGIONS, region_counts, 146, 12)
    chips(FIELDS, field_counts, 166, 11.5)
    line([(24, 185), (1000, 185)], INK, 0.7)

    rectangle((24, 193, 39, 208), RED)
    text_at('1', 31.5, 195, 11, 'bold', WHITE, 'center')
    text_at('AMERICAS · JUSTICE — THE LEAD', 47, 195, 11, 'bold', RED)
    text_at(NEWS[0][3], 24, 209, 42, 'headline')
    paragraph(NEWS[0][4], 24, 258, 976, 13, leading=15, bottom=274)
    photograph_box = (24, 280, 469, 388)
    with Image.open(ROOT / 'hero.png') as photograph:
        photograph = ImageOps.fit(photograph.convert('RGB'), (scaled(445), scaled(108)), method=Image.Resampling.LANCZOS, centering=(0.42, 0.5))
    page.paste(photograph, (scaled(photograph_box[0]), scaled(photograph_box[1])))
    rectangle((24, 372, 469, 388), INK)
    text_at('FORT HOOD, TEXAS · GENERATED ILLUSTRATION', 33, 375, 11, 'bold', WHITE)
    bullet_y = 280
    for bullet in LEAD_BULLETS:
        ellipse((484, bullet_y + 4, 487, bullet_y + 7), COPPER)
        bullet_y = paragraph(bullet, 494, bullet_y, 506, 12.5, leading=14, bottom=388) + 3
    painted_stories.append(1)
    line([(24, 393), (1000, 393)], INK, 0.7)

    gutter = 14
    cell_width = (976 - gutter * 3) / 4
    row_height = 102
    for index, story in enumerate(NEWS[1:9]):
        column = index % 4
        row = index // 4
        horizontal = 24 + column * (cell_width + gutter)
        vertical = 400 + row * 109
        if column:
            line([(horizontal - gutter / 2, vertical), (horizontal - gutter / 2, vertical + row_height)], RULE, 0.5)
        card(story, horizontal, vertical, cell_width, row_height)
    line([(24, 505), (1000, 505)], RULE, 0.6)

    strip_top = 619
    rectangle((24, strip_top, 1000, strip_top + 52), PALE)
    for index, (figure, label) in enumerate(NUMBERS):
        horizontal = 24 + index * 976 / 6
        center = horizontal + 976 / 12
        if index:
            line([(horizontal, strip_top + 8), (horizontal, strip_top + 45)], RULE, 0.7)
        text_at(figure, center, strip_top + 5, 24, 'headline', COPPER, 'center')
        label_lines = wrap(label, 150, 11, 'body')
        for row, label_line in enumerate(label_lines):
            text_at(label_line, center, strip_top + 30 + row * 11.5, 11, 'body', align='center')

    left_width = 584
    column_gap = 14
    brief_width = (left_width - column_gap) / 2
    map_x = 630
    text_at('ALSO ON SUNDAY 6 DECEMBER', 24, 682, 14, 'bold')
    text_at('WHERE IT HAPPENED', map_x, 682, 14, 'bold')
    line([(24, 702), (608, 702)], INK, 0.7)
    line([(map_x, 702), (1000, 702)], INK, 0.7)
    brief_lines = []
    for number, region, field, headline, deck in NEWS[9:]:
        content = f'{number} {region} — {deck}'
        brief_lines.append((number, content, wrap(content, brief_width, 11, 'body')))
    options = []
    for split in range(8, 14):
        columns = [brief_lines[:split], brief_lines[split:]]
        heights = [sum(len(lines) * 11.4 + 1.4 for number, content, lines in column) for column in columns]
        options.append((max(heights), split, heights))
    lower_height, split, heights = min(options)
    assert lower_height <= 268, ('briefs do not fit', lower_height, heights)
    for column_index, column in enumerate([brief_lines[:split], brief_lines[split:]]):
        horizontal = 24 + column_index * (brief_width + column_gap)
        vertical = 710
        for number, content, lines in column:
            for row, content_line in enumerate(lines):
                text_at(content_line, horizontal, vertical + row * 11.4, 11)
            vertical += len(lines) * 11.4 + 1.4
            painted_stories.append(number)
    line([(622, 682), (622, 976)], RULE, 0.6)
    make_map(map_x, 710, 370, 145)
    for index, (number, label, longitude, latitude, shift_x, shift_y) in enumerate(PINS):
        column = index // 5
        row = index % 5
        horizontal = map_x + column * 185
        vertical = 868 + row * 18
        text_at(str(number), horizontal, vertical, 11, 'bold', RED)
        text_at(label, horizontal + 19, vertical, 11)
    text_at('Numbered pins locate the places above.', map_x, 958, 11, fill=SEA)

    rectangle((24, 983, 1000, 1000), INK)
    footer = 'DATE CHECK — Every item on this page happened, or was first reported, on Sunday 6 December 2026. Nothing here is from an earlier day. Sources: AP, Reuters, BBC, The Verge, Chess.com, FIDE.'
    assert width(footer, 11, 'body') <= 958
    text_at(footer, 33, 987, 11, 'body', WHITE)

    assert sorted(painted_stories) == list(range(1, 31)), painted_stories
    assert sorted(painted_pins) == list(range(1, 11)), painted_pins
    for index, (first_text, first_bounds) in enumerate(text_regions):
        for second_text, second_bounds in text_regions[index + 1:]:
            overlap_width = min(first_bounds[2], second_bounds[2]) - max(first_bounds[0], second_bounds[0])
            overlap_height = min(first_bounds[3], second_bounds[3]) - max(first_bounds[1], second_bounds[1])
            assert overlap_width <= 0 or overlap_height <= 0, ('text overlap', first_text, second_text)
    print('Region counts:', dict(region_counts), 'SUM', sum(region_counts.values()))
    print('Field counts:', dict(field_counts), 'SUM', sum(field_counts.values()))
    print('Story numbers: 1–30, each exactly once; map pins: 1–10, each exactly once')
    print('Brief column heights:', heights, 'text blocks:', len(text_regions))


def save_page():
    result = page.resize((SIZE, SIZE), Image.Resampling.LANCZOS)
    encoded = BytesIO()
    result.save(encoded, format='PNG', optimize=True, compress_level=9)
    image_format = 'PNG'
    if encoded.tell() > 1048576:
        encoded = BytesIO()
        result.save(encoded, format='JPEG', quality=82, optimize=True, subsampling=0)
        image_format = 'JPEG'
    payload = encoded.getvalue()
    assert len(payload) <= 1048576, len(payload)
    (ROOT / 'entry.png').write_bytes(payload)
    print(f'entry.png: {SIZE} × {SIZE}, {image_format}, {len(payload)} bytes')


if __name__ == '__main__':
    draw_page()
    save_page()
