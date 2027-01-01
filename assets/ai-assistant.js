/* Portfolio AI guide: entirely local, portfolio guide for GitHub Pages.
 * No external service, API key, analytics or user-message transmission. Only
 * reminder timing and phrase history use tab-local session storage.
 * Answers are limited to verified facts already published in this portfolio.
 */
(() => {
  "use strict";

  const routes = { home:"index.html", trend:"trend.html", contact:"contact.html", calculator:"calculator.html", dashboard:"dashboard.html", pitch:"pitch.html" };
  const QUICK_QUESTIONS = [
    ["M12 4.1a3.5 3.5 0 1 0 0 7a3.5 3.5 0 1 0 0-7 M5 20v-2a7 5.5 0 0 1 14 0v2","請自我介紹","introduction"],
    ["M3.5 3.5v17h17 M7.5 16v-5 M12.5 16V7 M17.5 16v-6 M6.5 8l5-4 6 2.5 3-2.5","介紹市場研究","research"],
    ["M5 7h14a2 2 0 0 1 2 2v9a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2V9a2 2 0 0 1 2-2Z M8.5 7V5.5A1.5 1.5 0 0 1 10 4h4a1.5 1.5 0 0 1 1.5 1.5V7 M3 12h7m4 0h7 M10 11h4v3h-4Z","你的企管核心專長","skills"],
    ["M5 5h14a2 2 0 0 1 2 2v10a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2V7a2 2 0 0 1 2-2Z M4.5 6.5l7.5 6 7.5-6","如何聯絡你","contact"],
    ["M5 4h14a1.5 1.5 0 0 1 1.5 1.5v10A1.5 1.5 0 0 1 19 17H5a1.5 1.5 0 0 1-1.5-1.5v-10A1.5 1.5 0 0 1 5 4Z M12 17v4 M8 21h8 M7 13l4-4 3 2 3-4","介紹商務策略提案","pitch"]
  ];
  const WELCOME = "你好！我是這個作品集的 AI 小助手，可以為您介紹企管專長、門市營運經歷與各項作品。想先了解哪一部分？";
  const reduceMotion = window.matchMedia &&
    window.matchMedia("(prefers-reduced-motion: reduce)").matches;
  const currentPage = window.location.pathname.split("/").pop() || "index.html";
  function destination(target, section) {
    return (routes[target] || routes.home) + (section ? "#" + section : "");
  }

  // Text is drawn from the site's published work experience, skills, study
  // dates and the current industry research; answers refer only to published facts.
  const knowledge = {
    introduction: {
      answer: "黃博詩，萬能科技大學 企業管理系，曾任 Tomod’s 門市店長。這是個人作品集，收錄藥妝市場研究、線上損益試算、企業財務分析與互動式商務策略提案。",
      links: [["查看工作經歷", "contact", "career"], ["了解作品集", "home", "research"]]
    },
    experience: {
      answer: "主要經歷有三段：Tomod’s 藥妝約 6 年（含店長約 3 年）、築心動物醫院 4 年、Levi’s 服飾 2 年。",
      links: [["查看完整工作經歷", "contact", "career"]]
    },
    tomods: {
      answer: "在 Tomod's，從門市正職走向門市店長，任職約 6 年、其中約 3 年是店長，負責排班、帶訓、庫存與營運檢視。",
      links: [["查看 Tomod's 經歷", "contact", "career"]]
    },
    levis: {
      answer: "在 Levi's 任職約 2 年，負責銷售與穿搭建議，也參與門市陳列、補貨和盤點。",
      links: [["查看 Levi's 經歷", "contact", "career"]]
    },
    zhuxin: {
      answer: "在築心動物醫院任職約 4 年，負責櫃台服務、就診引導，也兼任新人帶訓。",
      links: [["查看築心工作經歷", "contact", "career"]]
    },
    skills: {
      answer: "四項核心管理能力：門市營運與人力調度、新人帶訓與工作指導、顧客服務與客訴處理、總部方針與營運協調。",
      links: [["閱讀核心管理能力", "contact", "competencies"]]
    },
    research: {
      answer: "藥妝市場研究聚焦臺灣藥妝與美妝產業，依產業背景、市場規模與走勢、商品與技術趨勢、消費者行為、通路與競爭格局、國際市場觀察、研究結論及資料來源八章展開。品牌只作為通路案例。",
      links: [["閱讀完整市場研究", "trend", "background"], ["查看研究結論", "trend", "conclusion"]]
    },
    education: {
      answer: "萬能科技大學 企業管理系。完整教育背景可於「關於我」查看。",
      links: [["查看教育背景", "contact", "education"]]
    },
    motivation: {
      answer: "作品集包含四項作品：藥妝市場研究、線上損益試算、企業財務分析與互動式商務策略提案；教育背景、核心管理能力、工作經歷和聯絡方式集中於「關於我」。",
      links: [["查看作品集", "home", "research"]]
    },
    resume: {
      answer: "教育背景、核心管理能力與工作經歷都在「關於我」，可直接閱讀。",
      links: [["查看工作經歷", "contact", "career"]]
    },
    contact: {
      answer: "可透過電話、Email 或 LINE 聯絡，聯絡頁可以直接開啟或複製資訊。",
      links: [["查看聯絡方式", "contact", "contact-methods"]]
    },

  };

  Object.assign(knowledge, {"market":{"answer":"2025 年藥妝零售營業額為 2,160 億元、年增 1.3%；成長率低於前一年，但高於整體零售。","links":[["查看市場走勢","trend","market"]]},"competition":{"answer":"研究涵蓋五類通路、11 個代表品牌：屈臣氏、康是美；松本清、Tomod’s、日藥本舖、札幌藥粧；寶雅；大樹、丁丁、佑全；杏一。依公開商品與服務比較，不作市占或品質排名。","links":[["查看通路與競爭格局","trend","competition"]]},"consumer":{"answer":"2026 年問卷的購買管道選取率：藥妝店 45.2%、網路 42.5%、生活百貨 28.7%、百貨專櫃 24.4%；此題以 697 名使用者為基數，複選比例不是市占率。","links":[["查看購買通路","trend","purchase-channels"]]},"sources":{"answer":"原始資料和研究限制都列在市場研究最後一章。","links":[["查看資料來源","trend","sources"]]},"region":{"answer":"「關於我」整理教育背景、四項核心管理能力、工作經歷及聯絡方式。本站不提供居住區域。","links":[["前往關於我","contact",""]]}});
  const patterns = [
    ["region", ["志願區域","區域任職","任職區域","希望在哪些區域","到職與排班"]],
    ["roadmap", ["90天","九十天","推進計畫"]],
    ["metrics", ["評估改善成效","評估指標","績效指標","毛利率","缺貨率","人時營業額","kpi"]],
    ["sources", ["研究來源","研究依據","資料來源"]],
    ["cases", ["如何改善門市營運","門市營運改善構想","改善構想"]],
    ["proposal", ["門市營運改善提案","到任後會怎麼規劃","到任後工作構想"]],
    ["market", ["市場研究","商品結構"]],
    ["competition", ["品牌競爭","品牌如何競爭","松本清"]],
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
    ["motivation", ["作品集介紹", "應徵動機", "應徵", "求職", "為什麼選擇", "到任後"]],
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
    pitch:{answer:"互動式商務策略提案以佑全（6929）2024–2025 年個別財報為基礎，整理財務洞察、SWOT 與年度三階段行動方案。提案 KPI 為示範目標，不是實際成效。",links:[["開啟互動式商務策略提案","pitch","slide-1"]]},
    pitchAction:{answer:"Q1 建立基準，Q2–Q3 試點驗證，Q4 僅推廣有正向增量營業利益的方案；KPI 是提案目標，不是佑全實績。",links:[["查看策略行動方案","pitch","slide-5"]]},
    researchYears:{answer:"營業額比較 2021–2025 全年，另列 2026 年 1–11 月及全年推估；商品環圖採 2025 年資料（115 年官方調查），並另比對 2019、2024 和 2025 年。",links:[["查看統計年份與來源","trend","sources"]]},
    matsukiyoCompetition:{answer:"研究把台灣松本清的獨家品牌與會員經營，和其他藥妝通路的藥師諮詢、在地選品及門市取貨等做法比較。",links:[["查看品牌競爭與通路比較","trend","competition"]]},
    dashboard:{answer:"企業財務分析採佑全藥品（6929）2024 Q1 至 2025 Q4 的八季公開個別財報，可依年度或季度篩選，並匯入 CSV／Excel。",links:[["開啟企業財務分析","dashboard",""]]},
    calculator:{answer:"損益兩平量＝每月固定成本÷單位邊際貢獻（售價減單位變動成本）；最低件數向上取整。可調整四項條件，查看預估每月損益與敏感度。",links:[["開啟線上損益試算","calculator",""]]},
    training:{answer:"帶新人時，先把收銀、補貨、諮詢和退換貨拆成步驟，再針對卡住的地方給回饋。",links:knowledge.skills.links},
    staffing:{answer:"門市排班依平假日客流調整，優先確保尖峰時段的人力。",links:knowledge.skills.links},
    service:{answer:"處理客訴時，會先聽完整、釐清問題，再依門市規範協助。",links:knowledge.skills.links},
    coordination:{answer:"把總部的促銷與陳列要求整理成門市檢查重點，再透過週會和團隊確認。",links:knowledge.skills.links}
  };
  Object.assign(knowledge,extra);
  // The research page reports industry evidence, not the retired execution proposal.
  const retiredProposal = {answer:"本作品集的研究頁聚焦臺灣藥妝產業，不提供門市執行方案；可以閱讀研究結論。",links:[["查看市場研究結論","trend","conclusion"]]};
  for (const key of ["cases","proposal","strategy","roadmap","metrics","inventory"]) knowledge[key]=retiredProposal;
  knowledge.location={answer:"研究按全臺家數比較兩種業態，美粧店比藥局更集中於北部及六都；這不是選址建議。",links:[["查看業態分布","trend","competition"]]};
  knowledge.digital={answer:"藥妝零售網銷占比在 2021 年升到 7.5%，2022–2025 大致維持在 7.2%–7.5%。",links:[["查看網路銷售占比","trend","online-sales"]]};
  knowledge.people=knowledge.training;
  knowledge.industryBackground={answer:"本研究採主計總處行業分類代碼 475，包括藥品及醫療用品零售（4751）與化粧品零售（4752）。2025 年該業別占臺灣整體零售營業收入約 4.5%，不是品牌市占率。經濟部指出高齡化、健康照護與保養需求是產業成長背景。",links:[["查看產業背景","trend","background"]]};
  knowledge.productMix={answer:"2025 年藥妝零售商品銷售結構：個人清潔及美妝保養 48.2%、藥品及醫療用品 22.1%、食品 13.6%、家庭器具及用品 7.8%、衣著鞋襪等個人用品 5.9%、其他（差額）2.4%。2024 年前兩類為 47.7% 與 21.4%。這是全業別商品銷售額占比，不是品牌市占率。",links:[["查看商品結構圖","trend","product-mix-chart"]]};
  knowledge.industryChain={answer:"產業價值鏈以原料與配方、製造與品牌、流通與零售、消費與回購四個環節觀察，並非企業單一流程或市場占比。",links:[["查看產業價值鏈","trend","industry-chain"]]};
  knowledge.productTechnology={answer:"商品技術研究區分產品標示、成分功能、成品試驗與消費市場證據，涵蓋防曬、底妝定妝及保養清潔護理。不能僅依成分名稱推定成品功效。",links:[["查看商品與配方技術","trend","product-technology"]]};
  knowledge.suncare={answer:"SPF 是 UVB 防護指標；PA 是 UVA 防護等級。比較防曬產品還須考量防水試驗、劑型、使用情境及容量價格。本站並未測試或排名個別防曬產品。",links:[["查看防曬技術研究","trend","product-technology"]]};
  knowledge.formulation={answer:"成膜與吸附是不同的成分功能；底妝定妝的轉印、粉感、油光與補妝相容性需依成品與使用條件評估，本站不以成分名稱推定效果或排行。",links:[["查看配方功能研究","trend","product-technology"]]};
  knowledge.pif={answer:"化粧品產品資訊檔案（PIF）制度是適用業者的品質、安全與功能資料管理要求，不是政府對每項產品的認證。成分資料與成品試驗必須分開判讀；CosIng 不是核准清單。",links:[["查看產品實證與來源","trend","product-technology"]]};
  knowledge.international={answer:"國際市場觀察以日本、韓國的高端美妝通路案例，加上 NIQ 全球美妝研究及美國 Ulta 公開財報作比較，不能直接外推臺灣市場。",links:[["查看國際市場觀察","trend","international"]]};
  knowledge.categoryLandscape={answer:"研究以美妝彩妝、肌膚保養、個人清潔與護理、生活及個人用品、健康保健、藥品與醫療用品六大領域觀察商品。這是研究用分類，不是官方各品類營收。",links:[["查看藥妝商品版圖","trend","product-categories"]]};
  knowledge.beautyImports={answer:"經濟部歷史資料顯示，2023 年保養品占化妝品進口值 48.3%，2024 年 1–10 月臉部彩妝進口值年增 3.4%；這不是國內零售市占，也不是 2026 年現況。",links:[["查看化妝品進口品類","trend","beauty-imports"]]};
  knowledge.premiumBeauty={answer:"臺灣資生堂列有部分屈臣氏、康是美及寶雅專櫃；日本松本清大阪旗艦店公告預計 2027/01/30 開幕並規劃引進高端美妝（尚未營運）；韓國 Olive Young 於 2023 年推出 Luxe Edit。這些是選定通路案例，不代表全產業市占。",links:[["閱讀專櫃美妝通路研究","trend","premium-beauty"]]};
  knowledge.consumerDecisions={answer:"創市際 2026 年 3 月調查指出，價格、產品成分是美妝保養品的主要考量，之後為便利易用與取得難易；1,106 份網友問卷不代表全體市場銷售。",links:[["查看消費者行為","trend","consumer-decisions"]]};
  knowledge.beautyUse={answer:"調查中肌膚保養品男性使用率 46.3%、女性 79.7%；底妝為 33.5%、66.1%，彩妝為 28.3%、61.0%。2026 年 3 月網友問卷，使用率不等於營收。",links:[["查看美妝使用率","trend","consumer-decisions"]]};
  knowledge.beautyPurchases={answer:"invosData 的美妝保養銷售指數以 2024 Q3 為 100，2025 Q3 約 102，2026 Q3 約 100；9–11 月追蹤的精華液等五類保養品合計銷售額年減 5.2%。公開摘要未完整揭露樣本與通路口徑，不能代表全臺美妝營業額。",links:[["查看美妝購買量能","trend","beauty-purchases"]]};
  knowledge.monthlyMarket={answer:"經濟部 2026 年 11 月藥妝零售營業額初估 191 億元、年減 1.5%；1–11 月累計 2,049 億元、年增 4.2%，同期整體零售年增 4.8%。",links:[["查看市場走勢","trend","market"]]};
  knowledge.categoryInterest={answer:"CMRI 2026 Q3 的 @cosme 瀏覽資料顯示洗臉、護髮、洗髮、香氛與沐浴清潔較受關注；臉部保養的洗臉品項占比較去年增加 1.0 個百分點。這是站內注意力，不代表銷售額。",links:[["查看品類關注","trend","category-interest"]]};
  knowledge.shoppingExperience={answer:"CMRI 2026 年 7 月 656 份美妝消費者調查中，81.1% 認同專櫃實際試用的優勢，70.3% 認同網購便利；57.6% 覺得試用不買尷尬、51.7% 不想被推銷。樣本以北部 30–44 歲女性為主，不能推論全臺消費者。",links:[["查看購物體驗","trend","shopping-experience"]]};
  knowledge.crossBorderBeauty={answer:"CMRI 2026 年 9 月調查共有 545 份樣本，其中 473 人具跨境購買經驗；跨境經驗者提及價格較低 64.1%、臺灣未販售商品 62.9%。限 @cosme 會員樣本，不是全臺市占率。",links:[["查看跨境美妝調查","trend","cross-border-beauty"]]};
  knowledge.fragranceTrend={answer:"財政部統計香氛用品專賣零售（香水、香粉）2020 年 265 百萬元、2025 年 627 百萬元，增加 136.6%；2026 年前九月年減 32.8%，與企業整併引起行業分類變動有關，非全體香氛消費。",links:[["查看香氛專賣統計","trend","fragrance-trend"]]};
  knowledge.beautyGlobal={answer:"NIQ 2026 研究摘要觀察部分消費者重視成分、功效與精簡程序；2025 全球美妝電商銷售額增長 18%。電通臺灣報告則指出季節、生活情境與服務影響消費選擇。不同市場不能直接外推。",links:[["查看國際市場觀察","trend","global-beauty-trends"]]};
  knowledge.ulta={answer:"Ulta Beauty 截至 2026/10/31 的季度合併淨銷售額年增 7.8%、可比銷售年增 5.8%。這是單一企業財報，不代表全美市場或臺灣通路，也不能直接歸因於跨價格帶策略。",links:[["查看國際零售案例","trend","global-beauty-trends"]]};
  knowledge.onlineSales={answer:"2025 年藥妝業網路銷售額為 162 億元，占當年營業額 7.5%；2021 年也為 7.5%，2022–2025 大致維持 7.2%–7.5%。",links:[["查看網路銷售占比","trend","online-sales"]]};
  knowledge.retailFormat={answer:"2025 年全臺藥局 17,590 家、美粧店 7,844 家。北部占各自業態 39.2% 與 48.9%；這是營利事業家數，不是品牌門市數或營收。",links:[["查看業態分布","trend","competition"]]};
  knowledge.marketCagr={answer:"依 2024 全年 2,132 億元、2026 年前十一月初步統計 2,049 億元及 2025 年 12 月 194 億元乘以 1.042 推估，2026 全年約 2,251 億元，2024–2026 預估 CAGR 約 2.76%；這不是官方全年實績或預測。",links:[["查看市場成長率推估","trend","market-cagr"]]};
  knowledge.growthComparison={answer:"2025 年藥妝業營業額 2,160 億元、年增 1.3%，整體零售則年減 0.2%；2026 年 1–11 月藥妝累計初估 2,049 億元、年增 4.2%，同期整體零售年增 4.8%；11 月藥妝年減 1.5%。",links:[["查看市場走勢","trend","market"]]};
  knowledge.conclusion={answer:"藥妝市場仍擴大但成長率放緩，不等於美妝需求同步成長。部分保養品檔期銷售轉弱；價格及成分、購物體驗及跨境選擇可作為通路比較維度。各資料口徑不同。",links:[["閱讀研究結論","trend","conclusion"]]};
  Object.assign(knowledge, {
    careerTarget:{answer:"目前以完成企業管理系學業為主，尚未設定特定職涯目標。",links:[["查看教育背景","contact","education"]]},
    currentJob:{answer:"網站列出 Tomod’s、築心動物醫院及 Levi’s 的過往經歷，未載明目前任職單位。",links:[["查看工作經歷","contact","career"]]},
    inventory:{answer:"門市營運能力包括定期盤點、缺貨查補及退換貨流程；這些是公開的管理能力，並非研究頁的執行方案。",links:knowledge.skills.links},
    revenueCost:{answer:"門市店長統整營收、追蹤營業目標，定期檢視耗損與消耗品等營運成本。",links:knowledge.skills.links},
    survey:{answer:"創市際調查於 2026/03/12–03/19 進行，對象為 15–64 歲網友，共 1,106 份有效問卷，其中 697 名美妝保養品使用者回答購買管道題；可複選，不能當作市占率。",links:[["查看購買管道調查","trend","purchase-channels"]]},
    marketInterpretation:{answer:"2025 年營業額創高、年增率卻由 2024 年 3.1% 降為 1.3%；藥妝領先整體零售是因整體零售轉為年減 0.2%，不是藥妝加速。研究未證明放緩的因果。",links:[["查看市場走勢","trend","market"]]},
    matsukiyo:{answer:"松本清官網列出 W/Mᴬᴬᴬ 等獨家系列、電子會員與電商服務。",links:knowledge.competition.links},
    tomodsBrand:{answer:"Tomod’s（三友藥妝）公開介紹駐店藥師、日韓選品及 2026 年自有品牌 DOOU。",links:knowledge.competition.links},
    watsons:{answer:"屈臣氏官網提供會員點數和門市快速取貨；取貨受營業時間、庫存及人力限制。",links:knowledge.competition.links},
    cosmed:{answer:"康是美的 OPENPOINT 可在實體門市及網購使用，官網也列出門市取貨公告。",links:knowledge.competition.links},
    poya:{answer:"寶雅屬美妝生活專賣通路，以美妝、保養及生活用品為核心，與藥妝店在部分商品上競爭。",links:knowledge.competition.links},
    jpmed:{answer:"日藥本舖以日本特色商品、獨家代理與門市藥師服務為特色。",links:knowledge.competition.links},
    satudora:{answer:"札幌藥粧是佑全藥品旗下日系通路品牌。",links:knowledge.competition.links},
    greattree:{answer:"大樹提供處方領藥、婦嬰、營養保健及醫療器材。",links:knowledge.competition.links},
    tintin:{answer:"丁丁藥局提供家庭健康照護、婦嬰及保健等複合商品。",links:knowledge.competition.links},
    yourchance:{answer:"佑全保健藥妝以社區藥事服務、藥品、保健及醫療器材為重點。",links:knowledge.competition.links},
    medfirst:{answer:"杏一屬醫療用品通路，提供醫材、居家護理與輔具等服務。",links:knowledge.competition.links},
    dashboardImport:{answer:"先下載標準 CSV 範本，填入每季營收、毛利、營業利益及稅後淨利；可匯入 UTF-8 CSV 或 Excel 第一個工作表（2 MB 以內）。資料只在分頁處理，不上傳或儲存。",links:[["開啟企業財務分析","dashboard","source-heading"]]},
    dashboardRates:{answer:"毛利率＝營業毛利÷營業收入；營益率＝營業利益÷營業收入。財務分析頁的小計與平均毛利率以金額加總後重算，不直接平均各季百分比。",links:[["查看獲利能力趨勢與表格","dashboard","chart-margin-title"]]},
    dashboardSources:{answer:"財務分析頁採佑全藥品財務資訊 2024、2025 年個別財報；Goodinfo 個別損益表、財報狗及公開資訊觀測站供查核。Q2–Q4 由累計值相減得到單季。",links:[["查看完整財報來源","dashboard","references"]]},
    dashboardSummary:{answer:"公開示範的八季合計營收 6,491,007 仟元、稅後淨利 -120,388 仟元，加權毛利率 33.46%；可在財務分析頁依年度、季度查每期數值。",links:[["查看季度財務表","dashboard","table-title"]]},
    dashboard2024:{answer:"佑全 2024 年公開個別財報營收 3,269,204 仟元、營業毛利 1,103,910 仟元、營業利益 -50,011 仟元、稅後淨利 -47,176 仟元，毛利率 33.77%、營益率 -1.53%。",links:[["查看季度財務表","dashboard","table-title"]]},
    dashboard2025:{answer:"佑全 2025 年公開個別財報營收 3,221,803 仟元、營業毛利 1,068,041 仟元、營業利益 -68,024 仟元、稅後淨利 -73,212 仟元，毛利率 33.15%、營益率 -2.11%。",links:[["查看季度財務表","dashboard","table-title"]]},
    calcDefaults:{answer:"預設商圈藥妝門市：售價 150 元、單位變動成本 60 元、每月固定成本 120,000 元、銷量 2,000 件。損益兩平 1,334 件、理論營業額 200,000 元，預估獲利 60,000 元；這是試算情境，非實績。",links:knowledge.calculator.links},
    calcMargin:{answer:"安全邊際率＝（預估銷售量－理論兩平量）÷預估銷售量×100%；預設為 33.33%。單位邊際貢獻＝售價減單位變動成本。",links:knowledge.calculator.links},
    calcSensitivity:{answer:"敏感度分析每次只變動一項條件 10%，比較售價、成本或銷量變化對月損益的影響；結果是情境試算，不代表實績。",links:knowledge.calculator.links}
  });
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
    conclusion:["結論","研究結論"], productMix:["商品","商品結構"], onlineSales:["網銷","網購"], retailFormat:["業態"], growthComparison:["市場","營業額"], consumer:["通路","購買管道"], research:["研究","專題","藥妝研究"], strategy:["策略","改善"],
    inventory:["缺貨","補貨","庫存改善"], competition:["競爭","品牌比較"],
    roadmap:["三個月","90日","九十日","進度計畫"], sources:["來源","引用","出處"],
    metrics:["成效","指標"], contact:["聯絡","聯繫","聯絡方式","聯絡方法","聯絡管道"],
    calculator:["損益","兩平","試算","在哪試算"], resume:["列印","履歷下載"],
    motivation:["動機","職涯","目標"]
  }).flatMap(([topic,words])=>words.map(word=>[normalize(word),topic])));

  // Periods and metrics are resolved before generic keyword matching. Keep
  // months, quarters, years and sampled research datasets distinct.
  const financeRows = [
    [2024,1,818097,295419,11839,10807],[2024,2,823878,278266,-7190,-3295],[2024,3,812587,269211,-23106,-20888],[2024,4,814642,261014,-31554,-33800],
    [2025,1,797872,269579,-11244,-12425],[2025,2,816840,274236,-4885,-6660],[2025,3,789549,263583,-23416,-26241],[2025,4,817542,260643,-28479,-27886]
  ];
  // Same MOEA 2026/12/23 table 2 linked in the market research. Amounts
  // are published in rounded NT$ billions (億元); November 2026 is preliminary.
  const annualMarket = {2021:[1908,-1.6,4.1],2022:[2019,5.8,8.3],2023:[2068,2.4,6.2],2024:[2132,3.1,2.6],2025:[2160,1.3,-0.2]};
  const monthlyMarket = {
    2025:{6:[178,-0.9],7:[164,2.6],8:[173,2.0],9:[195,-3.7],10:[197,2.0],11:[194,0.6],12:[194,-2.6]},
    2026:{1:[180,0.7],2:[173,9.6],3:[192,5.5],4:[184,6.5],5:[185,5.6],6:[182,2.6],7:[176,7.5],8:[181,4.5],9:[201,3.2],10:[205,4.0],11:[191,-1.5]}
  };
  const fmtNum=n=>n.toLocaleString("en-US");
  const fmtPct=n=>(n<0?"−":"")+Math.abs(n).toFixed(2)+"%";
  const monthNames={"一":1,"二":2,"三":3,"四":4,"五":5,"六":6,"七":7,"八":8,"九":9,"十":10,"十一":11,"十二":12};
  const toMonth=m=>monthNames[m]||Number(m);
  function parseYears(raw) {
    let years=[...raw.matchAll(/20[0-9]{2}/g)].map(m=>Number(m[0]));
    for(const m of raw.matchAll(/(?:^|[^0-9])(?:民國)?(1[0-9]{2})\s*年/g))years.push(Number(m[1])+1911);
    if (/今年|去年|前年/.test(raw)) {
      const current=Number(new Intl.DateTimeFormat("en",{year:"numeric",timeZone:"Asia/Taipei"}).format(new Date()));
      const anchor=years.length===1?years[0]:current;
      for (const m of raw.matchAll(/今年|去年|前年/g)) years.push((m[0]==="今年"?current:anchor)-({"今年":0,"去年":1,"前年":2}[m[0]]));
    }
    return [...new Set(years)];
  }
  function parsePeriod(question) {
    const raw=String(question).normalize("NFKC").toLowerCase().replace(/\s/g,"");
    const years=parseYears(raw);
    const range=raw.match(/(?:^|[^\d])([1-9]|1[0-2]|十[一二]?|[一二三四五六七八九])(?:月)?[~～－—–\-至到]([1-9]|1[0-2]|十[一二]?|[一二三四五六七八九])月/);
    const prefix=raw.match(/(?:前|累計至|截至)(1[0-2]|[1-9]|十[一二]?|[一二三四五六七八九])(?:個)?月/);
    const singles=[...raw.matchAll(/(?:^|[^\d])(1[0-2]|[1-9]|十[一二]?|[一二三四五六七八九])月/g)].map(m=>toMonth(m[1]));
    const half=raw.match(/上半年|下半年/);
    const monthRange=range?[toMonth(range[1]),toMonth(range[2])]:prefix?[1,toMonth(prefix[1])]:half?(half[0]==="上半年"?[1,6]:[7,12]):singles.length===1?[singles[0],singles[0]]:null;
    const qTokens=[...raw.matchAll(/(?:第)?([一二三四1-4])(?:季度|季)|q([1-4])/g)].map(m=>Number(m[2]||monthNames[m[1]]||m[1]));
    const qList=[...new Set(qTokens)];
    if (/前(?:三|3)季/.test(raw))qList.splice(0,qList.length,1,2,3);
    if (/前(?:兩|二|2)季/.test(raw))qList.splice(0,qList.length,1,2);
    if(qList.length===2&&/(?:季|q[1-4])[~～－—–\-至到](?:第)?(?:[一二三四1-4]季|q[1-4])/.test(raw)&&qList[0]<=qList[1])qList.splice(0,qList.length,...Array.from({length:qList[1]-qList[0]+1},(_,i)=>qList[0]+i));
    return {raw,years,months:monthRange,quarters:qList,qTokens,multipleMonths:!monthRange&&singles.length>1};
  }
  function summarizeFinance(year,quarters) {
    const rows=financeRows.filter(r=>r[0]===year&&quarters.includes(r[1]));
    return rows.reduce((a,row)=>a.map((n,i)=>n+row[i+2]),[0,0,0,0]);
  }
  const financeLabel=(y,qs)=>qs.length===4?`${y} 年`:qs.length===1?`${y} Q${qs[0]}`:`${y} 年 ${qs.map(q=>"Q"+q).join("、")} 合計`;
  const financeMath=(row,i)=>i<4?row[i]:i===7?row[0]-row[1]:i===8?row[1]-row[2]:i===4?row[1]/row[0]*100:i===5?row[2]/row[0]*100:row[3]/row[0]*100;
  function financeMetric(value) {
    if (/每股盈餘|每股淨利|eps|股息|股利|股價|市值|資產負債|現金流/.test(value))return -2;
    if (/營業費用/.test(value))return 8;
    if (/營業成本/.test(value))return 7;
    if (/淨利率|稅後利潤率/.test(value))return 6;
    if (/營益率|營業利益率/.test(value))return 5;
    if (/毛利率/.test(value))return 4;
    if (/稅後淨利|淨利|淨損/.test(value))return 3;
    if (/營業利益|營業損益|營業淨損/.test(value))return 2;
    if (/營業毛利|毛利/.test(value))return 1;
    if (/營收|營業額|營業收入|收入/.test(value))return 0;
    return -1;
  }
  const financeMetricNames=["營收","營業毛利","營業利益","稅後淨利","毛利率","營益率","淨利率","營業成本","營業費用"];
  const financeCostBasis=(i)=>i===7?"營收減營業毛利":"營業毛利減營業利益";
  const financeDisplay=(row,i)=>i<4||i>=7?fmtNum(financeMath(row,i))+" 仟元":fmtPct(financeMath(row,i));
  function financeCompare(first,second,metric) {
    const [y1,q1]=first,[y2,q2]=second,a=summarizeFinance(y1,q1),b=summarizeFinance(y2,q2);
    const i=metric<0?0:metric,x=financeMath(a,i),y=financeMath(b,i),diff=y-x;
    let trend;
    if(i>=4&&i<=6)trend=`相差 ${diff<0?"−":"+"}${Math.abs(diff).toFixed(2)} 個百分點`;
    else if(x>0&&y>=0)trend=`${financeMetricNames[i]}${diff<0?"減少":"增加"} ${Math.abs(diff/x*100).toFixed(2)}%`;
    else if(x<0&&y<0)trend=`${i===3?"淨損":i===2?"營業虧損":"負值"}${diff<0?"擴大":"收斂"} ${Math.abs(diff/x*100).toFixed(2)}%`;
    else trend=`差額 ${diff<0?"−":"+"}${fmtNum(Math.abs(diff))} 仟元`;
    return {...combine(["dashboardSummary"]),answer:`佑全 ${financeLabel(y1,q1)} ${financeMetricNames[i]} ${financeDisplay(a,i)}；${financeLabel(y2,q2)} ${financeDisplay(b,i)}，${trend}。${i===6?"淨利率由稅後淨利除以營收計算。":i>=7?`依公開個別財報，以${financeCostBasis(i)}計算。`:""}`};
  }
  function financeAnswer(value,period,context,linkedDashboard) {
    const {years,months,quarters,qTokens,multipleMonths,raw}=period;
    const metric=financeMetric(value);
    if (/市[占佔]率|市[占佔]/.test(value))return {...combine(["dashboard"]),answer:"佑全示範財報沒有提供市場占有率；本站不能以企業營收或通路品牌數量推算市占率。"};
    if (metric===-2)return {...combine(["dashboard"]),answer:"本站企業財務分析僅收錄營收、毛利、營業利益、稅後淨利與其獲利率，未收錄你詢問的這項指標。"};
    if (years.some(y=>y!==2024&&y!==2025))return {...combine(["dashboard"]),answer:"財務分析頁的公開示範只提供 2024、2025 年八季資料，沒有該年度的公開數值。"};
    let qs=quarters.slice();
    if(months||multipleMonths){
      if(qs.length||multipleMonths||!months||months[0]>months[1]||(months[0]-1)%3!==0||months[1]%3!==0)
        return {...combine(["dashboard"]),answer:"企業財務分析提供完整單季及年度財報，不提供單月或非完整季度的數值。"};
      qs=Array.from({length:(months[1]-months[0]+1)/3},(_,i)=>(months[0]+2)/3+i);
    }
    const compare=/比較|相比|相較|差多少|成長多少|增長多少|年增|\bvs\b|同期|較.*年|和.*比|跟.*比/.test(raw)||quarters.length===2&&/和|與|及|跟/.test(raw)&&!/合計|總計/.test(raw);
    const all=[1,2,3,4];
    if(years.length===2){
      if(qTokens.length>1&&new Set(qTokens).size>1&&qs.length!==1){
        const pairs=years.map(y=>[y,raw.match(new RegExp(y+"(?:年)?(?:第)?([一二三四1-4])季|"+y+"(?:年)?q([1-4])"))]);
        if(pairs.every(p=>p[1]))return financeCompare(...pairs.sort((a,b)=>a[0]-b[0]).map(([y,m])=>[y,[Number(m[2]||monthNames[m[1]]||m[1])]]),metric);
        return {answer:"請確認要比較兩個年度的哪一個季度，或兩個年度全年。",links:[],topics:["dashboard"]};
      }
      const sorted=years.slice().sort((a,b)=>a-b);
      return financeCompare([sorted[0],qs.length?qs:all],[sorted[1],qs.length?qs:all],metric);
    }
    if(years.length>2)return {answer:"財務分析僅提供 2024 與 2025 年，請指定欲比較的期間。",links:[],topics:["dashboard"]};
    const newYear=years[0];
    const rememberedYear=Number(context.financialYear||0);
    const year=newYear||((qs.length||linkedDashboard&&(metric>=0||/季增率|季比|環比|較上季/.test(value)))&&rememberedYear?rememberedYear:0);
    if(!qs.length&&newYear&&linkedDashboard&&!/全年|全年度|年度合計/.test(value)){
      if(context.pendingQuarter)qs=[context.pendingQuarter];
      else if(!context.financialYear&&context.financialQuarters?.length)qs=context.financialQuarters.slice();
    }
    if(!qs.length&&!newYear&&linkedDashboard&&(metric>=0||/季增率|季比|環比|較上季/.test(value))&&context.financialQuarters?.length)qs=context.financialQuarters.slice();
    if(qs.length&&!year){
      return {answer:"你想看 2024 年還是 2025 年的"+(qs.length===1?"這一季":"這段期間")+"財報？",links:[],topics:["dashboard"],pendingQuarter:qs.length===1?qs[0]:null,financialQuarters:qs};
    }
    if(year&&compare&&/同期|年增|同比|年比|成長多少|增長多少/.test(value)){
      if(year!==2025)return {...combine(["dashboard"]),answer:"本站只有 2024、2025 年，沒有 2023 年可供同期間年比。"};
      return financeCompare([2024,qs.length?qs:all],[2025,qs.length?qs:all],metric);
    }
    if(year&&compare&&qs.length===2&&!/(?:季|q[1-4])[~～－—–\-至到]/.test(raw)&&!months){
      const ordered=qs.slice().sort((a,b)=>a-b);
      return financeCompare([year,[ordered[0]]],[year,[ordered[1]]],metric);
    }
    if(year&&qs.length===1&&/季增率|季比|環比|較上季/.test(value)){
      const q=qs[0],priorYear=q===1?year-1:year,priorQ=q===1?4:q-1;
      if(priorYear<2024)return {...combine(["dashboard"]),answer:"本站沒有 2023 年第四季財報，無法計算 2024 年第一季與上季的變化。"};
      const r=financeCompare([priorYear,[priorQ]],[year,[q]],metric);
      return {...r,financialYear:String(year),financialQuarters:qs,answer:(metric<0?"若指營收季比，":"以上季為基準，")+r.answer};
    }
    if(metric>=7&&!year)return {answer:"你想查 2024 年還是 2025 年的"+financeMetricNames[metric]+"？也可以指定季度。",links:[],topics:["dashboard"]};
    if(year){
      const selected=qs.length?qs:all;
      const row=summarizeFinance(year,selected);
      if(metric>=7)return {...combine(["dashboardSummary"]),financialYear:String(year),financialQuarters:selected,answer:`佑全 ${financeLabel(year,selected)} ${financeMetricNames[metric]} ${financeDisplay(row,metric)}（依公開個別財報，以${financeCostBasis(metric)}計算）。`};
      const [revenue,gross,operating,net]=row;
      const answer=selected.length===4?knowledge["dashboard"+year].answer:`佑全 ${financeLabel(year,selected)} 公開個別財報營收 ${fmtNum(revenue)} 仟元、營業毛利 ${fmtNum(gross)} 仟元、營業利益 ${fmtNum(operating)} 仟元、稅後淨利 ${fmtNum(net)} 仟元，毛利率 ${(gross/revenue*100).toFixed(2)}%、營益率 ${(operating/revenue*100).toFixed(2)}%。`;
      return {...combine([selected.length===4?"dashboard"+year:"dashboardSummary"]),financialYear:String(year),financialQuarters:selected,answer:!newYear&&linkedDashboard&&metric>=0&&!quarters.length&&!months?"佑全 "+financeLabel(year,selected)+" "+financeMetricNames[metric]+" "+financeDisplay(row,metric)+"（公開個別財報"+(metric===6?"；由稅後淨利÷營收計算":"")+"）。":metric===6?answer+` 淨利率為 ${fmtPct(net/revenue*100)}（稅後淨利÷營收）。`:answer};
    }
    if (/毛利率|營益率|獲利率/.test(value))return combine(["dashboardRates"]);
    if (/合計|總營收|收入|稅後|獲利多少|營業毛利|營業利益/.test(value))return combine(["dashboardSummary"]);
    return combine(["dashboard"]);
  }
  function marketPeriodAnswer(period,context){
    const {years,months,quarters,multipleMonths}=period;
    const year=years[0]||Number(context.marketYear||0);
    let range=months;
    if(!range&&quarters.length===1)range=[(quarters[0]-1)*3+1,quarters[0]*3];
    if(!range&&!multipleMonths&&quarters.length===0)return null;
    if(years.length>1||multipleMonths||!range||range[0]>range[1])return {...combine(["monthlyMarket"]),answer:"請指定單一年份及月份，或明確的連續起訖月份；才能查對同一個統計期間。"};
    if(!year)return {...combine(["monthlyMarket"]),answer:"請問要查哪一年？經濟部原表提供 2025 年部分月份及 2026 年 1–11 月。",marketMonthRange:range};
    const [start,end]=range, label=start===end?`${year} 年 ${start} 月`:`${year} 年 ${start}–${end} 月`;
    const base={...combine(["monthlyMarket"]),marketYear:String(year),marketMonthRange:range};
    if(start===1&&end===11&&year===2026)return {...base,answer:knowledge.monthlyMarket.answer};
    if(start===1&&end===11&&year===2025)return {...base,answer:"經濟部 2026/12/23 表 2：2025 年 1–11 月藥妝零售營業額約 1,966 億元（按原表四捨五入後的全年 2,160 億元扣除 12 月 194 億元），非全年。"};
    const rows=Array.from({length:end-start+1},(_,i)=>monthlyMarket[year]?.[start+i]);
    if(rows.some(r=>!r))return {...base,answer:`本研究引用的經濟部表 2 未提供完整的 ${label} 數值，不能拿其他月份或全年代替。`};
    if(start===end){const [n,g]=rows[0];return {...base,answer:`經濟部表 2：${label}藥妝零售營業額${year===2026&&start===11?"初估 ":" "}${fmtNum(n)} 億元、年${g<0?"減":"增"} ${Math.abs(g).toFixed(1)}%。`};}
    return {...base,answer:`經濟部表 2：${label}藥妝零售營業額合計約 ${fmtNum(rows.reduce((n,r)=>n+r[0],0))} 億元（以原表各月四捨五入數值加總${year===2026&&end===11?"，含 11 月初步統計":""}）。`};
  }

  function answerCore(question, context) {
    const value = normalize(question);
    // With two plausible subjects in the last answer, don't silently choose
    // one for a pronoun or a duration question.
    const previous = context.topics.length === 1 ? context.topics[0] : "";
    if (/^(你好|您好|嗨+|哈囉|hello|hi|謝謝(你)?|感謝(你)?)$/.test(value)) {
      return {answer:/謝|感謝/.test(value) ? "不客氣！想接著了解哪一部分？" : "你好！想看工作經歷，還是了解市場研究？", links:[],topics:[]};
    }
    if (/天氣|股價|最新新聞|明牌|政治立場|住址|身分證|身份證|銀行帳號|家人電話|生日|性別|健康狀況|前一份薪水|薪資待遇/.test(value)) {
      return {answer:"作品集沒有提供這項資訊。你是想了解工作背景，還是找聯絡方式？",links:[],topics:[]};
    }

    if (/產業背景|研究背景|藥[妝粧]定義|行業分類|業別定義|代碼475|4751|4752|占整體零售|佔整體零售/.test(value) && !/佑全|6929|工作|履歷/.test(value)) return combine(["industryBackground"]);
    const explicitPitch=/商務策略提案|商業策略提案|策略提案|策略簡報|互動式簡報|網頁簡報|全螢幕簡報|webpitchdeck|pitchdeck|pitchhtml|swot/.test(value);
    const pitchFollow=previous.startsWith("pitch") && /^(那|所以|接著|請問|這個)?(提案|行動|kpi|目標|時間軸|階段|怎麼執行|如何執行)/.test(value);
    if(explicitPitch||pitchFollow){
      if(/kpi|行動|時間軸|階段|目標|執行/.test(value))return combine(["pitchAction"]);
      return combine(["pitch"]);
    }
    if(/cagr|年複合成長率|年複合增長率|複合年成長率|2026.*(?:全年.*(?:估計|預估)|(?:估計|預估).*全年)|(?:預估|推估).*2026.*(?:市場|營業額)/.test(value) &&
       !/統一超|2912|其他公司|寶雅|佑全|大樹|財報|損益試算/.test(value))return combine(["marketCagr"]);
    const brandTopics = [
      ["matsukiyo",/松本清|matsukiyo/],["tomodsBrand",/tomods|tomod|三友藥妝/],
      ["watsons",/屈臣氏|watsons/],["cosmed",/康是美|cosmed|openpoint/],["poya",/寶雅|poya/],["jpmed",/日藥本舖|日藥本鋪/],["satudora",/札幌藥[妝粧]|satudora/],["greattree",/大樹(?:藥局)?|greattree/],["tintin",/丁丁(?:藥局)?|tintin/],["yourchance",/佑全|yourchance/],["medfirst",/杏一|medfirst/]
    ].filter(([,re])=>re.test(value)).map(([key])=>key);
    const premiumResearch = /專櫃|高端美妝|高階美妝|高級美妝|prestige|luxeedit|oliveyoung|心齋橋|雪花秀|黛珂|beautyedition/.test(value);
    const importsResearch = /化[妝粧]品進口|美[妝粧]進口|彩[妝粧]進口|進口品類|進口值|保養品進口|清潔類進口/.test(value);
    const categoryResearch = /商品品類|商品版圖|商品分類|有哪些商品|彩妝有哪些|個人清潔與護理|生活用品|個人用品|健康保健|肌膚保養|美妝彩妝/.test(value);
    const explicitOtherSubject = /統一超|2912|損益試算|固定成本|邊際貢獻|工作經歷|管理能力|聯絡方式/.test(value);
    if (!explicitOtherSubject && !brandTopics.length && !/佑全|6929|財務分析|財報戰情室/.test(value)) {
      if (/價值鏈|供應鏈|產業鏈|上下游/.test(value)) return combine(["industryChain"]);
      if (/pif|cosing|產品資訊檔案|功能(?:評估|佐證)|成品試驗/.test(value)) return combine(["pif"]);
      if (/防曬|spf|uva|uvb|^pa(?:是|代表|等級|\+|$)/.test(value)) {
        if (/營收|營業額|市[占佔]率|銷售額|市場規模|成長率/.test(value)) return {...combine(["suncare"]),answer:"網站的防曬研究說明防護標示及比較維度，未收錄防曬獨立品類的市場規模、營業額或市占率，不能以整體藥妝數字代替。"};
        return combine(["suncare"]);
      }
      if (/成膜|成模|控油粉體|吸附|定妝|底妝.*配方/.test(value) && !/使用率|調查|市場|成長|購買/.test(value)) return combine(["formulation"]);
      if (/商品與技術|商品技術|產品技術|配方技術|配方功能|成分研究|產品宣稱/.test(value)) return combine(["productTechnology"]);
      if (/國際市場觀察|國際市場研究|日韓.*歐美|海外市場觀察/.test(value)) return combine(["international"]);
      if (/ultabeauty|ulta|美國美妝零售/.test(value)) {
        if (/毛利率|營益率|淨利|獲利|市[占佔]率/.test(value)) return {...combine(["ulta"]),answer:"本站僅列 Ulta Beauty 該季的淨銷售及可比銷售成長率，不提供所詢指標。"};
        return combine(["ulta"]);
      }
      if (/跨境.*(?:美妝|保養|消費|購買|電商)|(?:美妝|保養|彩妝).*跨境|海外(?:購買|購物)|臺灣未販售|台灣未販售/.test(value)) {
        if (/毛利率|營益率|淨利|獲利|市[占佔]率|營收|營業額/.test(value)) return {...combine(["crossBorderBeauty"]),answer:"本站跨境美妝資料為 @cosme 會員問卷，不是市場占有率、營業額或獲利資料。"};
        return combine(["crossBorderBeauty"]);
      }
      if (/購物體驗|專櫃.*(?:試用|推銷|購物習慣|壓力|選擇|購物動機)|(?:試用|推銷).*專櫃|不想被推銷|試用不買|實體體驗|自主選購/.test(value)) return combine(["shoppingExperience"]);
      if (/品類關注|商品關注|購物關注|站內瀏覽|頭皮護理.*(?:趨勢|關注)|(?:洗臉|護髮|洗髮|沐浴|髮品|清潔|香氛).*(?:關注|瀏覽)|關注.*(?:洗臉|護髮|洗髮|沐浴|髮品|清潔|香氛)/.test(value)) return combine(["categoryInterest"]);
      if (/11月|十一月/.test(value) && /藥[妝粧]|零售|市場/.test(value) && !/保養品|美妝實購|網銷|網路銷售|全年|前11月|前十一月|111月|1至11月|1到11月|1至十一月/.test(value)) return combine(["monthlyMarket"]);
      if (/香氛|香水零售|香粉|療癒經濟/.test(value) && !premiumResearch) {
        if (/毛利率|營益率|淨利|獲利|市[占佔]率/.test(value)) return {...combine(["fragranceTrend"]),answer:"本站的香氛資料為財政部特定專賣業別銷售額及增幅，不包含市場占有率或獲利率。"};
        return combine(["fragranceTrend"]);
      }
      if (/使用率|男性.*(?:保養|彩妝|底妝)|女性.*(?:保養|彩妝|底妝)|性別.*(?:美妝|保養)/.test(value)) return combine(["beautyUse"]);
      if (/invosdata|實購|實際購買走勢|美妝保養銷售指數|美妝購買量能|美妝市場量能|保養品.*(?:銷售|購買).*?(?:下滑|下降|年減|放緩|趨勢|走勢)|保養品旺季|保養品檔期|五類保養品|9月至11月.*保養/.test(value)) return combine(["beautyPurchases"]);
      if (/消費需求|選購因素|選購考量|購買考量|消費決策|購物心理|顧客重視|消費者行為|成分.*價格|價格.*成分|為什麼買/.test(value)) return combine(["consumerDecisions"]);
      if (/全球美妝|國際美妝趨勢|niq|電通|功效訴求|保養簡化|市場發展/.test(value)) return combine(["beautyGlobal"]);
    }
    if (!explicitOtherSubject && premiumResearch) {
      if (/毛利率|營益率|營收|獲利|市[占佔]率|財報|銷售額/.test(value)) return {...combine(["premiumBeauty"]),answer:"研究列舉臺灣、日本和韓國的高端美妝通路案例，沒有收錄這些品牌的營收、市占率或獲利數字。"};
      return combine(["premiumBeauty"]);
    }
    if (!explicitOtherSubject && importsResearch) {
      if (/2025|2026|2027|最新|今年/.test(value)) return {...combine(["beautyImports"]),answer:"研究收錄 2023 年化妝品進口占比及 2024 年 1–10 月進口值年增率；沒有 2025 年以後的同口徑品類資料，不能以歷史值代表現況。"};
      if (/零售市[占佔]率|毛利率|營益率|財報|獲利/.test(value)) return {...combine(["beautyImports"]),answer:"圖中的數字是海關進口值的占比與同期增減，並非零售營收、市占率或獲利率。"};
      return combine(["beautyImports"]);
    }
    if (!explicitOtherSubject && categoryResearch && !brandTopics.length && !/品牌比較/.test(value)) {
      if (/營收|營業額|市[占佔]率|占比|佔比|年增率|成長率|毛利率|營益率|財報/.test(value)) return {...combine(["categoryLandscape"]),answer:"六大商品領域是研究分類。經濟部零售統計把個人清潔及美妝保養合併，未拆出這六領域各自的營收與占比。"};
      return combine(["categoryLandscape"]);
    }
    // A named company, industry, or calculation is a subject, not a synonym
    // for the dashboard's accounting measures. Resolve it before old context.
    const retiredCompany=/統一超|2912/.test(value);
    if(retiredCompany && /營業成本|營業費用|財報|財務|營收|營業額|獲利|毛利|淨利|營益|收入|營業利益/.test(value)){
      if(brandTopics.length||/市場|產業/.test(value))return {answer:"統一超、其他公司的財報與藥妝市場是不同統計口徑；本作品集的財務分析現以佑全（6929）為示範。",links:[],topics:[]};
      return {...combine(["dashboard"]),answer:"財務分析頁目前示範佑全（6929）個別財報，不提供統一超的財務數值。"};
    }
    const dashboardCompany = /6929/.test(value) || (/佑全/.test(value) && /營業成本|營業費用|財報|財務|營收|營業額|營業收入|營益率|毛利|淨利|獲利|營業利益|虧損|盈餘|季增率|季比|環比|eps|股息|股利|資產負債|現金流|市值|年.*季|第?[一二三四1-4]季|上半年|下半年|q[1-4]|月.*收入/.test(value) && !/市[占佔]率|佑全保健藥妝/.test(value)) ||
      (previous==="yourchance" && /^(那|所以|接著|請問|它|這家)?(?:20[0-9]{2}年?)?(?:毛利率|營益率|獲利率|稅後淨利|營業成本|營業費用|財報|營收|營業額)/.test(value));
    const dashboardSubject = dashboardCompany || /戰情室|財務分析|財報分析|財務看板|bidashboard/.test(value);
    const industrySubject = /市場研究|藥[妝粧](?:零售|產業|市場|業)|(?:臺灣|台灣).*藥[妝粧]|市場(?:規模|營收|營業額|成長|毛利率|營益率)|整體零售|產業(?:營收|營業額|毛利率|營益率)|藥品、?醫療用品及化[妝粧]品零售業/.test(value);
    const calculatorSubject = /損益|打平|試算|邊際貢獻|安全邊際|固定成本|變動成本|敏感度|break.?even|(?:售價|銷量)(?:調成|調整為|改成|改為|設定為|變成|提高到|降低到)/.test(value);
    const financialMeasure = /營業成本|營業費用|毛利率|營益率|獲利率|淨利率|稅後淨利|營業毛利|營業利益|利潤率|盈餘|財報|獲利|營收|營業額|收入|年增率|成長率|市[占佔]率/.test(value);
    const profitMeasure = /營業成本|營業費用|毛利率|營益率|獲利率|淨利率|稅後淨利|營業毛利|營業利益|利潤率|盈餘|財報|獲利|利潤|毛利|淨利|淨益/.test(value);
    const brandContext = ["matsukiyo","matsukiyoCompetition","tomodsBrand","watsons","cosmed","competition","poya","jpmed","satudora","greattree","tintin","yourchance","medfirst"].includes(previous);
    const marketContext = ["market","growthComparison","marketInterpretation","research","conclusion","productMix","consumer","onlineSales","digital","retailFormat","sources"].includes(previous);
    const financialFollow = /^(?:(?:那|所以|接著|請問|它|這家|這個市場))?(?:20[0-9]{2}年?)?(?:的)?(?:毛利率|營益率|獲利率|淨利率|稅後淨利|營業毛利|營業利益|利潤率|財報|獲利|營收|營業額|收入|年增率|成長率|市[占佔]率)/.test(value);
    if ((financialMeasure || dashboardSubject) && dashboardCompany && (brandTopics.some(topic=>topic!=="yourchance") || industrySubject)) {
      return {answer:"你想查佑全示範財報，還是藥妝產業／品牌的數據？兩者是不同統計口徑。",links:[],topics:[]};
    }
    if (dashboardSubject && !dashboardCompany && brandTopics.length) {
      return {...combine(brandTopics.length===1?brandTopics:["competition"]),answer:"財務分析頁以佑全（6929）為示範；市場研究沒有收錄各品牌的營收或獲利率。"};
    }
    if (financialMeasure && !dashboardSubject && !calculatorSubject && !/店長|工作|任職|經歷|管理能力/.test(value) && (brandTopics.length || (brandContext && financialFollow && !industrySubject))) {
      if (/市[占佔]率|市[占佔]/.test(value)) return {...combine(["competition"]),answer:"研究只比較品牌公開商品與服務，沒有品牌市占率、營收或服務品質排名；不能據此判斷哪家最好。"};
      return {...combine(brandTopics.length===1?brandTopics:["competition"]),answer:"本研究比較藥妝通路品牌的公開商品與服務，沒有公開該品牌的營收、獲利率或財報數值（此處指本站未收錄該品牌獨立財務數字）。"};
    }
    const industryFinance = !dashboardSubject && !calculatorSubject && (industrySubject || (marketContext && financialFollow));
    if (industryFinance && profitMeasure) return {...combine(["growthComparison"]),answer:"藥妝市場研究提供營業額、成長率、商品結構與通路等統計，沒有提供全產業毛利率、營益率或獲利金額。"};
    if (/^(?:請)?(?:介紹|看看|查看|前往|開啟)?(?:市場研究|專題研究)(?:是什麼|介紹|嗎)?$/.test(value)) return combine(["research"]);
    // Only inherit the company/period on a genuinely related follow-up.
    // An explicit new subject (industry, another company, or calculator) wins.
    const relatedPeriod = /^(?:那|所以|接著|請問|想看|我想看)?(?:20[0-9]{2}年?)?(?:第?[一二三四1234]季|q[1-4])(?:的)?(?:財報|營收|營業額|營業收入|毛利率|營益率|稅後淨利|營業利益|營業成本|營業費用|淨利|獲利)?(?:呢|嗎|是多少|多少)?$/.test(value);
    const linkedDashboard = previous.startsWith("dashboard") && !industrySubject && !calculatorSubject && !brandTopics.length &&
      (relatedPeriod || /^(那|所以|接著|這|剛剛|請問)?(20[0-9]{2}|毛利率|營益率|淨利率|營收|營業收入|營業利益|營業毛利|營業成本|營業費用|淨利|稅後|資料|來源|匯入|怎麼算|每股盈餘|eps|市[占佔]率|季增率|季比|環比|較上季)/.test(value));
    const explicitDashboard = dashboardSubject || /營業成本|營業費用|財報|營益率|毛利率|稅後淨利|營業毛利|營業利益|csv|xlsx|excel|樞紐|匯入本公司/.test(value);
    if (/毛利率|獲利率/.test(value) && /店長|門市|工作|管理能力/.test(value) && !/佑全|戰情室|財務分析|財報|6929/.test(value)) return {...combine(["revenueCost"]),answer:"關於我記載營收與成本檢視、耗損及日常成本控管，但沒有公開個別門市毛利率或改善數值。"};
    if (dashboardSubject || (!industryFinance && !calculatorSubject && (explicitDashboard || linkedDashboard))) {
      if (/台積電|2330|全家(?:便利商店)?|5903|中華電(?:信)?|2412/.test(value))return {...combine(["dashboard"]),answer:"本站的財務示範只有佑全（6929）個別財報，未收錄你詢問的其他公司。"};
      if (!dashboardSubject&&!linkedDashboard&&parsePeriod(question).years.length&&!/公式|怎麼算|如何計算/.test(value))
        return {...combine(["dashboard"]),answer:"本站只收錄佑全（6929）2024、2025 年個別財報。請確認要查佑全的哪個年度及指標。"};
      if (/匯入|上傳|下載.*範本|csv|xlsx|excel|內部資料/.test(value)) return combine(["dashboardImport"]);
      if (/來源|出處|哪來|哪裡來|依據/.test(value)) return combine(["dashboardSources"]);
      if (/怎麼算|如何計算|公式/.test(value) && /毛利率|營益率|獲利率/.test(value)) return combine(["dashboardRates"]);
      return financeAnswer(value,parsePeriod(question),context,linkedDashboard);
    }
    if (calculatorSubject ||
        (previous.startsWith("calc") && /^(?:那|所以|請問|如果|假設|若)?(?:預設|成本|固定成本|變動成本|售價|銷量|利潤|獲利)/.test(value))) {
      const customConditions = /(?:調成|調整為|改成|改為|設定為|變成|提高到|降低到|如果|假設|若|以我的|自訂|目前輸入|現在輸入)/.test(value) ||
        /(?:固定成本|變動成本|售價|銷量)(?:是|為|等於|大約|約|設定)?(?:[0-9]+|[零一二三四五六七八九十百千萬兩]+)(?:元|塊|萬|件)?/.test(value);
      if (customConditions && !/預設條件是什麼|預設值是多少/.test(value)) {
        return {...combine(["calculator"]),answer:"這是自訂試算條件。請在線上損益試算輸入你的售價、單位變動成本、每月固定成本與銷量，即可看到正確的損益兩平件數及預估獲利；不能直接套用預設結果。"};
      }
      if (/預設|幾件|多少件|多少錢|多少元|獲利多少|一個月賺|每月賺|條件/.test(value) && !/怎麼算|公式|如果/.test(value)) return combine(["calcDefaults"]);
      if (/安全邊際|邊際貢獻/.test(value)) return combine(["calcMargin"]);
      if (/敏感度|變動10|變動百分之十/.test(value)) return combine(["calcSensitivity"]);
      return combine(["calculator"]);
    }
    if (/應徵|職涯|未來.*(?:方向|目標|工作|發展)|學習方向|求職|區域經理|區域營運經理|目標職位|下一份工作|想去哪工作/.test(value)) return combine(["careerTarget"]);
    if (/現在.*(?:工作|任職|上班)|目前.*(?:工作|任職|上班)|現職/.test(value)) return combine(["currentJob"]);
    if (/精選作品|專案有哪些|有哪些專案|專案有什麼|作品有哪些|作品有什麼|作品集有什麼|有哪些作品|(?:做了?|完成了?|製作了?|有)(?:哪些|哪幾個|什麼|甚麼)(?:專案作品|專案|作品)|三項作品|三個作品|四項作品|四個作品|網站.*(?:內容|功能|介紹|介紹什麼|主要是什麼)|作品集.*(?:做什麼|有什麼功能|有哪些功能|有哪些作品|有哪些專案)/.test(value) || /^(作品集|作品|網站|專案有哪些)$/.test(value)) return combine(["motivation"]);
    if (/^(?:請問)?(?:你|黃博詩)?(?:個人資料|個人資訊|關於我|居住區域|住哪裡|住在哪裡|在哪個地區)(?:呢|嗎)?$/.test(value)) return combine(["region"]);
    if (/使用者|訪客/.test(value) && /電話|信箱|地址/.test(value)) return {answer:"本站不提供訪客的私人資訊；小助手僅依作品集的公開內容回答。",links:[],topics:[]};
    if (/問卷|調查/.test(value) && /樣本|調查期間|受訪|多少人|幾人|幾份|對象/.test(value)) return combine(["survey"]);
    if (/為什麼|為何|原因/.test(value) && /市場|營業額|成長|放緩|大盤/.test(value)) return combine(["marketInterpretation"]);
    if (/市占率|市佔率|市占|市佔|品牌.*排名|品牌.*最好|哪家.*最好|哪間.*最好/.test(value) && (brandTopics.length || /藥妝|品牌|通路/.test(value))) return {...combine(["competition"]),answer:"研究只比較品牌公開商品與服務，沒有品牌市占率、營收或服務品質排名；不能據此判斷哪家最好。"};
    if (brandTopics.includes("satudora") && brandTopics.includes("yourchance") && /關係|同一|旗下|是不是|公司/.test(value) && !financialMeasure) return {...combine(["competition"]),answer:"札幌藥粧與佑全保健藥妝均為佑全藥品旗下通路品牌；本站把它們按服務定位分組，不當成兩家獨立企業。"};
    if (brandTopics.length && (/品牌|通路|競爭|會員|取貨|獨家|差異|比較|商品|藥師|研究/.test(value) ||
        brandTopics.some(key=>key!=="tomodsBrand") && !/工作|任職|經歷|店長/.test(value))) {
      if (brandTopics.length===1 && brandTopics[0]==="matsukiyo" && /競爭|比較|競品|其他品牌/.test(value)) return combine(["matsukiyoCompetition"]);
      return combine(brandTopics);
    }
    if (/營收|成本|耗損|營業目標/.test(value) && /店長|管理|門市|工作|經歷|能力|檢視/.test(value)) return combine(["revenueCost"]);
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
    if (/店長(?:當了|做了|擔任)?(?:多久|幾年|多少年)|(?:當|擔任)店長.*(?:多久|幾年|多少年)|店長任職.*(?:多久|幾年|多少年)/.test(value) && !companies.length) return {...combine(["tomods"]),answer:durations.tomods};
    // Give the specific, sourced section priority over a broad research or
    // employer mention. The dates refer to the two charts in the report.
    if ((/哪[一幾]?年|年份|資料期間|統計期間|資料年度|統計年度/.test(value) &&
        (/研究|資料|數據|統計|調查|圖表|營業額|商品結構/.test(value) || /47\.7|48\.2/.test(question))) &&
        !/學歷|教育|學校|入學|畢業/.test(value)) return combine(["researchYears"]);
    if (/松本清/.test(value) && /競爭|競品|品牌比較|和.*比|跟.*比/.test(value)) {
      return combine(["matsukiyoCompetition"]);
    }
    const yearValue = value.match(/20[0-9]{2}/)?.[0];
    const isRelatedYear = /^(?:那|所以|接著)?20[0-9]{2}(?:年)?(?:呢|嗎|的呢)?$/.test(value);
    if (yearValue && !/20[0-9]{2}.*20[0-9]{2}|來源|年份|資料期間|哪一年/.test(value)) {
      if (/網銷|網路銷售|網購占比|網購佔比|電商占比/.test(value) || (isRelatedYear && ["onlineSales","digital"].includes(previous))) {
        const shares={"2019":"4.0","2020":"5.6","2021":"7.5","2022":"7.3","2023":"7.2","2024":"7.3","2025":"7.5"};
        return {...combine(["onlineSales"]),answer:shares[yearValue]?`${yearValue} 年藥妝零售網路銷售占當年營業額 ${shares[yearValue]}%；這不是問卷選取率。`:"研究的七年網銷占比為 2019–2025 年，未提供你詢問的年度。"};
      }
      if (/商品結構|商品組成|商品占比|商品銷售結構/.test(value) || (isRelatedYear && previous==="productMix")) {
        const shares={"2019":["56.9","16.8"],"2024":["47.7","21.4"],"2025":["48.2","22.1"]};
        const row=shares[yearValue];
        return {...combine(["productMix"]),answer:yearValue==="2025"?knowledge.productMix.answer:row?`${yearValue} 年個人清潔、化粧保養占 ${row[0]}%，藥品及醫療用品占 ${row[1]}%；是產業商品營業額組成。`:"研究僅比較 2019、2024、2025 年兩大品類占比，未提供該年度；2026 年完整商品銷售結構尚未公布。"};
      }
      if (/營業額|市場規模|市場走勢|年增率/.test(value) || (industryFinance && /營收|收入|成長率/.test(value)) || (isRelatedYear && ["growthComparison","market","marketInterpretation"].includes(previous))) {
        const annual={"2021":["1,908","−1.6","4.1"],"2022":["2,019","5.8","8.3"],"2023":["2,068","2.4","6.2"],"2024":["2,132","3.1","2.6"],"2025":["2,160","1.3","−0.2"]};
        const row=annual[yearValue];
        const answer=yearValue==="2026"?"2026 年 1–11 月初步統計：藥妝營業額累計 2,049 億元、年增 4.2%，並非全年實績。":row?`${yearValue} 年藥妝營業額 ${row[0]} 億元，年增率 ${row[1]}%，整體零售年增率 ${row[2]}%。`:"研究提供 2021–2025 年全年及 2026 年 1–11 月初步統計，未提供該年度。";
        return {...combine(["growthComparison"]),answer};
      }
    }
    if (/研究結論|分析結論|研究發現|市場結論|研究結果|結論/.test(value)) return combine(["conclusion"]);
    if (/商品結構|商品組成|商品占比|商品銷售結構|化粧保養|化妝保養|藥品及醫療用品|醫材占比|環圖|圓環圖/.test(value) && !/品牌比較|品牌競爭/.test(value)) return combine(["productMix"]);
    if (/網銷|網路銷售|線上銷售|網購占比|網購佔比|電商占比|電商佔比|網購營業額|七年色階/.test(value)) return combine(["onlineSales"]);
    if (/業態分布|業態比較|藥局.*美[妝粧]店|美[妝粧]店.*藥局|北部占比|六都集中|藥局家數|美[妝粧]店家數|地區分布/.test(value)) return combine(["retailFormat"]);
    if ((industryFinance && /營收|營業額|收入|成長率|市場規模/.test(value)) || /市場規模|市場成長|市場大小|市場有多大|整體零售|零售成長|產業營業額|藥妝.*營業額|藥粧.*營業額|市場走勢|成長率差距/.test(value) || (/2019|2021|2024|2025|2026/.test(value) && /^(那|所以|接著)/.test(value) && ["growthComparison","market","marketInterpretation"].includes(previous))) return combine(["growthComparison"]);
    if (/購買管道|購買通路|購買渠道|哪裡買|消費者怎麼買|複選調查/.test(value)) return combine(["consumer"]);
    if (/四家品牌|四大品牌|主要通路|有哪些品牌|哪些藥妝|通路競爭版圖|業態與品牌|藥[妝粧](?:店|品牌|通路)?(?:有)?哪(?:些|幾)|藥妝店不只|哪些店家|品牌版圖|品牌有哪幾|通路有哪幾|專業連鎖藥局|醫療用品通路/.test(value)) return combine(["competition"]);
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
    const facet=knownFacets.find(([,re])=>re.test(value))?.[0];
    if (facet && !companies.length && !matched("roadmap") && !/研究|策略|改進|怎麼改善|怎麼衡量/.test(value)) {
      return combine([facet]);
    }
    if (companies.length && !/還有|以及|跟.*(?:聯絡|學校)|同時|分別/.test(value)) return combine(companies);
    if (matched("contact") && /寄信|郵件|信箱|email|mail/.test(value)) {
      return {...combine(["contact"]),answer:"在「關於我」的電子郵件區塊可開啟郵件或直接複製公開 Email。"};
    }
    if (short && !ranked.some(item=>item.key!==short && item.score>=4)) return combine([short]);
    if (!ranked.length) {
      if (previous && /^(那|可不可以|能不能|可以|請|接著)?再?(多|更|仔細|詳細|具體)?(說|講|介紹|聊|解釋|補充)(詳情|一點|一些|一下|一個|更多|詳細一點|看看)?(呢|嗎)?$/.test(value)) {
        const more={
          skills:"以人力調度為例，平日和假日會依客流調整班表。你想多了解排班還是帶訓？",
          experience:"藥妝偏門市管理，動物醫院偏櫃台和帶訓，服飾偏銷售與陳列。想先看哪一段？",
          tomods:"店長也會檢視營收和成本、主持門市例會。你想了解職責，還是任職時間？"
        }[previous];
        if(more) return {...combine([previous]),answer:more};
        return {...combine([previous]),answer:"你想深入了解剛剛的哪一部分？"};
      }
      if (/^管理(呢|方面|相關|經驗)?$/.test(value)) return {answer:"你想了解實際的門市管理經驗，還是這份藥妝市場研究？",links:[],topics:[]};
      if (previous && follow) return {answer:"你是在接著問上一題，還是想換個主題？",links:[],topics:[],keepContext:true};
      return {answer:"這題在作品集沒有明確對應的資料。可以問我工作經歷、市場研究、損益試算、財務分析、商務策略提案或聯絡方式。",links:[],topics:[]};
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

  const evidencePeriods={
    crossBorderBeauty:{years:[2026],months:[9],quarters:[3],label:"2026 年 9 月 @cosme 會員調查"},
    shoppingExperience:{years:[2026],months:[7],quarters:[3],label:"2026 年 7 月 CMRI 調查"},
    categoryInterest:{years:[2026],quarters:[3],label:"2026 年第三季 @cosme 瀏覽資料"},
    consumerDecisions:{years:[2026],months:[3],quarters:[1],label:"2026 年 3 月創市際問卷"},
    beautyUse:{years:[2026],months:[3],quarters:[1],label:"2026 年 3 月創市際問卷"},
    consumer:{years:[2026],months:[3],quarters:[1],label:"2026 年 3 月創市際問卷"},
    survey:{years:[2026],months:[3],quarters:[1],label:"2026 年 3 月創市際問卷"},
    retailFormat:{years:[2025],label:"2025 年營利事業家數統計"},
    ulta:{years:[2026],quarters:[3],label:"Ulta Beauty 截至 2026/10/31 的財年第三季財報"},
    beautyGlobal:{years:[2025,2026],label:"2025 年全球電商資料及 2026 年產業研究"},
    beautyImports:{years:[2023,2024],label:"2023 年及 2024 年 1–10 月進口統計"},
    fragranceTrend:{years:[2020,2025,2026],label:"2020、2025 全年及 2026 年前九月專賣業統計"}
  };
  function answerFor(question,context) {
    const period=parsePeriod(question),{raw,years,months,quarters}=period,value=normalize(question);
    const previous=context.topics.length===1?context.topics[0]:"";
    const workFinance=/^(?:那|所以|接著|請問|這家)?(?:營業額|營收|毛利率|淨利|營益率|獲利|收入|成本|營業成本|營業費用)(?:呢|嗎|是多少|多少)?$/.test(value);
    const explicitCompany=/台積電|2330|全家|5903|中華電|2412|佑全|6929|統一超|2912|松本清|tomods|三友|屈臣氏|康是美|寶雅|日藥本舖|札幌|大樹|丁丁|杏一|ulta|[0-9]{4}(?:股票|股價)/.test(value);
    const researchContext=["market","monthlyMarket","growthComparison","marketInterpretation","marketCagr"].includes(previous);
    const onlineContext=["onlineSales","digital"].includes(previous);
    const dataFollow=/^(?:那|所以|接著|請問)?(?:這個|這份|該|剛剛的)?(?:調查|問卷|資料|來源|樣本|受訪者|對象|時間|日期|期間|年份|多少人|幾人|幾份|來源是哪|數據哪來)/.test(value);
    const onlyPeriod=/^(?:那|所以|接著|請問|想看)?(?:20[0-9]{2}|民國1[0-9]{2}|今年|去年|前年)(?:年)?(?:[一二三四五六七八九十0-9]+月)?(?:呢|嗎|的呢)?$/.test(value);
    const monthFollow=/^(?:那|所以|接著|請問|想看)?(?:前)?(?:[一二三四五六七八九十0-9]+月|上半年|下半年)(?:呢|嗎|的呢|營業額|營收)?$/.test(value);
    if ((/匯入|上傳/.test(value) && /(?:自己|自家|我們|我的|本)的?公司|自有|內部資料|(?:我|你|使用者)?匯入的資料/.test(value)) ||
        (/^(?:請問|那)?(?:我|我們|自己|自家|本)的?公司/.test(value) && /營收|營業額|營業收入|毛利|營業利益|營益率|淨利|營業成本|營業費用|獲利/.test(value))) {
      return {...combine(["dashboardImport"]),answer:"請在企業財務分析頁使用匯入功能，依 CSV 範本整理自己的單季 CSV／Excel，再從裝置選取檔案。資料只在目前分頁處理，不會上傳或儲存；匯入後請直接閱讀看板的即時結果，小助手不會讀取你匯入的資料。"};
    }
    if (/^(?:請問)?營業(?:成本|費用)(?:怎麼算|如何計算|如何算|計算公式|公式)(?:呢|嗎)?$/.test(value)) {
      return {...combine(["dashboardSummary"]),answer:/營業成本/.test(value)?
        "依本站個別損益表，營業成本＝營業收入減營業毛利；請到財務分析查對原始財報及所選期間。":
        "依本站個別損益表，營業費用＝營業毛利減營業利益；請到財務分析查對原始財報及所選期間。"};
    }
    if (/下載|列印|匯出|儲存|存成/.test(value) && !/簡報|提案|履歷|簡歷/.test(value) &&
        (/市場研究|研究資料|研究頁(?:面)?|藥[妝粧](?:市場|研究)|產業研究/.test(value) ||
          (["research","sources","growthComparison","market","researchDownload"].includes(previous) && /^(?:那|所以|請問)?(?:可以|能|如何|怎麼)?(?:下載|列印|匯出|儲存|存成)/.test(value)))) {
      return {...combine(["sources"]),topics:["researchDownload"],answer:"市場研究沒有獨立的整頁 PDF 下載。要保存研究頁，可用瀏覽器的「列印」並選「儲存為 PDF」；個別原始報告可到「資料來源與限制」開啟來源連結。"};
    }
    if ((/提案|簡報|投影片|pitch/.test(value)||previous.startsWith("pitch")||/^(下載|列印|匯出)(pdf)?(?:呢|嗎)?$/.test(value))&&
        /下載|列印|匯出|pdf/.test(value)&&!/履歷|簡歷|試算|財務分析|市場研究/.test(value)){
      return {...combine(["pitch"]),answer:"策略提案頁右上方「列印 / 匯出 PDF」會開啟瀏覽器的列印介面，可選擇儲存為 PDF（六頁 A4 橫式），並保留圖表及引用；實際儲存方式依瀏覽器或裝置而異。"};
    }
    if(/^(?:那|所以|接著|請問)?(?:提案|行動|策略提案)?(?:kpi|指標)(?:呢|嗎|有哪些|是什麼)?$/.test(value)&&(previous.startsWith("pitch")||/提案/.test(value)))
      return {...combine(["pitchAction"]),answer:"提案目標：Q1 資料完整率至少 95%；Q2–Q3 試點單店營益率提升至少 0.20 個百分點、缺貨率不升；Q4 擴大方案 100% 通過門檻。皆為示範 KPI，不是佑全實績。"};
    if(previous.startsWith("dashboard")&&onlyPeriod&&years.length===1)
      return financeAnswer(value,period,context,true);
    if (employers.includes(previous)&&workFinance&&!explicitCompany) return {...combine([previous]),answer:"作品集未公開任職門市的實際營業額、成本或獲利數字，不能以產業統計代替個別門市績效。"};
    const beautyOnly=/美妝|化妝品|化粧品/.test(value)&&!/藥[妝粧]|藥品|醫療用品|475|全球|國際|跨境|保養品|進口|香氛|ulta|品牌|專櫃/.test(value);
    if(beautyOnly&&/網路銷售額|網銷|電商銷售額|電商營收|網購營業額|電商成長率/.test(value))
      return {...combine(["onlineSales"]),answer:"本站的網路銷售統計口徑是藥品、醫療用品及化粧品零售業（475），未提供單獨美妝電商的銷售額或成長率，不能將兩者等同。"};
    if(beautyOnly&&/營業額|營收|市場規模|cagr|年複合成長率/.test(value)&&!/使用率|購買管道|關注|實購|銷售指數|問卷/.test(value))
      return {...combine(["growthComparison"]),answer:"本站市場營業額主要採藥品、醫療用品及化粧品零售業（475），包含醫藥品類，並非單獨美妝市場規模；未收錄單獨美妝的同口徑營業額或推估。"};
    const overallOnly=/整體零售|全體零售/.test(value)&&!/藥[妝粧]|比較|差距|領先|跑贏/.test(value);
    if(overallOnly&&(months||quarters.length||period.multipleMonths)){
      if(years.length===1&&years[0]===2026&&months?.[0]===1&&months?.[1]===11)
        return {...combine(["growthComparison"]),answer:"經濟部 2026 年 1–11 月整體零售累計年增 4.8%，不同於藥妝零售同期的 4.2%。"};
      return {...combine(["growthComparison"]),answer:"研究列示整體零售全年成長率與 2026 年前十一月累計成長率，未收錄你詢問的整體零售單月、季度或其他累計期間；不能以藥妝零售年增率代替。"};
    }
    if(overallOnly&&years.length===1&&/年增率|成長率/.test(value)){
      const y=years[0],r=annualMarket[y];
      return {...combine(["growthComparison"]),answer:r?y+" 年整體零售營業額年增率 "+(r[2]<0?"−":"")+Math.abs(r[2]).toFixed(1)+"%。":y===2026?"2026 年 1–11 月整體零售累計年增 4.8%，並非全年。":"研究未收錄該年度的整體零售年增率。"};
    }
    const onlineAsk=/網銷|網路銷售|線上銷售|網購(?:營業額|成長率|年增率|銷售額|占比|佔比)|電商(?:占比|佔比|銷售額|年增率|成長率)/.test(value);
    if (!explicitCompany&&(onlineAsk||onlineContext&&onlyPeriod)&&!/跨境|全球|國際|美國|ulta/.test(value)) {
      if(years.length===1){
        const y=years[0],shares={2019:"4.0",2020:"5.6",2021:"7.5",2022:"7.3",2023:"7.2",2024:"7.3",2025:"7.5"};
        if(months||quarters.length)return {...combine(["onlineSales"]),answer:"本站引用的是全年藥妝零售網路銷售資料，沒有提供單月或單季網銷。"};
        if(/銷售額|營業額|年增|成長率|增長率/.test(value)&&!/占比|佔比/.test(value)){
          return {...combine(["onlineSales"]),answer:y===2025?"2025 年藥妝零售網路銷售額 162 億元、年增 4.9%，占當年營業額 7.5%。":"本站僅列出 2025 年網路銷售額與年增率、2019–2025 年各年網銷占比，沒有你詢問年度的網銷金額或年增率。"};
        }
        return {...combine(["onlineSales"]),answer:shares[y]?`${y} 年藥妝零售網路銷售占當年營業額 ${shares[y]}%；這不是問卷選取率。`:"研究的七年網銷占比為 2019–2025 年，未提供你詢問的年度。"};
      }
      if(years.length>1)return {...combine(["onlineSales"]),answer:"請指定一個年度，或在研究頁直接比較 2019–2025 年網銷占比。"};
      if(!years.length&&/年增|成長率|增長率/.test(value))return {...combine(["onlineSales"]),answer:"2025 年藥妝零售網路銷售額 162 億元、年增 4.9%，占營業額 7.5%。"};
    }
    const productAsk=/商品結構|商品組成|商品占比|商品銷售結構/.test(value);
    if(!explicitCompany&&(productAsk||previous==="productMix"&&onlyPeriod)&&years.length===1){
      const y=years[0],rows={2019:["56.9","16.8"],2024:["47.7","21.4"]};
      if(months||quarters.length)return {...combine(["productMix"]),answer:"商品銷售結構為年度調查，沒有提供單月或季度占比。"};
      if(y===2025)return combine(["productMix"]);
      if(rows[y])return {...combine(["productMix"]),answer:y+" 年個人清潔、化粧保養占 "+rows[y][0]+"%，藥品及醫療用品占 "+rows[y][1]+"%；是產業商品營業額組成。"};
      return {...combine(["productMix"]),answer:"研究僅比較 2019、2024、2025 年兩大品類占比，未提供該年度；2026 年完整商品銷售結構尚未公布。"};
    }
    if(!explicitCompany&&/整體零售.*營業額|整體零售.*營收/.test(value)&&!/藥[妝粧]|比較|年增率|成長率/.test(value))
      return {...combine(["growthComparison"]),answer:"本站圖表比較藥妝業營業額與整體零售年增率，未列整體零售營業額總值；可點入經濟部原表查看正確統計業別。"};
    const marketAsk=!explicitCompany&&!/保養品|彩妝|美妝實購|跨境|香氛|購買管道|使用率|商品結構|品牌市占|業態|進口|ulta|財報|固定成本|損益|全球|國際/.test(value)&&
      (/藥[妝粧]|整體零售|臺灣零售|台灣零售/.test(value)&&/市場|零售|營收|營業額|成長率|年增率/.test(value)||/市場(?:規模|營業額|成長率|營收)/.test(value)||researchContext&&(onlyPeriod||monthFollow||workFinance));
    if(!explicitCompany&&/cagr|年複合成長率|年複合增長率|複合年成長率/.test(value)&&!/財報|損益試算/.test(value)){
      if(years.length===2){
        const sorted=years.slice().sort((a,b)=>a-b),[from,to]=sorted;
        if(from===2024&&to===2026&&!months&&!quarters.length)return combine(["marketCagr"]);
        if(annualMarket[from]&&annualMarket[to]&&!months&&!quarters.length){
          const a=annualMarket[from][0],b=annualMarket[to][0],cagr=(Math.pow(b/a,1/(to-from))-1)*100;
          return {...combine(["marketCagr"]),answer:`${from}–${to} 年藥妝零售全年營業額由 ${fmtNum(a)} 億元至 ${fmtNum(b)} 億元，依經濟部原表四捨五入數值計算 CAGR 約 ${cagr.toFixed(2)}%。`};
        }
        return {...combine(["marketCagr"]),answer:"請指定研究已收錄的兩個完整年度（2021–2025），或 2024–2026 的全年推估；不可將部分月份當作全年實績。"};
      }
      if(years.length===1||months||quarters.length)return {...combine(["marketCagr"]),answer:"複合年成長率需要至少兩個明確的完整年度；請指定起始及結束年度。"};
    }
    if(marketAsk&&!/毛利率|營益率|淨利|獲利|市[占佔]率|占整體零售|佔整體零售|業別定義|產業背景/.test(value)){
      if(months||quarters.length||period.multipleMonths){
        // A bare November question refers to the latest explicitly reported
        // month, but a dated question must never be silently replaced.
        const p=!years.length&&!context.marketYear&&months?.[0]===11&&months?.[1]===11?{...period,years:[2026]}:period;
        return marketPeriodAnswer(p,context);
      }
      if(previous==="monthlyMarket"&&onlyPeriod&&context.marketMonthRange&&years.length===1&&!/全年/.test(value))
        return marketPeriodAnswer({...period,months:context.marketMonthRange},context);
      if(years.length===1&&!/為什麼|為何|原因|放緩|估計|預估|推估|cagr/.test(value)&&
          (onlyPeriod||/營收|營業額|市場規模|年增率|成長率|全年/.test(value))){
        const y=years[0],row=annualMarket[y];
        if(row)return {...combine(["growthComparison"]),marketYear:String(y),answer:y+" 年藥妝營業額 "+fmtNum(row[0])+" 億元，年增率 "+(row[1]<0?"−":"")+Math.abs(row[1]).toFixed(1)+"%，整體零售年增率 "+(row[2]<0?"−":"")+Math.abs(row[2]).toFixed(1)+"%。"};
        if(y===2026)return {...combine(["growthComparison"]),marketYear:"2026",answer:"2026 年 1–11 月初步統計：藥妝營業額累計 2,049 億元、年增 4.2%，並非全年實績。"};
        return {...combine(["growthComparison"]),answer:"研究提供 2021–2025 年全年及 2026 年 1–11 月初步統計，未提供該年度。"};
      }
      if(years.length===2){
        const [a,b]=years.slice().sort((x,y)=>x-y);
        if(annualMarket[a]&&annualMarket[b]){
          const x=annualMarket[a][0],y=annualMarket[b][0],change=(y/x-1)*100;
          return {...combine(["growthComparison"]),answer:`${a} 年藥妝零售營業額 ${fmtNum(x)} 億元，${b} 年 ${fmtNum(y)} 億元，兩年度累計${change<0?"下降":"增加"}約 ${Math.abs(change).toFixed(2)}%（非複合年增率）。`};
        }
        return {...combine(["growthComparison"]),answer:"本站目前提供 2021–2025 全年及 2026 年 1–11 月初步統計，不宜把不同完整程度的期間直接作年度比較。"};
      }
    }
    // A follow-up asking about a survey's sample/period/authority stays with
    // the already identified source, rather than selecting a generic survey.
    let result;
    if(evidencePeriods[previous]&&!explicitCompany&&(onlyPeriod||dataFollow)&&
      !/跨境|購物體驗|購買管道|商品結構|使用率|保養品|市場營業額|產業背景|其他調查/.test(value)) result=combine([previous]);
    else result=answerCore(question,context);
    const topic=result.topics?.length===1?result.topics[0]:"";
    const evidence=evidencePeriods[topic];
    if(evidence && !(topic==="beautyImports"&&years.some(y=>y>=2025)) && (years.some(y=>!evidence.years.includes(y))||
      months && !(topic==="beautyImports"&&years.length===1&&years[0]===2024&&months[0]===1&&months[1]===10||topic==="fragranceTrend"&&years.length===1&&years[0]===2026&&months[0]===1&&months[1]===9) && (!evidence.months||months[0]!==months[1]||!evidence.months.includes(months[0]))||
      quarters.length&&(!evidence.quarters||quarters.some(q=>!evidence.quarters.includes(q)))||period.multipleMonths))
      return {...result,answer:`本站這項資料的期間是 ${evidence.label}，未收錄你詢問的其他期間；不能以不同期別代替。`};
    if(topic==="industryBackground"&&years.some(y=>y!==2025)&&/占整體零售|佔整體零售|占比|比重/.test(value))
      return {...result,answer:"本站產業背景引用 2025 年業別營收占整體零售約 4.5%；未收錄其他年度的同口徑占比。"};
    if(topic==="beautyPurchases"&&years.length){
      const supported=years.every(y=>[2024,2025,2026].includes(y));
      if(!supported||quarters.length&&quarters.some(q=>q!==3)||months&&!(years.length===1&&years[0]===2026&&months[0]===9&&months[1]===11))return {...result,answer:"本站僅列 invosData 2024–2026 年第三季美妝保養銷售指數，以及 2026 年 9–11 月五項保養品合計銷售變化，未收錄所詢期別。"};
      if(years.length===1&&years[0]!==2026&&!months){const y=years[0],n={2024:100,2025:102,2026:100}[y];return {...result,answer:`invosData ${y} 年第三季美妝保養銷售指數約 ${n}（2024 Q3＝100）；公開摘要未完整揭露樣本與通路口徑，不代表全臺美妝營業額。`};}
    }
    if(["market","growthComparison","marketInterpretation"].includes(topic)&&years.length===1)result.marketYear=String(years[0]);
    return result;
  }

  function element(tag, className, textValue) {
    const node = document.createElement(tag);
    if (className) node.className = className;
    if (textValue != null) node.textContent = textValue;
    return node;
  }

  const pageKind = /trend|data-visualization/.test(currentPage) ? "trend" : /contact/.test(currentPage) ? "contact" : /pitch/.test(currentPage) ? "pitch" : /calculator/.test(currentPage) ? "calculator" : /dashboard/.test(currentPage) ? "dashboard" : "home";
  const menus = {
    home:["motivation","research","calculator","dashboard","pitch","introduction"],
    trend:["industryBackground","market","productTechnology","consumerDecisions","competition","international","conclusion","sources"],
    contact:["education","skills","experience","contact","motivation","introduction"],
    pitch:["pitch"],calculator:["calculator"],dashboard:["dashboard"]
  };
  const sectionDefs = {
    home:[["#top .lp-hero","profile","introduction","想了解個人背景嗎？"],["#research","research","motivation","想了解有哪些作品嗎？"]],
    trend:[["#background","background","industryBackground","想了解產業背景嗎？"],["#market","market","market","想了解市場趨勢嗎？"],["#products","products","productTechnology","想了解商品技術嗎？"],["#consumer","consumer","consumerDecisions","想了解消費者行為嗎？"],["#competition","competition","competition","想了解通路競爭嗎？"],["#international","international","international","想看看國際市場嗎？"],["#conclusion","conclusion","conclusion","想看研究結論嗎？"],["#sources","sources","sources","想查看研究來源嗎？"]],
    pitch:[[".slide:not([hidden])","presentation","pitch","想了解策略提案嗎？"]],
    calculator:[["#main","calculator","calculator","想了解損益試算嗎？"]],
    dashboard:[["#main","dashboard","dashboard","想了解企業財務分析嗎？"]],
    contact:[[".candidate-details-col","profile","introduction","想了解個人背景嗎？"],["#education","education","education","想了解教育背景嗎？"],["#competencies","competencies","skills","想了解管理能力嗎？"],["#career","career","experience","想了解工作經歷嗎？"],["#contact-methods","contact","contact","想找聯絡方式嗎？"]]
  };
  // Reminders deliberately use current, public portfolio topics only.
  // Each target corresponds to a verified knowledge-base answer and route.
  const GUIDE_DIRECTIONS = [
    ["introduction",["home:profile","contact:profile"],["想了解個人背景嗎？"]],
    ["motivation",["home:research"],["想了解有哪些作品嗎？"]],
    ["skills",["contact:competencies"],["想了解管理能力嗎？","想看看核心專長嗎？"]],
    ["experience",["contact:career"],["想了解工作經歷嗎？","想看看門市經驗嗎？"]],
    ["research",["home:research","trend:*"],["想看看市場研究嗎？"]],
    ["industryBackground",["trend:background"],["想了解產業背景嗎？"]],
    ["market",["trend:market"],["想了解市場趨勢嗎？"]],
    ["productMix",["trend:market"],["想看看商品銷售結構嗎？"]],
    ["productTechnology",["trend:products"],["想了解商品技術嗎？"]],
    ["international",["trend:international"],["想看看國際市場嗎？"]],
    ["competition",["trend:competition"],["想了解通路競爭嗎？","想看看通路定位嗎？"]],
    ["consumerDecisions",["trend:consumer"],["想了解消費者行為嗎？"]],
    ["conclusion",["trend:conclusion"],["想看看研究結論嗎？"]],
    ["sources",["trend:sources"],["想查看研究來源嗎？"]],
    ["calculator",["calculator:*"],["想試算門市損益嗎？"]],
    ["dashboard",["dashboard:*"],["想看看財務分析嗎？"]],
    ["pitch",["pitch:*"],["想看看商務策略提案嗎？"]],
    ["education",["contact:education"],["想了解教育背景嗎？"]],
    ["contact",["contact:contact"],["想了解聯絡方式嗎？"]]
  ];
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
    const headerIcon = element("span", "bs-ai-header-icon", "♥");
    headerIcon.setAttribute("aria-hidden", "true");
    const titleBlock = element("div", "bs-ai-title-block");
    titleBlock.append(
      element("strong", "bs-ai-title", "AI小助手"),
      element("span", "bs-ai-kicker", "AI PORTFOLIO GUIDE ／ 作品集導覽")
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
      // The approved A variant uses quiet, single-ink line icons, never emoji.
      // The text remains the button's only accessible name.
      const symbol = element("span", "bs-ai-chip-icon");
      symbol.setAttribute("aria-hidden", "true");
      const ns = "http://www.w3.org/2000/svg";
      const mark = document.createElementNS(ns, "svg");
      for (const [key, value] of Object.entries({
        viewBox:"0 0 24 24",fill:"none",stroke:"currentColor",
        "stroke-width":"1.55","stroke-linecap":"round","stroke-linejoin":"round",
        "aria-hidden":"true",focusable:"false"
      })) mark.setAttribute(key,value);
      const path = document.createElementNS(ns, "path");
      path.setAttribute("d",icon);
      mark.append(path);
      symbol.append(mark);
      button.append(symbol, element("span", "bs-ai-chip-text", question));
      button.addEventListener("click", () => submitQuestion(question, topic));
      shortcuts.append(button);
    }

    const messages = element("div", "bs-ai-messages");
    messages.id = "bs-ai-messages";
    messages.setAttribute("role", "log");
    messages.setAttribute("aria-label", "作品集導覽對話紀錄");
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
    const dock = element("div","bs-ai-dock");
    dock.setAttribute("role", "navigation");
    dock.setAttribute("aria-label", "作品集工具");
    dock.append(launcher, hint);
    root.append(panel, dock);
    const dockClearance = element("div", "bs-ai-dock-clearance");
    dockClearance.setAttribute("aria-hidden", "true");
    document.body.append(root, dockClearance);
    // Keep the original homepage route as a fallback when JavaScript is disabled.
    document.querySelector("a.home-action-pill--project")?.remove();

    // One frame clock for the assistant and its hint. A hidden bubble still shares the current
    // phase when it appears, and the actual button is not translated.
    const motionPreference = window.matchMedia("(prefers-reduced-motion: reduce)");
    const motionPeriod = 2700, motionHeight = 6;
    let motionFrame = null, lastMotionFrame = null, motionElapsed = 0;
    let motionHover = matchMedia("(hover: hover)").matches && dock.matches(":hover");
    function updateMotion() {
      const enabled = !motionPreference.matches;
      const paused = !enabled || document.hidden ||
        (panel.hidden && (motionHover || !!dock.querySelector(":focus-visible")));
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

    // Pin the shared hit targets at the bottom right on every viewport.
    // Scroll clearance keeps the last page controls reachable. Only the open
    // conversation may follow the visual viewport when the keyboard appears.
    let placementReady = false;
    function syncDockViewport() {
      const viewport = window.visualViewport;
      const visibleHeight = (!panel.hidden && viewport?.scale === 1) ? viewport.height : innerHeight;
      root.classList.toggle("bs-ai-compact-panel", visibleHeight <= 500 && (innerWidth > visibleHeight || visibleHeight <= 320));
      root.classList.toggle("bs-ai-very-short-panel", visibleHeight <= 320);
      if (panel.hidden || !viewport || viewport.scale !== 1) {
        root.style.removeProperty("--bs-dock-keyboard-height");
        root.style.removeProperty("--bs-dock-visible-height");
        return;
      }
      const inset = Math.max(0, innerHeight - viewport.height - viewport.offsetTop);
      root.style.setProperty("--bs-dock-keyboard-height", inset + "px");
      root.style.setProperty("--bs-dock-visible-height", viewport.height + "px");
    }
    document.documentElement.classList.add("bs-ai-dock-pinned");
    window.addEventListener("resize", syncDockViewport, {passive:true});
    window.visualViewport?.addEventListener("resize", syncDockViewport, {passive:true});
    window.visualViewport?.addEventListener("scroll", syncDockViewport, {passive:true});
    syncDockViewport();
    window.setTimeout(() => requestAnimationFrame(() => {
      placementReady = true;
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
    function excluded(direction) {
      const context = pageKind+":"+active.id;
      return direction[1].includes(context) || direction[1].includes(pageKind+":*") ||
        (currentPage==="data-visualization.html" && ["market","productMix","industryBackground","competition","consumerDecisions","conclusion","sources","research"].includes(direction[0]));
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
      const eligible = GUIDE_DIRECTIONS.filter(direction => !excluded(direction) && direction[0] !== state.lastTarget);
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
          GUIDE_DIRECTIONS.some(direction => direction[0] === state.lastTarget && excluded(direction))) {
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
        if (!response.keepContext) {
          conversation.topics = topics;
          conversation.financialYear = response.financialYear || null;
          conversation.pendingQuarter = response.pendingQuarter || null;
          conversation.financialQuarters = response.financialQuarters || null;
          conversation.marketYear = response.marketYear || null;
          conversation.marketMonthRange = response.marketMonthRange || null;
        }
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
