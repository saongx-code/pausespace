#!/usr/bin/env python3
"""占卜卡 v7「拾光」雜誌封面式（島主 12/24 定；參考圖 ref_v7_zine.jpg）
用法：python3 zine.py spec.json   → 1080x1920 PNG（手機桌布）
spec = {
  "photo": "照片路徑（Canva 生的寫實照片，直式）",
  "out": "輸出路徑.png",
  "title": "拾光",            # 2～4 字：從讖語裡挑的意象關鍵詞（島主原話），手寫大字
  "vert": ["青春", "是一啊", "..."],   # 讖語整句拆成直書幾行（由右往左排），放照片左上
  "vol": "VOL.8",            # 第幾張卡（或日期），照片右上
  "foot": ["est", "PAUSE SPACE", "2026 12/24", "島主項項", "薩滿占讀"],  # 左下小字，置中成一塊
  "paper": "#f4f3ef", "ink": "#2b2b2b", "light": "#ffffff"   # 紙、手寫標題與左下字、照片上的白字
}
"""
import json, sys, os
from PIL import Image, ImageDraw, ImageFont, ImageFilter
D = os.path.dirname(os.path.abspath(__file__))
SERIF = os.path.join(D, 'NotoSerifTC-Light.ttf'); HAND = os.path.join(D, 'KleeOne-Regular.ttf')
W, H = 1080, 1920
def hexc(h): h = h.lstrip('#'); return tuple(int(h[i:i+2], 16) for i in (0, 2, 4))

def main(p):
    S = json.load(open(p, encoding='utf8'))
    paper, ink, light = hexc(S.get('paper', '#f4f3ef')), hexc(S.get('ink', '#2b2b2b')), hexc(S.get('light', '#ffffff'))
    im = Image.new('RGB', (W, H), paper)
    # 紙紋：很淡的顆粒
    import random; rnd = random.Random(3)
    g = Image.effect_noise((W, H), 9).convert('L').filter(ImageFilter.GaussianBlur(0.6))
    im = Image.composite(im, Image.new('RGB', (W, H), tuple(max(0, c - 10) for c in paper)), g.point(lambda v: 255 if v > 120 else 225))
    # 照片：左右上留白，底邊被手寫標題壓過
    px0, py0, px1, py1 = 96, 190, 984, 1320
    ph = Image.open(S['photo']).convert('RGB'); pw, phh = px1 - px0, py1 - py0
    r = max(pw / ph.width, phh / ph.height); ph = ph.resize((int(ph.width * r) + 1, int(ph.height * r) + 1), Image.LANCZOS)
    ox, oy = (ph.width - pw) // 2, int((ph.height - phh) * S.get('crop_y', 0.5))
    ph = ph.crop((ox, oy, ox + pw, oy + phh)); im.paste(ph, (px0, py0))
    d = ImageDraw.Draw(im)
    # 照片左上：直書讖語（右邊第一行開始，往左排），細明體、白字
    f = ImageFont.truetype(SERIF, S.get('vert_size', 30)); step = int(f.size * 1.25); col = int(f.size * 1.7)
    vx = px0 + 70 + col * (len(S['vert']) - 1)
    for line in S['vert']:
        line = ''.join(c for c in line if c not in '，、。,.!！?？；;：:')  # 直書不放標點（照參考圖）
        y = py0 + 90
        for ch in line:
            if ch in '，、。':
                d.text((vx + f.size * 0.55, y - f.size * 0.45), ch, font=f, fill=light); y += int(step * 0.6); continue
            d.text((vx, y), ch, font=f, fill=light); y += step
        vx -= col
    # 照片右上：VOL
    fv = ImageFont.truetype(SERIF, 30); t = '  '.join(S.get('vol', 'VOL.1')) if False else S.get('vol', 'VOL.1')
    tw = d.textlength(t, font=fv) + 4 * len(t)
    x = px1 - 70 - tw
    for ch in t: d.text((x, py0 + 92), ch, font=fv, fill=light); x += d.textlength(ch, font=fv) + 4
    # 手寫大標題：右下，字一個比一個低、往右錯開，第一個字壓在照片底邊
    title = S['title']; n = len(title); sz = S.get('title_size', {2: 250, 3: 215, 4: 185}.get(n, 185))
    fh = ImageFont.truetype(HAND, sz)
    x0, y0 = S.get('title_x', 1000 - int(sz * (0.62 * (n - 1) + 1.0))), py1 - int(sz * 0.42)
    for i, ch in enumerate(title):
        layer = Image.new('RGBA', (sz * 2, sz * 2), (0, 0, 0, 0)); ImageDraw.Draw(layer).text((sz * 0.4, sz * 0.3), ch, font=fh, fill=ink + (255,))
        layer = layer.rotate([-3, 2, -1.5, 2.5][i % 4], resample=Image.BICUBIC)
        im.paste(layer, (int(x0 + i * sz * 0.62 - sz * 0.4), int(y0 + i * sz * 0.78 - sz * 0.3)), layer)
    d = ImageDraw.Draw(im)
    # 左下：小字一塊，置中
    ff = ImageFont.truetype(SERIF, 26); cx = 262; y = py1 + 150
    for i, line in enumerate(S.get('foot', [])):
        w = d.textlength(line, font=ff) + 3 * (len(line) - 1); x = cx - w / 2
        for ch in line: d.text((x, y), ch, font=ff, fill=ink); x += d.textlength(ch, font=ff) + 3
        y += 50
    im.save(S.get('out', 'zine_out.png')); print(S.get('out', 'zine_out.png'))

if __name__ == '__main__': main(sys.argv[1])
