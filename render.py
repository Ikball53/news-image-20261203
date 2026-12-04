from PIL import Image, ImageDraw, ImageFont
import textwrap, math
W=H=1024
img=Image.new('RGB',(W,H),(250,247,238)); d=ImageDraw.Draw(img)
B='/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'; R='/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'
def f(p,s): return ImageFont.truetype(p,s)
RED=(190,18,28); DARK=(22,24,32); GOLD=(245,183,49)
# header
d.rectangle([0,0,W,118],fill=RED)
d.text((28,14),'WORLD NEWS',font=f(B,54),fill='white')
d.text((30,76),'Thursday 3 December 2026  •  One front page, the whole planet',font=f(B,21),fill=(255,225,180))
d.ellipse([905,16,995,106],outline='white',width=4)
for i in range(5): d.arc([905+i*10,16,995-i*10,106],90,270,fill='white',width=2)
d.line([905,61,995,61],fill='white',width=3)
# lead box
d.rectangle([22,132,610,438],fill='white',outline=(210,205,190),width=2)
d.rectangle([22,132,610,164],fill=DARK); d.text((36,138),'LEAD STORY — UKRAINE',font=f(B,19),fill=GOLD)
d.multiline_text((36,174),'Russian strikes kill\n24 across Ukraine',font=f(B,42),fill=DARK,spacing=2)
d.multiline_text((36,282),'German embassy and National Opera\ndamaged in Kyiv; a shopping-centre\nstrike then killed four more people.\nKharkiv bus station: six dead.\nBerlin summons envoy.',font=f(R,21),fill=(55,58,66),spacing=5)
# simple skyline illustration
for x,h in [(470,70),(505,105),(545,60),(575,90)]:
    d.rectangle([x,438-h,x+34,438],fill=(70,80,100))
    for yy in range(438-h+12,425,18): d.rectangle([x+7,yy,x+15,yy+8],fill=GOLD)
d.polygon([(445,438),(490,385),(530,438)],fill=(120,120,125))
d.ellipse([545,180,600,235],fill=(255,140,40)); d.ellipse([560,195,590,225],fill=(255,205,60))
# map right
d.rectangle([626,132,1002,438],fill=(205,228,242),outline=(170,190,205),width=2)
d.text((642,140),'WHERE IT HAPPENED',font=f(B,18),fill=DARK)
# stylised continents
land=(238,220,170)
for box in [(645,185,760,275),(700,285,775,410),(790,180,855,245),(800,250,880,360),(850,175,985,280),(905,320,985,390)]:
    d.ellipse(box,fill=land)
dots=[(735,225),(820,205),(835,285),(930,220),(955,345),(705,320),(855,330),(790,300),(675,240),(900,260)]
for x,y in dots: d.ellipse([x-7,y-7,x+7,y+7],fill=RED,outline='white',width=2)
d.text((642,408),'Red dots = story locations',font=f(R,16),fill=(70,80,95))
# ALSO
d.rectangle([22,452,1002,492],fill=RED); d.text((36,459),'ALSO TODAY — 18 MORE STORIES',font=f(B,24),fill='white')
items=[
("MAURITANIA","224 feared dead after migrant boat from Senegal capsizes off coast",['green','gold','red']),
("CHINA","Kim Jong Un wraps up first state visit, tours Tianjin port",['red','red','red']),
("GAZA","Winter storm floods 20,000 tents; five-year-old boy drowns",['black','white','green']),
("NEPAL","3,915 people missing since August floods declared dead",['blue','red','blue']),
("INDIA","Parliament passes bills to expand legislature, redraw map 177\u201365",['orange','white','green']),
("DENMARK","Signs nuclear-deterrence declaration with France",['red','white','red']),
("USA","Nvidia chief Huang testifies to Senate on AI chips and China",['red','white','blue']),
("USA","Senate unanimously passes second Epstein files bill",['red','white','blue']),
("IRAN","Tanker explodes on sea mine leaving Strait of Hormuz, IRGC says",['green','white','red']),
("ISRAEL","Eisenkot coalition bid back on track after lawmakers break ranks",['blue','white','blue']),
("SUDAN","UAE quits Quad mediation group; Khartoum welcomes exit",['red','white','black']),
("UN","Famine alerts flash red in Sudan, South Sudan and Somalia",['blue','white','blue']),
("CLIMATE","WMO: strongest El Ni\u00f1o on record, to last into 2027",['orange','gold','orange']),
("NORWAY","Nobel Peace Prize committee chair removed from post",['red','blue','red']),
("S. KOREA","Ex-first lady Kim Keon-hee\u2019s five-year sentence upheld",['white','red','blue']),
("CRYPTO","Bitcoin falls about 14% in a day; market drops under $2 trillion",['orange','white','orange']),
("AI","Cognition raises $3bn at $78bn valuation",['purple','white','purple']),
("MUSIC","Bad Bunny tops Spotify Wrapped for a record fifth time",['red','white','blue']),
]
colw=326; rowh=86; x0=22; y0=500
for i,(place,text,cols) in enumerate(items):
    cx=x0+(i%3)*colw; cy=y0+(i//3)*rowh
    d.rectangle([cx,cy,cx+colw-8,cy+rowh-6],fill='white',outline=(215,210,195))
    d.text((cx+10,cy+6),place,font=f(B,15),fill=RED)
    wrapped='\n'.join(textwrap.wrap(text,width=34)[:3])
    d.multiline_text((cx+10,cy+26),wrapped,font=f(R,15),fill=DARK,spacing=2)
    # flag strip under item text (right-bottom)
    fx,fy=cx+colw-58,cy+rowh-24
    for j,c in enumerate(cols): d.rectangle([fx,fy+j*5,fx+42,fy+j*5+5],fill=c)
    d.rectangle([fx,fy,fx+42,fy+15],outline=(150,150,150))
d.text((28,1000),'Sources: Reuters, AP, BBC, Al Jazeera, WMO, UN — reported 3 Dec 2026',font=f(R,15),fill=(110,110,110))
img.save('/home/hatch/workspace/makefun/news-image-20261203/entry.png',optimize=True)
print('saved')
