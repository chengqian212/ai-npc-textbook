/* 实际训练的字计数→ReLU隐藏层→三类softmax网络。无外部接口。 */
'use strict';
const EmotionEngine=(()=>{
  const labels=['开心','着急或失落','平静'];
  const lines=['真替你高兴！愿你在溪桥镇玩得开心。','听起来这一路不太顺利。先歇一歇，需要帮忙可以告诉我。',''];
  const copy=x=>JSON.parse(JSON.stringify(x));
  const chars=text=>(text.toLowerCase().match(/[\u3400-\u9fff a-z0-9]/g)||[]).filter(c=>c!==' ');
  function validateSamples(samples){
    if(!Array.isArray(samples)||samples.length<9||samples.length>120)throw Error('请提供9至120条样本，每类至少3条。');
    const rows=samples.map(r=>{
      if(!r||typeof r.text!=='string'||!r.text.trim()||r.text.length>120||!chars(r.text).length||!labels.includes(r.label))throw Error('每条样本需有1至120字的有效句子和一个情绪标签。');
      return {text:r.text.trim(),label:r.label};
    });
    if(new Set(rows.map(r=>chars(r.text).join(''))).size!==rows.length)throw Error('样本句子不要重复（忽略标点和空格）。');
    if(labels.some(l=>rows.filter(r=>r.label===l).length<3))throw Error('每类至少保留3条样本。');
    if(new Set(rows.flatMap(r=>chars(r.text))).size>1500)throw Error('字表过大，请精简样本。');
    return rows;
  }
  function features(text,vocab){
    const counts=new Map();for(const c of chars(text))counts.set(c,(counts.get(c)||0)+1);
    const raw=vocab.map(c=>counts.get(c)||0),norm=Math.sqrt(raw.reduce((s,v)=>s+v*v,0));
    return {x:raw.map(v=>norm?v/norm:0),counts:vocab.map((c,i)=>({char:c,count:raw[i]})).filter(r=>r.count),unknown:[...counts.keys()].filter(c=>!vocab.includes(c))};
  }
  function create(samples){
    samples=validateSamples(samples);const vocab=[...new Set(samples.flatMap(r=>chars(r.text)))].sort();
    let seed=17;const random=()=>{seed=(Math.imul(1664525,seed)+1013904223)>>>0;return seed/4294967296;};
    const hidden=10;
    return {vocab,hidden,epochs:0,w1:vocab.map(()=>Array.from({length:hidden},()=> (random()-.5)*.6)),b1:Array(hidden).fill(.05),w2:Array.from({length:hidden},()=>labels.map(()=>(random()-.5)*.6)),b2:labels.map(()=>0)};
  }
  function forward(x,m){
    const z=m.b1.map((b,j)=>x.reduce((s,v,i)=>s+v*m.w1[i][j],b)),h=z.map(v=>Math.max(0,v));
    const logits=m.b2.map((b,k)=>h.reduce((s,v,j)=>s+v*m.w2[j][k],b)),max=Math.max(...logits),e=logits.map(v=>Math.exp(v-max)),sum=e.reduce((s,v)=>s+v,0);
    return {z,h,scores:e.map(v=>v/sum)};
  }
  function predict(text,m){
    const f=features(text,m.vocab),out=forward(f.x,m),index=out.scores.indexOf(Math.max(...out.scores));
    return {...f,...out,index,label:f.counts.length?labels[index]:'无法判断'};
  }
  function epoch(m,samples){
    const g1=m.w1.map(r=>r.map(()=>0)),gb1=m.b1.map(()=>0),g2=m.w2.map(r=>r.map(()=>0)),gb2=m.b2.map(()=>0);
    for(const row of samples){
      const x=features(row.text,m.vocab).x,{z,h,scores}=forward(x,m),y=labels.indexOf(row.label);
      const delta=scores.map((v,k)=>v-(k===y?1:0));
      const dh=z.map((v,j)=>v>0?delta.reduce((s,d,k)=>s+d*m.w2[j][k],0):0);
      for(let k=0;k<3;k++){gb2[k]+=delta[k];for(let j=0;j<m.hidden;j++)g2[j][k]+=h[j]*delta[k];}
      for(let j=0;j<m.hidden;j++){gb1[j]+=dh[j];for(let i=0;i<x.length;i++)g1[i][j]+=x[i]*dh[j];}
    }
    const rate=.35/samples.length;
    for(let i=0;i<m.vocab.length;i++)for(let j=0;j<m.hidden;j++)m.w1[i][j]-=rate*g1[i][j];
    for(let j=0;j<m.hidden;j++){m.b1[j]-=rate*gb1[j];for(let k=0;k<3;k++)m.w2[j][k]-=rate*g2[j][k];}
    for(let k=0;k<3;k++)m.b2[k]-=rate*gb2[k];
    m.epochs++;
  }
  function metrics(m,rows){
    let loss=0,correct=0;const perClass=labels.map(label=>({label,correct:0,total:0}));
    const predictions=rows.map(r=>{const p=predict(r.text,m),y=labels.indexOf(r.label),ok=p.label===r.label;loss-=Math.log(Math.max(1e-15,p.scores[y]));correct+=Number(ok);perClass[y].total++;perClass[y].correct+=Number(ok);return {text:r.text,expected:r.label,predicted:p.label,scores:p.scores,correct:ok};});
    return {loss:loss/rows.length,correct,total:rows.length,perClass,predictions};
  }
  function train(rows,epochs=400){
    rows=validateSamples(rows);const model=create(rows),history=[];
    for(let i=0;i<=epochs;i++){if([0,1,20,100,200,400].includes(i)||i===epochs)history.push({epoch:i,...metrics(model,rows),weight:model.w1[0][0]});if(i<epochs)epoch(model,rows);}
    return {model,history};
  }
  function respond(text,m,qa){
    const emotion=predict(text,m),location=KeywordEngine.rank(text,qa);
    let response,rule;
    if(!emotion.counts.length){response='这句话还没有足够的已学字词，请再说具体一点。';rule='没有有效特征，提示补充';}
    else if(emotion.label==='平静'){response=location.response;rule='平静类，使用地点问答';}
    else {
      response=lines[emotion.index];
      const asked=/怎么|哪里|在哪|几点|能否|可以|任务|想去|要去|想找|想休息|想住/.test(text);
      if(asked)response+='\n'+location.response;
      rule=asked?'情绪台词加地点问答（人工组合规则）':'只回应心情（人工组合规则）';
    }
    return {input:text,emotion,location,response,rule};
  }
  function validateModel(m,trainedSamples){
    const expected=create(trainedSamples);
    if(!m||m.hidden!==10||JSON.stringify(m.vocab)!==JSON.stringify(expected.vocab)||!Number.isInteger(m.epochs)||m.epochs<0||m.epochs>400)throw Error('模型字表或训练轮数无效。');
    const vec=(v,n)=>Array.isArray(v)&&v.length===n&&v.every(x=>Number.isFinite(x)&&Math.abs(x)<1e5);
    if(!Array.isArray(m.w1)||m.w1.length!==m.vocab.length||!m.w1.every(r=>vec(r,10))||!vec(m.b1,10)||!Array.isArray(m.w2)||m.w2.length!==10||!m.w2.every(r=>vec(r,3))||!vec(m.b2,3))throw Error('模型参数格式无效。');
    return copy(m);
  }
  return {labels,lines,chars,copy,features,create,forward,predict,epoch,metrics,train,respond,validateSamples,validateModel};
})();
if(typeof module!=='undefined')module.exports=EmotionEngine;
