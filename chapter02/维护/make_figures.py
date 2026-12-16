"""用程序绘制本章机制示意，不使用历史照片或合成网页截图。"""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
import json,sys
HERE=Path(__file__).resolve().parent
CH=HERE.parent
sys.path.insert(0,str(CH/'NPC实验'))
from 关键词核心 import rank
FONT='C:/Windows/Fonts/msyh.ttc'
BOLD='C:/Windows/Fonts/msyhbd.ttc'
def font(size,bold=False):return ImageFont.truetype(BOLD if bold else FONT,size)
def canvas(title,subtitle):
    im=Image.new('RGB',(1500,640),'#f5f4fb');d=ImageDraw.Draw(im)
    d.text((60,40),title,font=font(40,True),fill='#282240')
    d.text((60,105),subtitle,font=font(25),fill='#655d78')
    return im,d
def center(d,box,text,size=28,bold=False,color='#30274d'):
    x,y,w,h=box;f=font(size,bold);b=d.multiline_textbbox((0,0),text,font=f,spacing=14,align='center')
    d.multiline_text((x+(w-(b[2]-b[0]))/2,y+(h-(b[3]-b[1]))/2-4),text,font=f,fill=color,spacing=14,align='center')
im,d=canvas('小智怎样从一句话选出答案','本章比较标准问题，取出它关联的已有答案')
texts=['输入问题','拆成词','统计词频\n计算权重','比较每条\n标准问题','通过判断\n取对应答案']
for i,t in enumerate(texts):
    x=60+i*282;d.rounded_rectangle((x,235,x+240,395),radius=20,fill='#e8e3f7',outline='#beb0dd',width=2)
    center(d,(x,235,240,160),t,29,True)
    if i<4:
        d.line((x+250,315,x+270,315),fill='#8269b6',width=4);d.polygon([(x+270,315),(x+260,308),(x+260,322)],fill='#8269b6')
d.rounded_rectangle((900,475,1450,560),radius=15,fill='#fff1dd',outline='#ddb675',width=2)
center(d,(900,475,550,85),'没有共同词／低于阈值／最高分并列 → 追问',23)
d.line((1308,403,1308,468),fill='#b48a4d',width=3)
d.text((60,495),'问答库、词典与选择规则由人准备。',font=font(26),fill='#655d78')
d.text((60,540),'词语权重根据当前问答库统计。',font=font(26),fill='#655d78')
im.save(CH/'图片/01_加权匹配流程.png')
config=json.loads((CH/'NPC实验/问答库.json').read_text(encoding='utf-8'))
tr=rank('请问溪桥镇的铁匠铺可以修理装备',config)
terms={x['term']:x for x in tr['terms']}
im,d=canvas('同一个词，为什么得到这样的分量','当前库有9条标准问题；下列三个词在本次输入中各出现1次')
for i,term in enumerate(['请问','铁匠铺','修理']):
    x=60+i*475;t=terms[term];shade='#e7e0f7' if t['df']==3 else '#d6eae8'
    d.rounded_rectangle((x,205,x+430,535),radius=24,fill=shade)
    center(d,(x,235,430,60),term,44,True)
    center(d,(x,330,430,50),f'出现在 {t["df"]} / 9 条问题中',28)
    center(d,(x,405,430,50),f'本句权重 {t["weight"]:.4f}',29,True)
d.text((60,570),'“铁匠铺”和“请问”在这份库中同样常见；地点词不会自动获得更高权重。',font=font(25),fill='#655d78')
im.save(CH/'图片/02_词语权重对照.png')
print('已生成两幅机制图，数字取自当前真实内核。')
