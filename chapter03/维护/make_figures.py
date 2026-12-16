"""本章原创教学图，曲线只使用实际训练记录。"""
from pathlib import Path
import json
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, Circle

CH=Path(__file__).resolve().parent.parent
OUT=CH/'图片'
OUT.mkdir(exist_ok=True)
plt.rcParams.update({'font.sans-serif':['Microsoft YaHei'],'axes.unicode_minus':False,'font.size':12,'savefig.facecolor':'white'})
PURPLE='#5c5abd'
INK='#292a42'
BLUE='#e9edfc'

def box(ax,x,y,w,h,text,color=BLUE):
    ax.add_patch(FancyBboxPatch((x,y),w,h,boxstyle='round,pad=0.02,rounding_size=0.08',facecolor=color,edgecolor='#bbb9d4',lw=1.4))
    ax.text(x+w/2,y+h/2,text,ha='center',va='center',color=INK,fontsize=12,linespacing=1.6)

def arrow(ax,start,end,text=None):
    ax.annotate('',xy=end,xytext=start,arrowprops=dict(arrowstyle='->',lw=1.8,color=PURPLE))
    if text:
        ax.text((start[0]+end[0])/2,(start[1]+end[1])/2+.12,text,ha='center',color=INK,fontsize=10)

fig,ax=plt.subplots(figsize=(11,4.1),layout='constrained')
ax.set(xlim=(0,11),ylim=(0,4));ax.axis('off')
box(ax,.1,1.5,1.65,1,'玩家的一句话')
box(ax,2.4,2.35,2.45,1.1,'字计数 → 小网络\n判断情绪类别')
box(ax,5.5,2.35,2.3,1.1,'按类别选台词\n人预先准备')
box(ax,2.4,.35,5.4,1.1,'第二章地点匹配\n与标准问题比较，取出原有答案',color='#f1f1f6')
box(ax,8.6,1.5,2.1,1,'按人工规则组合\n得到最终回复')
arrow(ax,(1.75,2.2),(2.4,2.9));arrow(ax,(1.75,1.8),(2.4,.9))
arrow(ax,(4.85,2.9),(5.5,2.9));arrow(ax,(7.8,2.9),(8.6,2.2));arrow(ax,(7.8,.9),(8.6,1.8))
ax.set_title('情绪判断与地点问答分别处理，再组合回复',color=INK,pad=12)
fig.savefig(OUT/'01_回复流程.png',dpi=180);plt.close(fig)

# 多层网络图由下方逐项教学图模块生成。

history=json.loads((CH/'NPC实验/初始模型.json').read_text(encoding='utf-8'))['history']
x=[h['epoch'] for h in history]
fig,axes=plt.subplots(1,2,figsize=(10,3.8),layout='constrained')
axes[0].plot(x,[h['loss'] for h in history],marker='o',color=PURPLE,lw=2)
axes[0].set(xlabel='训练轮数',ylabel='平均训练损失',title='与训练标签的差别在减小',ylim=(0,1.2))
axes[1].plot(x,[h['correct'] for h in history],marker='s',color='#287b85',lw=2)
axes[1].set(xlabel='训练轮数',ylabel='训练集分对条数（共45条）',title='训练例子逐渐分对',ylim=(0,48),yticks=[0,15,30,45])
for a in axes:
    a.grid(axis='y',alpha=.22);a.spines[['top','right']].set_visible(False)
axes[0].annotate('400轮：约0.0100',xy=(400,history[-1]['loss']),xytext=(165,.43),arrowprops=dict(arrowstyle='->',color='#777'),fontsize=11)
fig.savefig(OUT/'03_真实训练曲线.png',dpi=180);plt.close(fig)

fig,ax=plt.subplots(figsize=(10.5,3.4),layout='constrained')
ax.set(xlim=(0,10.5),ylim=(0,3.4));ax.axis('off')
ax.plot([1.6,8.9],[1.9,1.9],color=PURPLE,lw=2)
entries=[(1.6,'1943','McCulloch、Pitts','用简化神经元网络\n研究逻辑计算'),(5.25,'1958','Rosenblatt','感知机\n从例子调整连接权重'),(8.9,'1986','Rumelhart、Hinton、Williams','反向传播的代表性论文\n训练多层网络')]
for x,year,name,note in entries:
    ax.scatter([x],[1.9],s=90,color=PURPLE,zorder=3)
    ax.text(x,2.4,year,ha='center',fontsize=19,color=PURPLE,weight='bold')
    ax.text(x,1.5,name,ha='center',fontsize=10.5)
    ax.text(x,.7,note,ha='center',fontsize=11,linespacing=1.6)
ax.text(5.25,3.1,'三个代表性工作；年份间距不按比例',ha='center',fontsize=12,color=INK)
fig.savefig(OUT/'05_历史线索.png',dpi=180);plt.close(fig)
print('已生成4张原创图，训练曲线取自实际记录。')

import runpy
runpy.run_path(str(Path(__file__).with_name("make_teaching_figures.py")),run_name="__main__")
