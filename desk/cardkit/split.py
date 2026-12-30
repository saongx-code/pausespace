#!/usr/bin/env python3
"""占卜卡 v8「分格」（島主 12/30 定；參考圖 ref_v8_split.jpg）
抽幾張牌就切幾格（3 或 4 格最常見），每格一張照片代表那張牌的意象，主題字直接壓在圖上。
用法：python3 split.py spec.json   → 1080x1920 PNG（手機桌布）
spec = {
  "out": "輸出.png",
  "title": "PLAY WITH SKY",           # 頂部大標（中文或英文都可，島主給的主題）
  "panels": [                          # 一張牌一格，照抽牌順序
    {"photo": "格1.jpg", "label": "過去｜高塔"},
    {"photo": "格2.jpg", "label": "現在｜星星"},
    {"photo": "格3.jpg", "label": "未來｜太陽"}
  ],
  "side": ["Minimalist-", "Post-"],    # 側邊直排小字（右上、左下），可省略
  "date": ["Tuesday", "29 April 2025"],# 底部日期線左右兩端，可省略（預設今天）
  "color": "#4a8fe0", "paper": "#fbfbf9"
}
"""
import json, sys, os, datetime
from PIL import Image, ImageDraw, ImageFont
D = os.path.dirname(os.path.abspath(__file__))
SANS = os.path.join(D, 'NotoSansTC.ttf')
W, H = 1080, 1920
def hexc(h): h = h.lstrip('#'); return tuple(int(h[i:i+2], 16) for i in (0, 2, 4))
def font(sz, wt=900):
    f = ImageFont.truetype(SANS, sz)
    try: f.set_variation_by_axes([wt])
    except Exception: pass
    return f
def cover(ph, w, h):
    r = max(w / ph.width, h / ph.height); ph = ph.resize((int(ph.width * r) + 1, int(ph.height * r) + 1), Image.LANCZOS)
    ox, oy = (ph.width - w) // 2, (ph.height - h) // 2
    return ph.crop((ox, oy, ox + w, oy + h))

def main(p):
    S = json.load(open(p, encoding='utf8'))
    col, paper = hexc(S.get('color', '#4a8fe0')), hexc(S.get('paper', '#fbfbf9'))
    im = Image.new('RGB', (W, H), paper); d = ImageDraw.Draw(im)
    # 大標：盡量放大但不超過版寬
    t = S.get('title', ''); sz = 120
    while sz > 40 and d.textlength(t, font=font(sz)) > W - 200: sz -= 4
    d.text((W // 2, 200), t, font=font(sz), fill=col, anchor='mm')
    P = S['panels']; n = max(1, len(P)); x0, x1, y0, y1, gap = 130, W - 130, 330, H - 250, 46
    ph = (y1 - y0 - gap * (n - 1)) // n
    lf = font(30, 500)
    for i, pn in enumerate(P):
        y = y0 + i * (ph + gap)
        im.paste(cover(Image.open(pn['photo']).convert('RGB'), x1 - x0, ph), (x0, y))
        if pn.get('label'):  # 牌名壓在格子左下，白字加淡陰影
            lx, ly = x0 + 26, y + ph - 30
            d.text((lx + 2, ly + 2), pn['label'], font=lf, fill=(0, 0, 0), anchor='ls')
            d.text((lx, ly), pn['label'], font=lf, fill=(255, 255, 255), anchor='ls')
    # 側邊直排小字
    side = S.get('side', [])
    sf = font(34, 400)
    for k, s in enumerate(side[:2]):
        tw = int(d.textlength(s, font=sf)) + 10; layer = Image.new('RGBA', (tw, 50), (0, 0, 0, 0))
        ImageDraw.Draw(layer).text((0, 25), s, font=sf, fill=col + (255,), anchor='lm')
        layer = layer.rotate(-90 if k == 0 else 90, expand=True)
        im.paste(layer, (x1 + 18, y0 + 20) if k == 0 else (x0 - 68, y1 - 20 - layer.height), layer)
    # 底部日期線
    dt = S.get('date') or [datetime.date.today().strftime('%A'), datetime.date.today().strftime('%d %B %Y')]
    df = font(40, 600); yb = H - 150
    d.text((x0, yb), dt[0], font=df, fill=col, anchor='lm'); d.text((x1, yb), dt[1], font=df, fill=col, anchor='rm')
    a = x0 + d.textlength(dt[0], font=df) + 34; b = x1 - d.textlength(dt[1], font=df) - 34
    if b > a: d.line((a, yb, b, yb), fill=col, width=5)
    im.save(S['out']); print(S['out'])

if __name__ == '__main__':
    main(sys.argv[1])
