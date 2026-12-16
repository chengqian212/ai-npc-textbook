"""3.3的逐项解释图与实验一的情绪纠错图。"""
from pathlib import Path
import json
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, Circle

CH=Path(__file__).resolve().parent.parent
OUT=CH/'图片'
OUT.mkdir(exist_ok=True)
plt.rcParams.update({'font.sans-serif':['Microsoft YaHei'],'axes.unicode_minus':False,'font.size':13,'savefig.facecolor':'white'})
INK='#292a42';PURPLE='#5c5abd';BLUE='#ebedfc';GREEN='#e7f4ee';RED='#fff0eb'

def panel(ax,x,y,w,h,text,face=BLUE,size=13):
    ax.add_patch(FancyBboxPatch((x,y),w,h,boxstyle='round,pad=.03,rounding_size=.08',facecolor=face,edgecolor='#babbd2',lw=1.25))
    ax.text(x+w/2,y+h/2,text,ha='center',va='center',fontsize=size,color=INK,linespacing=1.65)

def arrow(ax,a,b,text='',offset=.14):
    ax.annotate('',xy=b,xytext=a,arrowprops=dict(arrowstyle='->',color=PURPLE,lw=1.8))
    if text:ax.text((a[0]+b[0])/2,(a[1]+b[1])/2+offset,text,ha='center',fontsize=11,color=INK)

def canvas(w,h,xmax,ymax,title):
    fig,ax=plt.subplots(figsize=(w,h),layout='constrained')
    ax.set(xlim=(0,xmax),ylim=(0,ymax));ax.axis('off')
    ax.set_title(title,fontsize=17,color=INK,pad=15)
    return fig,ax

def save(fig,name):
    fig.savefig(OUT/name,dpi=180)
    plt.close(fig)

fig,ax=canvas(10,3.7,10,3.7,'一个学习例子，包含句子和人给的标签')
for y,sentence,label,color in [(2.55,'今天很开心','开心',GREEN),(1.5,'我好着急','着急或失落',RED),(.45,'请问旅馆怎么走','平静',BLUE)]:
    panel(ax,.15,y,3.9,.75,sentence,'#f6f6fa',14)
    arrow(ax,(4.1,y+.38),(5.25,y+.38),'人标注',.16)
    panel(ax,5.3,y,2.6,.75,label,color,14)
ax.text(8.7,2.93,'样本',ha='center',fontsize=14,color=INK)
ax.text(8.7,1.88,'＋',ha='center',fontsize=18,color=PURPLE)
ax.text(8.7,.83,'标签',ha='center',fontsize=14,color=INK)
ax.text(4.9,.05,'训练时用标签检查预测；预测新句时，不先把标签告诉网络。',ha='center',fontsize=11.5,color='#53536c')
save(fig,'06_样本与标签.png')

fig,ax=canvas(10,4.3,10,4.3,'“好开心呀”怎样变成网络接收的数字')
panel(ax,.2,3.1,2.5,.8,'输入：好开心呀','#f6f6fa',14)
arrow(ax,(2.8,3.5),(4.2,3.5),'按固定字表计数')
ax.text(6.8,3.5,'同一个字始终放在同一个位置',ha='center',fontsize=12,color=INK)
table=ax.table(cellText=[['字的位置','呀','好','开','心','旅','其余字…'],['原始次数',1,1,1,1,0,0],['缩放后输入','0.5','0.5','0.5','0.5','0','0']],cellLoc='center',bbox=[.03,.25,.94,.42],colWidths=[.19,.12,.12,.12,.12,.12,.21])
table.auto_set_font_size(False);table.set_fontsize(13)
for (r,c),cell in table.get_celld().items():
    cell.set_edgecolor('#c9c9db');cell.set_facecolor(BLUE if r==0 else ('#eff7f4' if r==2 else '#fafaff'))
ax.text(5,.6,'这句有4个已学字，各出现1次；缩放后，各为0.5。',ha='center',fontsize=12,color=INK)
ax.text(5,.15,'没出现的字记0。图中只画部分字的位置，完整输入有131个位置。',ha='center',fontsize=11.5,color='#53536c')
save(fig,'07_文字变数字.png')

fig,ax=canvas(11,5.0,11,5,'一个简化神经元：输入乘权重，加偏置，再作判断')
panel(ax,.1,3.35,2.45,.95,'“开心”出现1次\n输入1＝1','#f6f6fa')
panel(ax,.1,1.75,2.45,.95,'“着急”出现0次\n输入2＝0','#f6f6fa')
arrow(ax,(2.6,3.82),(4.05,3.0),'乘权重0.2',.24)
arrow(ax,(2.6,2.22),(4.05,2.6),'乘权重0.1',-.42)
panel(ax,4.1,2.1,2.2,1.4,'加权汇总\n1×0.2＋0×0.1\n＝0.2',BLUE,12.5)
panel(ax,4.1,.55,2.2,.8,'另加偏置 −0.3',RED,12)
arrow(ax,(5.2,1.4),(5.2,2.05))
arrow(ax,(6.35,2.8),(7.35,2.8))
panel(ax,7.4,2.1,3.3,1.4,'汇总值：−0.1\n没达到0 → 预测为0\n0代表“着急或失落”',RED,12.5)
ax.text(5.5,4.55,'这次输入的原句是“今天很开心”；两个输入数由数词次数得到。',ha='center',fontsize=12,color=INK)
ax.text(8.9,1.35,'人给的标签：1＝开心\n预测0与标签1不一致',ha='center',va='center',fontsize=13,color='#a44e37',linespacing=1.7)
ax.text(5.5,.1,'本图先只用两条词语线索和两类情绪，供实验一解释一次判断。',ha='center',fontsize=11.5,color='#53536c')
save(fig,'08_神经元怎样判断.png')

data=json.loads((CH/'NPC实验/初始模型.json').read_text(encoding='utf-8'))
ns={}
exec((CH/'NPC实验/情绪核心.py').read_text(encoding='utf-8'),ns)
scores=ns['predict']('好开心呀',data['model'])['scores']
fig,ax=canvas(10.5,6.4,12,6.5,'完整小网络：以训练后的“好开心呀”为例')
ax.text(1.25,5.75,'① 输入层\n把字计数缩放后送入',ha='center',fontsize=13,color=INK)
ax.text(5.1,5.75,'② 隐藏层\n10个单元分别计算',ha='center',fontsize=13,color=INK)
ax.text(9.35,5.75,'③ 输出层\n比较3类分数',ha='center',fontsize=13,color=INK)
inputs=[(2,4.75),(2,3.9),(2,3.05),(2,2.2)]
hidden=[(5.1,4.75),(5.1,3.9),(5.1,3.05),(5.1,2.2)]
outputs=[(8.0,4.5),(8.0,3.35),(8.0,2.2)]
for a in inputs:
    for b in hidden:ax.annotate('',xy=(b[0]-.16,b[1]),xytext=(a[0]+.16,a[1]),arrowprops=dict(arrowstyle='->',color='#dedeee',lw=.7),zorder=1)
for a in hidden:
    for b in outputs:ax.annotate('',xy=(b[0]-.16,b[1]),xytext=(a[0]+.16,a[1]),arrowprops=dict(arrowstyle='->',color='#dedeee',lw=.7),zorder=1)
for group in [inputs,hidden,outputs]:
    for x,y in group:ax.add_patch(Circle((x,y),.16,color=PURPLE if group is hidden else '#c5c8ec',zorder=2))
for (x,y),label in zip(inputs,['呀：0.5','好：0.5','开：0.5','心：0.5']):ax.text(x-.3,y,label,ha='right',va='center',fontsize=12,color=INK)
for (x,y),label,score in zip(outputs,['开心','着急或失落','平静'],scores):
    ax.text(x+.3,y,label+'  '+f'{score:.4f}',va='center',fontsize=13,color=INK)
ax.text(10,1.7,'④ 最高分是开心\n采用类别：开心',ha='center',fontsize=12.5,color=PURPLE,linespacing=1.7)
ax.text(1.3,1.65,'其余127个位置为0',ha='center',fontsize=11,color='#53536c')
ax.text(5.1,1.65,'这里只画4个，另外6个省略',ha='center',fontsize=11,color='#53536c')
panel(ax,.3,.15,11.3,1.0,'每个隐藏单元内部：按自己的连接权重汇总 → 加自己的偏置 → ReLU\nReLU把负数变成0，例如 −0.4 → 0；非负数保留，例如 0.6 → 0.6。','#f5f5fa',12)
save(fig,'02_小网络.png')

fig,ax=canvas(11,5.3,11,5.3,'训练时调整参数，预测时使用已有参数')
ax.text(.2,4.75,'训练一轮',fontsize=14,color=PURPLE,weight='bold')
panel(ax,.2,3.3,2.0,1.0,'45条训练句\n文字 → 数字','#f6f6fa',12.5)
panel(ax,2.9,3.3,2.0,1.0,'当前小网络\n算出三类分数',BLUE,12.5)
panel(ax,5.7,3.3,2.1,1.0,'与人给标签比较\n计算损失',RED,12)
panel(ax,5.7,4.55,2.1,.4,'标签：开心等',GREEN,11.5)
arrow(ax,(2.25,3.8),(2.85,3.8));arrow(ax,(4.95,3.8),(5.65,3.8));arrow(ax,(6.75,4.5),(6.75,4.33))
arrow(ax,(6.75,3.25),(6.75,2.65))
arrow(ax,(6.75,2.65),(3.9,2.65),'根据差别，计算参数调整',-.34)
arrow(ax,(3.9,2.65),(3.9,3.25))
ax.text(9.25,3.75,'更新两层的\n权重与偏置\n再算下一轮',ha='center',va='center',fontsize=12.5,linespacing=1.8,color=INK)
ax.text(.2,1.95,'预测一句',fontsize=14,color=PURPLE,weight='bold')
panel(ax,.2,.65,2.0,.95,'新句子\n文字 → 数字','#f6f6fa',12.5)
panel(ax,2.9,.65,2.0,.95,'训练好的网络\n参数保持不变',BLUE,12)
panel(ax,5.7,.65,2.1,.95,'三类分数\n选择最高分',GREEN,12.5)
arrow(ax,(2.25,1.12),(2.85,1.12));arrow(ax,(4.95,1.12),(5.65,1.12))
ax.text(9.25,1.15,'不先给正确标签\n不更新参数',ha='center',va='center',fontsize=12.5,linespacing=1.8,color=INK)
ax.text(5.5,.1,'观察句的参考标签只用来核对结果，不参与训练更新。',ha='center',fontsize=11.5,color='#53536c')
save(fig,'09_训练与预测.png')

fig,ax=canvas(11,5.1,11,5.1,'实验一：用“今天很开心”纠正一次情绪判断')
panel(ax,.2,3.9,10.5,.7,'同一句输入：“开心”1次、“着急”0次；人给的正确标签一直是1＝开心。','#f6f6fa',12.5)
panel(ax,.2,1.8,4.1,1.55,'调整前\n权重：0.2、0.1；偏置：−0.3\n1×0.2＋0×0.1−0.3＝−0.1\n预测0＝着急或失落，与标签1不符',RED,12)
panel(ax,6.6,1.8,4.1,1.55,'调整后\n权重：0.7、0.1；偏置：0.2\n1×0.7＋0×0.1＋0.2＝0.9\n预测1＝开心，与标签1一致',GREEN,12)
arrow(ax,(4.4,2.55),(6.5,2.55),'用标签与预测的差别',.35)
ax.text(5.45,1.75,'程序计算调整量',ha='center',fontsize=11.5,color=PURPLE)
panel(ax,.2,.2,10.5,1.0,'再检查“我好着急”：原先预测0，调整后却预测1，变错了。\n权重和偏置由不同句子共用，所以纠正一句之后，还要检查其他句子。',BLUE,12)
save(fig,'10_情绪纠错前后.png')
print('已生成样本、数字输入、神经元、多层网络、训练预测和纠错6幅图。')
