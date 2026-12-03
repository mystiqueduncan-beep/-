/* Portfolio AI guide: entirely local, portfolio guide for GitHub Pages.
 * No external service, API key, analytics or user-message transmission. Only
 * reminder timing and phrase history use tab-local session storage.
 * Answers are limited to verified facts already published in this portfolio.
 */
(() => {
  "use strict";

  const routes = { home:"index.html", trend:"trend.html", contact:"contact.html", resume:"resume.html", calculator:"calculator.html" };
  const reduceMotion = window.matchMedia &&
    window.matchMedia("(prefers-reduced-motion: reduce)").matches;
  const currentPage = window.location.pathname.split("/").pop() || "index.html";
  function destination(target, section) {
    return (routes[target] || routes.home) + (section ? "#" + section : "");
  }

  // Text is drawn from the site's published work experience, skills, study
  // dates and proposal; proposals are never presented as achieved results.
  const knowledge = {
    introduction: {
      answer: "您好，我是黃博詩，目前就讀萬能科技大學企業管理系，並以台灣松本清的區域營運經理為職涯發展目標。\n\n我具備 6 年 Tomod’s 日系藥妝經驗，其中 3 年擔任門市店長，負責門市營運、人力調度、商品庫存、營收與成本檢視，以及總部方針與門市之間的協調。\n\n此外，我曾在築心動物醫院任職 4 年，期間兼任新人帶訓，並具備 2 年 Levi’s 服飾零售經驗。不同產業的服務經歷，讓我更加重視顧客需求、標準作業流程、人員培育與團隊合作。\n\n我希望將既有的單店管理經驗與企業管理知識，延伸至跨店協調、巡店及店長輔導。因此，我也整理了藥妝產業趨勢研究，提出六項營運改善方針與 90 天推進構想，作為未來區域營運管理的思考基礎。",
      links: [["查看工作經歷", "home", "career"], ["了解應徵動機", "home", "motivation"]]
    },
    experience: {
      answer: "工作經歷包含：Tomod's 日系藥妝約 6 年（其中門市店長約 3 年）；築心動物醫院 4 年，擔任櫃台助理兼新人帶訓；Levi's 連鎖服飾 2 年，從事門市銷售、陳列和庫存工作。各段經歷的實際職責可在作品集中查看。",
      links: [["查看完整工作經歷", "home", "career"]]
    },
    tomods: {
      answer: "在 Tomod's，從門市正職走向門市店長。作品集記載的工作包括賣場營運、日常排班、人員帶訓、營收與成本檢視、商品研習，以及主持門市例會、參與總部月會。藥妝工作經歷約 6 年，其中店長約 3 年。",
      links: [["查看 Tomod's 經歷", "home", "career"]]
    },
    levis: {
      answer: "在 Levi's 任職約 2 年，負責主動銷售、依身型與穿搭需求提供建議，也參與陳列、商品整燙、補貨與庫存清點。這是服飾門市的工作經歷，不是區域經理職務。",
      links: [["查看 Levi's 經歷", "home", "career"]]
    },
    zhuxin: {
      answer: "在築心動物醫院任職約 4 年，擔任櫃台助理兼新人帶訓。工作涉及門診預約掛號、收費、飼主溝通、就診引導，以及新人的實務操作帶訓。",
      links: [["查看築心工作經歷", "home", "career"]]
    },
    skills: {
      answer: "作品集列出四項核心管理能力：① 門市營運與人力調度；② 新人帶訓與工作指導；③ 顧客服務與客訴處理；④ 總部方針與營運協調。這些能力主要來自既有門市實務。",
      links: [["閱讀核心管理能力", "home", "competencies"]]
    },
    research: {
      answer: "藥妝產業研究從市場與競爭、消費者行為、商圈展店、數位轉型及人才管理切入，延伸提出六項門市改善方針、90 天區域營運推進計畫與衡量指標。它是研究與改善提案，不代表已實施或獲得企業驗證的成果。",
      links: [["閱讀完整產業研究", "trend", "market"], ["查看六項改善方針", "trend", "strategy"]]
    },
    strategy: {
      answer: "改善提案的六個方向是：熱銷缺貨與即期庫存、尖峰排班與現場服務、商品諮詢與新人帶訓、體驗陳列與特色商品、會員回購與跨通路承接、數位工具與作業成本。90 天計畫依序建立基準、選店試行、比較成效。這些是待評估的方案，不是已完成的績效。",
      links: [["查看六項改善方針", "trend", "strategy"], ["查看 90 天計畫", "trend", "roadmap"]]
    },
    education: {
      answer: "目前就讀萬能科技大學企業管理系，2026 年 10 月入學，預計 2030 年 6 月畢業。網站明確標示為就讀中，並非已畢業。",
      links: [["查看教育背景", "contact", "education"]]
    },
    motivation: {
      answer: "作品集以台灣松本清區域營運經理為應徵目標，說明希望將既有的單店管理、帶訓與營運協調經驗，延伸到跨店營運改善的思考。相關措施是到任後構想，而非已任職或已完成的成果。",
      links: [["閱讀應徵動機", "home", "motivation"], ["查看到任後構想", "home", "proposal"]]
    },
    resume: {
      answer: "可於個人聯絡資訊頁找到原有個人簡歷入口，並使用該頁的 A4 列印與 PDF 功能。",
      links: [["前往個人聯絡資訊", "contact", ""]]
    },
    contact: {
      answer: "您可以透過行動電話、Email 或 LINE 與我聯絡。個人聯絡資訊頁提供直接撥打電話、開啟郵件、LINE 及複製資訊的功能。",
      links: [["前往聯絡資訊", "contact", ""]]
    },

  };

  Object.assign(knowledge, {"cases":{"answer":"改善構想包含新人帶訓流程標準化、尖峰排班與補貨調度、總部方針與門市例會，以過往實務延伸為區域巡店管理的構想。具體細節與成效於面談確認。","links":[["查看門市營運改善構想","home","cases"]]},"proposal":{"answer":"到任後先熟悉規範及商圈特性，再與主管和店長確認優先改善重點，經核可後選店試行、記錄回饋及檢討成效。實際安排依公司制度與主管指示調整。","links":[["查看到任後工作構想","home","proposal"]]},"market":{"answer":"研究由市場趨勢及商品結構切入，作為門市資源配置與營運決策的起點。","links":[["查看市場趨勢與營運決策","trend","market"]]},"competition":{"answer":"研究討論特色商品、電子會員、專業照護、在地選品、門市取貨與虛實通路等競爭面向。","links":[["查看品牌競爭與市場定位","trend","competition"]]},"consumer":{"answer":"研究探討美妝保養品購買管道、價格與成分考量，以及價值感知、體驗及信任。","links":[["查看消費者行為與購物心理","trend","consumer"]]},"location":{"answer":"研究以商圈資料及實地查核、投資效益與風險作為展店策略的考量。","links":[["查看商圈研究與展店策略","trend","location"]]},"digital":{"answer":"研究涵蓋庫存與效期管理、AI 輔助補貨、電子標籤與掃碼、會員與門市承接。","links":[["查看零售數位轉型","trend","digital"]]},"people":{"answer":"專題提出清楚的工作標準、分階段新人帶訓、具體行為回饋，並兼顧人效與工作負荷。","links":[["查看人才管理","trend","people"]]},"roadmap":{"answer":"90 天計畫分三階段：建立基準及確認優先問題、選店試行及每週追蹤、比較成效並決定是否擴大。這是推進構想，不是已實施的成果。","links":[["查看90 天推進計畫","trend","roadmap"]]},"metrics":{"answer":"評估面向包含同店營收、毛利額與毛利率、抽查缺貨率、報損成本率、人時營業額及會員回購率，屬於評估構想。","links":[["查看營運成效與成本評估","trend","metrics"]]},"sources":{"answer":"專題末尾列出資料來源及研究限制，可前往查閱原始研究依據。","links":[["查看資料來源","trend","sources"]]},"region":{"answer":"應徵職位為區域營運經理，志願區域為桃竹苗及大台北；到職與排班安排於面談確認。","links":[["查看應徵資訊","contact",""]]}});
  const patterns = [
    ["region", ["志願區域","區域任職","任職區域","希望在哪些區域","到職與排班"]],
    ["roadmap", ["90天","九十天","推進計畫"]],
    ["metrics", ["評估改善成效","評估指標","績效指標","毛利率","缺貨率","人時營業額","kpi"]],
    ["sources", ["研究來源","研究依據","資料來源"]],
    ["cases", ["如何改善門市營運","門市營運改善構想","改善構想"]],
    ["proposal", ["到任後會怎麼規劃","到任後工作構想"]],
    ["market", ["市場研究","商品結構"]],
    ["competition", ["品牌競爭","品牌如何競爭"]],
    ["consumer", ["顧客重視","消費者行為","購物心理"]],
    ["location", ["展店","商圈研究"]],
    ["digital", ["數位工具","數位轉型"]],
    ["people", ["人才管理","培育門市人才"]],
    ["contact", ["如何聯絡", "聯絡", "聯繫", "連絡", "聯絡方式", "聯絡資訊", "電子郵件", "信箱", "email", "mail", "電話", "line", "怎麼找你"]],
    ["resume", ["簡歷", "履歷表", "履歷pdf", "下載履歷", "列印履歷", "列印簡歷", "下載pdf", "a4", "pdf"]],
    ["education", ["學歷", "學校", "萬能", "企管系", "大學", "畢業", "就學", "讀什麼", "入學", "就讀", "學系"]],
    ["levis", ["levis", "牛仔", "服飾工作"]],
    ["zhuxin", ["築心", "動物醫院", "獸醫院"]],
    ["tomods", ["tomods", "tomods工作", "藥妝店長", "三友藥妝"]],
    ["strategy", ["90天", "九十天", "kpi", "績效指標", "改善方針", "改善策略", "改善計畫", "改善方案", "營運改善", "執行計畫", "管理提案", "六項", "6項"]],
    ["research", ["產業分析", "產業研究", "分析專題", "分析專案", "產業專題", "藥妝專題", "研究專題", "專題", "市場趨勢", "藥妝產業", "商圈", "數位轉型", "消費者行為", "專案", "競爭分析"]],
    ["skills", ["核心能力", "核心管理", "核心專長", "核心優勢", "企管核心", "管理能力", "專長", "優勢", "技能", "擅長", "強項", "帶訓", "排班"]],
    ["experience", ["工作經歷", "工作經驗", "過往經歷", "經歷", "資歷", "做過哪些工作", "任職", "履歷", "店長經驗"]],
    ["motivation", ["應徵動機", "應徵", "松本清", "求職", "為什麼選擇", "到任後"]],
    ["introduction", ["自我介紹", "介紹自己", "你是誰", "你叫什麼", "黃博詩", "博詩是誰", "關於你"]],
    ["greeting", ["你好", "您好", "嗨", "哈囉", "hello", "hi", "謝謝"]]
  ];

  function normalize(value) {
    return String(value).toLocaleLowerCase().normalize("NFKC").replace(/[^\p{L}\p{N}]/gu, "");
  }

  // Keep Latin terms as words: "online" must not match LINE, and "this"
  // must not match the greeting "hi". Chinese phrases can match naturally.
  function matches(question, word) {
    if (/^[a-z0-9]+$/i.test(word)) {
      const latin = String(question).normalize("NFKC").toLowerCase().replace(/['’]/g, "");
      return new RegExp("(^|[^a-z0-9])" + word.toLowerCase() + "(?=$|[^a-z0-9])").test(latin);
    }
    return normalize(question).includes(normalize(word));
  }

  // Prioritize what the visitor is asking about, not which exact phrase
  // they happen to type. Keep answers grounded in the public portfolio.
  const aliases = {
    skills: ["專業能力","專業技能","你會什麼","會什麼","拿手","擅長什麼","強在哪","有什麼本事","有什麼能力","能做什麼","管理面向","你能帶來什麼","專長","强項","competencies","professional skills","skills","得意なこと","強み"],
    experience: ["以前在哪上班","以前在哪工作","之前做什麼","做過什麼","做過哪些","在哪工作過","做過哪幾份","帶過店","職場背景","從業背景","零售經驗","過去在哪","work experience","career"],
    tomods: ["tomod","tomods","拖莫","特美事","日系藥妝店","藥妝店經歷"],
    zhuxin: ["動物診所","寵物醫院"],
    education: ["在哪念書","哪裡念書","念哪間","念什麼","念什麼系","讀哪間","讀哪所","讀哪裡","讀哪個系","在哪讀書","還在念書","學生","education"],
    contact: ["怎麼跟你聯絡","怎麼找到你","怎麼聯繫","怎麼約你","約面談","聯絡得到","寄信","加好友","打給你","手機號碼","contact"],
    motivation: ["想做區域經理","想做區域營運","想做區經理","為什麼想去","為何想去","想應徵什麼","下一份想做什麼","職涯目標","想挑戰什麼"],
    roadmap: ["前三個月","前90天","前九十天","前3個月","三個月規劃","三個月計畫","前三月","90day"],
    strategy: ["怎麼改善門市","怎麼讓門市更好","怎麼提升營運","六個改善","六項方針"],
    people: ["怎麼教新人","如何教新人","新人怎麼帶","怎麼帶新人","怎麼訓練新人","員工訓練"],
    research: ["這份研究","這個專題","研究重點","研究寫了什麼","研究做了什麼","研究在談什麼","產業報告"],
    sources: ["根據什麼","根據哪些","資料哪來","數據哪來","資料從哪","有什麼依據","引用什麼"],
    metrics: ["怎麼衡量","怎麼知道有效","如何衡量","怎麼驗證成效","看哪些數字"],
    location: ["怎麼選點","店開在哪","開店選址"],
    digital: ["電子標籤","數位化","智慧補貨","ai補貨"],
    resume: ["列印作品集","履歷檔","resume"],
    calculator: ["怎麼算損益","損益試算","損益兩平","損益平衡","打平","試算機","試算表","breakeven","break even"]
  };
  const extra = {
    calculator:{answer:"右下角的「線上損益試算」可以輸入售價、每件變動成本、固定成本和每月銷量，查看需要賣多少才打平。兩平銷售量是固定成本除以每件的邊際貢獻；要算至少幾件時，結果往上取整。",links:[["開啟線上損益試算","calculator",""]]},
    training:{answer:"帶新人時，黃博詩把收銀、補貨、諮詢和退換貨拆成步驟，再依照同仁卡住的地方給具體回饋。從步驟指引到回饋，都是作品集列出的實務做法。",links:knowledge.skills.links},
    staffing:{answer:"在門市排班上，黃博詩會依平日、假日的客流調人，把人力留給關鍵時段。營運工作也包括定期盤點、缺貨查補和檢視營收與耗損。",links:knowledge.skills.links},
    service:{answer:"遇到客訴時，黃博詩會先聽完整、釐清發生了什麼，再依門市規範協助。平時則先理解顧客需求，再提供商品選購建議。",links:knowledge.skills.links},
    coordination:{answer:"黃博詩把總部月會的促銷、陳列要求整理成門市檢查重點，再用週會與團隊確認，也會協調物流配送與檔期陳列進度。",links:knowledge.skills.links}
  };
  Object.assign(knowledge,extra);
  const knownFacets = [
    ["training",/新人|帶訓|帶人|教同事|培訓|培育|訓練員工|訓練同仁/],
    ["staffing",/排班|人力|調班|調度|缺人|尖峰/],
    ["service",/客訴|抱怨|奧客|顧客服務|顧客不滿/],
    ["coordination",/總部|跨部門|門市週會|門市例會/]
  ];
  const employers = ["tomods","zhuxin","levis"];
  const durations = {
    tomods:"黃博詩在 Tomod’s 約 6 年，其中約 3 年擔任門市店長。",
    zhuxin:"黃博詩在築心動物醫院約 4 年，任職期間也兼任新人帶訓。",
    levis:"黃博詩在 Levi’s 約 2 年，從事服飾門市銷售與營運。"
  };

  function combine(topics) {
    const seen = new Set();
    const links = topics.flatMap(key => knowledge[key].links).filter(([,page,hash]) => {
      const id = page + "#" + hash;
      if (seen.has(id)) return false;
      seen.add(id);
      return true;
    });
    return {answer:topics.map(key=>knowledge[key].answer).join("\n\n"),links,topics};
  }

  // Short subjects are meaningful even in a new conversation. Treat these
  // as exact phrases so, for example, a question about company performance
  // doesn't pick up the generic word "能力" and become a résumé answer.
  const shortSubjects = new Map(Object.entries({
    skills:["能力","專業","哪方面擅長","有哪些能力","有什麼技能","強項"],
    experience:["工作","經驗","職歷","工作內容","做過甚麼"],
    education:["學歷","教育","念書","讀書","哪間學校","讀哪裡"],
    research:["研究","專題","藥妝研究"], strategy:["策略","改善"],
    roadmap:["三個月","90日","九十日","進度計畫"], sources:["來源","引用","出處"],
    metrics:["成效","指標"], contact:["聯絡","聯繫","聯絡方式","聯絡方法","聯絡管道"],
    calculator:["損益","兩平","試算","在哪試算"], resume:["列印","履歷下載"],
    motivation:["動機","職涯","目標"]
  }).flatMap(([topic,words])=>words.map(word=>[normalize(word),topic])));

  function answerFor(question, context) {
    const value = normalize(question);
    // With two plausible subjects in the last answer, don't silently choose
    // one for a pronoun or a duration question.
    const previous = context.topics.length === 1 ? context.topics[0] : "";
    if (/^(你好|您好|嗨+|哈囉|hello|hi|謝謝(你)?|感謝(你)?)$/.test(value)) {
      return {answer:/謝|感謝/.test(value) ? "不客氣。有想接著了解的，直接問我就好。" : "你好！想先認識黃博詩，還是看看這份藥妝研究的重點？", links:[],topics:[]};
    }
    if (/天氣|股價|最新新聞|明牌|政治立場|住址|身分證|身份證|銀行帳號|家人電話|生日|性別|健康狀況|前一份薪水|薪資待遇/.test(value)) {
      return {answer:"作品集沒有提供這項資訊，我不能替它補答案。你是想了解黃博詩的公開背景、工作經驗，還是找聯絡方式？",links:[],topics:[]};
    }

    const short = shortSubjects.get(value.replace(/^(?:請問|我想問|我想了解|那麼|那)/,"").replace(/[嗎呢]$/,""));
    const linkedWork = /^(那|所以|這份|那份|這段).*(工作內容|職責|負責什麼|平常做什麼|工作是什麼)$/.test(value);
    if (linkedWork && employers.includes(previous)) return combine([previous]);
    const allKeys = new Set([...patterns.map(([key])=>key),...Object.keys(aliases)]);
    const ranked = [...allKeys].filter(key=>key!=="greeting").map(key=>{
      const terms = [...new Set([...(aliases[key] || []), ...(patterns.find(entry=>entry[0]===key)?.[1] || [])])];
      const hits = terms.filter(term => matches(question,term));
      const score = hits.length ? Math.max(...hits.map(term=>Math.min(9,normalize(term).length))) + Math.min(3,hits.length-1) : 0;
      return {key,score};
    }).filter(item=>item.score>0).sort((a,b)=>b.score-a.score);
    const matched = key => ranked.some(item=>item.key===key);
    const companies = employers.filter(matched);
    if (linkedWork && !companies.length && employers.includes(previous)) return combine([previous]);
    const follow = /^(那|所以|接著|接下來|還有|然後|例如|可以再|能再|它|這個|這些)|呢$/.test(value);
    const askingTenure = /多久|幾年|多少年|年資/.test(value);
    const tenureFollowup = /^(?:那|所以|請問)?(?:他|她|你)?(?:在那裡|在那邊|那家店|那份工作)?(?:任職|工作|做了?|當店長|擔任店長|店長)?(?:多久了?|幾年了?|多少年了?|年資)(?:呢|嗎)?$/.test(value);
    if (askingTenure && (companies.length || (!ranked.length && tenureFollowup && employers.includes(previous)))) {
      const topics=companies.length ? companies : [previous];
      return {...combine(topics),answer:topics.map(key=>durations[key]).join("\n\n")};
    }
    if (askingTenure && !ranked.length) {
      return {answer:"你想知道哪一段做了多久？黃博詩有 Tomod’s、築心動物醫院和 Levi’s 三段公開經歷。",links:[],topics:[]};
    }
    const stage = value.match(/(第[一二三123]|最後一|最後|第一個月|第二個月|第三個月)(階段|步|個月|期)?/);
    if (stage && (matched("roadmap") || (!short && !ranked.length && previous==="roadmap" && /^(?:那|所以|接著)?(?:第[一二三123]|最後)/.test(value)))) {
      const phase=/一|1/.test(stage[0])&&!/最後/.test(stage[0]) ? 0 : /二|2/.test(stage[0]) ? 1 : 2;
      const steps=["第一階段先建立各店的基準，和主管及店長確認最優先的問題，不急著一起改所有門市。","第二階段選店試行、每週追蹤指標與門市回饋，記下哪些做法能落地、哪些需要調整。","第三階段把試行成果與基準做比較，再決定擴大、調整或停止。這是規劃，不是已完成的成果。"];
      return {...combine(["roadmap"]),answer:steps[phase]};
    }
    const facet=knownFacets.find(([,re])=>re.test(value))?.[0];
    if (facet && !companies.length && !matched("roadmap") && !/研究|策略|改進|怎麼改善|怎麼衡量/.test(value)) {
      return combine([facet]);
    }
    if (companies.length && !/還有|以及|跟.*(?:聯絡|學校)|同時|分別/.test(value)) return combine(companies);
    if (matched("contact") && /寄信|郵件|信箱|email|mail/.test(value)) {
      return {...combine(["contact"]),answer:"你可以到聯絡頁的 Email 區塊直接開啟郵件，也可以複製信箱地址。"};
    }
    if (short && !ranked.some(item=>item.key!==short && item.score>=4)) return combine([short]);
    if (!ranked.length) {
      if (previous && /^(那|可不可以|能不能|可以|請|接著)?再?(多|更|仔細|詳細|具體)?(說|講|介紹|聊|解釋|補充)(詳情|一點|一些|一下|一個|更多|詳細一點|看看)?(呢|嗎)?$/.test(value)) {
        const more={
          skills:"可以。以人力調度為例，會看平日和假日的客流來安排人手；碰到顧客反映問題，則先聽清楚再依規範協助。你想多了解帶訓、排班，還是客服？",
          roadmap:"可以。這份構想不會一開始就全面改店，而是先盤點各店狀況，再找店試做，最後看數字和現場回饋決定要不要推廣。你想先看哪個階段？",
          experience:"可以。藥妝累積的是門市管理和人力調度，動物醫院偏櫃台服務與帶訓，服飾則偏銷售與陳列。你想深入哪一段？",
          tomods:"可以。除了日常排班和帶訓，店長工作會檢視營收與成本、主持門市例會，也要把總部的方針轉成門市執行項目。你想先了解職責，還是店長做了多久？"
        }[previous];
        if(more) return {...combine([previous]),answer:more};
        return {...combine([previous]),answer:"你想深入了解剛剛哪一部分？我可以把資料指到更具體的段落。"};
      }
      if (/^管理(呢|方面|相關|經驗)?$/.test(value)) return {answer:"你想了解實際的門市管理經驗，還是作品集提出的跨店管理構想？",links:[],topics:[]};
      if (previous && follow) return {answer:"你是在接著問上一題，還是想換個主題？可以多給我一點線索。",links:[],topics:[],keepContext:true};
      return {answer:"我還不確定你指的是哪一部分。是想了解工作背景、藥妝研究，還是找聯絡方式？",links:[],topics:[]};
    }
    if (matched("roadmap")) {
      const other=ranked.find(item=>["contact","education","calculator","resume"].includes(item.key));
      return combine(other ? ["roadmap",other.key] : ["roadmap"]);
    }
    const best=ranked[0].key;
    const two=ranked.find(item=>item.key!==best && item.score>=2 &&
      !((best==="research" && ["strategy","market"].includes(item.key)) ||
        (best==="experience" && item.key==="skills") || (best==="skills" && item.key==="experience")));
    return combine(two && /還有|以及|順便|和|跟|同時|分別|另外|與|，|；/.test(question) ? [best,two.key] : [best]);
  }

  function element(tag, className, textValue) {
    const node = document.createElement(tag);
    if (className) node.className = className;
    if (textValue != null) node.textContent = textValue;
    return node;
  }

  const pageKind = /trend|data-visualization/.test(currentPage) ? "trend" : /contact/.test(currentPage) ? "contact" : "home";
  const menus = {
    home:["motivation","experience","tomods","skills","cases","introduction"],
    trend:["research","market","strategy","roadmap","metrics","sources"],
    contact:["education","contact","region","motivation","experience","introduction"]
  };
  const sectionDefs = {
    home:[["#profile,.mag-hero-grid","profile","introduction","想先認識我嗎？"],["#motivation","motivation","motivation","想了解應徵動機嗎？"],["#competencies","competencies","skills","想了解管理能力嗎？"],["#cases","cases","cases","想了解改善構想嗎？"],["#career","career","experience","想了解工作經歷嗎？"],["#proposal","proposal","proposal","想了解工作構想嗎？"],["#research","research","research","想看看產業研究嗎？"]],
    trend:[["#market","market","market","想了解市場趨勢嗎？"],["#competition","competition","competition","想了解品牌競爭嗎？"],["#consumer","consumer","consumer","想了解消費者行為嗎？"],["#location","location","location","想了解展店策略嗎？"],["#digital","digital","digital","想了解數位轉型嗎？"],["#people","people","people","想了解人才管理嗎？"],["#experience","experience","tomods","想了解跨店管理嗎？"],["#strategy","strategy","strategy","想了解改善方針嗎？"],["#roadmap","roadmap","roadmap","想了解執行計畫嗎？"],["#metrics","metrics","metrics","想了解評估指標嗎？"],["#sources","sources","sources","想查看研究來源嗎？"]],
    contact:[[".candidate-specs-box","profile","region","想了解應徵方向嗎？"],["#education","education","education","想了解教育背景嗎？"],[".personal-resume-link","resume","region","想了解應徵方向嗎？"],["#phoneText,#emailText,#lineIdText","contact","contact","想找聯絡方式嗎？"]]
  };
  const highlightKey = "bs-reading-target";
  function revealTarget(section, scroll) {
    const target = document.getElementById(section);
    if (!target) return;
    if (scroll) target.scrollIntoView({block:"start",behavior:reduceMotion?"instant":"smooth"});
    target.classList.remove("bs-reading-highlight");
    requestAnimationFrame(()=>target.classList.add("bs-reading-highlight"));
    setTimeout(()=>target.classList.remove("bs-reading-highlight"),2600);
  }
  function mount() {
    if (document.getElementById("bs-ai-root")) return;
    const root = element("div", "bs-ai-root");
    root.id = "bs-ai-root";
    if (document.querySelector(".mobile-bottom-bar")) {
      root.classList.add("bs-ai-root--bottom-nav");
    }

    const panel = element("section", "bs-ai-panel");
    panel.id = "bs-ai-panel";
    panel.setAttribute("aria-label", "黃博詩的AI小助手");
    panel.setAttribute("role", "region");
    panel.hidden = true;

    const header = element("div", "bs-ai-header");
    const headerIcon = element("span", "bs-ai-header-icon", "✦");
    headerIcon.setAttribute("aria-hidden", "true");
    const titleBlock = element("div", "bs-ai-title-block");
    titleBlock.append(
      element("strong", "bs-ai-title", "AI小助手"),
      element("span", "bs-ai-kicker", "PORTFOLIO GUIDE / 作品集導覽")
    );
    const close = element("button", "bs-ai-close", "×");
    close.type = "button";
    close.setAttribute("aria-label", "關閉AI小助手");
    header.append(headerIcon, titleBlock, close);

    const messages = element("div", "bs-ai-messages");
    messages.id = "bs-ai-messages";
    messages.setAttribute("role", "log");
    messages.setAttribute("aria-label", "履歷導覽對話紀錄");
    messages.setAttribute("aria-live", "polite");
    messages.setAttribute("aria-relevant", "additions");

    const form = element("form", "bs-ai-form");
    const input = element("input", "bs-ai-input");
    input.type = "text";
    input.placeholder = "想了解什麼？";
    input.autocomplete = "off";
    input.maxLength = 200;
    input.setAttribute("aria-label", "輸入作品集相關問題");
    const send = element("button", "bs-ai-send", "➤");
    send.type = "submit";
    send.setAttribute("aria-label", "送出問題");
    form.append(input, send);

    const note = element("p", "bs-ai-disclaimer",
      "作品集問答｜依本站公開資料回答。");
    panel.append(header, messages, form, note);

    const launcher = element("button", "bs-ai-launcher");
    launcher.type = "button";
    launcher.setAttribute("aria-label", "開啟AI小助手");
    launcher.setAttribute("aria-expanded", "false");
    launcher.setAttribute("aria-controls", "bs-ai-panel");
    const face = element("span", "bs-ai-launcher-face");
    const emblem = element("span", "bs-ai-launcher-emblem", "♥");
    emblem.setAttribute("aria-hidden", "true");
    const starOne = element("span", "bs-ai-launcher-star bs-ai-launcher-star--one", "✧");
    const starTwo = element("span", "bs-ai-launcher-star bs-ai-launcher-star--two", "✦");
    starOne.setAttribute("aria-hidden", "true");
    starTwo.setAttribute("aria-hidden", "true");
    const label = element("span", "bs-ai-launcher-copy");
    label.append(element("strong", "bs-ai-launcher-label", "AI小助手"),
      element("small", "bs-ai-launcher-caption", "找資料・直達章節"));
    face.append(emblem, label, starOne, starTwo);
    launcher.append(face);
    const hint = element("button", "bs-ai-guide-hint");
    hint.type = "button";
    hint.tabIndex = -1;
    hint.setAttribute("aria-label", "開啟AI小助手");
    hint.setAttribute("aria-hidden", "true");
    const hintText = element("span", "bs-ai-guide-hint-text");
    hintText.setAttribute("aria-hidden", "true");
    const cursor = element("span", "bs-ai-guide-cursor");
    cursor.setAttribute("aria-hidden", "true");
    cursor.hidden = true;
    const hintFace = element("span", "bs-ai-guide-face");
    hintFace.append(hintText, cursor);
    hint.append(hintFace);
    const calculator = element("a", "bs-ai-calculator");
    calculator.href = "calculator.html";
    const calcFace = element("span", "bs-ai-launcher-face");
    const calcIcon = element("span", "bs-ai-launcher-emblem");
    calcIcon.setAttribute("aria-hidden", "true");
    calcIcon.innerHTML = '<svg width="18" height="18" viewBox="0 0 20 20" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round"><rect x="4" y="2" width="12" height="16" rx="2"/><path d="M7 6h6M7 10h1m4 0h1m-6 4h1m4 0h1"/></svg>';
    const calcCopy = element("span", "bs-ai-launcher-copy");
    calcCopy.append(element("strong", "bs-ai-launcher-label", "線上損益試算"),
      element("small", "bs-ai-launcher-caption", "算成本・看損益"));
    calcFace.append(calcIcon, calcCopy);
    calculator.append(calcFace);
    const dock = element("div","bs-ai-dock");
    dock.setAttribute("role", "navigation");
    dock.setAttribute("aria-label", "作品集工具");
    dock.append(calculator, launcher, hint);
    root.append(panel, dock);
    document.body.append(root);
    // Keep the original homepage route as a fallback when JavaScript is disabled.
    document.querySelector("a.home-action-pill--project")?.remove();

    // One frame clock for both faces. A hidden bubble still shares the current
    // phase when it appears, and neither of the actual buttons is translated.
    const motionPreference = window.matchMedia("(prefers-reduced-motion: reduce)");
    const motionPeriod = 2700, motionHeight = 6;
    let motionFrame = null, lastMotionFrame = null, motionElapsed = 0;
    let motionHover = matchMedia("(hover: hover)").matches && dock.matches(":hover");
    function updateMotion() {
      const enabled = panel.hidden && !motionPreference.matches;
      const paused = !enabled || document.hidden || motionHover || !!dock.querySelector(":focus-visible");
      if (paused) {
        if (motionFrame !== null) cancelAnimationFrame(motionFrame);
        motionFrame = null;
        lastMotionFrame = null;
        if (!enabled) {
          motionElapsed = 0;
          dock.style.removeProperty("--bs-reading-offset");
        }
      } else if (motionFrame === null) {
        motionFrame = requestAnimationFrame(animateMotion);
      }
    }
    function animateMotion(now) {
      if (lastMotionFrame !== null) motionElapsed = (motionElapsed + now - lastMotionFrame) % motionPeriod;
      lastMotionFrame = now;
      const offset = -motionHeight * (1 - Math.cos(motionElapsed * 2 * Math.PI / motionPeriod)) / 2;
      dock.style.setProperty("--bs-reading-offset", offset.toFixed(3) + "px");
      motionFrame = requestAnimationFrame(animateMotion);
    }
    dock.addEventListener("pointerenter", event => {
      if (event.pointerType === "touch") return;
      motionHover = true;
      updateMotion();
    });
    dock.addEventListener("pointerleave", event => {
      if (event.pointerType === "touch") return;
      motionHover = false;
      updateMotion();
    });
    dock.addEventListener("focusin", updateMotion);
    dock.addEventListener("focusout", () => queueMicrotask(updateMotion));
    motionPreference.addEventListener("change", updateMotion);
    document.addEventListener("visibilitychange", updateMotion);
    updateMotion();

    // Preserve the ordinary bottom-right dock unless it would cover a page
    // control. Choose another position for the whole dock, not its faces.
    // Placement does not affect the shared animation clock or page layout.
    // Reserve the reading bubble's footprint even before it appears. A
    // changing measured text width used to move both launcher buttons.
    const blockersSelector = "a[href], button, input, select, textarea, summary, [role=button], [role=tab], [contenteditable=true]";
    let placementFrame = 0, dockX = 0, dockY = 0;
    let placementReady = false;
    function schedulePlacement() {
      if (placementReady && !placementFrame) placementFrame = requestAnimationFrame(placeDock);
    }
    function setDockPosition(x, y) {
      if (x === dockX && y === dockY) return;
      dockX = x; dockY = y;
      root.style.setProperty("--bs-dock-x", x + "px");
      root.style.setProperty("--bs-dock-y", y + "px");
    }
    function placeDock() {
      placementFrame = 0;
      if (!panel.hidden) { setDockPosition(0, 0); return; }
      // Don't move a tool out from under a reader using its pointer or keys.
      if (dock.querySelector(":focus-visible") ||
          (matchMedia("(hover: hover)").matches && dock.matches(":hover"))) return;
      const viewportWidth = document.documentElement.clientWidth;
      const viewportHeight = document.documentElement.clientHeight;
      const base = dock.getBoundingClientRect();
      if (!base.width || !base.height) return;
      const pad = 7;
      const boxes = [calculator, launcher].map(e => {
        const r = e.getBoundingClientRect();
        return {left:r.left-dockX-pad, right:r.right-dockX+pad,
                top:r.top-dockY-pad-motionHeight, bottom:r.bottom-dockY+pad};
      });
      const reminder = hint.getBoundingClientRect();
      // Reserve enough for every existing question plus the cursor and face
      // padding. The hint is right-anchored, so typing never affects this.
      const reminderWidth = Math.min(184, viewportWidth - 45);
      boxes.push({left:reminder.right-dockX-reminderWidth-pad, right:reminder.right-dockX+pad,
                  top:reminder.top-dockY-pad-motionHeight, bottom:reminder.bottom-dockY+pad});
      const margin = Math.min(16, viewportWidth * .04);
      const leftmost = Math.min(...boxes.map(r => r.left)) + pad;
      const rightmost = Math.max(...boxes.map(r => r.right)) - pad;
      const dxMin = Math.min(0, Math.ceil(margin - leftmost));
      const dxMax = Math.max(0, Math.floor(viewportWidth - margin - rightmost));
      const dyMin = Math.min(0, Math.ceil(margin - Math.min(...boxes.map(r => r.top))));
      const dyMax = Math.max(0, Math.floor(viewportHeight - margin - Math.max(...boxes.map(r => r.bottom))));
      const controls = [];
      for (const el of document.querySelectorAll(blockersSelector)) {
        if (root.contains(el) || el.closest("[inert], [aria-hidden=true]") || el.matches(":disabled")) continue;
        const r = el.getBoundingClientRect();
        if (r.width < 1 || r.height < 1 || r.right <= 0 || r.left >= viewportWidth ||
            r.bottom <= 0 || r.top >= viewportHeight) continue;
        const paint = getComputedStyle(el);
        if (paint.visibility !== "visible" || paint.pointerEvents === "none") continue;
        controls.push(r);
      }
      const overlaps = (box, r, x, y) =>
        box.left+x < r.right && box.right+x > r.left &&
        box.top+y < r.bottom && box.bottom+y > r.top;
      function overlapArea(x, y) {
        let area = 0;
        for (const box of boxes) for (const r of controls) {
          if (overlaps(box,r,x,y)) area +=
            (Math.min(box.right+x,r.right)-Math.max(box.left+x,r.left)) *
            (Math.min(box.bottom+y,r.bottom)-Math.max(box.top+y,r.top));
        }
        return area;
      }
      if (!overlapArea(0, 0)) { setDockPosition(0, 0); return; }
      // Look for the closest unobstructed position on either side. Candidates
      // include the edges of controls so there are no viewport-specific guesses.
      let best = {x:0, y:0, area:Infinity, distance:Infinity};
      const columns = new Set([0, dxMin, dxMax]);
      for (const r of controls) for (const box of boxes) {
        if (r.top < box.bottom && r.bottom > box.top) {
          for (const x of [Math.floor(r.left-box.right), Math.ceil(r.right-box.left)]) {
            if (x >= dxMin && x <= dxMax) columns.add(x);
          }
        }
      }
      for (const x of columns) {
        const levels = new Set([0, dyMin, dyMax]);
        for (const r of controls) for (const box of boxes) {
          if (r.left >= box.right+x || r.right <= box.left+x) continue;
          for (const y of [Math.floor(r.top-box.bottom), Math.ceil(r.bottom-box.top)]) {
            if (y >= dyMin && y <= dyMax) levels.add(y);
          }
        }
        for (const y of levels) {
          const distance = Math.abs(x) * 1.25 + Math.abs(y);
          if (best.area === 0 && distance >= best.distance) continue;
          const area = overlapArea(x,y);
          if (area < best.area || (area === best.area && distance < best.distance)) best = {x,y,area,distance};
        }
      }
      // Keep a nearby previous safe position while controls pass by; this
      // avoids jumping between sides when two candidates are equally good.
      const previousDistance = Math.abs(dockX) * 1.25 + Math.abs(dockY);
      if (best.area === 0 && dockX >= dxMin && dockX <= dxMax &&
          dockY >= dyMin && dockY <= dyMax && previousDistance <= best.distance + 16 &&
          !overlapArea(dockX,dockY)) return;
      setDockPosition(best.x,best.y);
    }
    window.addEventListener("scroll", event => {
      if (!(event.target instanceof Node) || !root.contains(event.target)) schedulePlacement();
    }, {capture:true, passive:true});
    window.addEventListener("resize", schedulePlacement, {passive:true});
    window.addEventListener("load", schedulePlacement, {once:true});
    window.addEventListener("pageshow", schedulePlacement);
    document.addEventListener("focusout", schedulePlacement);
    document.addEventListener("toggle", schedulePlacement, true);
    dock.addEventListener("pointerleave", schedulePlacement);
    document.fonts?.ready?.then(schedulePlacement);
    if ("ResizeObserver" in window) {
      const layoutObserver = new ResizeObserver(schedulePlacement);
      layoutObserver.observe(document.body);
      layoutObserver.observe(dock);
    }
    // Let the first-screen entrance settle before exposing a clickable
    // dock. Measure and reveal in one frame, with no visible relocation.
    window.setTimeout(() => requestAnimationFrame(() => {
      placementReady = true;
      placeDock();
      root.classList.add("bs-ai-dock-ready");
      scheduleHint();
    }), 850);

    let openedOnce = false;
    let busy = false;
    let composing = false;
    const conversation = {topics:[]};
    const sections = sectionDefs[pageKind].flatMap(d=>Array.from(document.querySelectorAll(d[0])).map(node=>({node,id:d[1],topic:d[2],phrase:d[3]})));
    function visibleSection() {
      const y = innerHeight * .32;
      const candidates = sections.map(s=>({...s,box:s.node.getBoundingClientRect()})).filter(s=>s.box.height>0);
      const inside = candidates.filter(s=>s.box.top<=y && s.box.bottom>=y).sort((a,b)=>b.box.top-a.box.top);
      if (inside.length) return inside[0];
      return candidates.filter(s=>s.box.top<=y).sort((a,b)=>b.box.top-a.box.top)[0] || candidates[0] || {id:"overview",topic:menus[pageKind][0],phrase:"想先看看重點嗎？"};
    }
    let active = visibleSection(), pendingSection = false, sectionTimer = 0;
    let afterClose = 0;

    // Once greeted, suggest only topics outside the visible section.
    const directions = [
      ["introduction",["home:profile"],["想了解個人背景嗎？","想看看職涯方向嗎？"]],
      ["motivation",["home:motivation"],["想了解應徵動機嗎？","想了解職涯規劃嗎？"]],
      ["skills",["home:competencies"],["想了解管理能力嗎？","想看看核心專長嗎？"]],
      ["cases",["home:cases"],["想了解改善構想嗎？","想看看門市改善方法嗎？"]],
      ["experience",["home:career","trend:experience"],["想了解工作經歷嗎？","想看看門市實務嗎？"]],
      ["proposal",["home:proposal"],["想了解工作構想嗎？","想看看到任後的規劃嗎？"]],
      ["research",["home:research","trend:*"],["想看看產業研究嗎？","想了解研究重點嗎？"]],
      ["market",["trend:market"],["想了解市場趨勢嗎？","想看看商品結構嗎？"]],
      ["competition",["trend:competition"],["想了解品牌競爭嗎？","想看看品牌定位嗎？"]],
      ["consumer",["trend:consumer"],["想了解消費者行為嗎？","想了解顧客需求嗎？"]],
      ["location",["trend:location"],["想了解展店策略嗎？","想了解商圈評估嗎？"]],
      ["digital",["trend:digital"],["想了解數位轉型嗎？","想看看數位工具嗎？"]],
      ["people",["trend:people"],["想了解人才管理嗎？","想了解新人帶訓嗎？"]],
      ["strategy",["trend:strategy"],["想了解改善方針嗎？","想看看六項改善構想嗎？"]],
      ["roadmap",["trend:roadmap"],["想了解執行計畫嗎？","想看看90天計畫嗎？"]],
      ["metrics",["trend:metrics"],["想了解評估指標嗎？","想了解如何衡量成效嗎？"]],
      ["sources",["trend:sources"],["想查看研究來源嗎？","想了解研究依據嗎？"]],
      ["education",["contact:education"],["想了解教育背景嗎？","想看看學習經歷嗎？"]],
      ["region",["contact:profile","contact:resume"],["想了解應徵方向嗎？","想看看求職條件嗎？"]],
      ["contact",["contact:contact"],["想了解聯絡方式嗎？","想看看聯絡管道嗎？"]],
      ["data",["trend:market","trend:consumer","trend:metrics","data:*"],["想看看數據分析嗎？","想了解數據重點嗎？"]]
    ];
    function excluded(direction) {
      const context = pageKind+":"+active.id;
      return direction[1].includes(context) || direction[1].includes(pageKind+":*") ||
        (currentPage==="data-visualization.html" && ["market","consumer","metrics","data","research"].includes(direction[0]));
    }
    const key = "bs-ai-guide-timing-v1";
    const timing = { first:2000, enter:400, char:140, hold:10000, fade:600, gap:20000, idle:2000 };
    let state = { seen:false, nextAt:Date.now()+timing.first, last:"", lastTarget:"", used:[], usedTargets:[] };
    try {
      const saved = JSON.parse(sessionStorage.getItem(key) || "null");
      if (saved && typeof saved.seen === "boolean" && Number.isFinite(saved.nextAt)
        && typeof saved.last === "string" && Array.isArray(saved.used)) {
        state = { seen:saved.seen, nextAt:saved.nextAt, last:saved.last, lastTarget:typeof saved.lastTarget==="string"?saved.lastTarget:"", used:saved.used.slice(-42),
          usedTargets:Array.isArray(saved.usedTargets)?saved.usedTargets.slice(-21):[] };
      }
    } catch (_) { /* Storage can be denied; reminders still work within the page. */ }
    const save = () => { try { sessionStorage.setItem(key, JSON.stringify(state)); } catch (_) {} };
    save();
    // Scheduling a future hint must never cancel the current typing/hold phase.
    let scheduleTimer = 0, phaseTimer = 0, lastScroll = -Infinity, hintVisible = false, fadeUntil = 0;
    function clearScheduledHint() { window.clearTimeout(scheduleTimer); scheduleTimer = 0; }
    function clearHintTimer() {
      clearScheduledHint();
      window.clearTimeout(phaseTimer); phaseTimer = 0;
    }
    function hideHint() {
      hintVisible = false;
      hint.classList.remove("is-visible");
      hint.tabIndex = -1;
      hint.setAttribute("aria-hidden", "true");
      cursor.hidden = true;
    }
    function pickPhrase() {
      if (!state.seen) return {target:"",phrase:"想找什麼嗎？"};
      const eligible = directions.filter(direction => !excluded(direction) && direction[0] !== state.lastTarget);
      let pool = eligible.filter(direction => !state.usedTargets.includes(direction[0]));
      if (!pool.length) { state.usedTargets = []; pool = eligible; }
      const [target,,phrases] = pool[Math.floor(Math.random() * pool.length)];
      const unused = phrases.filter(phrase => !state.used.includes(phrase));
      const options = unused.length ? unused : phrases;
      return {target,phrase:options[Math.floor(Math.random() * options.length)]};
    }
    function scheduleHint() {
      if (hintVisible) return;
      clearScheduledHint();
      if (!panel.hidden || document.hidden) return;
      const delay = Math.max(0, state.nextAt-Date.now(), lastScroll+timing.idle-Date.now());
      scheduleTimer = window.setTimeout(() => {
        scheduleTimer = 0;
        if (!panel.hidden || document.hidden || hintVisible) return;
        if (Date.now()-lastScroll < timing.idle) { scheduleHint(); return; }
        // A scroll-idle timer and an ordinary repeat can expire in the same
        // turn. Read the actual viewport before choosing the queued question.
        detectSection(false);
        if (Date.now() < state.nextAt) { scheduleHint(); return; }
        showHint();
      }, delay);
    }
    function showHint() {
      if (!placementReady || hintVisible || !panel.hidden || document.hidden) return;
      clearScheduledHint();
      const {target,phrase} = pickPhrase();
      pendingSection = false;
      const letters = Array.from(phrase);
      const duration = reduceMotion ? 0 : timing.enter+letters.length*timing.char;
      state.seen = true;
      state.last = phrase;
      state.lastTarget = target;
      if (target) state.usedTargets = state.usedTargets.concat(target).slice(-21);
      state.used = state.used.concat(phrase).slice(-42);
      state.nextAt = Date.now()+duration+timing.hold+(reduceMotion ? 0 : timing.fade)+timing.gap;
      save();
      hintVisible = true;
      hint.dataset.target = target;
      hintText.textContent = reduceMotion ? phrase : "";
      cursor.hidden = reduceMotion;
      hint.classList.add("is-visible");
      hint.tabIndex = 0;
      hint.removeAttribute("aria-hidden");
      const finish = () => {
        cursor.hidden = true;
        phaseTimer = window.setTimeout(endHint, timing.hold);
      };
      let i = 0;
      const type = () => {
        if (!hintVisible) return;
        hintText.textContent = letters.slice(0, ++i).join("");
        if (i < letters.length) phaseTimer = window.setTimeout(type, timing.char);
        else finish();
      };
      if (reduceMotion) finish();
      else phaseTimer = window.setTimeout(type, timing.enter+timing.char);
    }
    function endHint() {
      // Do not remove a focused control underneath keyboard users.
      if (document.activeElement === hint) {
        phaseTimer = window.setTimeout(endHint, 1000);
        return;
      }
      hideHint();
      fadeUntil = Date.now()+(reduceMotion ? 0 : timing.fade);
      state.nextAt = fadeUntil+(pendingSection ? 0 : timing.gap);
      save();
      scheduleHint();
    }
    function stopHint() { clearHintTimer(); hideHint(); }
    function restartHint() {
      stopHint();
      state.nextAt = Date.now()+timing.gap;
      save();
      scheduleHint();
    }
    function detectSection(reschedule = true) {
      const next = visibleSection();
      if (next.id === active.id) return;
      active = next;

      if (!panel.hidden) return;
      if (!state.seen || document.hidden) return;
      pendingSection = true;
      // After scrolling settles, do not keep advertising the newly active
      // section. Never dismiss the bubble while a keyboard user is on it.
      if (hintVisible && document.activeElement !== hint &&
          directions.some(direction => direction[0] === state.lastTarget && excluded(direction))) {
        window.clearTimeout(phaseTimer);
        endHint();
        return;
      }
      if (!hintVisible) {
        state.nextAt = Math.max(Date.now(), afterClose, fadeUntil);
        save();
        if (reschedule) scheduleHint();
      }
    }
    // Listen to document and nested scroll containers, but never chat scrolling.
    window.addEventListener("scroll", event => {
      if (event.target instanceof Node && root.contains(event.target)) return;
      lastScroll = Date.now();
      clearTimeout(sectionTimer);
      sectionTimer = setTimeout(detectSection,timing.idle);
    }, { passive:true,capture:true });
    window.addEventListener("hashchange",()=>{
      clearTimeout(sectionTimer); sectionTimer=setTimeout(detectSection,timing.idle);
    });
    window.addEventListener("resize",()=>{clearTimeout(sectionTimer);sectionTimer=setTimeout(detectSection,timing.idle);},{passive:true});
    try {
      const pending=JSON.parse(sessionStorage.getItem(highlightKey)||"null");
      if(pending && pending.page===currentPage && Date.now()-pending.at<30000) {
        sessionStorage.removeItem(highlightKey);
        setTimeout(()=>revealTarget(pending.section,true),350);
      }
    } catch (_) {}

    document.addEventListener("visibilitychange", () => {
      if (document.hidden) stopHint();
      else scheduleHint();
    });
    window.addEventListener("pagehide", stopHint);
    window.addEventListener("pageshow", () => { if (!hintVisible) scheduleHint(); });
    scheduleHint();

    function scrollToLatest() {
      messages.scrollTop = messages.scrollHeight;
    }

    function message(sender, textValue, links) {
      const line = element("div", "bs-ai-message bs-ai-message--" + sender);
      const bubble = element("div", "bs-ai-bubble");
      bubble.append(element("p", "bs-ai-message-text", textValue));
      if (links && links.length) {
        const actions = element("div", "bs-ai-actions");
        links.forEach(data => {
          const a = element("a", "bs-ai-action-link", data[0] + " ↗");
          a.href = destination(data[1], data[2]);
          a.addEventListener("click",event=>{
            if (event.metaKey||event.ctrlKey||event.shiftKey||event.altKey||!data[2]) return;
            const url = new URL(a.href,location.href);
            const same = url.pathname===location.pathname;
            if (same && document.getElementById(data[2])) {
              event.preventDefault();
              history.pushState(null,"",url.hash);
              setOpen(false);
              revealTarget(data[2],true);
            } else {
              try {sessionStorage.setItem(highlightKey,JSON.stringify({page:url.pathname.split("/").pop(),section:data[2],at:Date.now()}));} catch (_) {}
            }
          });
          actions.append(a);
        });
        bubble.append(actions);
      }
      line.append(bubble);
      messages.append(line);
      scrollToLatest();
      return line;
    }

    function setOpen(open) {
      panel.hidden = !open;
      if (open) setDockPosition(0, 0);
      else schedulePlacement();
      root.classList.toggle("bs-ai-root--open", open);
      updateMotion();
      launcher.setAttribute("aria-expanded", String(open));
      launcher.setAttribute("aria-label", open ? "收合AI小助手" : "開啟AI小助手");
      pendingSection=false;
      if (!open) afterClose=Date.now()+timing.gap;
      restartHint();
      if (open) {
        if (!openedOnce) {
          message("bot",
            "您好，我是 AI 小助手。想了解這份作品集中的工作經歷、管理能力或藥妝產業研究嗎？您可以直接提問，我會整理重點，並帶您找到相關章節。",
            []);
          openedOnce = true;
        }
        if (!matchMedia("(pointer: coarse)").matches) input.focus({ preventScroll: true });
        else close.focus({preventScroll:true});
      } else {
        launcher.focus({ preventScroll: true });
      }
    }

    function setBusy(value) {
      busy = value;
      input.disabled = value;
      send.disabled = value;
    }

    function submitQuestion(rawQuestion) {
      const question = String(rawQuestion).trim().slice(0, 200);
      if (!question || busy) return;
      message("user", question, []);
      input.value = "";
      setBusy(true);
      const typing = element("div", "bs-ai-message bs-ai-message--bot");
      typing.setAttribute("aria-label", "正在整理作品集回答");
      const dots = element("div", "bs-ai-bubble bs-ai-typing");
      dots.setAttribute("aria-hidden", "true");
      for (let index = 0; index < 3; index += 1) {
        dots.append(element("i", "bs-ai-dot"));
      }
      typing.append(dots);
      messages.append(typing);
      scrollToLatest();

      window.setTimeout(() => {
        typing.remove();
        const response = answerFor(question,conversation);
        const topics=response.topics||[];
        if (!response.keepContext) conversation.topics = topics;
        const line=message("bot", response.answer, response.links);
        setBusy(false);
        if (!panel.hidden && document.activeElement===document.body) input.focus({ preventScroll: true });
        if(topics[0]==="introduction") messages.scrollTop=line.offsetTop-messages.offsetTop;
      }, reduceMotion ? 0 : Math.min(780, 320 + question.length * 17));
    }

    launcher.addEventListener("click", () => setOpen(panel.hidden));
    hint.addEventListener("click", () => setOpen(true));
    close.addEventListener("click", () => setOpen(false));
    form.addEventListener("submit", event => {
      event.preventDefault();
      if (!composing) submitQuestion(input.value);
    });
    input.addEventListener("compositionstart", () => { composing = true; });
    input.addEventListener("compositionend", () => { composing = false; });
    document.addEventListener("keydown", event => {
      if (event.key === "Escape" && !panel.hidden) setOpen(false);
      else if (event.key === "Escape" && hintVisible) {
        if (document.activeElement === hint) launcher.focus({ preventScroll:true });
        restartHint();
      }
    });
  }

  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", mount, { once: true });
  } else {
    mount();
  }
})();
