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
  # 島主 12/25：主角是「宜」和「忌」，日期是配角
  jq = l.getJieQi(); lun = '農曆' + l.getMonthInChinese().translate(T2) + '月' + l.getDayInChinese() + (('・' + jq.translate(T2)) if jq else (('・' + moon(l.getDay())) if moon(l.getDay()) else ''))
  ctext(d, yr + '年　' + l.getYearInGanZhi().translate(T2) + '年【' + l.getYearShengXiao().translate(T2) + '年】', 120, SER(30), MU, 6)
  ctext(d, day.strftime('%Y.%m.%d ') + WKE[day.weekday()] + '　' + str(day.month) + '月' + str(day.day) + '日 星期' + WK[day.weekday()], 172, SAN(28), MU, 1)
  ctext(d, lun, 216, SAN(26), MU, 2)
  # 宜：超大單字＋一句
  f = SER(330); bb = d.textbbox((0, 0), '宜', font=f); d.text(((W - (bb[2] - bb[0])) / 2 - bb[0], 300 - bb[1]), '宜', font=f, fill=FG)
  y = h[0]; fs = 92 if len(y) <= 6 else 80 if len(y) <= 8 else 66
  ctext(d, y, 680, SER(fs), FG, 12)
  d.line((330, 850, W - 330, 850), fill=(150, 162, 154), width=2)
  # 忌：大字（杏色）
  f = SER(200); bb = d.textbbox((0, 0), '忌', font=f); d.text(((W - (bb[2] - bb[0])) / 2 - bb[0], 910 - bb[1]), '忌', font=f, fill=AC)
  ctext(d, h[1], 1150, SER(64), AC, 10)
  ctext(d, '「' + h[2] + '」', 1290, SAN(26), MU, 1)
  ctext(d, 'PAUSE SPACE  空白空拍', 1340, SAN(22), (140, 156, 147), 3)
  return im, idx
if __name__ == '__main__':
  start = datetime.date.fromisoformat(sys.argv[1]) if len(sys.argv) > 1 else datetime.date.today()
  n = int(sys.argv[2]) if len(sys.argv) > 2 else 1
  for i in range(n):
    day = start + datetime.timedelta(days=i); im, idx = render(day)
    im.save(ROOT + 'kv/cal/' + day.strftime('%Y%m%d') + '.jpg', quality=86, optimize=True)
  print('ok', n)
