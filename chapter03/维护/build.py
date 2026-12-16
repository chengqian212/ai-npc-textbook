"""生成单文件HTML与分解实验；不生成章节正文。"""
import base64
import contextlib
import io
import json
from pathlib import Path
import time

ROOT=Path(__file__).resolve().parents[3]
CH=ROOT/'教材/chapter03'
LAB=CH/'NPC实验'
MAINT=CH/'维护'

def write_json(path,value):
    path.write_text(json.dumps(value,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')

samples=json.loads((LAB/'情绪样本.json').read_text(encoding='utf-8'))['samples']
qa=json.loads((LAB/'问答库.json').read_text(encoding='utf-8'))
evaluation=json.loads((MAINT/'evaluation.json').read_text(encoding='utf-8'))
keyword=(LAB/'关键词核心.py').read_text(encoding='utf-8')
core=(LAB/'情绪核心.py').read_text(encoding='utf-8')
ns={}
exec(keyword+'\n'+core,ns)
start=time.perf_counter()
trained=ns['train'](samples)
seconds=time.perf_counter()-start
model=trained['model']
before=ns['create'](samples)
history=[{k:h[k] for k in ['epoch','loss','correct','total','weight']} for h in trained['history']]
report=dict(origin='制作方事先训练（Python）',seconds=seconds,before=ns['metrics'](before,samples),after=ns['metrics'](model,samples),history=history,tests=[dict(text=r['text'],expected=r['label'],before=ns['predict'](r['text'],before)['label'],after=ns['predict'](r['text'],model)['label'],inTraining=False) for r in evaluation['development']])
initial=dict(schema='xiaozhi-emotion-v1',name='我的情绪版小智',origin='制作方事先训练',samples=samples,trainedSamples=samples,model=model,qa=qa,report=report)
write_json(LAB/'初始模型.json',dict(model=model,trainedSamples=samples,history=history))
page=(MAINT/'page.html').read_text(encoding='utf-8')
replacements={
 '__BASE_CSS__':(ROOT/'教材/公共素材/style.css').read_text(encoding='utf-8'),
 '__INITIAL_DATA__':json.dumps(dict(initial=initial,tests=evaluation['development']),ensure_ascii=False).replace('<','\\u003c'),
 '__KEYWORD_ENGINE__':(MAINT/'keyword-engine.js').read_text(encoding='utf-8'),
 '__EMOTION_ENGINE__':(MAINT/'emotion-engine.js').read_text(encoding='utf-8'),
 '__UI_SCRIPT__':(MAINT/'emotion-ui.js').read_text(encoding='utf-8'),
}
for key,value in replacements.items():
    page=page.replace(key,value)
# 第三章页面默认展示上一章的完整关键词作品，保留其导入与配置功能。
# 只隔离存储、隐藏重复的章切换控件，并将上一章定位到其关键词版本。
previous=(ROOT/'教材/chapter02/NPC实验/小智_关键词版.html').read_text(encoding='utf-8')
previous=previous.replace("'xiaozhi-chapter2-tfidf-v1'","'xiaozhi-chapter3-previous-tfidf-v1'")
previous=previous.replace('singularity-xiaozhi-chapter2-revisit-v1','singularity-xiaozhi-chapter3-legacy-rules-v1')
previous=previous.replace('回测第一版的同一句话，查看词语权重和候选分数。最高分也不保证回答了你的问题。','先输入着急与开心两句话，看看关键词版是否给出不同回应。')
adapter="""<style>[data-mode]{display:none!important}</style><script>switchMode('v2');byId('modeHint').textContent='第二章关键词版：先导入上一节作品，再测试两种心情。';const shortcuts=document.querySelectorAll('[data-question]');shortcuts[0].dataset.question='找不到旅馆，我好着急';shortcuts[0].textContent='着急的一句';shortcuts[1].dataset.question='终于找到旅馆了，真开心';shortcuts[1].textContent='开心的一句';download=function(data,name){parent.postMessage({type:'chapter3-previous-export',payload:data,name},'*');};</script>"""
previous=previous.replace('</body>',adapter+'</body>')
bar='''<nav id="chapterSwitch" aria-label="本章新旧版本"><button type="button" data-chapter="previous" aria-pressed="true">上一章 · 第二章关键词版</button><button type="button" data-chapter="current" aria-pressed="false">本章 · 第三章情绪版</button><p id="chapterHint">先用关键词版完成挑战，再切到情绪版，用相同输入比较。</p></nav><iframe id="previousNPC" title="上一章：第二章关键词版完整作品"></iframe>'''
wrapper_style='''<style>body{display:flex;flex-direction:column}#chapterSwitch{width:100%;max-width:800px;padding:10px 16px 6px;margin:0 auto;flex-shrink:0}#chapterSwitch button{font:13px var(--font-main);padding:8px 10px;border-radius:8px;border:1px solid #8781ac;background:#302b50;color:#eee;cursor:pointer;margin-right:6px}#chapterSwitch button[aria-pressed=true]{background:#667eea;border-color:#b6c0ff}#chapterHint{font-size:12px;color:#c7c3dc;margin-top:6px;line-height:1.5}#previousNPC{flex:1;min-height:0;border:0;width:100%}#currentNPC{flex:1;min-height:0;height:auto;width:100%}[hidden]{display:none!important}</style>'''
page=page.replace('</head>',wrapper_style+'</head>').replace('<body>','<body>'+bar).replace('<main class="app-container">','<main class="app-container" id="currentNPC" hidden>')
previous_json=json.dumps(previous,ensure_ascii=False).replace('<','\\u003c')
switch_script='''<script id="previousData" type="application/json">'''+previous_json+'''</script><script>
document.getElementById('previousNPC').srcdoc=JSON.parse(document.getElementById('previousData').textContent);
window.addEventListener('message',event=>{
 if(event.source!==document.getElementById('previousNPC').contentWindow||(event.origin!==location.origin&&event.origin!=='null')||event.data?.type!=='chapter3-previous-export')return;
 const value=event.data.payload,name=event.data.name;
 if(!['xiaozhi-chapter2.npc.json','xiaozhi-chapter2-dialogue.json'].includes(name)||!['xiaozhi-keywords','xiaozhi-dialogue'].includes(value?.format))return;
 const url=URL.createObjectURL(new Blob([JSON.stringify(value,null,2)],{type:'application/json'}));
 const link=document.createElement('a');link.href=url;link.download=name;document.body.append(link);link.click();link.remove();setTimeout(()=>URL.revokeObjectURL(url),1000);
});
document.querySelectorAll('[data-chapter]').forEach(button=>button.addEventListener('click',()=>{
 const current=button.dataset.chapter==='current';
 document.getElementById('previousNPC').hidden=current;document.getElementById('currentNPC').hidden=!current;
 document.querySelectorAll('[data-chapter]').forEach(b=>b.setAttribute('aria-pressed',String(b===button)));
 document.getElementById('chapterHint').textContent=current?'第三章情绪版：先试聊，再训练；地点问答与情绪判断分别查看。':'第二章关键词版：可导入上一节作品，两版的对话和配置分别保留。';
}));</script>'''
page=page.replace('</body>',switch_script+'</body>')
(LAB/'小智_情绪版.html').write_text(page,encoding='utf-8')

# Notebook中的准备格完整嵌入核心与数据，三个实验无需本地文件或服务。
cells=[]
def md(text):
    cells.append(dict(cell_type='markdown',metadata={},source=text.splitlines(keepends=True)))
def code(text):
    cells.append(dict(cell_type='code',metadata={},source=text.splitlines(keepends=True),execution_count=None,outputs=[]))

md('''# 第3章 · 情绪版小智的三个分解实验

这份材料供第三章正文使用。打开课堂展示的[小智作品](小智_情绪版.html)，先用上一章关键词版完成挑战，再切到本章情绪版试聊。接着运行下面三个实验，最后回到情绪版补样本、训练和测试。

连接好了Notebook，单击代码单元，按 **Shift+Enter** 运行。每格的结果显示在代码下方，不用填写或修改代码。

## 先运行准备格

下面准备好45条虚构训练样本、第二章问答库和小网络的计算方法。它没有开始训练。复杂的梯度计算放在这里；后面的实验会直接显示输入、标签、参数变化和实际预测。准备格先运行一次，再从上到下运行三个实验。
''')
code(keyword+'\n'+core+'\nSAMPLES='+repr(samples)+'\nQA='+repr(qa)+'\nTESTS='+repr(evaluation['development'])+'\nprint("已准备45条训练样本和6条观察句，可以开始实验。")\n')

md('''## 实验一 · 同一句情绪表达，为什么会改判

先把情绪分类缩成一个小演示：只数“开心”和“着急”两个词，只分开心和着急或失落两类。这里标签1代表开心，0代表着急或失落。两个人工选定的词是输入线索，标签是人给的正确类别。

程序最初把“今天很开心”判成0，与人给的标签1不同。这就是本次要纠正的错误：用标签与预测的差别调整权重、偏置，再算同一句话。

这一步只解释参数怎样影响情绪判断；实验二才使用完整的字计数、多层网络和三类情绪。
''')
name='10_情绪纠错前后.png'
cells[-1]['attachments']={name:{'image/png':base64.b64encode((CH/'图片'/name).read_bytes()).decode()}}
cells[-1]['source']+=['\n![同一情绪句子的判断与参数调整](attachment:'+name+')\n']
code('''情绪名称 = {0: "着急或失落", 1: "开心"}
示例 = [("今天很开心", 1), ("我好着急", 0),
        ("终于找到旅馆了，真开心", 1), ("找不到旅馆，我好着急", 0)]
权重 = [0.2, 0.1]
偏置 = -0.3
当前句子, 正确标签 = 示例[0]
输入 = [当前句子.count("开心"), 当前句子.count("着急")]
汇总值 = 输入[0] * 权重[0] + 输入[1] * 权重[1] + 偏置
预测标签 = int(汇总值 >= 0)
print("句子：", 当前句子, "输入[开心次数, 着急次数]：", 输入)
print("人给的标签：", 正确标签, 情绪名称[正确标签])
print("纠错前：权重", 权重, "偏置", 偏置, "汇总值", round(汇总值, 3))
print("纠错前预测：", 预测标签, 情绪名称[预测标签])
原权重, 原偏置 = 权重[:], 偏置
差值 = 正确标签 - 预测标签
print("标签减预测：", 正确标签, "-", 预测标签, "=", 差值)
for i in range(2):
    权重[i] += 0.5 * 差值 * 输入[i]
偏置 += 0.5 * 差值
新汇总值 = 输入[0] * 权重[0] + 输入[1] * 权重[1] + 偏置
print("纠错后：权重", [round(v, 3) for v in 权重], "偏置", round(偏置, 3), "汇总值", round(新汇总值, 3))
print("纠错后预测：", int(新汇总值 >= 0), 情绪名称[int(新汇总值 >= 0)])
print("\\n同一组参数，再检查其他句子：")
for 句子, 标签 in 示例:
    a, b = 句子.count("开心"), 句子.count("着急")
    原预测 = int(a * 原权重[0] + b * 原权重[1] + 原偏置 >= 0)
    新预测 = int(a * 权重[0] + b * 权重[1] + 偏置 >= 0)
    print(句子, "标签", 标签, "调整前", 原预测, "调整后", 新预测,
          "新判断是否正确：", 新预测 == 标签)
''')
md('''## 实验二 · 一批例子怎样改变网络

运行一次。程序从固定的初始参数开始，用45条样本训练400轮。每轮都会根据预测与标签的差别，调整网络权重等参数。六条观察句没有参加训练，字表也只从训练句建立。

先看三类各一条样本的标签和字计数，再看同一训练句的三类分数怎样改变。计数会缩放后送入网络。训练表中只用SAMPLES更新参数，TESTS六条观察句只统计结果。最后追踪字“心”到隐藏单元1的连接权重。

“平均损失”表示模型输出与训练标签的差别，越低通常表示越贴近这些训练例子。训练集全对，还需要检查新句；这里的新句测试规模很小。
''')
code('''model = create(SAMPLES)
untrained = create(SAMPLES)
for label in LABELS:
    row = next(r for r in SAMPLES if r["label"] == label)
    print("样本：", row["text"], "标签：", row["label"])
    print("字计数：", "、".join(r["char"] + "×" + str(r["count"])
                            for r in features(row["text"], model["vocab"])["counts"]))
print("网络：", len(model["vocab"]), "个字输入 → 10个ReLU隐藏单元 → 3个类别")
tracked = model["vocab"].index("心")
first_weight = model["w1"][tracked][0]
print("轮数  训练损失  训练集分对  新句分对  ‘心’到隐藏单元1的权重")
for round_number in range(401):
    if round_number in [0, 1, 20, 100, 200, 400]:
        training = metrics(model, SAMPLES)
        testing = metrics(model, TESTS)
        print(round_number, round(training["loss"], 4),
              str(training["correct"]) + "/45", str(testing["correct"]) + "/6",
              round(model["w1"][tracked][0], 5))
    if round_number < 400:
        epoch(model, SAMPLES)
print("字‘心’到隐藏单元1的权重：", round(first_weight, 5), "→", round(model["w1"][tracked][0], 5))
print("\\n同一训练句：今天很开心；人给标签：开心")
for stage, network in [("训练前", untrained), ("训练后", model)]:
    result = predict("今天很开心", network)
    print(stage, "三类分数", dict(zip(LABELS, [round(v, 4) for v in result["scores"]])),
          "预测", result["label"])
print("\\n六条未参与训练的观察句：")
for row in TESTS:
    print(row["text"], "参考", row["label"], "训练前", predict(row["text"], untrained)["label"],
          "训练后", predict(row["text"], model)["label"])
''')
md('''## 实验三 · 分对了类别，回复就合适吗

先运行实验二，再运行本格。本格直接展示“选择最高分类别、查台词表、组合地点答案”的处理。前两项由模型和人工台词表分别完成。是否附上地点问答，也由人工写好的问句线索规则决定；网络没有学习怎样指路或生成台词。

逐句比较类别、分数、地点输出与最终回复。开场两句是否获得了不同回应？“我好着急，旅馆在哪里”能否同时获得情绪回应与路线？再看“不开心”和混合情绪的句子，指出哪里分错或回应不合适。

最后回到网页，输入同样的句子，展开依据核对整体结果。
''')
code('''INPUTS = ["找不到旅馆，我好着急", "终于找到旅馆了，真开心", "等了好久，我有点着急",
          "终于修好装备了，真开心", "铁匠铺在哪里", "我好着急，旅馆在哪里",
          "不开心", "开心是开心，可还是着急", "我走累了，想找个地方歇脚", "！！！"]
experiment_results = []
for text in INPUTS:
    prediction = predict(text, model)
    scores = prediction["scores"]
    chosen = max(range(3), key=lambda k: scores[k])
    category = LABELS[chosen]
    location = rank(text, QA)
    if not prediction["counts"]:
        category = "无法判断"
        reply = "这句话还没有足够的已学字词，请再说具体一点。"
    elif category == "平静":
        reply = location["response"]
    else:
        reply = LINES[chosen]
        if re.search(r"怎么|哪里|在哪|几点|能否|可以|任务|想去|要去|想找|想休息|想住", text):
            reply += "\\n" + location["response"]
    print("\\n输入：", text)
    print("① 已学字计数：", "、".join(r["char"] + "×" + str(r["count"])
                                   for r in prediction["counts"]) or "无")
    if prediction["counts"]:
        print("② 各类分数：", dict(zip(LABELS, [round(v, 4) for v in scores])))
    else:
        print("② 没有有效特征，不采用类别分数")
    print("采用类别：", category)
    print("③ 地点模块独立输出：", location["response"])
    print("④ 最终回复：", reply)
    experiment_results.append(dict(input=text,category=category,scores=scores,response=reply))
''')
md('''## 回到完整作品

1. 在网页试聊开场两句和新句，展开“看看这句话怎样变成回复”，分别检查情绪类别、地点结果和最终台词。
2. 点击“重新训练”，再展开“查看训练前后与新句测试”。初始体验的模型是制作方事先训练的；点击后的结果会标成“本次点击训练”。
3. 点击“查看与补充样本”。可先用“不开心”找出问题，再增加“我不开心”“一点都不开心”“我并不开心”三条“着急或失落”样本，点击“应用并训练”。测试另一句“心里不开心”，并复测“旅馆在哪里”等原先答对的句子。补过的句子只能说明训练后的记忆情况，新句才用于观察能否推广。
4. 保存作品，刷新后从作品版本中选回，再问同一句；也可导出作品文件，之后导入。导出对话可保留实际输入、回复和预测依据。

对应教学方案：A先在3.1记旧版结果，在3.4用新版回测；B、C放在3.4训练和试聊中；D放在3.5讨论错误。保存与恢复等E项由制作方交付前检查。

请记录一条成功和一条失败。情绪分对、回应合适、地点答对分开判断。想继续试边界时，可用“太好了，又白跑一趟”“我很开心才怪”等句子。无需修改代码。
''')

execution_ns={}
execution=[]
for i,cell in enumerate(cells):
    if cell['cell_type']!='code':
        continue
    out=io.StringIO()
    with contextlib.redirect_stdout(out):
        exec(''.join(cell['source']),execution_ns)
    cell['execution_count']=len(execution)+1
    cell['outputs']=[dict(output_type='stream',name='stdout',text=out.getvalue().splitlines(keepends=True))]
    execution.append(dict(cell=i,output=out.getvalue()))
nb=dict(cells=cells,metadata=dict(kernelspec=dict(display_name='Python 3',language='python',name='python3'),language_info=dict(name='python',version='3.10')),nbformat=4,nbformat_minor=5)
for i,cell in enumerate(cells):
    cell['id']=f'chapter3-{i:02d}'
write_json(LAB/'第03章_分解实验.ipynb',nb)
write_json(MAINT/'Notebook执行.json',dict(cells=execution,experiment_results=execution_ns['experiment_results']))
print(f'已生成HTML与Notebook，训练耗时{seconds:.3f}秒；4个代码格均执行完成。')
