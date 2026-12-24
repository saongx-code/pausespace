# 滿月儀式結尾限動：封面＋每格 2 則故事＋結尾。用法：python3 moonend.py stories.json outdir [photo.jpg]
import json, sys, os
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageOps
K=os.path.dirname(os.path.abspath(__file__))+'/'
W,H=1080,1920;BG=(52,68,61);FG=(243,239,230);AC=(227,195,166);MU=(190,186,176)
S=lambda n:ImageFont.truetype(K+'NotoSerifTC-Light.ttf',n);T=lambda n:ImageFont.truetype(K+'NotoSansTC.ttf',n)
def base(photo=None):
  if photo:
    im=ImageOps.fit(Image.open(photo).convert('RGB'),(W,H)).filter(ImageFilter.GaussianBlur(2))
    im=Image.blend(im,Image.new('RGB',(W,H),BG),0.62)
  else:
    im=Image.new('RGB',(W,H),BG);g=Image.new('L',(W,H),0);ImageDraw.Draw(g).ellipse((340,120,740,520),fill=110);g=g.filter(ImageFilter.GaussianBlur(80))
    im=Image.composite(Image.new('RGB',(W,H),(105,120,108)),im,g)
  return im
def c(d,t,y,f,fill=FG,sp=0):
  w=d.textlength(t,font=f)+sp*(len(t)-1);x=(W-w)/2
  for ch in t: d.text((x,y),ch,font=f,fill=fill);x+=d.textlength(ch,font=f)+sp
def wrap(t,n):
  L=[];cur=''
  for ch in t:
    if len(cur)>=n and ch not in '，。、！？；：」）…': L.append(cur);cur=''
    cur+=ch
  if cur: L.append(cur)
  return L
def main(js,out,photo=None):
  st=[x.strip() for x in json.load(open(js,encoding='utf8')) if x.strip()];os.makedirs(out,exist_ok=True);n=0
  im=base(photo);d=ImageDraw.Draw(im);d.ellipse((450,240,630,420),fill=(240,232,214))
  c(d,'12.24  CHRISTMAS EVE  ×  FULL MOON',560,S(28),AC,3);c(d,'今年，',760,S(78),FG,8);c(d,'我最感謝自己的那一刻',870,S(70),FG,6)
  c(d,'平安夜滿月儀式・%d 個人的故事'%len(st),1060,T(34),MU,3);c(d,'PAUSE SPACE  空白空拍',1780,S(28),MU,4)
  n+=1;im.save(f'{out}/{n:02d}.png')
  for i in range(0,len(st),2):
    im=base(photo);d=ImageDraw.Draw(im);d.ellipse((510,190,570,250),fill=(240,232,214))
    hh=sum(len(wrap(x[:110],15))*int(S(50 if len(x[:110])<45 else 42).size*1.6)+230 for x in st[i:i+2]);y=max(400,(H-hh)//2)
    for s in st[i:i+2]:
      s=s[:110];L=wrap(s,15);f=S(50 if len(s)<45 else 42)
      d.text((150,y-40),'「',font=S(70),fill=AC)
      for line in L: d.text((180,y+40),line,font=f,fill=FG);y+=int(f.size*1.6)
      y+=60;d.text((W-330,y),'— 島民・匿名',font=T(28),fill=MU);y+=170
    c(d,'平安夜滿月儀式',1780,S(28),MU,4);n+=1;im.save(f'{out}/{n:02d}.png')
  im=base(photo);d=ImageDraw.Draw(im);d.ellipse((450,240,630,420),fill=(240,232,214))
  for k,t in enumerate(['謝謝今晚的你們','把自己好好地','帶進下一年']): c(d,t,720+k*120,S(70),FG,8)
  c(d,'下一個滿月，島上見 🌙'.replace(' 🌙',''),1120,T(38),AC,4);c(d,'PAUSE SPACE  空白空拍',1780,S(28),MU,4)
  n+=1;im.save(f'{out}/{n:02d}.png');print(n,'frames')
if __name__=='__main__': main(sys.argv[1],sys.argv[2],sys.argv[3] if len(sys.argv)>3 else None)
