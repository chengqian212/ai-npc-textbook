"""以正文Notebook为唯一编辑源，执行并导出维护用图文核验页。"""
from pathlib import Path
import base64
import contextlib
import hashlib
import html
import io
import json
import re
import sys
import xml.etree.ElementTree as ET
from urllib.parse import unquote,urlparse
from PIL import Image
import markdown

CH=Path(__file__).resolve().parent.parent
SOURCE=CH/'Notebook/第03章_会学习的NPC.ipynb'
nb=json.loads(SOURCE.read_text(encoding='utf-8'))
lab=json.loads((CH/'NPC实验/第03章_分解实验.ipynb').read_text(encoding='utf-8'))
codes=[c for c in nb['cells'] if c['cell_type']=='code']
lab_codes=[c for c in lab['cells'] if c['cell_type']=='code']
assert len(codes)==4
assert [c['source'] for c in codes]==[c['source'] for c in lab_codes], '正文代码应与已验分解实验完全一致'
body='\n'.join(''.join(c['source']) for c in nb['cells'] if c['cell_type']=='markdown')
headings=re.findall(r'^## 3\.([1-6]) ',body,re.M)
assert headings==list('123456'),headings
assert all(t in body for t in ['找不到旅馆，我好着急','终于找到旅馆了，真开心','心里不开心','3.5 思考与总结','3.6 历史卡片'])
assert '阿桥' not in body
ns={}
reuse='--reuse-output' in sys.argv
for i,cell in enumerate(codes,1):
    if reuse:
        assert cell['outputs']==lab_codes[i-1]['outputs'],f'第{i}格已有输出与已执行实验不同，不能复用'
        continue
    out=io.StringIO()
    with contextlib.redirect_stdout(out):
        exec(compile(''.join(cell['source']),f'第三章正文代码格{i}','exec'),ns)
    actual=out.getvalue()
    assert actual==''.join(lab_codes[i-1]['outputs'][0]['text']), f'第{i}格输出与实验不一致'
    cell['execution_count']=i
    cell['outputs']=[dict(output_type='stream',name='stdout',text=actual.splitlines(keepends=True))]

core=json.loads((CH/'维护/核心验收.json').read_text(encoding='utf-8'))
for case in ([] if reuse else core['records']):
    actual=ns['respond'](case['input'],ns['model'],ns['QA'])
    assert actual['response']==case['response']
    assert actual['emotion']['label']==case['emotion']['label']
    assert max(abs(a-b) for a,b in zip(actual['emotion']['scores'],case['emotion']['scores']))<1e-10

images=0
github_images=[]
for cell in nb['cells']:
    text=''.join(cell['source'])
    for name,assets in cell.get('attachments',{}).items():
        assert 'attachment:'+name in text,name
        for mime,value in assets.items():
            data=base64.b64decode(value,validate=True)
            if mime=='image/svg+xml':ET.fromstring(data)
            else:Image.open(io.BytesIO(data)).verify()
            if (CH/'图片'/name).exists():assert data==(CH/'图片'/name).read_bytes(),name
            images+=1
    if cell['cell_type']=='markdown':
        for target in re.findall(r'!\[[^\]]*\]\(([^)]+)\)',text):
            if target.startswith('https://raw.githubusercontent.com/chengqian212/ai-npc-textbook/main/chapter03/'):
                name=Path(unquote(urlparse(target).path)).name
                image_file=CH/'图片'/name
                assert image_file.exists(),name
                Image.open(image_file).verify()
                github_images.append(target)
        for target in re.findall(r'\]\(([^)]+)\)',text):
            if not target.startswith(('http:','https:','attachment:','#')):
                assert (SOURCE.parent/target).exists(),target

with SOURCE.open('w',encoding='utf-8',newline='\n') as stream:
    stream.write(json.dumps(nb,ensure_ascii=False,indent=2)+'\n')
parts=[]
for i,cell in enumerate(nb['cells']):
    text=''.join(cell['source'])
    if cell['cell_type']=='markdown':
        for name,assets in cell.get('attachments',{}).items():
            for mime,value in assets.items():text=text.replace('attachment:'+name,'data:'+mime+';base64,'+value)
        parts.append(f'<section class="markdown" data-cell="{i}">'+markdown.markdown(text,extensions=['tables','fenced_code','sane_lists','toc'])+'</section>')
    else:
        block='<pre class="code"><code>'+html.escape(text)+'</code></pre>'
        if cell.get('metadata',{}).get('jupyter',{}).get('source_hidden'):
            block='<details><summary>准备格完整计算工具（展开查看）</summary>'+block+'</details>'
        outputs=''.join('<pre class="output">'+html.escape(''.join(o.get('text',[])))+'</pre>' for o in cell['outputs'])
        parts.append('<section class="code-cell">'+block+outputs+'</section>')
css="""*{box-sizing:border-box}body{margin:0;background:#f3f2f8;color:#282636;font:17px/1.9 'Microsoft YaHei','Segoe UI',sans-serif}main{max-width:1000px;padding:42px 60px 70px;margin:24px auto;background:#fff;border-radius:15px}h1{font-size:32px;line-height:1.5;margin:0 0 30px}h2{font-size:25px;margin:45px 0 22px;padding-bottom:12px;border-bottom:2px solid #e4def5;line-height:1.55}h3{font-size:21px;margin:30px 0 15px;line-height:1.5}p{margin:15px 0}a{color:#6250ab}img{max-width:100%;height:auto;display:block;margin:22px auto}table{width:100%;border-collapse:collapse;margin:20px 0;font-size:15px;line-height:1.8}th,td{padding:11px;border:1px solid #dedbe8;text-align:left;vertical-align:top}th{background:#f5f2fb}pre{background:#f7f6fa;padding:18px;border:1px solid #e4e0ec;border-radius:8px;font:13px/1.7 Consolas,'Microsoft YaHei',monospace;white-space:pre-wrap;overflow-wrap:anywhere}.output{background:#f4faf7;border-left:4px solid #91b6a4}code{font-family:Consolas,'Microsoft YaHei',monospace}p code{background:#f4f1fa;padding:2px 5px;border-radius:4px}details{padding:12px 16px;background:#f6f3fb;border-radius:8px}summary{cursor:pointer;color:#66518e}.code-cell{margin-bottom:24px}em{font-size:14px;color:#6d677c}li{margin:8px 0}@media(max-width:700px){main{margin:0;padding:24px 18px;border-radius:0}body{font-size:16px}table{display:block;overflow:auto}h1{font-size:27px}h2{font-size:23px}}"""
page='<!doctype html><html lang="zh-CN"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>第三章 · 正文渲染核验</title><style>'+css+'</style></head><body><main>'+''.join(parts)+'</main></body></html>'
(CH/'维护/正文渲染核验.html').write_text(page,encoding='utf-8')
report=dict(status='pass',source=str(SOURCE.relative_to(CH)),source_sha256=hashlib.sha256(SOURCE.read_bytes()).hexdigest(),code_sha256=hashlib.sha256(''.join(''.join(c['source']) for c in codes).encode()).hexdigest(),code_cells=len(codes),markdown_cells=len(nb['cells'])-len(codes),image_attachments=images,github_image_links=len(github_images),cross_language_cases=len(core['records']),execution='复用未改代码与逐字一致的已验输出' if reuse else '干净命名空间顺序执行',scope='正文代码及输出与已执行分解实验一致，沿用30组网页内核对照；六节顺序及图片原文件有效。GitHub资源的HTTP与字节核验另见GitHub发布验收.json。渲染页仅作维护核验。')
(CH/'维护/Notebook验收.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
print(json.dumps(report,ensure_ascii=False))
