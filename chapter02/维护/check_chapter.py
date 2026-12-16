"""正文Notebook为主编辑源：执行核对后导出维护用图文检查页。"""
from pathlib import Path
import json,io,contextlib,re,base64,hashlib,html
from PIL import Image
import markdown

P=Path(__file__).resolve().parent.parent
source=P/'Notebook/第02章_关键词NPC.ipynb'
nb=json.loads(source.read_text(encoding='utf-8'))
lab=json.loads((P/'NPC实验/第02章_分解实验.ipynb').read_text(encoding='utf-8'))
body='\n'.join(''.join(c['source']) for c in nb['cells'] if c['cell_type']=='markdown')
assert all(f'## 2.{i} ' in body for i in range(1,7))
for phrase in ['我路过铁匠铺，现在想去旅馆','铁匠铺我已经去过了，旅馆怎么走','找不到旅馆，我好着急','终于找到旅馆了，真开心','同一份数据和分词结果']:
    assert phrase in body,phrase
codes=[c for c in nb['cells'] if c['cell_type']=='code']
lab_codes=[c for c in lab['cells'] if c['cell_type']=='code']
assert [''.join(c['source']) for c in codes]==[''.join(c['source']) for c in lab_codes],'正文应复用同版实验代码'
namespace={}
for n,c in enumerate(codes,1):
    out=io.StringIO()
    with contextlib.redirect_stdout(out):exec(compile(''.join(c['source']),f'正文代码格{n}','exec'),namespace)
    c['execution_count']=n
    c['outputs']=[dict(output_type='stream',name='stdout',text=out.getvalue().splitlines(True))]
    assert out.getvalue()==''.join(lab_codes[n-1]['outputs'][0]['text']),f'第{n}格输出与lab材料不一致'
images=0
for c in nb['cells']:
    for key,assets in c.get('attachments',{}).items():
        for mime,value in assets.items():
            raw=base64.b64decode(value);Image.open(io.BytesIO(raw)).verify();images+=1
        assert 'attachment:'+key in ''.join(c['source'])
    if c['cell_type']=='markdown':
        for target in re.findall(r'\]\(([^)]+)\)',''.join(c['source'])):
            if not target.startswith(('http:','https:','attachment:','#')):assert (source.parent/target).exists(),target
record=json.loads((P/'维护/核心验收.json').read_text(encoding='utf-8'))
for case in record['cases']:
    for mode,weighted in [('weighted',True),('unweighted',False)]:
        result=namespace['rank'](case['input'],namespace['配置'],weighted)
        assert result['response']==case[mode]['response'] and result['reason']==case[mode]['reason']
        assert result['tokens']==case[mode]['tokens']
        for actual,expected in zip(result['scores'],case[mode]['scores']):
            assert actual['index']==expected['index'] and abs(actual['score']-expected['score'])<1e-12
for case in record.get('threshold_examples',[]):
    actual=namespace['rank'](case['input'],{**namespace['配置'],'threshold':case['threshold']})
    expected=case['trace']
    assert actual['reason']==expected['reason'] and actual['response']==expected['response']
    for a,b in zip(actual['scores'],expected['scores']):
        assert a['index']==b['index'] and abs(a['score']-b['score'])<1e-12
source.write_text(json.dumps(nb,ensure_ascii=False,indent=1),encoding='utf-8')
parts=[]
for c in nb['cells']:
    text=''.join(c['source'])
    if c['cell_type']=='markdown':
        for key,assets in c.get('attachments',{}).items():
            for mime,value in assets.items():text=text.replace('attachment:'+key,'data:'+mime+';base64,'+value)
        parts.append('<section class="markdown">'+markdown.markdown(text,extensions=['tables','fenced_code','sane_lists','toc','md_in_html'])+'</section>')
    else:
        block='<pre class="code"><code>'+html.escape(text)+'</code></pre>'
        if c.get('metadata',{}).get('jupyter',{}).get('source_hidden'):block='<details><summary>准备好的完整计算工具（展开查看）</summary>'+block+'</details>'
        outputs=''.join('<pre class="output">'+html.escape(''.join(o.get('text',[])))+'</pre>' for o in c['outputs'])
        parts.append('<section class="code-cell">'+block+outputs+'</section>')
preview='''<!doctype html><html lang="zh-CN"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>第2章 关键词NPC · 正文渲染核验</title><style>
*{box-sizing:border-box}body{margin:0;background:#f3f2f8;color:#282636;font:17px/1.9 'Microsoft YaHei','Segoe UI',sans-serif}main{max-width:1000px;padding:50px 64px 70px;margin:24px auto;background:#fff;border-radius:15px}h1{font-size:32px;margin:0 0 32px;line-height:1.5}h2{font-size:25px;margin:48px 0 22px;border-bottom:2px solid #e5def5;padding-bottom:12px;line-height:1.55}h3{font-size:21px;margin:30px 0 15px;line-height:1.5}p{margin:15px 0}a{color:#6250ab}img{max-width:100%;height:auto;display:block;margin:22px auto}blockquote{border-left:4px solid #8a73c5;background:#f6f3fc;padding:2px 20px;margin:20px 0}table{width:100%;border-collapse:collapse;margin:20px 0;font-size:15px;line-height:1.8}th,td{padding:12px;border:1px solid #dedbe8;text-align:left;vertical-align:top}th{background:#f5f2fb}pre{background:#f7f6fa;padding:18px;border:1px solid #e4e0ec;border-radius:8px;font:13px/1.7 Consolas,'Microsoft YaHei',monospace;white-space:pre-wrap;overflow-wrap:anywhere}pre.output{background:#f5faf8;border-left:4px solid #9bbdb0}code{font-family:Consolas,'Microsoft YaHei',monospace}p code{background:#f4f1fa;padding:2px 5px;border-radius:4px}details{padding:12px 16px;background:#f6f3fb;border-radius:8px}summary{cursor:pointer;color:#66518e}.code-cell{margin-bottom:24px}em{font-size:14px;color:#6d677c}li{margin:8px 0}@media(max-width:700px){main{margin:0;padding:24px 18px;border-radius:0}body{font-size:16px}table{display:block;overflow:auto}h1{font-size:27px}h2{font-size:23px}}
</style></head><body><main>'''+''.join(parts)+'</main></body></html>'
(P/'维护/正文渲染核验.html').write_text(preview,encoding='utf-8')
report={'status':'pass','chapter_source':str(source.relative_to(P)),'code_cells':len(codes),'markdown_cells':len(nb['cells'])-len(codes),'image_attachments':images,'threshold_cross_language_cases':len(record.get('threshold_examples',[])),'cross_language_cases':len(record['cases'])*2,'source_sha256':hashlib.sha256(source.read_bytes()).hexdigest(),'scope':'正文4格代码干净命名空间顺序执行，全部输出与已验分解实验一致；32组网页内核对照一致；6节结构、图片附件及本地入口有效。渲染核验页由正文Notebook导出，非作品或另一份主编辑源。'}
(P/'维护/Notebook验收.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps({k:v for k,v in report.items() if k not in ['source_sha256','scope']},ensure_ascii=False))
