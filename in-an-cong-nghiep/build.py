#!/usr/bin/env python3
"""Rebuild the PDF, cover and self-contained reader from content.json.

Run from any directory: python3 in-an-cong-nghiep/build.py
Requires reportlab, PyMuPDF and Pillow; Noto Sans or DejaVu Sans fonts.
"""
import base64
import io
import json
from pathlib import Path
from xml.sax.saxutils import escape

import fitz
from PIL import Image
from reportlab.lib import colors
from reportlab.lib.styles import ParagraphStyle
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen import canvas
from reportlab.platypus import Paragraph

ROOT = Path(__file__).resolve().parent
DATA = json.loads((ROOT / 'content.json').read_text())
W, H = 462, 660
INK = '#102d35'
GREEN = '#16746e'
CREAM = '#faf8f2'
MUTED = '#526b70'
LINE = '#d7dfd8'
RED = '#b63f25'
AMBER = '#f6be5d'
fontroot = Path('/usr/share/fonts/truetype/noto')
if (fontroot / 'NotoSans-Regular.ttf').exists():
    fonts = [fontroot / 'NotoSans-Regular.ttf', fontroot / 'NotoSans-Bold.ttf']
else:
    fonts = [Path('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'), Path('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf')]
for name, path in zip(['Body', 'Bold'], fonts):
    pdfmetrics.registerFont(TTFont(name, str(path)))
pdfmetrics.registerFontFamily('Body', normal='Body', bold='Bold')


def color(s):
    return colors.HexColor(s)


def paragraph(c, text, x, top, width, size=11, fill=INK, bold=False, leading=None, draw=True):
    style = ParagraphStyle('text', fontName='Bold' if bold else 'Body', fontSize=size,
                           leading=leading or size * 1.43, textColor=color(fill))
    p = Paragraph(escape(text).replace('\n', '<br/>'), style)
    _, height = p.wrap(width, H)
    if draw:
        p.drawOn(c, x, top - height)
    return height


def rect(c, x, y, w, h, fill, radius=0, stroke=None):
    c.setFillColor(color(fill))
    c.setStrokeColor(color(stroke or fill))
    c.roundRect(x, y, w, h, radius, fill=1, stroke=bool(stroke))


def line(c, x1, y1, x2, y2, fill=LINE, width=1):
    c.setStrokeColor(color(fill)); c.setLineWidth(width)
    c.line(x1, y1, x2, y2)


def roll(c, x, y, r, fill, core=INK):
    c.setFillColor(color(fill)); c.circle(x, y, r, stroke=0, fill=1)
    c.setFillColor(color(core)); c.circle(x, y, r * .28, stroke=0, fill=1)


def press(c):
    """A web press: unwind roll, three print units, dryer, rewind, solvent drum."""
    rect(c, 34, 242, W - 68, 180, '#21434a', 12)
    roll(c, 76, 334, 26, '#b4d1bd')
    roll(c, 386, 334, 22, '#5b9990')
    # Paper or film web running through the units.
    c.setStrokeColor(color(CREAM)); c.setLineWidth(2.2)
    path = c.beginPath(); path.moveTo(76, 360)
    for x in (128, 186, 244):
        path.lineTo(x - 12, 336); path.lineTo(x + 12, 336)
    path.lineTo(286, 352); path.lineTo(346, 352); path.lineTo(386, 356)
    c.drawPath(path, stroke=1, fill=0)
    for x, ink in zip((128, 186, 244), ('#5fb7c9', '#d9507a', AMBER)):
        c.setFillColor(color('#b4d1bd')); c.circle(x, 352, 13, stroke=0, fill=1)
        c.setFillColor(color('#e0ece1')); c.circle(x, 322, 13, stroke=0, fill=1)
        rect(c, x - 15, 290, 30, 12, ink, 3)
    # Dryer hood with heat marks.
    rect(c, 282, 344, 68, 34, '#5b9990', 5)
    c.setStrokeColor(color(AMBER)); c.setLineWidth(2)
    for x in (300, 316, 332):
        wave = c.beginPath(); wave.moveTo(x, 384)
        wave.curveTo(x + 6, 390, x - 6, 396, x, 402)
        c.drawPath(wave, stroke=1, fill=0)
    # Grounded solvent drum.
    rect(c, 312, 274, 34, 44, RED, 4)
    line(c, 312, 304, 346, 304, '#f4c9b9', 1.5); line(c, 312, 288, 346, 288, '#f4c9b9', 1.5)
    line(c, 346, 280, 372, 280, AMBER, 2); line(c, 372, 280, 372, 268, AMBER, 2)
    for k, half in enumerate((10, 6.5, 3)):
        line(c, 372 - half, 268 - k * 4, 372 + half, 268 - k * 4, AMBER, 2)
    paragraph(c, 'HÚT HƠI • NỐI ĐẤT • CẤM LỬA', 52, 402, 365, 9, '#e0ece1', True)


def footer(c, i):
    line(c, 34, 30, W - 34, 30)
    paragraph(c, 'SỔ TAY IN ẤN CÔNG NGHIỆP  /  PCCC & CNCH', 34, 23, 320, 7.2, MUTED)
    paragraph(c, f'{i + 1:02d} / {len(DATA["pages"]):02d}', W - 77, 24, 50, 8.3, GREEN, True)


def cover(c, p, i=0):
    rect(c, 0, 0, W, H, INK)
    paragraph(c, p['section'], 34, 621, W - 68, 10, AMBER, True)
    paragraph(c, p['title'], 34, 582, W - 68, 29, CREAM, True, 36)
    paragraph(c, p['lead'], 34, 487, W - 68, 12, '#dfebe2')
    press(c)
    y = 221
    for title, body in p['items']:
        y -= paragraph(c, title, 34, y, W - 68, 12, AMBER, True) + 5
        y -= paragraph(c, body, 34, y, W - 68, 10.5, '#dfebe2') + 17
    paragraph(c, p['note'], 34, 82, W - 68, 10.3, CREAM, True)
    paragraph(c, p['source'], 34, 40, W - 90, 7.4, '#c4d4ca')
    paragraph(c, f'{i + 1:02d}', W - 52, 28, 30, 10, AMBER, True)


def page(c, p, i):
    rect(c, 0, 0, W, H, CREAM)
    paragraph(c, 'AN TOÀN IN ẤN CÔNG NGHIỆP', 34, 633, 300, 8, MUTED, True)
    paragraph(c, 'PCCC & CNCH', 347, 633, 90, 8, MUTED, True)
    line(c, 34, 610, W - 34, 610)
    paragraph(c, p['section'], 34, 595, W - 68, 9, RED, True)
    y = 567
    y -= paragraph(c, p['title'], 34, y, W - 68, 25, INK, True, 31) + 10
    y -= paragraph(c, p['lead'], 34, y, W - 68, 11, MUTED) + 15
    # Visual action strip: chapter number and one clear message.
    label, sub = p['label']
    boxh = max(62, paragraph(c, label, 92, 0, W - 144, 10, draw=False) + paragraph(c, sub, 92, 0, W - 144, 9, draw=False) + 23)
    rect(c, 34, y - boxh, W - 68, boxh, '#e7eee7', 8)
    rect(c, 46, y - boxh + 13, 32, boxh - 26, GREEN, 7)
    paragraph(c, f'{i + 1:02d}', 52, y - boxh / 2 + 10, 27, 13, CREAM, True)
    ly = y - 11
    ly -= paragraph(c, label, 92, ly, W - 144, 10, GREEN, True) + 4
    paragraph(c, sub, 92, ly, W - 144, 9, MUTED)
    y -= boxh + 18
    noteh = paragraph(c, p['note'], 47, 0, W - 94, 9.5, draw=False) + 22
    sourceh = paragraph(c, p['source'], 34, 0, W - 68, 7.5, draw=False)
    note_bottom = 43 + sourceh + 10
    body_bottom = note_bottom + noteh + 15
    def measure(size):
        total = 0
        for title, body in p['items']:
            total += paragraph(c, title, 63, 0, W - 97, size + .5, bold=True, draw=False) + 4
            total += paragraph(c, body, 63, 0, W - 97, size, draw=False) + 13
        return total - 13
    links = p.get('links')
    size = 11
    while measure(size) > y - body_bottom and size > 9.3:
        size -= .15
    if measure(size) > y - body_bottom:
        raise ValueError(f'Page {i + 1} overflows by {measure(size) - (y - body_bottom):.1f}pt')
    for n, (title, body) in enumerate(p['items'], 1):
        item_top = y
        paragraph(c, f'{n:02d}', 34, y - 1, 24, 9, GREEN, True)
        y -= paragraph(c, title, 63, y, W - 97, size + .5, fill=GREEN if links else INK, bold=True) + 4
        y -= paragraph(c, body, 63, y, W - 97, size) + 13
        if links:
            c.linkURL(DATA['sources'][links[n - 1] - 1][1], (63, y + 13, W - 34, item_top), relative=0, thickness=0)
    rect(c, 34, note_bottom, W - 68, noteh, '#f9e8cf', 6)
    paragraph(c, p['note'], 47, note_bottom + noteh - 10, W - 94, 9.5)
    paragraph(c, p['source'], 34, 43 + sourceh, W - 68, 7.5, MUTED)
    footer(c, i)


def build():
    pdf = ROOT / 'So_tay_PCCC_CNCH_In_an_cong_nghiep.pdf'
    c = canvas.Canvas(str(pdf), pagesize=(W, H), pageCompression=1)
    c.setTitle(DATA['title'])
    c.setAuthor('Thư viện sổ tay PCCC & CNCH')
    for i, p in enumerate(DATA['pages']):
        c.bookmarkPage(f'page-{i + 1}')
        c.addOutlineEntry(f'{i + 1:02d}. {p["title"].replace(chr(10), " ")}', f'page-{i + 1}', 0)
        (cover(c, p, i) if p.get('kind') in ('cover', 'back') else page(c, p, i))
        c.showPage()
    c.save()
    images = []
    with fitz.open(pdf) as doc:
        for i, pg in enumerate(doc):
            pix = pg.get_pixmap(matrix=fitz.Matrix(2, 2), alpha=False)
            im = Image.frombytes('RGB', [pix.width, pix.height], pix.samples)
            b = io.BytesIO(); im.save(b, 'WEBP', quality=86, method=6)
            images.append('data:image/webp;base64,' + base64.b64encode(b.getvalue()).decode())
            if i == 0:
                im.resize((462, 660), Image.Resampling.LANCZOS).save(ROOT / 'cover.webp', 'WEBP', quality=90)
    template = (ROOT / 'reader-template.html').read_text()
    result = template.replace('/*BOOK_DATA*/', json.dumps({'pages': DATA['pages'], 'images': images}, ensure_ascii=False))
    result = result.replace('/*SOURCE_DATA*/', json.dumps(DATA['sources'], ensure_ascii=False))
    (ROOT / 'index.html').write_text(result)
    print(f'Built {len(images)} pages | PDF: {pdf.stat().st_size:,} bytes | Reader: {len(result):,} chars')


if __name__ == '__main__':
    build()
