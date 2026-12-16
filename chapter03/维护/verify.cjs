'use strict';
const fs=require('node:fs'),path=require('node:path'),vm=require('node:vm'),assert=require('node:assert/strict'),{performance}=require('node:perf_hooks');
const dir=__dirname,lab=path.join(dir,'../NPC实验');
const read=name=>JSON.parse(fs.readFileSync(path.join(lab,name),'utf8'));
const context=vm.createContext({console});
vm.runInContext(fs.readFileSync(path.join(dir,'keyword-engine.js'),'utf8')+'\n'+fs.readFileSync(path.join(dir,'emotion-engine.js'),'utf8'),context);
const {E,K}=vm.runInContext('({E:EmotionEngine,K:KeywordEngine})',context);
const rows=read('情绪样本.json').samples,qa=read('问答库.json'),ev=JSON.parse(fs.readFileSync(path.join(dir,'evaluation.json'),'utf8'));
const normalized=s=>E.chars(s).join('');
for(const group of ['development','holdout'])for(const r of ev[group])assert(!rows.some(t=>normalized(t.text)===normalized(r.text)),'训练与检验句重复');
assert.equal(new Set([...ev.development,...ev.holdout].map(r=>normalized(r.text))).size,15);
const initial=E.create(rows),probe=E.copy(initial),eps=1e-5;
probe.w1[0][0]+=eps;const plus=E.metrics(probe,rows).loss;
probe.w1[0][0]-=2*eps;const minus=E.metrics(probe,rows).loss;
const corrected=E.copy(initial);E.epoch(corrected,rows);
const numericGradient=(plus-minus)/(2*eps),actualGradient=(initial.w1[0][0]-corrected.w1[0][0])/.35;
assert(Math.abs(numericGradient-actualGradient)<1e-7,'实际权重更新须与损失梯度一致');
const start=performance.now(),trained=E.train(rows),seconds=(performance.now()-start)/1000,m=trained.model;
assert(trained.history.at(-1).loss<trained.history[0].loss);
assert.equal(E.metrics(m,rows).correct,45);
assert.notEqual(m.w1[0][0],initial.w1[0][0]);
const fromPython=read('初始模型.json').model;
let maxModelError=0;
for(const key of ['w1','w2','b1','b2']){
 const a=m[key].flat(Infinity),b=fromPython[key].flat(Infinity);
 assert.equal(a.length,b.length);a.forEach((v,i)=>{maxModelError=Math.max(maxModelError,Math.abs(v-b[i]));});
}
assert(maxModelError<1e-10,'Python和网页训练结果不一致');
const tested=[...ev.development.map(r=>r.text),...ev.holdout.map(r=>r.text),...ev.boundary,'不开心','我很开心才怪'];
const records=tested.map(text=>{
 const a=E.respond(text,m,qa),p=E.respond(text,fromPython,qa);
 assert.equal(a.response,p.response);
 for(let k=0;k<3;k++)assert(Math.abs(a.emotion.scores[k]-p.emotion.scores[k])<1e-10);
 const old=K.rank(text,qa);
 assert.equal(JSON.stringify(a.location),JSON.stringify(old),'增加情绪功能不能改变地点计算');
 return {input:text,before:E.predict(text,initial).label,...a};
});
for(const text of ['','！！！','xyz987'])assert.equal(E.predict(text,m).label,'无法判断');
assert(E.respond('终于找到旅馆了，真开心',m,qa).response.includes('高兴'));
assert(!E.respond('终于找到旅馆了，真开心',m,qa).response.includes('开放'));
assert(E.respond('我好着急，旅馆在哪里',m,qa).response.includes('中央广场向西'));
assert.equal(E.predict('不开心',m).label,'开心'); // 真实失败，供教学保留。
const additions=['我不开心','一点都不开心','我并不开心'].map(text=>({text,label:'着急或失落'}));
const after=E.train([...rows,...additions]).model;
const fresh=['心里不开心','这趟旅行真快乐','我迷路了很担心','旅馆在哪里','铁匠铺在哪里'];
const augmentation=fresh.map(text=>({input:text,before:E.predict(text,m).label,after:E.predict(text,after).label,beforeScores:E.predict(text,m).scores,afterScores:E.predict(text,after).scores}));
const restored=E.validateModel(JSON.parse(JSON.stringify(m)),rows);
for(const t of tested)assert.equal(JSON.stringify(E.predict(t,m)),JSON.stringify(E.predict(t,restored)));
let invalidRejected=0;
for(const mutate of [w=>w.w1.pop(),w=>w.b1[0]=NaN,w=>w.vocab.push('伪'),w=>w.epochs=-1]){
 const bad=E.copy(m);mutate(bad);assert.throws(()=>E.validateModel(bad,rows));invalidRejected++;
}
assert.throws(()=>E.validateSamples([...rows,rows[0]]));
assert.throws(()=>E.validateSamples(rows.filter(r=>r.label!=='开心')));
const html=fs.readFileSync(path.join(lab,'小智_情绪版.html'),'utf8');
assert(!/__BASE_CSS__|__INITIAL_DATA__|__UI_SCRIPT__/.test(html));
const embedded=JSON.parse(html.match(/<script id="initialData" type="application\/json">([\s\S]*?)<\/script>/)[1]);
assert.equal(JSON.stringify(embedded.initial.model),JSON.stringify(fromPython));
const previousHtml=JSON.parse(html.match(/<script id="previousData" type="application\/json">([\s\S]*?)<\/script>/)[1]);
assert(previousHtml.includes("const STORE='xiaozhi-chapter3-previous-tfidf-v1'"));
assert(previousHtml.includes(fs.readFileSync(path.join(dir,'../..','chapter02/维护/keyword-engine.js'),'utf8')),'上一版须接入第二章真实内核');
const originalUI=fs.readFileSync(path.join(dir,'../..','chapter02/维护/keyword-ui.js'),'utf8').replace("'xiaozhi-chapter2-tfidf-v1'","'xiaozhi-chapter3-previous-tfidf-v1'").replace('回测第一版的同一句话，查看词语权重和候选分数。最高分也不保证回答了你的问题。','先输入着急与开心两句话，看看关键词版是否给出不同回应。');
assert(previousHtml.includes(originalUI),'上一版完整配置与导入逻辑应保留');
assert(previousHtml.includes("switchMode('v2')"));
assert(previousHtml.includes('chapter3-previous-export'));
assert(html.includes('id="currentNPC" hidden'));
assert.equal((html.match(/data-chapter="/g)||[]).length,2);
const notebookResults=JSON.parse(fs.readFileSync(path.join(dir,'Notebook执行.json'),'utf8'));
assert.equal(notebookResults.cells.length,4);
for(const r of notebookResults.experiment_results){
 const actual=E.respond(r.input,m,qa);
 assert.equal(r.response,actual.response,'Notebook分支输出须与网页一致');
 assert.equal(r.category,actual.emotion.label);
 r.scores.forEach((v,k)=>assert(Math.abs(v-actual.emotion.scores[k])<1e-10));
}
const browserExportPath=path.join(dir,'测试材料/浏览器补样本作品.npc.json');
let browserExportChecked=false;
if(fs.existsSync(browserExportPath)){
 const exported=JSON.parse(fs.readFileSync(browserExportPath,'utf8'));
 const restoredBrowser=E.validateModel(exported.model,exported.trainedSamples);
 assert.equal(exported.samples.length,48);
 for(const text of fresh){
  const a=E.predict(text,restoredBrowser),b=E.predict(text,after);
  assert.equal(a.label,b.label);
  for(let k=0;k<3;k++)assert(Math.abs(a.scores[k]-b.scores[k])<1e-10);
 }
 browserExportChecked=true;
}
const report={trainingSeconds:seconds,samples:rows.length,vocabulary:m.vocab.length,hidden:m.hidden,gradientCheck:{numericGradient,actualGradient},maxPythonJavaScriptModelError:maxModelError,notebookCasesChecked:notebookResults.experiment_results.length,browserExportChecked,training:trained.history.map(h=>({epoch:h.epoch,loss:h.loss,correct:h.correct,total:h.total,weight:h.weight})),development:E.metrics(m,ev.development),holdout:E.metrics(m,ev.holdout),records,augmentation,invalidModelsRejected:invalidRejected};
fs.writeFileSync(path.join(dir,'核心验收.json'),JSON.stringify(report,null,2));
fs.mkdirSync(path.join(dir,'测试材料'),{recursive:true});
fs.writeFileSync(path.join(dir,'测试材料/第三章初始作品.npc.json'),JSON.stringify(embedded.initial));
fs.writeFileSync(path.join(dir,'测试材料/无效作品.json'),JSON.stringify({...embedded.initial,model:{...m,w1:[]}}));
console.log(JSON.stringify({passed:true,seconds,vocabulary:m.vocab.length,maxModelError,development:report.development.correct,holdout:report.holdout.correct,augmentation},null,2));
