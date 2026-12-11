"""与网页相同的字计数、ReLU网络、softmax和全批量梯度下降。只用标准库。"""
import math
import re
from collections import Counter

LABELS=['开心','着急或失落','平静']
LINES=['真替你高兴！愿你在溪桥镇玩得开心。','听起来这一路不太顺利。先歇一歇，需要帮忙可以告诉我。','']

def chars(text):
    return re.findall(r'[\u3400-\u9fff a-z0-9]',text.lower().replace(' ',''))

def features(text,vocab):
    counts=Counter(chars(text))
    raw=[counts[c] for c in vocab]
    norm=math.sqrt(sum(v*v for v in raw))
    return dict(x=[v/norm if norm else 0 for v in raw],counts=[dict(char=c,count=n) for c,n in zip(vocab,raw) if n],unknown=[c for c in counts if c not in vocab])

def create(samples):
    vocab=sorted(set(c for r in samples for c in chars(r['text'])))
    seed=17
    def random():
        nonlocal seed
        seed=(1664525*seed+1013904223)&0xffffffff
        return seed/4294967296
    return dict(vocab=vocab,hidden=10,epochs=0,w1=[[(random()-.5)*.6 for _ in range(10)] for _ in vocab],b1=[.05]*10,w2=[[(random()-.5)*.6 for _ in LABELS] for _ in range(10)],b2=[0.]*3)

def forward(x,m):
    z=[b+sum(v*m['w1'][i][j] for i,v in enumerate(x)) for j,b in enumerate(m['b1'])]
    h=[max(0,v) for v in z]
    logits=[b+sum(v*m['w2'][j][k] for j,v in enumerate(h)) for k,b in enumerate(m['b2'])]
    top=max(logits)
    e=[math.exp(v-top) for v in logits]
    total=sum(e)
    return dict(z=z,h=h,scores=[v/total for v in e])

def predict(text,m):
    f=features(text,m['vocab'])
    out=forward(f['x'],m)
    index=out['scores'].index(max(out['scores']))
    return dict(**f,**out,index=index,label=LABELS[index] if f['counts'] else '无法判断')

def epoch(m,samples):
    g1=[[0.]*10 for _ in m['vocab']]
    gb1=[0.]*10
    g2=[[0.]*3 for _ in range(10)]
    gb2=[0.]*3
    for row in samples:
        x=features(row['text'],m['vocab'])['x']
        out=forward(x,m)
        y=LABELS.index(row['label'])
        delta=[v-int(k==y) for k,v in enumerate(out['scores'])]
        dh=[sum(d*m['w2'][j][k] for k,d in enumerate(delta)) if v>0 else 0 for j,v in enumerate(out['z'])]
        for k in range(3):
            gb2[k]+=delta[k]
            for j in range(10):
                g2[j][k]+=out['h'][j]*delta[k]
        for j in range(10):
            gb1[j]+=dh[j]
            for i in range(len(x)):
                g1[i][j]+=x[i]*dh[j]
    rate=.35/len(samples)
    for i in range(len(m['vocab'])):
        for j in range(10):
            m['w1'][i][j]-=rate*g1[i][j]
    for j in range(10):
        m['b1'][j]-=rate*gb1[j]
        for k in range(3):
            m['w2'][j][k]-=rate*g2[j][k]
    for k in range(3):
        m['b2'][k]-=rate*gb2[k]
    m['epochs']+=1

def metrics(m,rows):
    loss=0
    correct=0
    per_class=[dict(label=l,correct=0,total=0) for l in LABELS]
    predictions=[]
    for r in rows:
        p=predict(r['text'],m)
        y=LABELS.index(r['label'])
        ok=p['label']==r['label']
        loss-=math.log(max(1e-15,p['scores'][y]))
        correct+=int(ok)
        per_class[y]['total']+=1
        per_class[y]['correct']+=int(ok)
        predictions.append(dict(text=r['text'],expected=r['label'],predicted=p['label'],scores=p['scores'],correct=ok))
    return dict(loss=loss/len(rows),correct=correct,total=len(rows),perClass=per_class,predictions=predictions)

def train(rows,epochs=400):
    model=create(rows)
    history=[]
    for i in range(epochs+1):
        if i in [0,1,20,100,200,400] or i==epochs:
            history.append(dict(epoch=i,**metrics(model,rows),weight=model['w1'][0][0]))
        if i<epochs:
            epoch(model,rows)
    return dict(model=model,history=history)

def respond(text,m,qa):
    # rank由第二章的关键词核心提供；网络只决定情绪类别。
    emotion=predict(text,m)
    location=rank(text,qa)
    if not emotion['counts']:
        response='这句话还没有足够的已学字词，请再说具体一点。'
        rule='没有有效特征，提示补充'
    elif emotion['label']=='平静':
        response=location['response']
        rule='平静类，使用地点问答'
    else:
        response=LINES[emotion['index']]
        asked=bool(re.search(r'怎么|哪里|在哪|几点|能否|可以|任务|想去|要去|想找|想休息|想住',text))
        if asked:
            response+='\n'+location['response']
        rule='情绪台词加地点问答（人工组合规则）' if asked else '只回应心情（人工组合规则）'
    return dict(input=text,emotion=emotion,location=location,response=response,rule=rule)
