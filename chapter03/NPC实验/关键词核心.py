"""与HTML相同的词典分词、TF-IDF、余弦匹配，仅使用标准库。"""
import re
import math
from collections import Counter

WORDS=sorted('铁匠铺 旅馆 溪桥镇 小镇 中央广场 公告栏 石桥 蓝色 屋顶 送信 任务 领取 打造 修理 装备 休息 住宿 客房 歇脚 哪里 怎么 位置 介绍 什么 请问 可以 你好 小智 每天 几点 营业 开放 全天 现在 已经 路过 找到 终于 开心 着急 打听 地方 一晚 想 不 去 找 的 在 是 我 要 过 了 有 个 能 到'.split(),key=lambda x:-len(x))

def tokenize(text):
    result=[]
    for part in re.findall(r'[\u3400-\u9fff]+|[a-z0-9]+',text.lower()):
        if not re.search(r'[\u3400-\u9fff]',part):
            result.append(part)
            continue
        i=0
        while i<len(part):
            word=next((w for w in WORDS if part.startswith(w,i)),part[i])
            result.append(word)
            i+=len(word)
    return result

def rank(text,config,weighted=True):
    docs=[tokenize(row['question']) for row in config['qa']]
    df=Counter(t for doc in docs for t in set(doc))
    idf={t:math.log((1+len(docs))/(1+n))+1 for t,n in df.items()}
    def vector(tokens):
        return {t:n*(idf[t] if weighted else 1) for t,n in Counter(tokens).items() if t in df}
    tokens=tokenize(text)
    q=vector(tokens)
    norm=lambda v:math.sqrt(sum(x*x for x in v.values()))
    qn=norm(q)
    scores=[]
    for i,doc in enumerate(docs):
        v=vector(doc)
        vn=norm(v)
        score=sum(w*v.get(t,0) for t,w in q.items())/(qn*vn) if qn and vn else 0
        scores.append(dict(index=i,**config['qa'][i],score=score,shared=[t for t in q if t in v]))
    scores.sort(key=lambda x:(-x['score'],x['index']))
    best=scores[0]
    ties=[s for s in scores if abs(s['score']-best['score'])<1e-10] if best['score']>0 else []
    reason,response='matched',best['answer']
    if not qn or best['score']<=0:
        reason,response='no-overlap','我还没有找到足够的词语线索，请再说具体一点。'
    elif best['score']<config['threshold']:
        reason,response='below-threshold','这句话与已有问题匹配得还不够，我暂时不能确定。你能换个说法吗？'
    elif len(ties)>1:
        reason,response='tie','这句话对应多个同分的候选问题，我还不能确定你要问哪一个。请再说具体一点。'
    return dict(input=text,tokens=tokens,terms=[dict(term=t,tf=n,df=df[t],idf=idf.get(t),weight=q.get(t,0)) for t,n in Counter(tokens).items()],scores=scores,weighted=weighted,threshold=config['threshold'],reason=reason,response=response,selected=best['index'] if reason=='matched' else None)
