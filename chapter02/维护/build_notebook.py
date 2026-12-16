from pathlib import Path
import json, io, contextlib, uuid, re

here=Path(__file__).resolve().parent
out=here.parent/'NPC实验'
core=(out/'关键词核心.py').read_text(encoding='utf-8')
config=json.loads((out/'问答库.json').read_text(encoding='utf-8'))
cells=[]
def md(s):
    s=re.sub(r'(?<=\S)(\*\*[^*\n]+\*\*)',r' \1',s)
    s=re.sub(r'(\*\*[^*\n]+\*\*)(?=\S)',r'\1 ',s)
    cells.append(dict(cell_type='markdown',id=uuid.uuid4().hex[:8],metadata={},source=s.splitlines(True)))
def code(s):cells.append(dict(cell_type='code',id=uuid.uuid4().hex[:8],metadata={},source=s.splitlines(True),execution_count=None,outputs=[]))
md('''# 第2章 NPC分解实验材料

本文件保留三个分解实验供复用，完整教材见[第2章正文](https://github.com/chengqian212/ai-npc-textbook/blob/main/chapter02/Notebook/%E7%AC%AC02%E7%AB%A0_%E5%85%B3%E9%94%AE%E8%AF%8DNPC.ipynb)。三个实验解释同一个HTML作品的分词、加权匹配、选择与拒答。

连接好了Notebook，单击代码单元，按 **Shift+Enter** 运行。不需要编写或修改代码。

先在课堂展示的完整作品中选择**第一版·台词规则**。有上一节保存的`.npc.json`时，点第一版里的“导入作品”，选择实际保存的配置，再问“我路过铁匠铺，现在想去旅馆”。保留本次回复与命中依据，随后切到第二版用同一句话比较。作品配置与导出的对话不是同一种文件：旧对话用页首“回看导出的对话”打开。

下面使用网页初始的9条问答和同一词典，没有把开场句补进库，也没有同义词替换。网页自行补库以后，结果可能与这里不同。''')
md('''## 准备好的运行框架

下面完整提供词典、问答库与评分函数，运行一次即可。无需逐行阅读；后面三个实验直接展示要观察的处理。这里用固定词典从左到右优先匹配较长词，未知汉字暂按单字保留。这是简化分词器，不代表所有中文分词方法。复杂计算不作为掌握要求。''')
code(core+'\n配置 = '+repr(config)+'\nprint("已准备", len(配置["qa"]), "条标准问题，可以开始实验。")\n')
md('''## 实验一：一句话被拆成哪些词

对应网页的输入处理。先预测“铁匠铺”会不会被拆开，再运行，检查两个地点词和“不”。词被保留下来，并不表示程序知道“不去”该否定哪一个地点。''')
code('''for 原句 in ["我路过铁匠铺，现在想去旅馆", "请问小镇的旅馆在哪里", "我不去铁匠铺，我要找旅馆"]:
    词语 = []
    for 连续文字 in re.findall(r"[\\u3400-\\u9fff]+|[a-z0-9]+", 原句.lower()):
        位置 = 0
        while 位置 < len(连续文字):
            匹配词 = 连续文字[位置]
            for 候选词 in WORDS:
                if 连续文字.startswith(候选词, 位置):
                    匹配词 = 候选词
                    break
            词语.append(匹配词)
            位置 += len(匹配词)
    assert 词语 == tokenize(原句)
    print(原句)
    print(" / ".join(词语))
''')
md('''## 实验二：同一份库，加权前后怎样选

对应网页的权重与候选分数。输入“请问溪桥镇的铁匠铺可以修理装备”。看“请问”“溪桥镇”等共同词和“修理”“装备”的统计，比较不加权时哪些候选并列、加权后谁排在前面。下面的对数和余弦计算已经给全，只需看中间结果，不要求记公式。''')
code('''问题 = "请问溪桥镇的铁匠铺可以修理装备"
标准问题的词 = [tokenize(行["question"]) for 行 in 配置["qa"]]
文档频率 = Counter()
for 一条问题 in 标准问题的词:
    for 词 in set(一条问题):
        文档频率[词] += 1
逆文档频率 = {词: math.log((1 + len(标准问题的词)) / (1 + 次数)) + 1
              for 词, 次数 in 文档频率.items()}
print("词 | 本句次数TF | 含词问题数DF | IDF")
for 词, 次数 in Counter(tokenize(问题)).items():
    print(词, 次数, 文档频率[词], round(逆文档频率.get(词, 0), 4))

for 使用权重 in [False, True]:
    def 表示(词列表):
        return {词: 次数 * (逆文档频率[词] if 使用权重 else 1)
                for 词, 次数 in Counter(词列表).items() if 词 in 文档频率}
    输入表示 = 表示(tokenize(问题))
    候选得分 = []
    for 序号, 词列表 in enumerate(标准问题的词):
        候选表示 = 表示(词列表)
        共同贡献 = sum(权重 * 候选表示.get(词, 0) for 词, 权重 in 输入表示.items())
        两边长度 = math.sqrt(sum(x*x for x in 输入表示.values())) * math.sqrt(sum(x*x for x in 候选表示.values()))
        分数 = 共同贡献 / 两边长度 if 两边长度 else 0
        候选得分.append((序号, 分数))
    print("\\nTF-IDF加权" if 使用权重 else "\\n不加权（词频）")
    for 序号, 分数 in sorted(候选得分, key=lambda x: (-x[1], x[0])):
        print(round(分数, 4), 配置["qa"][序号]["question"])
    for 序号, 分数 in 候选得分:
        完整结果 = rank(问题, 配置, 使用权重)
        assert abs(分数 - next(s["score"] for s in 完整结果["scores"] if s["index"] == 序号)) < 1e-12
''')
md('''## 实验三：分数何时变成答案

对应网页的选择与拒答。完整评分函数提供候选，下面的条件判断直接展示是否采用它：没有共同词、低于阈值、最高分并列，都不会任意选第一条。先比较“旅馆在哪里”和“有没有地方歇脚”在0.22、0.70、0.95三档阈值下的变化：哪些有用答案被保留，哪些错配被拦住，哪些可回答的问题却得到追问；再看开场原句、相近新句和未知输入。提高阈值没有增加知识，候选分数也不会因此提高。''')
code('''测试组合 = [("旅馆在哪里", 0.22), ("旅馆在哪里", 0.70), ("旅馆在哪里", 0.95),
            ("有没有地方歇脚", 0.22), ("有没有地方歇脚", 0.70), ("有没有地方歇脚", 0.95),
            ("我路过铁匠铺，现在想去旅馆", 0.22),
            ("铁匠铺我已经去过了，旅馆怎么走", 0.22),
            ("星云宇宙", 0.22), ("观星台在哪里", 0.22)]
for 输入, 阈值 in 测试组合:
    评分 = rank(输入, 配置)
    候选 = 评分["scores"]
    最高分 = 候选[0]["score"]
    并列 = [项 for 项 in 候选 if abs(项["score"] - 最高分) < 1e-10]
    if 最高分 <= 0:
        决定 = "no-overlap"
    elif 最高分 < 阈值:
        决定 = "below-threshold"
    elif len(并列) > 1:
        决定 = "tie"
    else:
        决定 = "matched"
    核对 = rank(输入, {**配置, "threshold": 阈值})
    assert 决定 == 核对["reason"]
    print(输入, "阈值", 阈值, "最高分", round(最高分, 4), 决定)
    print(核对["response"], "\\n")
''')
md('''## 回到完整作品

先用初始库回测开场两句，记录第一版规则顺序、第二版候选分数与实际帮助。第二版遇到并列后追问，是额外的选择规则，不能全归功于TF-IDF；它没有从一句话中理解真正目的地。

然后在第二版“设计问答”中添加“有没有地方歇脚”，对应答案填写现有旅馆路线。应用或保存后，重试原句、未补入的“我想找个歇脚的地方”和“铁匠铺在哪里”。这次数据增加会重算全库权重。保存命名配置、导出作品，刷新后选回该配置再测；导出对话另外保留。

最后试“找不到旅馆，我好着急”和“终于找到旅馆了，真开心”。当前初始库会回复旅馆开放时间，没有分别处理两种心情，留给第三章继续观察。''')
scope={}
count=0
for c in cells:
    if c['cell_type']!='code':continue
    count+=1
    capture=io.StringIO()
    with contextlib.redirect_stdout(capture):exec(compile(''.join(c['source']),'分解实验','exec'),scope)
    c['execution_count']=count
    c['outputs']=[dict(output_type='stream',name='stdout',text=capture.getvalue().splitlines(True))]
nb=dict(cells=cells,metadata=dict(kernelspec=dict(display_name='Python 3',language='python',name='python3'),language_info=dict(name='python',version='3')),nbformat=4,nbformat_minor=5)
(out/'第02章_分解实验.ipynb').write_text(json.dumps(nb,ensure_ascii=False,indent=1),encoding='utf-8')
# 同题交叉验证Python和HTML实际使用的JavaScript内核。
get_rank=scope['rank']
record=json.loads((here/'核心验收.json').read_text(encoding='utf-8'))
for case in record['cases']:
    for key,weighted in [('unweighted',False),('weighted',True)]:
        actual=get_rank(case['input'],config,weighted)
        assert actual['tokens']==case[key]['tokens']
        assert actual['reason']==case[key]['reason'] and actual['response']==case[key]['response']
        for a,b in zip(actual['scores'],case[key]['scores']):
            assert a['index']==b['index'] and abs(a['score']-b['score'])<1e-12
(here/'Notebook验收.json').write_text(json.dumps({'executed_code_cells':count,'cross_language_cases':len(record['cases'])*2,'status':'pass','scope':'干净命名空间顺序执行全部代码；与HTML内核分词、候选顺序、分数、选择与回复交叉核对'},ensure_ascii=False,indent=2),encoding='utf-8')
print('通过：4个代码单元顺序执行；32组JavaScript/Python结果一致。')
