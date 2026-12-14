#!/usr/bin/env python3
"""Rebuild the PDF, cover and self-contained reader from content.json.

Run from any directory: python3 khu-dan-cu/build.py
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


def house(c, x, y, w, h, fill=GREEN):
    rect(c, x, y, w, h, fill, 2)
    path = c.beginPath(); path.moveTo(x - 5, y + h)
    path.lineTo(x + w / 2, y + h + 24); path.lineTo(x + w + 5, y + h)
    path.close(); c.setFillColor(color(fill)); c.drawPath(path, fill=1, stroke=0)
    rect(c, x + w * .37, y, w * .25, h * .45, AMBER, 1)
    for wx in [x + 9, x + w - 21]:
        rect(c, wx, y + h * .62, 12, 13, CREAM, 1)


def community(c):
    rect(c, 34, 242, W - 68, 180, '#21434a', 12)
    house(c, 55, 280, 69, 63, '#5b9990')
    house(c, 151, 280, 78, 90, '#b4d1bd')
    house(c, 256, 280, 62, 59, '#5b9990')
    line(c, 50, 269, 410, 269, '#b4d1bd', 2)
    # An open route toward the gathering point.
    line(c, 190, 280, 190, 250, AMBER, 3)
    line(c, 190, 250, 375, 250, AMBER, 3)
    c.setFillColor(color(AMBER)); c.circle(375, 310, 27, stroke=0, fill=1)
    paragraph(c, '114', 352, 322, 54, 19, INK, True)
    paragraph(c, 'LỐI ĐI THÔNG • LỰC LƯỢNG SẴN SÀNG', 52, 402, 365, 9, '#e0ece1', True)


def footer(c, i):
    line(c, 34, 30, W - 34, 30)
    paragraph(c, 'SỔ TAY KHU DÂN CƯ  /  PCCC & CNCH', 34, 23, 320, 7.2, MUTED)
    paragraph(c, f'{i + 1:02d} / {len(DATA["pages"]):02d}', W - 77, 24, 50, 8.3, GREEN, True)


def cover(c, p):
    rect(c, 0, 0, W, H, INK)
    paragraph(c, p['section'], 34, 621, W - 68, 10, AMBER, True)
    paragraph(c, p['title'], 34, 582, W - 68, 29, CREAM, True, 36)
    paragraph(c, p['lead'], 34, 487, W - 68, 12, '#dfebe2')
    community(c)
    y = 221
    for title, body in p['items']:
        y -= paragraph(c, title, 34, y, W - 68, 12, AMBER, True) + 5
        y -= paragraph(c, body, 34, y, W - 68, 10.5, '#dfebe2') + 17
    paragraph(c, p['note'], 34, 82, W - 68, 10.3, CREAM, True)
    paragraph(c, p['source'], 34, 40, W - 90, 7.4, '#c4d4ca')
    paragraph(c, '01', W - 52, 28, 30, 10, AMBER, True)


def page(c, p, i):
    rect(c, 0, 0, W, H, CREAM)
    paragraph(c, 'SỔ TAY KHU DÂN CƯ', 34, 633, 300, 8, MUTED, True)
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
    size = 11
    while measure(size) > y - body_bottom and size > 9.3:
        size -= .15
    if measure(size) > y - body_bottom:
        raise ValueError(f'Page {i + 1} overflows by {measure(size) - (y - body_bottom):.1f}pt')
    for n, (title, body) in enumerate(p['items'], 1):
        item_top = y
        paragraph(c, f'{n:02d}', 34, y - 1, 24, 9, GREEN, True)
        y -= paragraph(c, title, 63, y, W - 97, size + .5, fill=GREEN if i == len(DATA['pages']) - 1 else INK, bold=True) + 4
        y -= paragraph(c, body, 63, y, W - 97, size) + 13
        if i == len(DATA['pages']) - 1:
            c.linkURL(DATA['sources'][n - 1][1], (63, y + 13, W - 34, item_top), relative=0, thickness=0)
    rect(c, 34, note_bottom, W - 68, noteh, '#f9e8cf', 6)
    paragraph(c, p['note'], 47, note_bottom + noteh - 10, W - 94, 9.5)
    paragraph(c, p['source'], 34, 43 + sourceh, W - 68, 7.5, MUTED)
    footer(c, i)


def build():
    pdf = ROOT / 'So_tay_PCCC_CNCH_Khu_dan_cu.pdf'
    c = canvas.Canvas(str(pdf), pagesize=(W, H), pageCompression=1)
    c.setTitle(DATA['title'])
    c.setAuthor('Thư viện sổ tay PCCC & CNCH')
    for i, p in enumerate(DATA['pages']):
        c.bookmarkPage(f'page-{i + 1}')
        c.addOutlineEntry(f'{i + 1:02d}. {p["title"].replace(chr(10), " ")}', f'page-{i + 1}', 0)
        (cover(c, p) if i == 0 else page(c, p, i))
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
