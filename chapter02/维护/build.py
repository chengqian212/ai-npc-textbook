"""构建无网络依赖的单文件作品及实验材料。只使用Python标准库。"""
from pathlib import Path
import json, re

HERE=Path(__file__).resolve().parent
CHAPTER=HERE.parent
ROOT=CHAPTER.parent.parent
OUT=CHAPTER/'NPC实验'
OUT.mkdir(exist_ok=True)
first=(ROOT/'教材/chapter01/NPC实验/小智_规则版.html').read_text(encoding='utf-8-sig')
style=re.search(r'<style>(.*?)</style>',first,re.S)[1]
# 只隔离本章内嵌第一版的保存空间；引擎、导入格式、原界面均不改变。
first=first.replace("'singularity-xiaozhi-chapter1-v2'","'singularity-xiaozhi-chapter2-revisit-v1'")
town=json.loads((ROOT/'教材/公共素材/小镇设定.json').read_text(encoding='utf-8-sig'))
inn,smith=town['places'][1],town['places'][0]
initial={'town':'溪桥镇','npc_name':'小智','threshold':0.22,'qa':[
 {'question':'请问溪桥镇的旅馆在哪里','answer':inn['route']},
 {'question':'请问溪桥镇的铁匠铺在哪里','answer':smith['route']},
 {'question':'请问溪桥镇的小镇有什么','answer':'溪桥镇有铁匠铺和旅馆。你可以在中央广场的公告栏查看送信任务。'},
 {'question':'旅馆可以休息住宿吗','answer':'旅馆可以休息和住宿。'+inn['route']},
 {'question':'铁匠铺可以打造修理装备吗','answer':'铁匠铺可以打造和修理装备。'+smith['route']},
 {'question':'公告栏有什么任务 怎么领取送信任务','answer':town['tasks'][0]['description']+'要先到公告栏领取信件；我这里只介绍任务，没有替你领取。'},
 {'question':'铁匠铺几点营业','answer':'铁匠铺每天九点到十八点营业。'},
 {'question':'旅馆几点开放','answer':'旅馆全天开放。'},
 {'question':'你好小智','answer':'你好，欢迎来到溪桥镇！'},
 {'question':'我路过铁匠铺，现在想去旅馆','answer':inn['route']}
]}
(OUT/'问答库.json').write_text(json.dumps(initial,ensure_ascii=False,indent=2),encoding='utf-8')
engine=(HERE/'keyword-engine.js').read_text(encoding='utf-8')
ui=(HERE/'keyword-ui.js').read_text(encoding='utf-8')
def js(value):return json.dumps(value,ensure_ascii=False).replace('<','\\u003c')
html='''<!DOCTYPE html><html lang="zh-CN"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>溪桥镇 · 小智 · 规则与关键词实验</title><style>'''+style+'''
body{overflow:hidden}.shell{height:100dvh;display:flex;flex-direction:column}.version-bar{max-width:800px;width:100%;margin:0 auto;padding:10px 16px 8px;border-bottom:1px solid #ffffff20;flex-shrink:0}.version-actions{display:flex;gap:8px;align-items:center;flex-wrap:wrap}.version-actions button,.qa-card button{padding:8px 12px;background:#343050;border:1px solid #787092;border-radius:8px;color:#eee;cursor:pointer;font:13px var(--font-main)}.version-actions [aria-pressed=true]{background:#667eea;border-color:#b0a6ff}.mode-hint{font-size:12px;color:#c0bed4;line-height:1.6;margin-top:6px}.surface{flex:1;min-height:0;width:100%}.surface[hidden]{display:none!important}iframe.surface{border:0}.surface .app-container{height:100%;max-width:800px}.table-scroll{overflow:auto}table{border-collapse:collapse;width:100%;font-size:12px;margin:8px 0}td,th{text-align:left;padding:6px;border:1px solid #ffffff22;white-space:normal;min-width:56px}th{background:#ffffff0b}.trace-content p{margin:6px 0}.trace-panel{max-height:35vh}#messages{min-height:60px}.qa-card{display:grid;gap:8px;border:1px solid #ffffff22;border-radius:8px;padding:12px;margin:8px 0}.qa-card label{display:grid;gap:5px}.qa-card textarea{width:100%;background:#151229;color:#eee;border:1px solid #787092;border-radius:6px;padding:8px;font:14px var(--font-main);min-height:55px}.lab-dialog{position:fixed;inset:0;margin:auto;width:min(800px,94vw);max-height:88dvh;overflow:auto;padding:18px;background:#201c3a;color:#eee;border:1px solid #8981af;border-radius:14px}.lab-dialog::backdrop{background:#090719bb}.dialog-title{display:flex;justify-content:space-between;align-items:center;margin-bottom:12px}.lab-dialog button{background:#5968c8;color:#fff;border:1px solid #8890c9;padding:8px 12px;border-radius:7px;cursor:pointer}.lab-dialog input{background:#151229;color:#fff;padding:8px;border:1px solid #787092;border-radius:6px}#oldTurns p{line-height:1.7;white-space:pre-wrap;overflow-wrap:anywhere;margin-bottom:10px}.edit-actions{display:flex;gap:8px;flex-wrap:wrap;margin:10px 0}.help-note{font-size:12px;line-height:1.7;color:#c0bed4}.shortcuts{display:flex;flex-wrap:wrap;gap:6px;padding:5px 0}.shortcuts button{font-family:var(--font-main)}@media(max-width:600px){.version-bar{padding:8px 12px}.version-actions button{font-size:12px;padding:7px}.mode-hint{font-size:11px}.work-toolbar select{min-width:100px}.trace-panel{max-height:29vh}.header{padding-top:10px}.input-area{padding:10px 0}.shortcuts .chip{padding:5px 9px;font-size:12px}}
</style></head><body><main class="shell"><nav class="version-bar" aria-label="小智版本切换"><div class="version-actions"><button data-mode="v1" aria-pressed="true">第一版 · 台词规则</button><button data-mode="v2" aria-pressed="false">第二版 · 关键词权重</button><button id="reviewImport">回看导出的对话</button><input id="reviewFile" type="file" accept=".json" hidden></div><p id="modeHint" class="mode-hint"></p><p id="outerNote" role="status" class="help-note"></p></nav>
<iframe id="v1" class="surface" title="第一版：第一章规则作品"></iframe>
<section id="v2" class="surface" aria-label="第二版关键词作品" hidden><div class="app-container"><header class="header"><div class="header-left"><div class="avatar">🧑‍🌾</div><div><h1>小智</h1><div id="currentWork" class="header-subtitle"></div></div></div><button id="reset2" class="btn-reset">↻ 重新对话</button></header>
<div class="work-toolbar"><label for="saved">作品配置</label><select id="saved"></select><button id="design2">设计问答</button><button id="import2">导入作品</button><button id="export2">导出作品</button><button id="dialogue2">导出对话</button><input id="file2" type="file" accept=".json" hidden></div><p id="notice" role="status" class="work-status"></p>
<div id="messages" class="chat-area" role="log" aria-label="第二版对话"></div><div class="shortcuts"><button class="chip" data-question="我路过铁匠铺，现在想去旅馆">重试开场句</button><button class="chip" data-question="铁匠铺我已经去过了，旅馆怎么走">相近新问法</button><button class="chip" data-question="请问溪桥镇的旅馆在哪里">直接问路</button></div><details class="trace-panel"><summary>看看词语权重和候选分数</summary><div id="evidence" class="trace-content"></div></details><div class="input-area"><input id="question" aria-label="向第二版小智提问" maxlength="2000" placeholder="输入你想问小智的话……"><button id="send">发送</button></div></div></section></main>
<dialog id="editor" class="lab-dialog"><div class="dialog-title"><h2>设计第二版问答</h2><button id="closeEditor">关闭</button></div><p id="editNote" class="help-note" role="status"></p><label for="threshold">匹配阈值（0—1）</label> <input id="threshold" type="number" min="0" max="1" step="0.01"><div id="qaRows"></div><button id="addQA">添加一条问答</button><div class="edit-actions"><label for="newName">作品名称</label><input id="newName" maxlength="60"><button id="apply2">应用到草稿</button><button id="save2">保存作品配置</button></div></dialog>
<dialog id="reviewDialog" class="lab-dialog"><div class="dialog-title"><h2>导出的对话记录</h2><button id="closeReview">关闭记录</button></div><div id="oldTurns"></div></dialog>
<script>document.getElementById('v1').srcdoc='''+js(first)+''';const INITIAL='''+js(initial)+''';</script><script>'''+engine+'''</script><script>'''+ui+'''
document.querySelectorAll('[data-question]').forEach(b=>b.onclick=()=>{byId('question').value=b.dataset.question;send();});
</script></body></html>'''
(OUT/'小智_关键词版.html').write_text(html,encoding='utf-8')
print('已构建第二章单文件HTML与问答库。')
