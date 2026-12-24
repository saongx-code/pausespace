# 邀請卡「一頁日曆」（島主 12/25 參考雜誌日曆：大留白、超大日期、左右直排小字、宜一句大字）
# 用法：python3 calpage.py 2026-12-25 [天數]  → kv/cal/YYYYMMDD.jpg（籤＝一年中第幾天 % 22，跟後端一致）
import sys, os, json, datetime
from PIL import Image, ImageDraw, ImageFont
from lunar_python import Solar
K = os.path.dirname(os.path.abspath(__file__)) + '/'; ROOT = K + '../../'
W, H = 1080, 1440; BG = (61, 79, 71); FG = (243, 239, 230); MU = (184, 192, 184); AC = (227, 195, 166)
SER = lambda n: ImageFont.truetype(K + 'NotoSerifTC-Light.ttf', n)
def SAN(n, w=300):
  f = ImageFont.truetype(K + 'NotoSansTC.ttf', n)
  try: f.set_variation_by_axes([w])
  except Exception: pass
  return f
T2 = str.maketrans('马腊冬龙鸡猪关', '馬臘冬龍雞豬關')
NUM = '〇壹貳參肆伍陸柒捌玖'
WK = '一二三四五六日'; WKE = ['Mon.', 'Tue.', 'Wed.', 'Thu.', 'Fri.', 'Sat.', 'Sun.']
HEAL = json.load(open(ROOT + 'kv/heal/heal.json', encoding='utf8'))
def ctext(d, t, y, f, fill, sp=0):
  w = sum(d.textlength(c, font=f) for c in t) + sp * (len(t) - 1); x = (W - w) / 2
  for c in t: d.text((x, y), c, font=f, fill=fill); x += d.textlength(c, font=f) + sp
def vtext(d, t, x, y, f, fill, gap=6):
  for c in t:
    if c == ' ': y += f.size * 0.6; continue
    w = d.textlength(c, font=f); d.text((x - w / 2, y), c, font=f, fill=fill); y += f.size + gap
def moon(ld):
  if ld == 15: return '滿月'
  if ld < 15 and ld >= 11: return '滿月前' + '一二三四'[15 - ld - 1] + '日'
  if ld in (1, 30): return '新月'
  if 7 <= ld <= 8: return '上弦月'
  if 22 <= ld <= 23: return '下弦月'
  return ''
def render(day):
  l = Solar.fromYmd(day.year, day.month, day.day).getLunar()
  idx = (day.timetuple().tm_yday) % len(HEAL); h = HEAL[idx]
  im = Image.new('RGB', (W, H), BG); d = ImageDraw.Draw(im)
  d.rectangle((48, 48, W - 48, H - 48), outline=(120, 136, 127), width=2)
  yr = ''.join(NUM[int(c)] for c in str(day.year))
  # 島主 12/25：完全照範例版面，只留一個重點——正中間超大的「宜」（範例的「6」位置）
  jq = l.getJieQi(); mn = moon(l.getDay())
  ctext(d, yr + '年　' + l.getYearInGanZhi().translate(T2) + '年【' + l.getYearShengXiao().translate(T2) + '年】', 150, SER(36), FG, 8)
  left = l.getMonthInChinese().translate(T2) + '月' + l.getDayInChinese() + ((' ' + jq.translate(T2)) if jq else ((' ' + mn) if mn else ''))
  vtext(d, left, 175, 360, SER(38), MU, 4)
  cm = '十一' if day.month == 11 else '十二' if day.month == 12 else '十' if day.month == 10 else '〇一二三四五六七八九'[day.month]
  dd = day.day; cd = ('二十' if dd == 20 else '廿' + '〇一二三四五六七八九'[dd - 20]) if 20 <= dd < 30 else ('三十' if dd == 30 else '三十一' if dd == 31 else ('十' + ('' if dd == 10 else '〇一二三四五六七八九'[dd - 10])) if dd >= 10 else '〇一二三四五六七八九'[dd])
  vtext(d, cm + '月' + cd + '日 星期' + WK[day.weekday()], W - 175, 360, SER(38), MU, 4)
  f = SER(400); bb = d.textbbox((0, 0), '宜', font=f); d.text(((W - (bb[2] - bb[0])) / 2 - bb[0], 380 - bb[1]), '宜', font=f, fill=FG)
  ctext(d, day.strftime('%Y.%m.%d ') + WKE[day.weekday()], 870, SAN(32, 250), MU, 1)
  d.line((260, 960, W - 260, 960), fill=(150, 162, 154), width=2)
  y = h[0]; ctext(d, y, 1010, SER(64 if len(y) <= 7 else 56), FG, 10)
  f2 = SER(32); t2 = '忌　' + h[1]; w2 = d.textlength(t2, font=f2) + 3 * len(t2)
  x0 = (W - (110 + 36 + w2)) / 2; d.rectangle((x0, 1150, x0 + 110, 1166), fill=AC)
  x = x0 + 146
  for c in t2: d.text((x, 1136), c, font=f2, fill=AC); x += d.textlength(c, font=f2) + 3
  ctext(d, 'PAUSE SPACE  空白空拍', 1290, SAN(22), (140, 156, 147), 4)
  return im, idx
if __name__ == '__main__':
  start = datetime.date.fromisoformat(sys.argv[1]) if len(sys.argv) > 1 else datetime.date.today()
  n = int(sys.argv[2]) if len(sys.argv) > 2 else 1
  for i in range(n):
    day = start + datetime.timedelta(days=i); im, idx = render(day)
    im.save(ROOT + 'kv/cal/' + day.strftime('%Y%m%d') + '.jpg', quality=86, optimize=True)
  print('ok', n)
