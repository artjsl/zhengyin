# 港式、台式與外國學習者（英、西、日、韓語母語）的普通話常見發音問題

說明每種錯誤「為什麼會發生」，用來寫診斷回答的原因段落。規則 ID 對應 `scripts/diagnose.py` 的 `rule_id`。

## 目錄
- 港式（粵語母語）
- 台式（閩南語／台灣國語影響）
- 英語母語者 English speakers（美、英、南非、澳、加等）
- 西班牙語母語者 Hispanohablantes
- 日語母語者 日本語話者
- 韓語母語者 한국어 화자
- 兩地共通
- 聲調補充

---

## 港式（粵語母語）

| 規則 ID | 錯誤 | 例子 | 原因 |
|---|---|---|---|
| retro2flat | zh ch sh → z c s | 是 shì → 四 sì；詩人 → 私人 | 粵語沒有翹舌音，舌尖習慣放在齒背 |
| n2l / l2n | n、l 不分 | 你 nǐ → lǐ；男 nán → 藍 lán | 香港「懶音」普遍，n 常讀成 l |
| n2ng / ng2n | 前後鼻音互混 | 人民 → 人名；開飯 → 開放 | 粵語鼻音韻尾分布和普通話不同（粵語另有 -m），對應不上 |
| u2i | ü → i | 去 qù → 氣 qì；名譽 → 名義 | 粵語的圓唇前元音在不同字裡出現，學普通話時容易忘記圓唇 |
| r2y | r → y（零聲母） | 熱 rè → 夜 yè；肉 ròu → 又 yòu；人 → 銀 | 普通話讀 r 的字，粵語多讀 j（類似 y） |
| hu2f | h(u) → f | 花 huā → 發 fā；歡 → 翻 | 粵語「花、歡、火」等字讀 f 聲母 |

其他港式特徵（腳本不一定能從辨識結果看出來，可在回答中補充）：
- **輕聲、兒化**少用，每個字都讀得一樣重。
- **第一聲**常偏低、不夠高平。
- 把粵語的入聲短促感帶進普通話，字尾突然收住。

## 台式（閩南語／台灣國語影響）

| 規則 ID | 錯誤 | 例子 | 原因 |
|---|---|---|---|
| retro2flat | zh ch sh → z c s | 吃飯 → 次飯；老師 → 老斯 | 閩南語沒有翹舌音，台灣國語日常也常不捲舌 |
| flat2retro | z c s → zh ch sh（矯枉過正） | 資源 → 支援；早到 → 找到 | 刻意練捲舌後連平舌音也捲 |
| ng2n | -ing → -in、-eng → -en | 鯨魚 → 金魚；朋友 → 盆友；風 fēng → fēn | 台灣國語後鼻音弱化最常見 |
| f2h | f → h(u) | 飛機 → 灰機；發 → 花；風 → 烘 | 閩南語沒有 f，常以 h 代替 |
| r2l | r → l | 熱 rè → 樂 lè；入口 → 路口 | 閩南語沒有捲舌 r，以 l 或 z 代替 |
| n2l | n → l | 男女 → 藍女 | 部分地區受閩南語影響 |

其他台式特徵：
- **輕聲少用**：「東西」「朋友」「衣服」的第二字讀成完整聲調。
- **兒化幾乎不用**：這不一定算錯，台灣標準國語本來就少用兒化。提醒使用者依需要（考試、對大陸聽眾）選擇。
- **uo → o**：「我 wǒ」讀得像「ǒ」。
- **第三聲只讀半上**（21），不上揚。在台灣國語中可接受，但單字或句尾要讀完整 214 才標準。

## 英語母語者 English speakers

適用於美國、英國、南非、澳洲、加拿大等以英語為母語的學習者。英語母語者最大的困難是**聲調**，其次是**送氣**和**拼音字母的英文讀法**。用英文回答時，可直接使用 Explanation 欄。

| 規則 ID | 錯誤 | 例子 | 原因（中文） | Explanation (English) |
|---|---|---|---|---|
| （聲調） | 聲調錯誤 | 麻 má → 馬 mǎ；媽 → 罵 | 英文用音高表達情緒和語氣，不區分字義；句尾上揚、強調時重讀都會蓋掉原本的聲調 | English uses pitch for emotion and intonation, not word meaning. Rising question intonation or stress overrides the lexical tone. |
| asp | 送氣／不送氣混淆 | 爸 bà → 怕 pà；肚 → 兔 | 英文的 b/p 是清濁對立，中文是送氣對立；英語母語者常把 b 讀成濁音或把 p 讀太弱 | English contrasts voiced vs voiceless (b/p); Mandarin contrasts unaspirated vs aspirated. Mandarin b is like the p in “spy”, p like the p in “pie”. |
| palatal2retro | j q x → zh ch sh | 西 xī → 詩 shī；雞 → 知 | 英文沒有舌面前音，直覺套用英文 j / ch / sh | English has no alveolo-palatal sounds, so learners substitute English j / ch / sh. Keep the tongue tip down behind the lower teeth. |
| retro2palatal | zh ch sh → j q x | 知 → 雞 | 舌尖沒有翹起 | The tongue tip is not curled up and back. |
| c2k | c 讀成 k | 草 cǎo → 考 kǎo | 英文字母 c 常讀 k | The letter c is usually k in English; in pinyin it is “ts”. |
| c2s | c 讀成 s | 次 cì → 四 sì | 英文 c 在 i、e 前讀 s | In English c before i/e sounds like s; pinyin c is still “ts”. |
| q2k | q 讀成 k | 七 qī → kī | 英文 q 讀 k（queen） | English q sounds like k (queen); pinyin q is a ch-like sound. |
| x2s | x 讀成 s（或 ks、z） | 西 xī → 思 sī | 英文 x 讀 ks 或 z | English x is “ks” or “z”; pinyin x is between s and sh with the tongue tip down. |
| z2zh | z 讀成英文 j | 字 zì | 英文 z 是濁音 | English z is voiced; pinyin z is “dz” as in “beds”. |
| h2zero | h 太弱 | 好 hǎo → 襖 ǎo | 英文 h 只是氣音，中文 h 是舌根摩擦 | English h is just breath; Mandarin h has friction at the back of the mouth (like Scottish “loch”). |
| u2u | ü 讀成 u | 綠 lǜ → 路 lù；女 → 怒 | 英文沒有 ü；拼音 ju qu xu yu 裡省略了兩點 | English has no ü, and pinyin drops the dots in ju, qu, xu, yu, so learners read them as “oo”. |
| r2l | r 讀成 l（或英文捲舌 r） | 熱 rè → 樂 lè | 英文 r 會圓唇，被聽成 l 或 w | English r is rounded and can be heard as l or w; Mandarin r is unrounded with the tongue tip curled. |
| ng2n | -ng 讀成 -n | 京 → 金 | 鼻音韻尾不清楚 | The back nasal is weak. |

其他英語母語者特徵（腳本不一定看得出來，可在回答中補充）：
- **e** 讀成英文 bed 的 e（應為後半高不圓唇元音，近似 “uh”）。
- **-i** 在 zi ci si / zhi chi shi ri 後讀成 “ee”（應延續舌尖位置）。
- **-ian** 讀成 “ee-an”（應接近 “yen”）；**-ui** 讀成 “wee”（應為 uei）。
- **第三聲**讀得太完整、太長；句中第三聲通常只讀低降的「半上」。
- 把每個字讀得一樣重，缺少輕聲（謝謝 xièxie、朋友 péngyou）。

## 西班牙語母語者 Hispanohablantes

西班牙語沒有聲調、沒有送氣音，也沒有 sh、zh、ü；拼音字母又常被照西班牙文規則讀。

| 規則 ID | 錯誤 | 例子 | 原因 |
|---|---|---|---|
| （聲調） | 聲調錯誤 | 麻 → 馬 | 西語用語調表達疑問；重音會讓音節變長變高，蓋掉聲調 |
| asp | 送氣不足 | 怕 pà → 爸 bà | 西語的 p t k 不送氣，正好等於中文的 b d g；中文 p t k 要加強氣流 |
| retro2flat / x2s | sh、x 讀成 s | 詩、西 → 思 | 西語只有 s（拉丁美洲 z、c 也讀 s） |
| z2s | z 讀成 s | 字 → 四 | 拉丁美洲西語 z 讀 s |
| c2s / c2k | c 讀成 s 或 k | 次 → 四；草 → 考 | 西語 c 在 e、i 前讀 s／θ，在 a、o、u 前讀 k |
| q2k | q 讀成 k | 七 | 西語 qu 讀 k（queso） |
| r2l | r 讀成彈舌 r，被聽成 l | 熱 → 樂 | 西語 r 是彈舌或顫音 |
| u2u | ü 讀成 u | 綠 → 路 | 西語沒有 ü |
| ng2n | -ng 讀成 -n | 京 → 金 | 西語詞尾只有 n |

**優勢**：西語 j（jamón）≈ 中文 h；西語 ch ≈ 接近 q／ch；西語 p t k ≈ 中文 b d g（說明時直接用這些類比）。

## 日語母語者 日本語話者

| 規則 ID | 錯誤 | 例子 | 原因 |
|---|---|---|---|
| （聲調） | 聲調錯誤，尤其二、三聲 | 麻 → 馬 | 日語只有高低兩種音高，而且落在整個詞上 |
| retro2palatal | zh ch sh 讀成 j q x | 知 → 雞；是 → 戲 | 日語「ジ・チ・シ」是舌面音，沒有捲舌音 |
| flat2palatal | i 前的 z c s 讀成 j q x | 四 → 系；字 → 記 | 日語「シ」「ジ」「チ」會把 si、zi 變成舌面音 |
| n2ng / ng2n | 前後鼻音不分 | 人民 ↔ 人名 | 日語「ん」隨後音變化，不區分 -n／-ng；可用「案内（-n）／案外（-ng）」說明 |
| r2l / l2r | r、l 混淆 | 熱 → 樂；路 → 入 | 日語只有一個彈舌的ラ行音 |
| f2h / hu2f | f、h(u) 混淆 | 飛 → 灰；花 → 發 | 日語「フ」是雙唇擦音，介於 f 和 hu 之間 |
| asp | 送氣不足 | 怕 → 爸 | 日語清濁對立，不靠送氣 |
| u2u / u2i | ü 讀成 u 或 i | 綠 → 路 | 日語沒有 ü，常用「ユ」代替 |

其他：e 讀成「エ」；u 讀成不圓唇的「ウ」；長音、促音的習慣讓字長短不一。

## 韓語母語者 한국어 화자

| 規則 ID | 錯誤 | 例子 | 原因 |
|---|---|---|---|
| （聲調） | 聲調錯誤 | 麻 → 馬 | 首爾韓語沒有聲調；句尾習慣上揚 |
| f2p | f 讀成 p | 發 → 趴；咖啡 | 韓語沒有 f，外來語用 ㅍ 代替 |
| r2l / l2r | r、l 混淆 | 熱 → 樂；路 → 入 | 韓語 ㄹ 一個音位兼 r／l |
| retro2palatal / retro2flat | zh ch sh 讀成 j q x 或 z c s | 知 → 雞；是 → 四 | 韓語 ㅈ ㅊ ㅅ 沒有捲舌 |
| flat2palatal | i 前的 z c s 讀成 j q x | 字 → 記；四 → 系 | 韓語「시」「지」會顎化 |
| asp | 送氣混淆 | 爸 ↔ 怕 | 韓語有平音、緊音、送氣音三分；中文 b d g ≈ ㅃ ㄸ ㄲ，p t k ≈ ㅍ ㅌ ㅋ |
| u2i | ü 讀成 i | 女 → 你 | 韓語「위」是滑音，常變成 i |

**優勢**：韓語有 -n（ㄴ）和 -ng（ㅇ）韻尾，前後鼻音通常沒問題。

## 兩地共通

- **撮口音 ü**：兩地都可能讀成 i，嘴唇沒有圓起來（u2i）。
- **zh ch sh 和 j q x 混淆**：偶爾把「知」讀成「基」，屬於舌位不穩定，從舌尖翹起（zh）和舌面貼硬顎（j）的差別說明。

## 聲調補充

五度標記：第一聲 55、第二聲 35、第三聲 214、第四聲 51、輕聲短而輕。

- **三聲變調**：兩個第三聲相連，前一個變第二聲（你好 ní hǎo）。
- **「一」「不」變調**：在第四聲前讀第二聲（一個 yí gè、不是 bú shì）。
- 港式常見：一、四聲不分高低；台式常見：二、三聲混淆。
