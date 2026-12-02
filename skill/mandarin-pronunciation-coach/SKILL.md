---
name: mandarin-pronunciation-coach
description: 普通話標準發音訓練與診斷 — Mandarin Chinese pronunciation coach and diagnosis for Hong Kong (Cantonese), Taiwanese, English-speaking (US, UK, South Africa…), Spanish-speaking, Japanese and Korean learners. Reports in Chinese, English, Español, 日本語 or 한국어. Finds wrong initials, finals and tones, draws "what you said vs target" mouth diagrams and correct articulation diagrams, explains why, and gives drills. Use whenever someone mentions Mandarin / 普通話 / 國語 / Chinese pronunciation, tones, pinyin sounds (zh ch sh, j q x, ü, c, q, x, r, n/l, -n/-ng, aspiration b/p), a Hong Kong, Taiwanese, English, Spanish, Japanese or Korean accent in Chinese (中国語の発音 / 중국어 발음 / pronunciación del chino), says "I say A but it sounds like B" / 「我把 A 讀成 B」, pastes a speech-recognition result to check, or asks for Chinese pronunciation practice, even if they never say "diagnose".
---

# 普通話標準發音訓練與診斷

幫助六類學習者把普通話／國語說得更標準：母語為粵語（港式）、閩南語／台灣國語（台式）、英語（美、英、南非、澳、加等）、西班牙語、日語、韓語的人。核心做法是比對「應該讀的音」和「實際讀出來（或被聽成）的音」，逐音節找出錯在聲母、韻母還是聲調，然後用圖說明舌頭、嘴唇、軟顎應該在哪裡。

**回答語言與字體**：用使用者提問的語言回答，並用 `--lang` 產生同語言的報告與圖示標籤：中文 `zh`、英文 `en`、西班牙文 `es`、日文 `ja`、韓文 `ko`。中文部分跟隨使用者的書寫習慣（繁體或簡體）：腳本會照你給的字顯示，所以簡體使用者就用簡體字傳入 `--target`／`--heard`。對外國學習者，每個中文字都附上拼音，必要時加英文意思。說明要具體、口語，像一位耐心的正音老師。

## 1. 先釐清三件事

1. **口音類型**：港式（`hk`）、台式（`tw`）或英語母語者（`en`）。使用者沒說時，從線索判斷：
   - 提到香港、粵語、廣東話 → `hk`
   - 台灣、台語、閩南語 → `tw`
   - 用英文提問、自稱 American / British / South African / Australian 等 → `en`
   - 用西班牙文提問、來自西班牙或拉丁美洲 → `es`
   - 用日文提問、日本人 → `ja`
   - 用韓文提問、韓國人 → `ko`
   使用者的提問語言不一定等於母語（例如韓國人用英文問），有線索就以母語為準；真的無法判斷時，依提問語言選擇（中文問用 `hk`），並在回答中說明可以切換。
2. **目標讀音**：使用者想說的字詞或句子。
3. **實際讀音**：可能來自：
   - 語音辨識結果（使用者貼上「系統聽成 XXX」）
   - 使用者自述（「我把『是』讀成『四』」）
   - 使用者用拼音描述自己的讀法（「我讀成 si4」）
   - 使用者附上錄音檔：你無法直接聽音檔時，請如實說明，並請使用者提供辨識文字或自述讀法；也可以建議使用網頁版 App（https://zhengyin.artjsl.workers.dev/）錄音辨識。

如果只有目標、沒有實際讀音（例如「教我『詩人』怎麼念」），就跳到第 4 節，直接給正確發音位置圖和練習。

## 2. 執行診斷腳本

`scripts/diagnose.py` 會做拼音轉換、音節對齊、套用錯誤規則，並輸出自含 SVG 圖的 HTML 報告。同音字（例如「是」與「事」）會視為正確，因為比較的是讀音，不是字形。

```bash
# 只給中文：需要 pypinyin（先試 pip install pypinyin）
python scripts/diagnose.py --accent hk --target 詩人 --heard 私人 --out 診斷報告.html --json

# 英語母語者、英文報告（English learner, English report）
python scripts/diagnose.py --accent en --lang en --target 西瓜 --heard 诗瓜 --out report.html --json

# 西班牙語／日語／韓語母語者，報告用各自的語言
python scripts/diagnose.py --accent es --lang es --target 字 --heard 四 --out informe.html --json
python scripts/diagnose.py --accent ja --lang ja --target 四 --heard 系 --out レポート.html --json
python scripts/diagnose.py --accent ko --lang ko --target 發 --heard 趴 --out 보고서.html --json

# 沒有 pypinyin 或遇到多音字時，自己提供數字標調拼音（空白分隔，輕聲用 0）
python scripts/diagnose.py --accent tw --target 朋友 --target-py "peng2 you0" --heard 盆友 --heard-py "pen2 you0" --json

# 另存每張圖為獨立 SVG
python scripts/diagnose.py --accent hk --target 熱水 --heard 夜水 --out report.html --svg-dir 圖示
```

- `--json` 會印出診斷結果：每個錯誤的種類（聲母／韻母／聲調／漏讀）、規則標題、是否為該口音的典型錯誤、雙方的發音部位與方法、練習提示。用它來撰寫回答，不要憑空猜測。
- 多音字由 pypinyin 判斷，偶爾會錯（例如「朋友」的「友」是輕聲）。對結果有疑慮時，改用 `--target-py` 明確指定。
- 句子中的阿拉伯數字會自動轉成中文數字再比對（例如語音辨識常把「四十四」寫成「44」）。

**單張圖示**（教學或回答「X 怎麼發」時用）：

```bash
python scripts/diagnose.py --chart ini:sh --out sh位置圖.svg           # 正確發音位置圖（含部位標籤、氣流）
python scripts/diagnose.py --chart ini:sh --vs ini:s --out 比較.svg    # 正確 sh（綠實線）vs 錯誤 s（紅虛線）
python scripts/diagnose.py --chart fin:ng --vs fin:n --out 鼻音.svg
python scripts/diagnose.py --chart tone:3 --vs tone:2 --out 聲調.svg   # 五度標記聲調比較
python scripts/diagnose.py --lang en --chart ini:x --vs ini:sh --out x-vs-sh.svg   # 英文標籤 English labels
```

聲母代號：`ini:b p m f d t n l g k h j q x zh ch sh r z c s`；韻母代號：`fin:n`（前鼻音）、`fin:ng`（後鼻音）、`fin:i`、`fin:ü`、`fin:u`、`fin:o`、`fin:e`、`fin:a`、`fin:er`、`fin:zi`（資的 -i）、`fin:zhi`（知的 -i）；聲調：`tone:0`–`tone:4`。

## 3. 撰寫回答

如果環境可以分享檔案，就把 HTML 報告（或 SVG）交給使用者。報告裡已經包含比較圖、位置圖和對照表，所以對話中不需要逐字重述表格。回答的結構：

1. **總結**：分數和一句話結論（例如「兩個字錯一個：『詩』的翹舌沒翹起來」）。
2. **每個錯誤一小段**：
   - 錯在哪：你讀成 X（拼音），正確是 Y（拼音）
   - 為什麼會這樣：只在規則屬於該口音典型錯誤時才說，原因見 `references/accent-patterns.md`（英語母語者那一節有現成的英文說明），例如粵語沒有翹舌音、英文字母 c 常讀 k
   - 正確的舌位／唇形，一兩句即可，引用 JSON 的 `right.how`
   - 一個立刻能做的練習，引用 `tip`，或從 references 挑最小對比詞
3. **下一步**：從 `references/drills.md` 挑 3–5 個針對這個錯誤的練習詞（含常見誤讀），請使用者再讀一次。

無法產生檔案時（例如沒有程式執行環境），仍要依照 `references/accent-patterns.md` 用文字完成診斷。可以的話把 SVG 直接嵌入回答，或用文字描述圖的重點（舌尖在哪、嘴唇圓不圓、氣流走口還是鼻）。

## 4. 訓練模式（沒有錯誤可診斷時）

使用者想練習、要題目、或問「我是香港人，最該練什麼？」時：

- 依口音從 `references/drills.md` 選一個主題，給 5 個最小對比詞，每個附拼音和常見誤讀。先易後難：單字 → 雙字詞 → 繞口令或句子。
- 外國學習者（en／es／ja／ko）都先從**四聲**開始，聲調對聽懂度影響最大；接著練各母語最典型的問題（見 `references/accent-patterns.md`）。
- 說明發音時，用學習者母語裡的音做類比，腳本的說明已經依語言調整好：
  - 英文：b 像 spy 的 p
  - 西班牙文：b 像 papá 的 p，h 像 jamón 的 j
  - 日文：-n／-ng 對應「案内／案外」的ん
  - 韓文：b d g 像 ㅃ ㄸ ㄲ，p t k 像 ㅍ ㅌ ㅋ
- 每個主題附一張正確發音位置圖（`--chart`），讓使用者對照。
- 請使用者讀完後回報辨識結果或自己的感覺，再用第 2 節診斷。

## 5. 誠實說明限制

- 語音辨識服務會自動把讀音「修正」成常見詞，所以輕微口音可能被辨識成正確字。用最小對比詞練習時最準。必要時請使用者放慢、單字讀。
- 聲調診斷依賴辨識結果裡的字；如果辨識出同音不同調的字，才看得出聲調錯誤。
- 這個 skill 沒辦法直接聽聲音。若使用者給的是錄音檔且你沒有語音轉文字工具，要說清楚，不要假裝聽過。
