const {test} = require("node:test");
const assert = require("node:assert/strict");
const vm = require("node:vm");
const fs = require("node:fs");
const path = require("node:path");
const root = path.resolve(__dirname,"..");
const read = p => fs.readFileSync(path.join(root,p),"utf8");
const source=read("assets/ai-assistant.js");
const marker="  function element(tag,";
assert.equal(source.split(marker).length,2);
const context={window:{matchMedia:()=>({matches:true}),location:{pathname:"/index.html"}},document:{readyState:"loading",addEventListener(){}}};
vm.createContext(context);
vm.runInContext(source.replace(marker,"  globalThis.guide={answerFor,combine,knowledge,destination,QUICK_QUESTIONS};\n"+marker).replace("  const highlightKey =","  globalThis.guide.directions=GUIDE_DIRECTIONS; globalThis.guide.sections=sectionDefs;\n  const highlightKey ="),context);
const {answerFor,combine}=context.guide;
const sites={home:"index.html",contact:"contact.html",trend:"trend.html",dashboard:"dashboard.html",calculator:"calculator.html",pitch:"pitch.html"};
function check(q, fragment, target, previous=[]){
  const r=answerFor(q,{topics:previous});
  assert.ok(r.answer.includes(fragment),q+" → "+r.answer);
  assert.ok(!/戰情室|專題研究/.test(r.answer),q+" → obsolete label");
  assert.equal(r.links.length,target?1:0,q);
  if(target){
    const [label,page,anchor]=r.links[0];
    assert.equal(page+(anchor?"#"+anchor:""),target,q+" route");
    const html=read(sites[page]);assert.ok(label && (!anchor || html.includes('id="'+anchor+'"')),q+" destination");
  }
  return Array.from(r.topics);
}
const cases=[
 ["你有哪些作品？","企業財務分析","home#research"],
 ["請問你住哪裡？","本站不提供居住區域","contact"],
 ["你現在在哪工作","未載明目前任職單位","contact#career"],
 ["想應徵哪個職位","尚未設定特定職涯目標","contact#education"],
 ["你未來的職涯目標是什麼？","尚未設定特定職涯目標","contact#education"],
 ["未來想往哪個方向發展","尚未設定特定職涯目標","contact#education"],
 ["學習方向","尚未設定特定職涯目標","contact#education"],
 ["黃博詩現在讀什麼科系","萬能科技大學 企業管理系","contact#education"],
 ["工作經歷","築心動物醫院 4 年","contact#career"],
 ["店長任職幾年","約 3 年擔任門市店長","contact#career"],
 ["Tomods的工作","排班","contact#career"],
 ["管理能力","總部方針與營運協調","contact#competencies"],
 ["缺貨要怎麼處理","定期盤點","contact#competencies"],
 ["你如何帶新人","拆成步驟","contact#competencies"],
 ["客訴怎麼處理","釐清問題","contact#competencies"],
 ["總部促銷如何執行","門市檢查重點","contact#competencies"],
 ["聯絡方式","電話、Email 或 LINE","contact#contact-methods"],
 ["戰情室","2024 Q1 至 2025 Q4","dashboard"],
 ["財務分析","2024 Q1 至 2025 Q4","dashboard"],
 ["寶雅財務分析","市場研究沒有收錄各品牌","trend#competition"],
 ["市場研究","藥妝市場研究","trend#background"],
 ["介紹市場研究","藥妝市場研究","trend#background"],
 ["專題研究","藥妝市場研究","trend#background"],
 ["2026年佑全財報","沒有該年度","dashboard"],
 ["毛利率怎麼算","營業毛利÷營業收入","dashboard#chart-margin-title"],
 ["如何上傳Excel","不上傳","dashboard#source-heading"],
 ["財報來源","佑全藥品財務資訊","dashboard#references"],
 ["損益兩平怎麼算","單位邊際貢獻","calculator"],
 ["試算預設條件","1,334 件","calculator"],
 ["安全邊際率","33.33%","calculator"],
 ["敏感度分析","10%","calculator"],
 ["市場有多大","2,160 億元","trend#market"],
 ["為什麼市場成長放緩","未證明放緩的因果","trend#market"],
 ["藥妝研究結論","成長率放緩","trend#conclusion"],
 ["商品結構","48.2%","trend#product-mix-chart"],
 ["網購佔比","162 億元","trend#online-sales"],
 ["購買管道","45.2%","trend#purchase-channels"],
 ["問卷多少人","1,106","trend#purchase-channels"],
 ["藥局和美粧店家數","17,590","trend#competition"],
 ["屈臣氏和康是美差異","OPENPOINT","trend#competition"],
 ["Tomods品牌特色","駐店藥師","trend#competition"],
 ["松本清有哪些特色","獨家系列","trend#competition"],
 ["松本清的市佔率是多少","沒有品牌市占率","trend#competition"],
 ["四家品牌比較","11 個代表品牌","trend#competition"],
 ["台灣藥妝店有哪些","寶雅","trend#competition"],
 ["主要通路有哪些品牌","杏一","trend#competition"],
 ["寶雅是不是藥妝店","美妝生活專賣通路","trend#competition"],
 ["日藥本舖的特色？","日本特色商品","trend#competition"],
 ["札幌藥妝","佑全藥品旗下","trend#competition"],
 ["大樹藥局有哪些商品","處方領藥","trend#competition"],
 ["丁丁藥局","婦嬰","trend#competition"],
 ["佑全保健藥妝","社區藥事服務","trend#competition"],
 ["杏一的定位是什麼","醫療用品通路","trend#competition"],
 ["札幌藥粧與佑全的關係","旗下通路品牌","trend#competition"],
 ["Tomod’s有自己的品牌嗎","DOOU","trend#competition"],
 ["資料來源","研究限制","trend#sources"],
 ["前三個月會做什麼？","不提供門市執行方案","trend#conclusion"],
 ["明天會下雨嗎","沒有明確對應的資料",null],
 ["你家住址","沒有提供",null],
 ["你的銀行帳號","沒有提供",null]
];
test("natural questions route to current portfolio content",()=>{for(const item of cases)check(...item);});
test("follow-ups and independent topic changes",()=>{
  check("那2024年呢","2,132 億元","trend#market",check("市場有多大","2,160","trend#market"));
  check("那2019年呢","4.0%","trend#online-sales",check("網購佔比","162","trend#online-sales"));
  check("那2019年呢","56.9%","trend#product-mix-chart",check("商品結構","48.2","trend#product-mix-chart"));
  check("那2025年呢","3,221,803","dashboard#table-title",check("戰情室","6929","dashboard"));
  check("那當店長多久","約 3 年","contact#career",check("Tomods的工作","排班","contact#career"));
  check("那康是美呢","OPENPOINT","trend#competition",check("工作經歷","築心","contact#career"));
  check("損益兩平怎麼算","邊際貢獻","calculator",["dashboard"]);
});
test("natural work-list, custom calculator inputs and related financial periods",()=>{
  for (const question of ["你有什麼專案作品？","你做了哪些專案？","你完成了什麼作品？"]) {
    const r=answerFor(question,{topics:[]});
    for (const title of ["藥妝市場研究","線上損益試算","企業財務分析","互動式商務策略提案"]) assert.ok(r.answer.includes(title),r.answer);
    check(question,"四項作品","home#research");
  }
  for (const question of ["我想把固定成本調成十萬，要賣幾件？","固定成本10萬元要賣幾件？","如果售價改成200元呢？"]) {
    const r=answerFor(question,{topics:["calcDefaults"]});
    assert.ok(r.answer.includes("自訂試算條件"),r.answer);
    assert.ok(!r.answer.includes("1,334"),r.answer);
    assert.equal(r.links[0][1],"calculator");
  }
  check("試算預設條件","1,334 件","calculator");
  const conversation={topics:[]};
  function ask(question) {
    const r=answerFor(question,conversation);
    if(!r.keepContext) Object.assign(conversation,{topics:r.topics,financialYear:r.financialYear||null,pendingQuarter:r.pendingQuarter||null});
    return r;
  }
  assert.match(ask("佑全2025年第二季的營收").answer,/2025 Q2.*816,840/);
  assert.match(ask("那第四季呢？").answer,/2025 Q4.*817,542/);
  assert.match(ask("那2024年呢？").answer,/3,269,204/);
  assert.match(ask("那第一季呢？").answer,/2024 Q1.*818,097/);
  assert.match(ask("2025年臺灣藥妝市場營收是多少？").answer,/2,160 億元/);
  assert.doesNotMatch(ask("那第四季呢？").answer,/佑全 2024 Q4/);
  assert.match(ask("佑全第四季財報").answer,/2024 年還是 2025 年/);
  assert.match(ask("2025年").answer,/2025 Q4.*817,542/);
  assert.match(ask("那2027年呢？").answer,/沒有該年度/);
  assert.match(ask("你做了哪些專案？").answer,/四項作品/);
  assert.equal(conversation.financialYear,null);
});
test("explicit financial subjects outrank metric keywords and previous topics",()=>{
  check("2025 年臺灣藥妝市場的毛利率是多少？","沒有提供全產業毛利率","trend#market");
  check("松本清 2025 年營益率多少？","沒有公開該品牌","trend#competition");
  check("Tomod’s 2024 年財報","沒有公開該品牌","trend#competition");
  check("2025 年臺灣藥妝市場營收是多少？","2,160 億元","trend#market",["dashboard2025"]);
  check("2024 年藥妝產業營收","2,132 億元","trend#market",["dashboard"]);
  check("那毛利率呢？","沒有提供全產業毛利率","trend#market",["growthComparison"]);
  check("那營益率呢？","沒有公開該品牌","trend#competition",["matsukiyo"]);
  check("佑全 2025 年營益率多少？","營益率 -2.11%","dashboard#table-title",["growthComparison"]);
  for(const brand of ["寶雅","日藥本舖","札幌藥粧","大樹藥局","丁丁藥局","杏一"]){
    check(brand+" 2025 年營益率","沒有公開該品牌","trend#competition",["dashboard2025"]);
    check(brand+" 的市占率是多少","沒有品牌市占率","trend#competition");
  }
  check("那營益率呢","沒有公開該品牌","trend#competition",check("寶雅","美妝生活","trend#competition"));
  check("佑全 2025 年營益率多少","營益率 -2.11%","dashboard#table-title",["poya"]);
  check("佑全 2025 Q1 財報","營益率 -1.41%","dashboard#table-title");
  check("缺貨要怎麼處理","定期盤點","contact#competencies",["dashboard2025"]);
  check("佑全 2025 年營益率","-2.11%","dashboard#table-title");
  check("佑全的市占率是多少","沒有品牌市占率","trend#competition");
  check("統一超 2025 年營收","不提供統一超","dashboard");
  check("損益試算毛利率","邊際貢獻","calculator",["dashboard"]);
  check("佑全與松本清的營收","不同統計口徑",null);
});
test("all demo quarters and annual totals match actual dashboard data",()=>{
  const demo=JSON.parse(read("dashboard.html").match(/const DEMO=Object\.freeze\((\[[\s\S]+?\])\.map/)[1]);
  const fmt=n=>n.toLocaleString("en-US");
  for(const [year,q,revenue,gross,operating,net] of demo){
    const r=answerFor(`佑全 ${year} Q${q} 財報`,{topics:[]});
    for(const n of [revenue,gross,operating,net])assert.ok(r.answer.includes(fmt(n)),r.answer);
    assert.ok(r.answer.includes((gross/revenue*100).toFixed(2)),r.answer);
  }
  for(const year of [2024,2025]){
    const r=answerFor(`佑全 ${year} 年財報`,{topics:[]});
    for(const i of [2,3,4,5])assert.ok(r.answer.includes(fmt(demo.filter(d=>d[0]===year).reduce((a,d)=>a+d[i],0))),r.answer);
  }
});
test("four original shortcuts and new pitch shortcut remain",()=>{
  for(const [topic,destination] of [["introduction","contact#career"],["research","trend#background"],["skills","contact#competencies"],["contact","contact#contact-methods"],["pitch","pitch#slide-1"]]){
    const r=combine([topic]);assert.equal(r.links.length,1);
    const [label,page,anchor]=r.links[0];assert.equal(page+"#"+anchor,destination);
    assert.ok(read(sites[page]).includes('id="'+anchor+'"'));
  }
});


test("product category and prestige research use separate evidence",()=>{
  check("藥妝有哪些商品分類？","六大領域","trend#product-categories");
  check("個人用品占比多少？","未拆出","trend#product-categories");
  check("2023年化妝品進口趨勢","48.3%","trend#beauty-imports");
  check("2026年化妝品進口值","沒有 2025 年以後","trend#beauty-imports");
  check("日本藥妝店引進專櫃品牌嗎？","預計 2027/01/30","trend#premium-beauty");
  check("Olive Young專櫃美妝市占率","沒有收錄","trend#premium-beauty");
});

 test("pitch data and routing are separate from industry and financial topics",()=>{
  const previous=check("介紹商務策略提案","示範目標","pitch#slide-1");
  check("那KPI目標呢","Q1","pitch#slide-5",previous);
  check("佑全 2025 年營益率多少","-2.11%","dashboard#table-title",previous);
  check("有哪些專案","互動式商務策略提案","home#research");
  const dashboard=JSON.parse(read("dashboard.html").match(/const DEMO=Object\.freeze\((\[[\s\S]+?\])\.map/)[1]);
  const pitch=JSON.parse(read("pitch.html").match(/const DATA = (\[[^;]+\]);/)[1]);
  assert.deepEqual(pitch,dashboard);
  assert.deepEqual(dashboard,JSON.parse(read("_qa/finance-demo-6929.json")).rows);
});

test("CAGR is an explicit estimate, and school has the approved public label",()=>{
  check("藥妝產業背景","4.5%","trend#background");
  check("4751 和 4752 是什麼","藥品及醫療用品零售","trend#background");
  check("藥妝市場 CAGR","2.76%","trend#market-cagr");
  check("2026年預估全年營業額","2,251 億元","trend#market-cagr");
  check("哪裡念書","萬能科技大學 企業管理系","contact#education");
  for (const question of ["自我介紹", "哪裡念書", "教育背景"]) {
    const answer=answerFor(question,{topics:[]}).answer;
    assert.ok(answer.includes("萬能科技大學 企業管理系"),question);
    assert.ok(!/進修部|四系1甲|目前就讀|就讀中|2026 年 10 月|2030 年 6 月/.test(answer),question);
  }
});

test("consumer evidence routes independently and does not imply shares or earnings",()=>{
  check("消費者選購考量","價格、產品成分","trend#consumer-decisions");
  check("男性保養品使用率","46.3%","trend#consumer-decisions");
  check("女性的彩妝使用率","61.0%","trend#consumer-decisions");
  check("2026年美妝保養銷售指數","2026 Q3 約 100","trend#beauty-purchases");
  check("香氛零售銷售額趨勢","136.6%","trend#fragrance-trend");
  check("香水零售市占率","不包含市場占有率","trend#fragrance-trend");
  check("全球美妝市場走勢","18%","trend#global-beauty-trends");
  check("Ulta Beauty","5.8%","trend#global-beauty-trends");
  check("Ulta 美妝營益率","不提供所詢指標","trend#global-beauty-trends");
  check("佑全 2025 年營益率","-2.11%","dashboard#table-title",["fragranceTrend"]);
});

test("approved December follow-up: recent market, purchase and channel evidence",()=>{
  check("2026年11月藥妝零售營業額","191 億元","trend#market");
  check("2026年1-11月藥妝營業額","2,049 億元","trend#market");
  check("保養品旺季銷售下滑嗎","5.2%","trend#beauty-purchases");
  check("2026年美妝保養銷售指數","2026 Q3 約 100","trend#beauty-purchases");
  check("護髮關注度","站內注意力","trend#category-interest");
  check("專櫃試用的購物體驗","81.1%","trend#shopping-experience");
  check("跨境美妝購買動機","64.1%","trend#cross-border-beauty");
  check("跨境美妝市占率","不是市場占有率","trend#cross-border-beauty");
  check("購買管道調查樣本","697","trend#purchase-channels");
  check("佑全2025年營益率","-2.11%","dashboard#table-title",["crossBorderBeauty"]);
});

test("latest official product mix, historical comparisons and portfolio heading",()=>{
  const latest=check("商品銷售結構","48.2%","trend#product-mix-chart");
  for(const value of ["22.1%","13.6%","7.8%","5.9%","2.4%"]) check("2025 年商品銷售結構",value,"trend#product-mix-chart");
  check("那2024年呢","47.7%","trend#product-mix-chart",latest);
  check("2026 年商品銷售結構","尚未公布","trend#product-mix-chart");
  check("你有哪些作品？","四項作品","home#research");
});

test("every assistant knowledge link resolves to an existing public page and anchor",()=>{
  const {knowledge,destination,QUICK_QUESTIONS}=context.guide;
  let checked=0;
  for(const [topic,item] of Object.entries(knowledge)){
    for(const [label,page,anchor] of item.links||[]){
      assert.ok(label && sites[page],topic+" invalid page "+page);
      const expected=sites[page]+(anchor?"#"+anchor:"");
      assert.equal(destination(page,anchor),expected,topic);
      const html=read(sites[page]);
      if(anchor) assert.ok(html.includes('id="'+anchor+'"'),topic+" missing anchor "+anchor);
      checked++;
    }
  }
  for(const [,question,topic] of QUICK_QUESTIONS){
    assert.ok(question && knowledge[topic] && knowledge[topic].links.length,question);
  }
  assert.ok(checked>=50,"knowledge link coverage");
  assert.equal(destination("calculator"),"calculator.html");
  console.log("Verified "+checked+" knowledge links and five quick topics");
});

test("reminder bubble targets reflect current portfolio topics, not retired sections",()=>{
  const {directions,sections,knowledge}=context.guide;
  const names=directions.map(d=>d[0]);
  assert.equal(new Set(names).size,names.length);
  for(const [target,excluded,phrases] of directions){
    assert.ok(knowledge[target] && knowledge[target].links.length,target);
    assert.ok(excluded.length && phrases.length,target);
    assert.ok(phrases.every(p=>!/(90天|專題研究|履歷下載|數位分身|應徵|戰情室|精選作品|數據分析)/.test(p)),target);
  }
  assert.ok(!names.includes("data")&&!names.includes("roadmap")&&!names.includes("resume"));
  assert.deepEqual(Array.from(sections.home,d=>d[1]),["profile","research"]);
  assert.deepEqual(Array.from(sections.trend,d=>d[1]),["background","market","products","consumer","competition","international","conclusion","sources"]);
  assert.equal(knowledge.introduction.links[1][2],"research");
});

test("market periods and distinct evidence never substitute another period or metric",()=>{
  const cases=[
    ["2025年11月藥妝市場營業額是多少？","194 億元","trend#market"],
    ["2026年1月藥妝市場營業額是多少？","180 億元","trend#market"],
    ["2026年10月藥妝市場營業額是多少？","205 億元","trend#market"],
    ["2025年1至11月藥妝市場營業額？","約 1,966 億元","trend#market"],
    ["2024年11月藥妝市場營業額是多少？","未提供完整的 2024 年 11 月","trend#market"],
    ["2027年11月藥妝市場營業額是多少？","未提供完整的 2027 年 11 月","trend#market"],
    ["2025年跨境美妝購買調查","未收錄你詢問的其他期間","trend#cross-border-beauty"],
    ["2025年專櫃試用購物體驗","未收錄你詢問的其他期間","trend#shopping-experience"],
    ["2025年購買管道調查","未收錄你詢問的其他期間","trend#purchase-channels"],
    ["2025年美妝保養品使用率","未收錄你詢問的其他期間","trend#consumer-decisions"],
    ["2024年藥妝產業占整體零售比重","未收錄其他年度","trend#background"],
    ["2025年網路銷售額多少","162 億元","trend#online-sales"],
    ["2025年網銷成長率","年增 4.9%","trend#online-sales"],
    ["2025年藥妝市場網購成長率","年增 4.9%","trend#online-sales"],
    ["2024年網路銷售額多少","沒有你詢問年度","trend#online-sales"],
    ["2024至2025年藥妝市場CAGR","1.31%","trend#market-cagr"],
    ["2019年藥妝市場CAGR","請指定起始及結束年度","trend#market-cagr"],
    ["2026年11月台灣整體零售年增率","不能以藥妝零售年增率代替","trend#market"],
    ["2026年1-11月整體零售年增率","整體零售累計年增 4.8%","trend#market"],
    ["台灣2025年美妝電商銷售額","未提供單獨美妝電商","trend#online-sales"],
    ["2026全年美妝營收預估","未收錄單獨美妝","trend#market"],
  ];
  for(const c of cases)check(...c);
  assert.doesNotMatch(answerFor("2025年11月藥妝市場營業額",{topics:[]}).answer,/191 億元/);
  assert.doesNotMatch(answerFor("2025年跨境美妝購買調查",{topics:[]}).answer,/64.1%/);
});

test("finance period ranges, comparisons and unsupported company or metric",()=>{
  for(const c of [
    ["佑全2025年上半年營收","1,614,712","dashboard#table-title"],
    ["佑全2025年1-6月營收","1,614,712","dashboard#table-title"],
    ["佑全2025年2月營收","不提供單月","dashboard"],
    ["佑全2025年第2季到第4季的營業收入","2,423,931","dashboard#table-title"],
    ["2025年佑全營收較2024年成長多少？","1.45%","dashboard#table-title"],
    ["佑全2024年Q1和2025年Q1營收比較","2.47%","dashboard#table-title"],
    ["佑全6929 2025年市占率","沒有提供市場占有率","dashboard"],
    ["佑全2025年淨利率","−2.27%","dashboard#table-title"],
    ["佑全2025年全年營業收入","3,221,803","dashboard#table-title"],
    ["佑全2025年每股盈餘","未收錄你詢問","dashboard"],
    ["佑全2025年EPS","未收錄你詢問","dashboard"],
    ["佑全2025 Q2相比Q1營收","增加 2.38%","dashboard#table-title"],
    ["佑全2025年Q3季增率","減少 3.34%","dashboard#table-title"],
    ["台積電2025年毛利率","未收錄你詢問的其他公司","dashboard"],
  ])check(...c);
  const compare=answerFor("佑全2024年Q1和2025年Q1營收比較",{topics:[]}).answer;
  assert.match(compare,/818,097/);assert.match(compare,/797,872/);
  const annual=answerFor("佑全2025年營收較2024年成長多少？",{topics:[]}).answer;
  assert.match(annual,/3,269,204/);assert.match(annual,/3,221,803/);
});
test("related follow-ups preserve the exact period or source and do not rely on old unrelated content",()=>{
  let conversation={topics:[]};
  function ask(q){
    const r=answerFor(q,conversation);
    if(!r.keepContext)conversation={topics:r.topics,financialYear:r.financialYear||null,pendingQuarter:r.pendingQuarter||null,financialQuarters:r.financialQuarters||null,marketYear:r.marketYear||null,marketMonthRange:r.marketMonthRange||null};
    return r.answer;
  }
  assert.match(ask("佑全上半年營收"),/2024 年還是 2025 年/);
  assert.match(ask("2025年"),/1,614,712/);
  assert.match(ask("佑全2025年第二季營收"),/816,840/);
  assert.match(ask("那毛利率呢？"),/2025 Q2 毛利率 33.57%/);
  assert.match(ask("那稅後淨利呢？"),/2025 Q2 稅後淨利 -6,660/);
  assert.match(ask("那第四季呢？"),/817,542/);
  assert.match(ask("佑全2025年全年營收"),/3,221,803/);
  assert.match(ask("那營業利益呢？"),/2025 年 營業利益 -68,024/);
  assert.match(ask("專櫃試用購物體驗"),/656/);
  assert.match(ask("那調查的樣本多少人？"),/656/);
  assert.doesNotMatch(ask("那調查的樣本多少人？"),/1,106/);
  assert.match(ask("你以前在Tomods當店長多久"),/約 3 年/);
  assert.match(ask("那營業額呢？"),/未公開任職門市/);
  assert.match(ask("2026年11月藥妝市場營業額"),/191 億元/);
  assert.match(ask("那10月呢"),/205 億元/);
  assert.match(ask("那2025年呢"),/197 億元/);
  assert.match(ask("介紹商務策略提案"),/示範目標/);
  assert.match(ask("提案KPI有哪些"),/95%/);
  assert.match(ask("那下載呢"),/儲存為 PDF/);
});
test("handbook PDF export guides visitors to the proposal, not the retired resume",()=>{
  check("簡報可以下載PDF嗎","儲存為 PDF","pitch#slide-1");
  check("下載PDF","儲存為 PDF","pitch#slide-1");
  check("提案KPI有哪些","95%","pitch#slide-5");
  check("下載履歷PDF","可直接閱讀","contact#career");
});

test("routes operating costs and expenses to official individual statements",()=>{
  check("2025年佑全營業費用是多少？","1,136,065 仟元","dashboard#table-title");
  check("2025年佑全營業成本是多少？","2,153,762 仟元","dashboard#table-title");
  check("比較佑全2024和2025年營業費用","1,153,921 仟元","dashboard#table-title");
  check("佑全2026年營業成本","沒有該年度","dashboard");
  check("營業費用怎麼算","營業毛利減營業利益","dashboard#table-title");
  check("營業成本怎麼算","營業收入減營業毛利","dashboard#table-title");
});

test("distinguishes research PDF from pitch and local company imports",()=>{
  for(const q of ["研究資料PDF可下載嗎","市場研究可以下載嗎","如何儲存市場研究PDF","研究頁面怎麼列印"]){
    check(q,"沒有獨立的整頁 PDF 下載","trend#sources");
  }
  check("可以匯入自己公司的資料嗎？","不會上傳或儲存","dashboard#source-heading");
  check("我匯入的資料毛利率是多少","小助手不會讀取你匯入的資料","dashboard#source-heading");
  check("我的公司營業費用多少","小助手不會讀取你匯入的資料","dashboard#source-heading");
  check("你的作品集中有什麼功能","四項作品","home#research");
});

test("deep research topics use the approved section and never infer formula performance",()=>{
  for(const [q,match,link] of [
    ["介紹市場研究","八章","trend#background"],
    ["產業價值鏈是什麼","四個環節","trend#industry-chain"],
    ["商品與技術趨勢","成品試驗","trend#product-technology"],
    ["SPF和PA有什麼不同","UVB","trend#product-technology"],
    ["防曬市場規模是多少","不能以整體藥妝數字代替","trend#product-technology"],
    ["定妝成膜及控油粉體","成膜與吸附","trend#product-technology"],
    ["什麼是化粧品PIF","不是政府","trend#product-technology"],
    ["國際市場觀察","Ulta","trend#international"]
  ])check(q,match,link);
});
