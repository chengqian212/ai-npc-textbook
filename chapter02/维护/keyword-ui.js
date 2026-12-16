'use strict';
const byId=id=>document.getElementById(id), clone=x=>JSON.parse(JSON.stringify(x));
const STORE='xiaozhi-chapter2-tfidf-10qa-v2';
let doc2={format:'xiaozhi-keywords',version:1,kernel:'chapter2-tfidf-v1',draft:clone(INITIAL),snapshots:[]};
let selection='draft', turns=[], persist=true, active='v1';
function checkedDoc(v){
  if(!v||v.format!=='xiaozhi-keywords'||v.version!==1||v.kernel!=='chapter2-tfidf-v1'||!Array.isArray(v.snapshots)||v.snapshots.length>100)throw Error('请选择第二版导出的作品配置。');
  const ids=new Set();
  return {format:v.format,version:1,kernel:v.kernel,draft:KeywordEngine.validate(v.draft),snapshots:v.snapshots.map(s=>{
    if(!s||typeof s.id!=='string'||!s.id||s.id==='draft'||ids.has(s.id)||typeof s.name!=='string'||!s.name.trim()||s.name.length>60)throw Error('保存版本格式不正确。');ids.add(s.id);
    return {id:s.id,name:s.name,config:KeywordEngine.validate(s.config)};
  })};
}
function note(s){byId('notice').textContent=s+(persist?'':' 当前不能保存到浏览器，请导出作品。');}
function saveDoc(){try{localStorage.setItem(STORE,JSON.stringify(doc2));}catch{persist=false;}}
function newId(){return typeof crypto!=='undefined'&&crypto.randomUUID?crypto.randomUUID():'work-'+Date.now()+'-'+Math.random().toString(16).slice(2);}
try{const raw=localStorage.getItem(STORE);if(raw)doc2=checkedDoc(JSON.parse(raw));}catch{persist=false;}
function config(){return selection==='draft'?doc2.draft:doc2.snapshots.find(s=>s.id===selection).config;}
function label(){return selection==='draft'?'本章草稿':doc2.snapshots.find(s=>s.id===selection).name;}
function textNode(tag,text,host){const e=document.createElement(tag);e.textContent=text;host.append(e);return e;}
function download(data,name){const u=URL.createObjectURL(new Blob([JSON.stringify(data,null,2)],{type:'application/json'}));const a=document.createElement('a');a.href=u;a.download=name;document.body.append(a);a.click();a.remove();setTimeout(()=>URL.revokeObjectURL(u),1000);}
function refreshSelect(){byId('saved').replaceChildren();for(const s of [{id:'draft',name:'本章草稿'},...doc2.snapshots]){const o=textNode('option',s.name,byId('saved'));o.value=s.id;}byId('saved').value=selection;}
function addMessage(role,text){const row=textNode('div','',byId('messages'));row.className='message '+role;const avatar=textNode('div',role==='user'?'👤':'🧑‍🌾',row);avatar.className='msg-avatar';const wrap=textNode('div','',row);textNode('div',text,wrap).className='msg-bubble';textNode('div',role==='user'?'你':'小智 · 第二版 · '+label(),wrap).className='msg-time';}
function renderTurns(){byId('messages').replaceChildren();if(!turns.length){const e=textNode('div','',byId('messages'));e.className='empty-state';textNode('div','🏡',e).className='icon';textNode('h2','比较词语，再选答案',e);textNode('p','回测第一版的同一句话，查看词语权重和候选分数。最高分也不保证回答了你的问题。',e);}for(const t of turns){addMessage('user',t.input);addMessage('eliza',t.trace.response);}byId('messages').scrollTop=byId('messages').scrollHeight;byId('currentWork').textContent='第二版 · TF-IDF关键词匹配 · '+label();}
function table(headers,rows,host){const wrap=textNode('div','',host);wrap.className='table-scroll';const t=textNode('table','',wrap),head=textNode('thead','',t),tr=textNode('tr','',head);headers.forEach(x=>textNode('th',x,tr));const b=textNode('tbody','',t);for(const row of rows){const r=textNode('tr','',b);row.forEach(x=>textNode('td',String(x),r));}}
const number=x=>x==null?'未收录':x.toFixed(4);
function traceView(t){const h=byId('evidence');h.replaceChildren();if(!t){textNode('p','发出一句话后，这里显示分词、权重与全部候选。',h);return;}
 textNode('p','分词：'+t.tokens.join(' / '),h);
 table(['词','本句次数TF','含该词的问题数DF','IDF','本句权重'],t.terms.map(x=>[x.term,x.tf,x.df,number(x.idf),number(x.weight)]),h);
 textNode('p','未收录词的权重为0，不用于本次匹配；并未把近义词自动合并。分数不是正确概率。',h);
 const baseline=KeywordEngine.rank(t.input,config(),false);
 table(['候选标准问题','不加权分数','TF-IDF分数','共同词'],t.scores.map(x=>[x.question,number(baseline.scores.find(y=>y.index===x.index).score),number(x.score),x.shared.join('、')||'无']),h);
 textNode('p','阈值：'+t.threshold+'；选择依据：'+({'matched':'最高分通过门槛且没有并列','tie':'最高分并列，追问澄清','below-threshold':'最高分没有达到门槛','no-overlap':'没有有效的共同词'}[t.reason]),h);
 textNode('p','不加权与加权采用同一库、分词与余弦评分，只替换词语权重；候选按加权分数排列。',h);
}
function send(){const input=byId('question').value.trim();if(!input)return;if(input.length>2000){note('问题请控制在2000字以内。');return;}if(turns.length>=200){note('请先导出对话，再重新对话。');return;}const trace=KeywordEngine.rank(input,config());turns.push({input,trace,kernel:'chapter2-tfidf-v1',label:label(),config:clone(config()),created:new Date().toISOString()});byId('question').value='';renderTurns();traceView(trace);note('已回复。展开依据，比较候选与玩家实际需求。');}
function switchMode(mode){active=mode;byId('v1').hidden=mode!=='v1';byId('v2').hidden=mode!=='v2';document.querySelectorAll('[data-mode]').forEach(b=>b.setAttribute('aria-pressed',String(b.dataset.mode===mode)));byId('modeHint').textContent=mode==='v1'?'第一版：先用第一章的作品挑战小智，也可以导入上一节导出的作品。':'第二版：用同一句话复测，查看权重、候选分数与实际回答。';}
document.querySelectorAll('[data-mode]').forEach(b=>b.onclick=()=>switchMode(b.dataset.mode));
byId('send').onclick=send;byId('question').onkeydown=e=>{if(e.key==='Enter'&&!e.isComposing){e.preventDefault();send();}};
byId('reset2').onclick=()=>{turns=[];renderTurns();traceView(null);note('仅清空第二版本次对话，配置仍保留。');};
byId('saved').onchange=()=>{selection=byId('saved').value;turns=[];renderTurns();traceView(null);note('已切换配置。此前对话请提前导出。');};
byId('export2').onclick=()=>download(doc2,'xiaozhi-chapter2.npc.json');
byId('dialogue2').onclick=()=>download({format:'xiaozhi-dialogue',kernel:'chapter2-tfidf-v1',turns},'xiaozhi-chapter2-dialogue.json');
let editing=null;
function renderEditor(){byId('qaRows').replaceChildren();editing.qa.forEach((row,i)=>{
 const card=textNode('section','',byId('qaRows'));card.className='qa-card';textNode('strong','问答 '+(i+1),card);
 for(const [key,title]of [['question','标准问题'],['answer','对应答案']]){const l=textNode('label',title,card),inp=textNode('textarea','',l);inp.value=row[key];inp.maxLength=key==='question'?300:800;inp.setAttribute('aria-label','问答'+(i+1)+' '+title);inp.oninput=()=>row[key]=inp.value;}
 const b=textNode('button','移除',card);b.type='button';b.disabled=editing.qa.length<=2;b.onclick=()=>{editing.qa.splice(i,1);renderEditor();};
 });byId('addQA').disabled=editing.qa.length>=80;
}
byId('design2').onclick=()=>{editing=clone(config());byId('threshold').value=editing.threshold;byId('newName').value='';byId('editNote').textContent='先完成固定问答库对照，再补充问题；答案请核对小镇设定。关闭窗口会放弃尚未应用的修改。';renderEditor();byId('editor').showModal();};
byId('closeEditor').onclick=()=>byId('editor').close();byId('addQA').onclick=()=>{editing.qa.push({question:'',answer:''});renderEditor();};
function apply(save){try{const raw=byId('threshold').value;if(raw.trim()==='')throw Error('请填写阈值。');const candidate=KeywordEngine.validate({...editing,threshold:Number(raw)});const name=byId('newName').value.trim();if(save&&(!name||name.length>60))throw Error('请填写1至60字作品名称。');if(save&&doc2.snapshots.length>=100)throw Error('已保存100个配置，请先导出作品。');doc2.draft=candidate;selection='draft';if(save){selection=newId();doc2.snapshots.push({id:selection,name,config:clone(candidate)});}saveDoc();turns=[];refreshSelect();renderTurns();traceView(null);byId('editor').close();note(save?'已保存“'+name+'”，重开后可在作品配置中选择。':'已应用到草稿，统计权重已按当前库重算，请回测原题。');}catch(e){byId('editNote').textContent=e.message;}}
byId('apply2').onclick=()=>apply(false);byId('save2').onclick=()=>apply(true);
byId('import2').onclick=()=>byId('file2').click();
byId('file2').onchange=async()=>{try{const f=byId('file2').files[0];if(!f)return;if(f.size>2*1024*1024)throw Error('请选择2MB以内的作品。');const incoming=checkedDoc(JSON.parse(await f.text()));if(doc2.snapshots.length+incoming.snapshots.length+1>100)throw Error('导入后超过100个配置。');for(const s of [...incoming.snapshots,{name:'导入的草稿',config:incoming.draft}]){selection=newId();doc2.snapshots.push({id:selection,name:s.name,config:clone(s.config)});}saveDoc();turns=[];refreshSelect();renderTurns();traceView(null);note('已添加导入配置，原有草稿和保存配置保留。');}catch(e){note('导入失败：'+e.message);}finally{byId('file2').value='';}};
byId('reviewImport').onclick=()=>byId('reviewFile').click();
byId('reviewFile').onchange=async()=>{try{const f=byId('reviewFile').files[0];if(!f)return;if(f.size>4*1024*1024)throw Error('请选择4MB以内的对话记录。');const v=JSON.parse(await f.text());if(v.format!=='xiaozhi-dialogue'||!['chapter1-rules-v2','chapter2-tfidf-v1'].includes(v.kernel)||!Array.isArray(v.turns)||v.turns.length>200)throw Error('请选择第一或第二版导出的对话记录；配置文件请用“导入作品”。');const checked=v.turns.map(t=>{const output=typeof t.response==='string'?t.response:t.trace?.response;if(typeof t.input!=='string'||t.input.length>2000||typeof output!=='string'||output.length>3000)throw Error('对话记录内容格式不正确。');return {input:t.input,output,label:typeof t.label==='string'?t.label.slice(0,80):''};});const h=byId('oldTurns');h.replaceChildren();textNode('p',(v.kernel==='chapter1-rules-v2'?'第一版':'第二版')+' · 导入记录回看（不改变当前配置，也不是本次重新运行的结果）',h);checked.forEach(t=>{textNode('p','你：'+t.input,h);textNode('p','小智：'+t.output+(t.label?'（'+t.label+'）':''),h);});byId('reviewDialog').showModal();}catch(e){byId('outerNote').textContent='导入失败：'+e.message;}finally{byId('reviewFile').value='';}};
byId('closeReview').onclick=()=>byId('reviewDialog').close();
document.querySelector('#v2 .trace-panel').addEventListener('toggle',()=>requestAnimationFrame(()=>{byId('messages').scrollTop=byId('messages').scrollHeight;}));
refreshSelect();renderTurns();traceView(null);switchMode('v1');note('先用准备好的问答库完成同题比较，再进行配置。');
