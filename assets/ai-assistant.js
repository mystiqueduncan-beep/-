/* Portfolio AI guide: entirely local, portfolio guide for GitHub Pages.
 * No external service, API key, analytics or user-message transmission. Only
 * reminder timing and phrase history use tab-local session storage.
 * Answers are limited to verified facts already published in this portfolio.
 */
(() => {
  "use strict";

  const routes = { home:"index.html", trend:"trend.html", contact:"contact.html", resume:"resume.html", calculator:"calculator.html", dashboard:"dashboard.html" };
  const QUICK_QUESTIONS = [
    ["📌","請自我介紹","introduction"],
    ["📊","介紹你的產業分析專案","research"],
    ["💼","你的企管核心專長","skills"],
    ["📬","如何聯絡你","contact"]
  ];
  const WELCOME = "你好！我是黃博詩的 AI 數位分身，可以為您介紹他的企管專長、門市營運經歷與產業專案。想先了解哪一部分？";
  const robotIcon = '<svg width="26" height="26" viewBox="0 0 26 26" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" focusable="false"><path d="M13 4v3m-8 7H3m20 0h-2"/><rect x="5" y="7" width="16" height="14" rx="4"/><path d="M11 17h4"/><circle cx="13" cy="3" r="1" fill="currentColor" stroke="none"/><circle cx="10" cy="12.5" r="1.15" fill="currentColor" stroke="none"/><circle cx="16" cy="12.5" r="1.15" fill="currentColor" stroke="none"/></svg>';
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
      answer: "黃博詩目前就讀萬能科技大學企業管理系進修部，曾在 Tomod’s 任職約 6 年、其中約 3 年擔任店長。作品集的職涯目標是台灣松本清區域營運經理。",
      links: [["查看工作經歷", "home", "career"], ["了解應徵動機", "home", "motivation"]]
    },
    experience: {
      answer: "主要經歷有三段：Tomod’s 藥妝約 6 年（含店長約 3 年）、築心動物醫院 4 年、Levi’s 服飾 2 年。",
      links: [["查看完整工作經歷", "home", "career"]]
    },
    tomods: {
      answer: "在 Tomod's，從門市正職走向門市店長，任職約 6 年、其中約 3 年是店長，負責排班、帶訓、庫存與營運檢視。",
      links: [["查看 Tomod's 經歷", "home", "career"]]
    },
    levis: {
      answer: "在 Levi's 任職約 2 年，負責銷售與穿搭建議，也參與門市陳列、補貨和盤點。",
      links: [["查看 Levi's 經歷", "home", "career"]]
    },
    zhuxin: {
      answer: "在築心動物醫院任職約 4 年，負責櫃台服務、就診引導，也兼任新人帶訓。",
      links: [["查看築心工作經歷", "home", "career"]]
    },
    skills: {
      answer: "四項核心管理能力：門市營運與人力調度、新人帶訓、顧客服務與客訴處理、總部方針與門市協調。",
      links: [["閱讀核心管理能力", "home", "competencies"]]
    },
    research: {
      answer: "「藥妝產業研究 × 區域營運改善提案」以市場數據、通路競爭與消費者行為為基礎，再提出六項門市改善提案，不代表已實施。",
      links: [["閱讀完整產業研究", "trend", "market"], ["查看六項改善方針", "trend", "strategy"]]
    },
    strategy: {
      answer: "六項方針聚焦庫存、排班、帶訓、商品陳列、會員回購和數位工具。它們是待評估的改善方案。",
      links: [["查看六項改善方針", "trend", "strategy"], ["查看 90 天計畫", "trend", "roadmap"]]
    },
    education: {
      answer: "目前就讀萬能科技大學企業管理系進修部，2026 年 10 月入學，預計 2030 年 6 月畢業。",
      links: [["查看教育背景", "contact", "education"]]
    },
    motivation: {
      answer: "應徵目標是台灣松本清區域營運經理，希望把單店管理、帶訓和營運協調的經驗用在跨店管理。",
      links: [["閱讀應徵動機", "home", "motivation"], ["查看到任後構想", "home", "proposal"]]
    },
    resume: {
      answer: "個人聯絡資訊頁可開啟 A4 簡歷，並列印或下載 PDF。",
      links: [["前往個人聯絡資訊", "contact", ""]]
    },
    contact: {
      answer: "可透過電話、Email 或 LINE 聯絡，聯絡頁可以直接開啟或複製資訊。",
      links: [["前往聯絡資訊", "contact", ""]]
    },

  };

  Object.assign(knowledge, {"cases":{"answer":"改善構想來自新人帶訓、尖峰排班及門市例會的經驗，供未來巡店管理參考。","links":[["查看門市營運改善構想","home","cases"]]},"proposal":{"answer":"到任後先了解店況，再和主管、店長確認優先事項，經核可後試行與檢討。","links":[["查看到任後工作構想","home","proposal"]]},"market":{"answer":"市場研究從商品結構和市場趨勢切入，作為門市資源配置的參考。","links":[["查看市場趨勢與營運決策","trend","market"]]},"competition":{"answer":"品牌競爭重點包括選品、會員、服務，以及線上購物和門市取貨如何銜接。","links":[["查看品牌競爭與市場定位","trend","competition"]]},"consumer":{"answer":"研究關注顧客在哪裡買，以及價格、成分與試用體驗如何影響選擇。","links":[["查看消費者行為與購物心理","trend","consumer"]]},"location":{"answer":"選點會比對商圈資料與實地觀察，再評估投資效益及風險。","links":[["查看商圈研究與展店策略","trend","location"]]},"digital":{"answer":"數位改善聚焦庫存與效期、補貨、電子標籤，以及會員與門市取貨。","links":[["查看零售數位轉型","trend","digital"]]},"people":{"answer":"人才管理從清楚的工作標準開始，搭配分階段帶訓與具體回饋。","links":[["查看人才管理","trend","people"]]},"roadmap":{"answer":"90 天計畫分三階段：建立基準、選店試行、比較成效。這是規劃，不是既有成績。","links":[["查看90 天推進計畫","trend","roadmap"]]},"metrics":{"answer":"成效可看同店營收、毛利、缺貨、報損、人時營業額和回購率。","links":[["查看營運成效與成本評估","trend","metrics"]]},"sources":{"answer":"原始資料和研究限制都列在專題最後一章。","links":[["查看資料來源","trend","sources"]]},"region":{"answer":"志願區域是桃竹苗及大台北；到職與排班安排面談確認。","links":[["查看應徵資訊","contact",""]]}});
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
    education: ["教育背景","學校背景","就學背景","就讀科系","在哪念書","哪裡念書","念哪間","念什麼","念什麼系","讀哪間","讀哪所","讀哪裡","讀哪個系","在哪讀書","還在念書","學生","education"],
    contact: ["怎麼跟你聯絡","怎麼找到你","怎麼聯繫","怎麼約你","約面談","聯絡得到","寄信","加好友","打給你","手機號碼","contact"],
    motivation: ["想做區域經理","想做區域營運","想做區經理","為什麼想去","為何想去","想應徵什麼","下一份想做什麼","職涯目標","想挑戰什麼"],
    roadmap: ["前三個月","前90天","前九十天","前3個月","三個月規劃","三個月計畫","前三月","90day"],
    strategy: ["怎麼改善門市","怎麼讓門市更好","怎麼提升營運","六個改善","六項方針"],
    people: ["怎麼教新人","如何教新人","新人怎麼帶","怎麼帶新人","怎麼訓練新人","員工訓練"],
    research: ["研究報告","專題報告","藥妝報告","這份研究","這個專題","研究重點","研究寫了什麼","研究做了什麼","研究在談什麼","產業報告"],
    sources: ["研究資料來源","統計出處","這份資料哪來","根據什麼","根據哪些","資料哪來","數據哪來","資料從哪","有什麼依據","引用什麼"],
    competition: ["品牌比較","通路競爭","競爭分析","競品分析","競爭定位"],
    metrics: ["怎麼衡量","怎麼知道有效","如何衡量","怎麼驗證成效","看哪些數字"],
    location: ["怎麼選點","店開在哪","開店選址"],
    digital: ["電子標籤","數位化","智慧補貨","ai補貨"],
    resume: ["列印作品集","履歷檔","resume"],
    calculator: ["怎麼算損益","損益試算","損益兩平","損益平衡","打平","試算機","試算表","breakeven","break even"]
  };
  const extra = {
    inventory:{answer:"先分清楚是有貨沒上架、配送延遲，還是需求預估有落差，再用主力商品查補表在尖峰前巡補。",links:[["查看熱銷缺貨改善做法","trend","strategy-01"]]},
    researchYears:{answer:"營業額引用 2026 年 1 至 7 月統計；商品結構採 2024 年銷售資料。兩組資料的期間不同。",links:[["查看統計年份與來源","trend","market"]]},
    matsukiyoCompetition:{answer:"研究把台灣松本清的獨家品牌與會員經營，和其他藥妝通路的藥師諮詢、在地選品及門市取貨等做法比較。",links:[["查看品牌競爭與通路比較","trend","competition"]]},
    dashboard:{answer:"「企業財報與營運戰情室」用統一超（2912）八季公開合併財報示範，包含年度／季度篩選、獲利趨勢圖及直接在瀏覽器處理的 CSV／Excel 匯入。",links:[["開啟企業財報戰情室","dashboard",""]]},
    calculator:{answer:"兩平銷售量是固定成本除以每件的邊際貢獻。輸入售價、成本和銷量，就能試算要賣幾件才打平。",links:[["開啟線上損益試算","calculator",""]]},
    training:{answer:"帶新人時，先把收銀、補貨、諮詢和退換貨拆成步驟，再針對卡住的地方給回饋。",links:knowledge.skills.links},
    staffing:{answer:"門市排班依平假日客流調整，優先確保尖峰時段的人力。",links:knowledge.skills.links},
    service:{answer:"處理客訴時，會先聽完整、釐清問題，再依門市規範協助。",links:knowledge.skills.links},
    coordination:{answer:"把總部的促銷與陳列要求整理成門市檢查重點，再透過週會和團隊確認。",links:knowledge.skills.links}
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
    const items = topics.map(key => knowledge[key]);
    // Answer all identified parts, then give one destination rather than a
    // row of competing links. No link is added for clarifying questions.
    const firstLink = items.find(item => item.links.length)?.links[0];
    return {answer:items.map(item=>item.answer).join("\n"),links:firstLink ? [firstLink] : [],topics};
  }

  // Short subjects are meaningful even in a new conversation. Treat these
  // as exact phrases so, for example, a question about company performance
  // doesn't pick up the generic word "能力" and become a résumé answer.
  const shortSubjects = new Map(Object.entries({
    skills:["能力","專業","哪方面擅長","有哪些能力","有什麼技能","強項"],
    experience:["工作","經驗","職歷","工作內容","做過甚麼"],
    education:["學歷","教育","念書","讀書","哪間學校","讀哪裡"],
    research:["研究","專題","藥妝研究"], strategy:["策略","改善"],
    inventory:["缺貨","補貨","庫存改善"], competition:["競爭","品牌比較"],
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
      return {answer:/謝|感謝/.test(value) ? "不客氣！想接著了解哪一部分？" : "你好！想看工作經歷，還是了解藥妝研究？", links:[],topics:[]};
    }
    if (/天氣|股價|最新新聞|明牌|政治立場|住址|身分證|身份證|銀行帳號|家人電話|生日|性別|健康狀況|前一份薪水|薪資待遇/.test(value)) {
      return {answer:"作品集沒有提供這項資訊。你是想了解工作背景，還是找聯絡方式？",links:[],topics:[]};
    }

    if (/企業財報|財報戰情室|營運戰情室|統一超財報|2912財報|財務看板|bidashboard/.test(value)) {
      return combine(["dashboard"]);
    }
    const short = shortSubjects.get(value.replace(/^(?:請問|我想問|我想了解|那麼|那)/,"").replace(/[嗎呢]$/,""));
    const linkedWork = /^(?:那|所以|這份|那份|這段|這個職位)(?:你|他|她|主要|平常|在那裡)*(?:工作內容|職責|做什麼|做了什麼|負責什麼|工作是什麼)(?:呢|嗎)?$/.test(value);
    const allKeys = new Set([...patterns.map(([key])=>key),...Object.keys(aliases)]);
    const ranked = [...allKeys].filter(key=>key!=="greeting").map(key=>{
      const terms = [...new Set([...(aliases[key] || []), ...(patterns.find(entry=>entry[0]===key)?.[1] || [])])];
      const hits = terms.filter(term => matches(question,term));
      const score = hits.length ? Math.max(...hits.map(term=>Math.min(9,normalize(term).length))) + Math.min(3,hits.length-1) : 0;
      return {key,score};
    }).filter(item=>item.score>0).sort((a,b)=>b.score-a.score);
    const matched = key => ranked.some(item=>item.key===key);
    const companies = employers.filter(matched);
    // Give the specific, sourced section priority over a broad research or
    // employer mention. The dates refer to the two charts in the report.
    if ((/哪[一幾]?年|年份|資料期間|統計期間|資料年度|統計年度/.test(value) &&
        (/研究|資料|數據|統計|調查|圖表|營業額|商品結構/.test(value) || /47\.7/.test(question))) &&
        !/學歷|教育|學校|入學|畢業/.test(value)) return combine(["researchYears"]);
    if (/松本清/.test(value) && /競爭|競品|品牌比較|和.*比|跟.*比/.test(value)) {
      return combine(["matsukiyoCompetition"]);
    }
    if (short === "inventory" ||
        (/(缺貨|補貨|庫存)/.test(value) && /(怎麼|怎樣|如何|處理|調整|改善|解決|對策|建議)/.test(value) &&
        !/缺貨率.*(?:計算|怎麼算|公式)|報損成本率|安全庫存量.*(?:計算|怎麼算)/.test(value) &&
        !/智慧補貨|ai補貨/.test(value))) return combine(["inventory"]);
    if (linkedWork && !companies.length && employers.includes(previous)) return combine([previous]);
    const follow = /^(那|所以|接著|接下來|還有|然後|例如|可以再|能再|它|這個|這些)|呢$/.test(value);
    const askingTenure = /多久|幾年|多少年|年資/.test(value);
    const tenureFollowup = /^(?:那|所以|請問)?(?:他|她|你)?(?:在那裡|在那邊|那家店|那份工作)?(?:任職|工作|做了?|當店長|擔任店長|店長)?(?:多久了?|幾年了?|多少年了?|年資)(?:呢|嗎)?$/.test(value);
    if (askingTenure && (companies.length || (!ranked.length && tenureFollowup && employers.includes(previous)))) {
      const topics=companies.length ? companies : [previous];
      return {...combine(topics),answer:topics.map(key=>durations[key]).join("\n\n")};
    }
    if (askingTenure && !ranked.length) {
      return {answer:"你想知道哪一段做了多久：Tomod’s、築心動物醫院，還是 Levi’s？",links:[],topics:[]};
    }
    const stage = value.match(/(第[一二三123]|最後一|最後|第一個月|第二個月|第三個月)(階段|步|個月|期)?/);
    if (stage && (matched("roadmap") || (!short && !ranked.length && previous==="roadmap" && /^(?:那|所以|接著)?(?:第[一二三123]|最後)/.test(value)))) {
      const phase=/一|1/.test(stage[0])&&!/最後/.test(stage[0]) ? 0 : /二|2/.test(stage[0]) ? 1 : 2;
      const steps=["第一階段先建立各店基準，和主管及店長確認優先改善的問題。","第二階段選店試行，每週追蹤指標與門市回饋。","第三階段比較試行結果與基準，再決定擴大、調整或停止。"];
      return {...combine(["roadmap"]),answer:steps[phase]};
    }
    const facet=knownFacets.find(([,re])=>re.test(value))?.[0];
    if (facet && !companies.length && !matched("roadmap") && !/研究|策略|改進|怎麼改善|怎麼衡量/.test(value)) {
      return combine([facet]);
    }
    if (companies.length && !/還有|以及|跟.*(?:聯絡|學校)|同時|分別/.test(value)) return combine(companies);
    if (matched("contact") && /寄信|郵件|信箱|email|mail/.test(value)) {
      return {...combine(["contact"]),answer:"在聯絡頁的 Email 區塊可以開啟郵件或複製信箱地址。"};
    }
    if (short && !ranked.some(item=>item.key!==short && item.score>=4)) return combine([short]);
    if (!ranked.length) {
      if (previous && /^(那|可不可以|能不能|可以|請|接著)?再?(多|更|仔細|詳細|具體)?(說|講|介紹|聊|解釋|補充)(詳情|一點|一些|一下|一個|更多|詳細一點|看看)?(呢|嗎)?$/.test(value)) {
        const more={
          skills:"以人力調度為例，平日和假日會依客流調整班表。你想多了解排班還是帶訓？",
          roadmap:"先盤點再選店試行，最後看數據和門市回饋。你想了解哪一階段？",
          experience:"藥妝偏門市管理，動物醫院偏櫃台和帶訓，服飾偏銷售與陳列。想先看哪一段？",
          tomods:"店長也會檢視營收和成本、主持門市例會。你想了解職責，還是任職時間？"
        }[previous];
        if(more) return {...combine([previous]),answer:more};
        return {...combine([previous]),answer:"你想深入了解剛剛的哪一部分？"};
      }
      if (/^管理(呢|方面|相關|經驗)?$/.test(value)) return {answer:"你想了解實際的門市管理經驗，還是作品集提出的跨店管理構想？",links:[],topics:[]};
      if (previous && follow) return {answer:"你是在接著問上一題，還是想換個主題？",links:[],topics:[],keepContext:true};
      return {answer:"你想了解工作背景、藥妝研究，還是找聯絡方式？",links:[],topics:[]};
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
    const headerIcon = element("span", "bs-ai-header-icon");
    headerIcon.innerHTML = robotIcon;
    headerIcon.setAttribute("aria-hidden", "true");
    const titleBlock = element("div", "bs-ai-title-block");
    titleBlock.append(
      element("strong", "bs-ai-title", "AI小助手"),
      element("span", "bs-ai-kicker", "AI RÉSUMÉ AVATAR / 個人 AI 數位履歷分身")
    );
    const close = element("button", "bs-ai-close", "×");
    close.type = "button";
    close.setAttribute("aria-label", "關閉AI小助手");
    header.append(headerIcon, titleBlock, close);

    const shortcuts = element("div", "bs-ai-chips");
    shortcuts.setAttribute("role", "group");
    shortcuts.setAttribute("aria-label", "快速提問");
    for (const [icon, question, topic] of QUICK_QUESTIONS) {
      const button = element("button", "bs-ai-chip");
      button.type = "button";
      const symbol = element("span", "bs-ai-chip-icon", icon);
      symbol.setAttribute("aria-hidden", "true");
      button.append(symbol, element("span", "bs-ai-chip-text", question));
      button.addEventListener("click", () => submitQuestion(question, topic));
      shortcuts.append(button);
    }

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
    panel.append(header, shortcuts, messages, form, note);

    const launcher = element("button", "bs-ai-launcher");
    launcher.type = "button";
    launcher.setAttribute("aria-label", "開啟AI小助手");
    launcher.setAttribute("aria-expanded", "false");
    launcher.setAttribute("aria-controls", "bs-ai-panel");
    const face = element("span", "bs-ai-launcher-face");
    const emblem = element("span", "bs-ai-launcher-emblem");
    emblem.innerHTML = robotIcon;
    emblem.setAttribute("aria-hidden", "true");
    const label = element("span", "bs-ai-launcher-copy");
    label.append(element("strong", "bs-ai-launcher-label", "AI小助手"));
    face.append(emblem, label);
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
    const dockClearance = element("div", "bs-ai-dock-clearance");
    dockClearance.setAttribute("aria-hidden", "true");
    document.body.append(root, dockClearance);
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
    // On phones and compact, short windows, scrolling content passes above
    // a predictable fixed dock instead of pushing the buttons into the page.
    // Reserve the reading bubble's footprint even before it appears. A
    // changing measured text width used to move both launcher buttons.
    const blockersSelector = "a[href], button, input, select, textarea, summary, [role=button], [role=tab], [contenteditable=true]";
    const pinDock = matchMedia("(pointer: coarse) and (max-width: 960px), (max-width: 760px) and (max-height: 500px)");
    let placementFrame = 0, dockX = 0, dockY = 0;
    let placementReady = false;
    function schedulePlacement() {
      if (!pinDock.matches && placementReady && !placementFrame) {
        placementFrame = requestAnimationFrame(placeDock);
      }
    }
    function syncDockViewport() {
      const viewport = window.visualViewport;
      if (!pinDock.matches || panel.hidden || !viewport || viewport.scale !== 1) {
        root.style.removeProperty("--bs-dock-keyboard-height");
        root.style.removeProperty("--bs-dock-visible-height");
        return;
      }
      // iOS can pan the layout viewport and shorten the visual viewport
      // without resizing CSS viewport units when the keyboard opens.
      const inset = Math.max(0, innerHeight - viewport.height - viewport.offsetTop);
      root.style.setProperty("--bs-dock-keyboard-height", inset + "px");
      root.style.setProperty("--bs-dock-visible-height", viewport.height + "px");
    }
    function syncDockMode() {
      document.documentElement.classList.toggle("bs-ai-dock-pinned", pinDock.matches);
      if (pinDock.matches) setDockPosition(0, 0);
      else schedulePlacement();
      syncDockViewport();
    }
    function setDockPosition(x, y) {
      if (x === dockX && y === dockY) return;
      dockX = x; dockY = y;
      root.style.setProperty("--bs-dock-x", x + "px");
      root.style.setProperty("--bs-dock-y", y + "px");
    }
    function placeDock() {
      placementFrame = 0;
      if (pinDock.matches || !panel.hidden) { setDockPosition(0, 0); return; }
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
    window.addEventListener("resize", syncDockMode, {passive:true});
    pinDock.addEventListener("change", syncDockMode);
    window.visualViewport?.addEventListener("resize", syncDockViewport, {passive:true});
    window.visualViewport?.addEventListener("scroll", syncDockViewport, {passive:true});
    syncDockMode();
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
      syncDockViewport();
      updateMotion();
      launcher.setAttribute("aria-expanded", String(open));
      launcher.setAttribute("aria-label", open ? "收合AI小助手" : "開啟AI小助手");
      pendingSection=false;
      if (!open) afterClose=Date.now()+timing.gap;
      restartHint();
      if (open) {
        if (!openedOnce) {
          message("bot", WELCOME, []);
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

    function submitQuestion(rawQuestion, quickTopic) {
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
        const response = quickTopic ? combine([quickTopic]) : answerFor(question,conversation);
        const topics=response.topics||[];
        if (!response.keepContext) conversation.topics = topics;
        const reply = message("bot", response.answer, response.links);
        if (!motionPreference.matches) reply.classList.add("bs-ai-message--revealed");
        setBusy(false);
        if (!panel.hidden && document.activeElement===document.body) input.focus({ preventScroll: true });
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
