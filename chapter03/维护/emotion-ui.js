'use strict';
(()=>{
  const E=EmotionEngine,$=id=>document.getElementById(id),data=JSON.parse($('initialData').textContent),key='xiaozhi-chapter3-emotion-v1';
  const clone=E.copy;let state=clone(data.initial),saved=[],conversation=[],last=null,busy=false;
  function notice(text){$('workStatus').textContent=text;}
  function dirty(){return JSON.stringify(state.samples)!==JSON.stringify(state.trainedSamples);}
  function updateStatus(){
    $('modelStatus').textContent=`当前模型：${state.origin} · ${state.model.epochs}轮 · ${state.trainedSamples.length}条训练样本`+(dirty()?' · 样本草稿已改，当前仍使用上次模型':'');
    $('workName').value=state.name;
    $('trainProgress').value=state.model.epochs;
  }
  function refreshVersions(){
    const select=$('workSelect');select.replaceChildren(new Option('初始体验 · 事先训练','initial'));
    saved.forEach((w,i)=>select.add(new Option(w.name,String(i))));
  }
  function currentVersion(label){
    const select=$('workSelect');select.querySelector('option[value="current"]')?.remove();
    select.add(new Option(label,'current'));select.value='current';
  }
  function clearChat(){conversation=[];last=null;$('chatArea').replaceChildren($('emptyState'));$('emptyState').hidden=false;$('emptyState').style.display='flex';$('traceText').textContent='发送一句话后，这里显示字计数、情绪预测、地点匹配和台词选择。';}
  function message(role,text){
    $('emptyState').style.display='none';const row=document.createElement('div');row.className='message '+role;
    const avatar=document.createElement('div');avatar.className='msg-avatar';avatar.textContent=role==='user'?'你':'小智';
    const bubble=document.createElement('div');bubble.className='msg-bubble';bubble.textContent=text;row.append(avatar,bubble);$('chatArea').append(row);$('chatArea').scrollTop=$('chatArea').scrollHeight;
  }
  function trace(r){
    const e=r.emotion,l=r.location;
    const ranking=l.scores.slice(0,3).map(s=>`${s.score.toFixed(4)}  ${s.question}`).join('\n');
    const reason={matched:'采用最高分答案','no-overlap':'没有共同有效词','below-threshold':'分数低于门槛',tie:'最高分并列，继续追问'}[l.reason];
    $('traceText').textContent=`① 文字变数字\n已学字的次数：${e.counts.map(x=>x.char+'×'+x.count).join('、')||'无'}\n未学过的字：${e.unknown.join('、')||'无'}\n计数除以整句计数向量的长度，再交给网络。\n\n② 小网络判断情绪\n${E.labels.map((label,k)=>label+'：'+e.scores[k].toFixed(4)).join('\n')}\n采用类别：${e.label}\n分数高仍可能分错；无有效特征时不采用类别。\n\n③ 第二章地点匹配（独立计算）\n${ranking}\n门槛：${l.threshold}；结果：${reason}\n地点问答输出：${l.response}\n\n④ 人工规定怎样组合回复\n${r.rule}\n${r.response}`;
  }
  function send(text){
    if(busy)return;const input=text.trim();if(!input){notice('请先写一句话。');return;}
    const r=E.respond(input,state.model,state.qa);last=r;message('user',input);message('eliza',r.response);conversation.push({...r,modelOrigin:state.origin,epochs:state.model.epochs});trace(r);$('userInput').value='';notice(dirty()?'本次使用上次训练好的模型；样本草稿尚未训练。':'已回复。展开依据，可以分别查看情绪和地点结果。');
  }
  function cell(row,text,tag='td'){const td=document.createElement(tag);td.textContent=text;row.append(td);return td;}
  function showLearning(){
    const box=$('learningResult');box.replaceChildren();const report=state.report;
    if(!report){box.textContent='此作品没有训练对照记录。重新训练后可以查看。';return;}
    const p=document.createElement('p');p.className='panel-note';p.textContent=`${report.origin}；用时${report.seconds.toFixed(3)}秒。训练集分对 ${report.before.correct}/${report.before.total} → ${report.after.correct}/${report.after.total}；平均损失 ${report.before.loss.toFixed(4)} → ${report.after.loss.toFixed(4)}（越低表示与训练标签更接近）。字“${state.model.vocab[0]}”到隐藏单元1的权重 ${report.history[0].weight.toFixed(5)} → ${report.history.at(-1).weight.toFixed(5)}。`;
    box.append(p);
    const table=document.createElement('table'),head=document.createElement('tr');['训练轮数','训练集分对','平均损失'].forEach(x=>cell(head,x,'th'));table.append(head);
    report.history.forEach(h=>{const r=document.createElement('tr');[h.epoch,`${h.correct}/${h.total}`,h.loss.toFixed(4)].forEach(x=>cell(r,String(x)));table.append(r);});box.append(table);
    const testTable=document.createElement('table'),h=document.createElement('tr');['观察句','参考标签','训练前','训练后'].forEach(x=>cell(h,x,'th'));testTable.append(h);
    report.tests.forEach(t=>{const r=document.createElement('tr');[t.text,t.expected,t.before,t.after+(t.inTraining?'（已加入训练）':'')].forEach(x=>cell(r,x));testTable.append(r);});box.append(testTable);
  }
  function addSample(row){
    const tr=document.createElement('tr'),a=document.createElement('td'),b=document.createElement('td'),c=document.createElement('td');
    const input=document.createElement('input');input.value=row.text;input.maxLength=120;
    const select=document.createElement('select');E.labels.forEach(l=>select.add(new Option(l,l)));select.value=row.label;
    const del=document.createElement('button');del.textContent='删除';del.type='button';del.onclick=()=>{tr.remove();renumber();};
    a.append(input);b.append(select);c.append(del);tr.append(a,b,c);$('sampleRows').append(tr);renumber();
  }
  function renumber(){[...$('sampleRows').children].forEach((r,i)=>{r.querySelector('input').setAttribute('aria-label',`样本${i+1}句子`);r.querySelector('select').setAttribute('aria-label',`样本${i+1}标签`);});}
  function openSamples(){if(busy)return;$('sampleRows').replaceChildren();state.samples.forEach(addSample);$('sampleStatus').textContent=`当前草稿${state.samples.length}条；模型训练用${state.trainedSamples.length}条。`;$('designDialog').showModal();}
  function readSamples(){return E.validateSamples([...$('sampleRows').children].map(r=>({text:r.querySelector('input').value,label:r.querySelector('select').value})));}
  function setBusy(value){busy=value;['trainBtn','samplesBtn','saveBtn','exportBtn','importBtn','workSelect','sendBtn','btnReset'].forEach(id=>$(id).disabled=value);}
  async function train(){
    if(busy)return;state.name=$('workName').value.trim()||'我的情绪版小智';setBusy(true);const rows=clone(state.samples),model=E.create(rows),before=E.metrics(model,rows),old=clone(model),history=[];const start=performance.now();
    try{
      for(let i=0;i<=400;i++){
        if([0,1,20,100,200,400].includes(i))history.push({epoch:i,...E.metrics(model,rows),weight:model.w1[0][0]});
        if(i%20===0){$('trainProgress').value=i;notice(`正在训练：${i}/400轮。`);await new Promise(resolve=>setTimeout(resolve,0));}
        if(i<400)E.epoch(model,rows);
      }
      state.model=model;state.trainedSamples=rows;state.origin='本次点击训练';
      state.report={origin:'本次点击训练',seconds:(performance.now()-start)/1000,before,after:E.metrics(model,rows),history,tests:data.tests.map(t=>({text:t.text,expected:t.label,before:E.predict(t.text,old).label,after:E.predict(t.text,model).label,inTraining:rows.some(r=>E.chars(r.text).join('')===E.chars(t.text).join(''))}))};
      clearChat();currentVersion('本次训练 · '+state.name);updateStatus();showLearning();notice(`本次训练完成，用时${state.report.seconds.toFixed(3)}秒。请重新试聊，查看新模型的结果。`);
    }catch(e){notice('训练未完成：'+e.message);}finally{setBusy(false);}
  }
  function validateWork(w){
    if(!w||w.schema!=='xiaozhi-emotion-v1'||typeof w.name!=='string'||!w.name.trim()||w.name.length>60)throw Error('请选择第三章情绪版作品。');
    const samples=E.validateSamples(w.samples),trainedSamples=E.validateSamples(w.trainedSamples),model=E.validateModel(w.model,trainedSamples),qa=KeywordEngine.validate(w.qa);
    // 训练对照属于运行记录，导入不采信外部报告，重新训练可以重建。
    return {schema:w.schema,name:w.name.trim(),samples,trainedSamples,model,qa,origin:'导入或重开的模型',report:null};
  }
  function snapshot(){const w=clone(state);w.name=$('workName').value.trim()||'我的情绪版小智';return w;}
  function download(value,name){const blob=new Blob([JSON.stringify(value,null,2)],{type:'application/json'}),url=URL.createObjectURL(blob),a=document.createElement('a');a.href=url;a.download=name;a.click();setTimeout(()=>URL.revokeObjectURL(url),1000);}
  function save(){
    if(saved.length>=100){notice('已保存100个版本，请导出当前作品文件保留。');return;}
    const w=snapshot();if(w.name.length>60){notice('作品名称限60字。');return;}
    const next=[...saved,w];try{localStorage.setItem(key,JSON.stringify(next));saved=next;state=w;refreshVersions();$('workSelect').value=String(saved.length-1);notice('已保存作品。刷新页面后可从作品版本中选回。');}catch(e){notice('浏览器未能保存，请用“导出作品”保留文件。');}
  }
  $('chatForm').addEventListener('submit',e=>{e.preventDefault();if(!e.isComposing)send($('userInput').value);});
  $('userInput').addEventListener('keydown',e=>{if(e.key==='Enter'&&e.isComposing)e.preventDefault();});
  document.querySelectorAll('.chip').forEach(b=>b.onclick=()=>send(b.dataset.text));
  $('btnReset').onclick=()=>{clearChat();notice('当前对话已清空，样本和模型保留。');};
  $('samplesBtn').onclick=openSamples;$('closeDesign').onclick=()=>$('designDialog').close();
  $('addRow').onclick=()=>{const text=$('newText').value.trim();if(!text){$('sampleStatus').textContent='先写一句训练例子。';return;}addSample({text,label:$('newLabel').value});$('newText').value='';$('sampleStatus').textContent='已添加到表格；应用并训练后生效。';};
  $('applySamples').onclick=()=>{try{state.samples=readSamples();$('designDialog').close();currentVersion('样本草稿 · '+state.name);updateStatus();notice('已保留样本草稿。点击重新训练后，模型才会改变。');}catch(e){$('sampleStatus').textContent=e.message;}};
  $('applyTrain').onclick=()=>{try{state.samples=readSamples();$('designDialog').close();train();}catch(e){$('sampleStatus').textContent=e.message;}};
  $('trainBtn').onclick=train;$('saveBtn').onclick=save;
  $('exportBtn').onclick=()=>{download(snapshot(),'小智_情绪版.npc.json');notice('已导出样本、地点问答和当前模型。');};
  $('logBtn').onclick=()=>{download({chapter:3,name:state.name,records:conversation},'小智_情绪版对话.json');notice('已导出当前对话和各次预测依据。');};
  $('importBtn').onclick=()=>$('importFile').click();
  $('importFile').onchange=async e=>{const f=e.target.files[0];if(!f)return;try{if(f.size>2000000)throw Error('作品文件不能超过2MB。');const candidate=validateWork(JSON.parse(await f.text()));state=candidate;currentVersion('导入 · '+state.name);clearChat();updateStatus();showLearning();notice('已导入作品，当前使用导入文件中的模型。需要长期保留可点击保存作品。');}catch(err){notice('导入失败：'+err.message+' 当前作品保留。');}finally{e.target.value='';}};
  $('workSelect').onchange=()=>{const v=$('workSelect').value;if(v==='current')return;state=v==='initial'?clone(data.initial):validateWork(saved[Number(v)]);$('workSelect').querySelector('option[value="current"]')?.remove();clearChat();updateStatus();showLearning();notice(v==='initial'?'已选择初始体验，模型是事先训练好的。':'已重开保存作品，使用保存时的模型。');};
  for(const id of ['tracePanel','learningPanel'])$(id).addEventListener('toggle',()=>requestAnimationFrame(()=>{$('chatArea').scrollTop=$('chatArea').scrollHeight;}));
  try{const items=JSON.parse(localStorage.getItem(key)||'[]');if(!Array.isArray(items)||items.length>100)throw Error();saved=items.map(validateWork);}catch(e){notice('未读取已有作品；仍可使用初始体验或导入文件。');}
  refreshVersions();updateStatus();showLearning();notice('当前是事先训练好的初始体验。点击“重新训练”，观察本次真实训练。');
})();
