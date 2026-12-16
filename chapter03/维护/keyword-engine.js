/* 本章确定性词典分词 + TF-IDF。无同义词替换、语序规则或远程服务。 */
'use strict';
const KeywordEngine = (() => {
  const words = '铁匠铺 旅馆 溪桥镇 小镇 中央广场 公告栏 石桥 蓝色 屋顶 送信 任务 领取 打造 修理 装备 休息 住宿 客房 歇脚 哪里 怎么 位置 介绍 什么 请问 可以 你好 小智 每天 几点 营业 开放 全天 现在 已经 路过 找到 终于 开心 着急 打听 地方 一晚 想 不 去 找 的 在 是 我 要 过 了 有 个 能 到'.split(' ').sort((a,b)=>b.length-a.length);
  function tokenize(text) {
    const result=[];
    for (const part of text.toLowerCase().match(/[\u3400-\u9fff]+|[a-z0-9]+/g)||[]) {
      if (!/[\u3400-\u9fff]/.test(part)) { result.push(part); continue; }
      for(let i=0;i<part.length;) {
        const word=words.find(w=>part.startsWith(w,i))||part[i];
        result.push(word); i+=word.length;
      }
    }
    return result;
  }
  function count(tokens) { const m=new Map(); for(const t of tokens)m.set(t,(m.get(t)||0)+1); return m; }
  function validate(value) {
    if(!value || value.town!=='溪桥镇' || value.npc_name!=='小智' || !Array.isArray(value.qa) || value.qa.length<2 || value.qa.length>80) throw Error('请保留溪桥镇小智的2至80条问答。');
    if(!Number.isFinite(value.threshold)||value.threshold<0||value.threshold>1)throw Error('阈值应在0到1之间。');
    const qa=value.qa.map(row=>{
      if(!row || typeof row.question!=='string' || !row.question.trim() || row.question.length>300 || !tokenize(row.question).length || typeof row.answer!=='string' || !row.answer.trim() || row.answer.length>800) throw Error('每条问题限1至300字、需有有效词；答案限1至800字。');
      return {question:row.question.trim(),answer:row.answer.trim()};
    });
    if(new Set(qa.map(x=>x.question)).size!==qa.length)throw Error('标准问题不要重复。');
    return {town:'溪桥镇',npc_name:'小智',threshold:value.threshold,qa};
  }
  function rank(text,config,weighted=true) {
    config=validate(config);
    const docs=config.qa.map(x=>tokenize(x.question)), n=docs.length;
    const df=new Map();
    for(const d of docs)for(const t of new Set(d))df.set(t,(df.get(t)||0)+1);
    const idf=t=>Math.log((1+n)/(1+df.get(t)))+1;
    const tokens=tokenize(text), queryCount=count(tokens);
    const vector=ts=>new Map([...count(ts)].filter(([t])=>df.has(t)).map(([t,tf])=>[t,tf*(weighted?idf(t):1)]));
    const q=vector(tokens), norm=v=>Math.sqrt([...v.values()].reduce((s,x)=>s+x*x,0)), qn=norm(q);
    const scores=docs.map((d,i)=>{
      const v=vector(d), vn=norm(v); let dot=0;
      for(const [t,w]of q)dot+=w*(v.get(t)||0);
      return {index:i,question:config.qa[i].question,answer:config.qa[i].answer,score:qn&&vn?dot/(qn*vn):0,shared:[...q.keys()].filter(t=>v.has(t))};
    }).sort((a,b)=>b.score-a.score||a.index-b.index);
    const best=scores[0], ties=best.score>0?scores.filter(x=>Math.abs(x.score-best.score)<1e-10):[];
    let reason='matched',response=best.answer;
    if(!qn || best.score<=0){reason='no-overlap';response='我还没有找到足够的词语线索，请再说具体一点。';}
    else if(best.score<config.threshold){reason='below-threshold';response='这句话与已有问题匹配得还不够，我暂时不能确定。你能换个说法吗？';}
    else if(ties.length>1){reason='tie';response='这句话对应多个同分的候选问题，我还不能确定你要问哪一个。请再说具体一点。';}
    return {input:text,tokens,terms:[...queryCount].map(([term,tf])=>({term,tf,df:df.get(term)||0,idf:df.has(term)?idf(term):null,weight:q.get(term)||0})),scores,weighted,threshold:config.threshold,reason,response,selected:reason==='matched'?best.index:null};
  }
  return {tokenize,validate,rank,words};
})();
if(typeof module!=='undefined')module.exports=KeywordEngine;
