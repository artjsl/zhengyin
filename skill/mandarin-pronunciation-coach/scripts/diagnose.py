#!/usr/bin/env python3
"""普通話標準發音訓練與診斷：比對「目標讀音」與「實際聽到的讀音」，產生診斷報告與圖示。

用法（三選一提供讀音）：
  # 1. 只給中文（需要 pypinyin：pip install pypinyin）
  python diagnose.py --accent hk --target 詩人 --heard 私人 --out report.html

  # 2. 中文 + 拼音（不需要 pypinyin；拼音用數字標調，空白分隔，輕聲用 0 或 5）
  python diagnose.py --accent tw --target 飛機 --target-py "fei1 ji1" --heard 灰機 --heard-py "hui1 ji1"

  # 3. 只給拼音
  python diagnose.py --target-py "shi4 si4" --heard-py "si4 si4"

口音 --accent：hk＝港式（粵語）、tw＝台式、en＝英語母語者（美、英、南非、澳等）、
              es＝西班牙語母語者、ja＝日語母語者、ko＝韓語母語者
語言 --lang：zh＝中文報告（預設）、en English、es Español、ja 日本語、ko 한국어

輸出：
  --out report.html   自含 SVG 圖示的 HTML 診斷報告（預設 report.html）
  --svg-dir DIR       另外把每張圖存成獨立 .svg 檔（可選）
  --json              在標準輸出印出 JSON 診斷結果（給 Claude 讀取、撰寫說明用）
  --chart KEY         只畫單張部位圖，KEY 例如 ini:sh、fin:ng、tone:3；可加 --vs ini:s 畫比較圖
"""
import argparse, html, json, os, re, sys, unicodedata

# ---------------------------------------------------------------- 語言 Language
LANG = "zh"
_EN = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "i18n_en.json"), encoding="utf-8"))
# skill 報告專用、網頁 App 沒有的字串
_EXTRA = {
    "es": {"Tip: ": "Consejo: ", "Mandarin Pronunciation Report": "Informe de pronunciación del mandarín",
           "Mandarin Pronunciation Training & Diagnosis": "Entrenamiento y diagnóstico de pronunciación del mandarín",
           "Accent profile: {a} speakers · Red dashed = what you said, green solid = target": "Perfil: hablantes de {a} · Rojo discontinuo = lo que dijiste, verde continuo = lo correcto",
           "Target: ": "Objetivo: ", "✓ Every syllable is correct. Well done!": "✓ Todas las sílabas son correctas. ¡Muy bien!",
           "Score {s}; {n} error(s); report: {r}": "Puntuación {s}; {n} error(es); informe: {r}"},
    "ja": {"Tip: ": "アドバイス：", "Mandarin Pronunciation Report": "中国語発音診断レポート",
           "Mandarin Pronunciation Training & Diagnosis": "中国語（普通話）発音トレーニングと診断",
           "Accent profile: {a} speakers · Red dashed = what you said, green solid = target": "母語：{a} · 赤の破線＝あなたの発音、緑の実線＝正しい発音",
           "Target: ": "目標：", "✓ Every syllable is correct. Well done!": "✓ すべての音節が正しく発音できています。よくできました！",
           "Score {s}; {n} error(s); report: {r}": "得点 {s}、誤り {n} 件、レポート：{r}"},
    "ko": {"Tip: ": "조언: ", "Mandarin Pronunciation Report": "중국어 발음 진단 보고서",
           "Mandarin Pronunciation Training & Diagnosis": "중국어(보통화) 발음 훈련과 진단",
           "Accent profile: {a} speakers · Red dashed = what you said, green solid = target": "모국어: {a} · 빨간 점선 = 내 발음, 초록 실선 = 올바른 발음",
           "Target: ": "목표: ", "✓ Every syllable is correct. Well done!": "✓ 모든 음절이 정확합니다. 잘했어요!",
           "Score {s}; {n} error(s); report: {r}": "점수 {s}, 오류 {n}개, 보고서: {r}"},
}


def tx(en):
    if LANG in ("zh", "en") or en is None:
        return en
    return _EXTRA.get(LANG, {}).get(en) or _EN["I18N"].get(LANG, {}).get(en) or en


L = lambda zh, en: zh if LANG == "zh" else tx(en)
LF = lambda zh, en, **v: re.sub(r"\{(\w+)\}", lambda m: str(v.get(m.group(1), m.group(0))), L(zh, en))
tr = lambda o, k: (o.get(k) if LANG == "zh" else tx(o.get(k + "_en") if o.get(k + "_en") is not None else o.get(k)))

# ---------------------------------------------------------------- 拼音工具
INI = ["zh", "ch", "sh", "b", "p", "m", "f", "d", "t", "n", "l", "g", "k", "h", "j", "q", "x", "r", "z", "c", "s", "y", "w"]
HAN = re.compile(r"[㐀-鿿豈-﫿]")


def split(py):
    py = py.lower().replace("v", "ü").replace("u:", "ü")
    ini = next((i for i in INI if py.startswith(i)), "")
    rest = py[len(ini):]
    if ini == "y":
        ini = ""
        if rest.startswith("u"):
            rest = "ü" + rest[1:]
        elif not rest.startswith("i"):
            rest = "i" + rest
    elif ini == "w":
        ini = ""
        rest = "u" if rest == "u" else "u" + rest
    if ini in ("j", "q", "x") and rest.startswith("u"):
        rest = "ü" + rest[1:]
    rest = {"ui": "uei", "iu": "iou", "un": "uen"}.get(rest, rest)
    return ini, rest


def parse_py_token(tok):
    tok = tok.strip().lower()
    # 支援聲調符號拼音
    marks = {"ā": "a1", "á": "a2", "ǎ": "a3", "à": "a4", "ē": "e1", "é": "e2", "ě": "e3", "è": "e4",
             "ī": "i1", "í": "i2", "ǐ": "i3", "ì": "i4", "ō": "o1", "ó": "o2", "ǒ": "o3", "ò": "o4",
             "ū": "u1", "ú": "u2", "ǔ": "u3", "ù": "u4", "ǖ": "ü1", "ǘ": "ü2", "ǚ": "ü3", "ǜ": "ü4"}
    tone = 0
    out = ""
    for ch in tok:
        if ch in marks:
            out += marks[ch][0]
            tone = int(marks[ch][1])
        else:
            out += ch
    m = re.match(r"^([a-zü:v]+)([0-5])?$", out)
    if not m:
        return None
    base = m.group(1)
    if m.group(2):
        tone = int(m.group(2))
    if tone == 5:
        tone = 0
    return base.replace("v", "ü").replace("u:", "ü"), tone


DIG = "零一二三四五六七八九"


def num_zh(n):
    n = int(n)
    if n < 10:
        return DIG[n]
    if n >= 10000:
        return "".join(DIG[int(d)] for d in str(n))
    units = ["", "十", "百", "千"]
    s = str(n); out = ""; zero = False
    for i, d in enumerate(s):
        d = int(d); p = len(s) - 1 - i
        if d == 0:
            zero = True; continue
        if zero and out:
            out += "零"
        zero = False
        out += ("" if (d == 1 and p == 1 and i == 0) else DIG[d]) + units[p]
    return out


def syllables(text=None, py=None):
    """回傳 [{ch, py, ini, fin, tone}]。"""
    chars = []
    if text:
        text = re.sub(r"\d+", lambda m: num_zh(m.group(0)), text)
        chars = HAN.findall(text)
    pys = []
    if py:
        for t in re.split(r"[\s,，。、'’\-]+", py.strip()):
            if not t:
                continue
            r = parse_py_token(t)
            if r:
                pys.append(r)
    elif chars:
        try:
            from pypinyin import pinyin, Style
        except ImportError:
            sys.exit("需要拼音：請安裝 pypinyin（pip install pypinyin），或用 --target-py / --heard-py 直接提供數字標調拼音。")
        raw = pinyin("".join(chars), style=Style.TONE3, neutral_tone_with_five=True, errors="ignore")
        for r in raw:
            pys.append(parse_py_token(r[0]) or ("", 0))
    n = max(len(chars), len(pys))
    out = []
    for i in range(n):
        base, tone = pys[i] if i < len(pys) else ("", 0)
        ini, fin = split(base) if base else ("", "")
        out.append({"ch": chars[i] if i < len(chars) else base, "py": base, "ini": ini, "fin": fin, "tone": tone})
    return out


def mark(py, tone):
    if not tone or tone > 4:
        return py
    M = {"a": "āáǎà", "e": "ēéěè", "i": "īíǐì", "o": "ōóǒò", "u": "ūúǔù", "ü": "ǖǘǚǜ"}
    idx = py.find("a")
    if idx < 0: idx = py.find("e")
    if idx < 0 and "ou" in py: idx = py.find("o")
    if idx < 0:
        for i in range(len(py) - 1, -1, -1):
            if py[i] in "iouü":
                idx = i; break
    if idx < 0:
        return py
    return py[:idx] + M[py[idx]][tone - 1] + py[idx + 1:]


pm = lambda s: mark(s["py"], s["tone"])
TONE_NAME_ZH = ["輕聲", "第一聲（陰平）", "第二聲（陽平）", "第三聲（上聲）", "第四聲（去聲）"]
TONE_NAME_EN = ["neutral tone", "1st tone (high level)", "2nd tone (rising)", "3rd tone (dipping)", "4th tone (falling)"]
tone_name = lambda t: L(TONE_NAME_ZH[t], TONE_NAME_EN[t])
TONE_CHAO = ["輕", "55", "35", "214", "51"]
tone_chao = lambda t: L("輕", "short") if t == 0 else TONE_CHAO[t]

# ---------------------------------------------------------------- 發音部位資料
TONGUE = {
    "rest": [[61, 113], [86, 103], [125, 96], [163, 112]],
    "dental": [[55, 103], [70, 97], [118, 98], [163, 113]],
    "alveolar": [[61, 90], [78, 93], [120, 98], [163, 113]],
    "retro": [[63, 114], [73, 83], [87, 90], [126, 99], [163, 114]],
    "retroGap": [[63, 114], [72, 88], [86, 94], [126, 100], [163, 114]],
    "palatal": [[56, 115], [70, 95], [93, 81], [140, 100], [166, 114]],
    "velar": [[60, 117], [88, 108], [128, 96], [155, 86], [171, 108]],
    "velarGap": [[60, 117], [88, 109], [128, 99], [154, 90], [171, 108]],
    "vI": [[56, 115], [72, 98], [96, 86], [140, 102], [166, 114]],
    "vU": [[60, 118], [88, 112], [130, 100], [152, 91], [170, 110]],
    "vO": [[60, 118], [88, 114], [128, 105], [150, 97], [168, 112]],
    "vA": [[60, 118], [86, 117], [125, 113], [165, 125]],
    "vER": [[64, 114], [76, 92], [90, 96], [126, 100], [163, 114]],
    "iD": [[56, 105], [72, 99], [118, 99], [163, 113]],
    "iR": [[63, 114], [74, 88], [88, 94], [126, 100], [163, 114]],
}


def A(t, lips, vel, c, place, manner, how, flow=None):
    return {"t": t, "lips": lips, "vel": vel, "c": c, "place": place, "manner": manner, "how": how, "flow": flow}


ART = {
    "b": A("rest", "closed", "up", [36, 102], "雙唇", "不送氣塞音", "雙唇緊閉，然後輕輕彈開，氣流不要噴出。"),
    "p": A("rest", "closed", "up", [36, 102], "雙唇", "送氣塞音", "雙唇緊閉，彈開時噴出一股強氣流。"),
    "m": A("rest", "closed", "down", [36, 102], "雙唇", "鼻音", "雙唇閉合，軟顎下垂，氣流從鼻腔出來。", "nasal"),
    "f": A("rest", "labio", "up", [51, 104], "唇齒（上齒＋下唇）", "擦音", "上齒輕輕碰下唇內側，氣流從縫中擦出；嘴唇不要收圓，舌頭不用出力。"),
    "d": A("alveolar", "neutral", "up", [62, 87], "舌尖＋上齒齦", "不送氣塞音", "舌尖抵住上齒齦，然後彈開，不送氣。"),
    "t": A("alveolar", "neutral", "up", [62, 87], "舌尖＋上齒齦", "送氣塞音", "舌尖抵住上齒齦，彈開時送出強氣流。"),
    "n": A("alveolar", "neutral", "down", [62, 87], "舌尖＋上齒齦", "鼻音", "舌尖抵住上齒齦，軟顎下垂，讓氣流從鼻腔出來，鼻子會有震動感。", "nasal"),
    "l": A("alveolar", "neutral", "up", [62, 87], "舌尖＋上齒齦", "邊音", "舌尖抵住上齒齦，軟顎上升擋住鼻腔，氣流從舌頭兩側流出。", "lateral"),
    "g": A("velar", "neutral", "up", [160, 85], "舌根＋軟顎", "不送氣塞音", "舌根抬起抵住軟顎，然後彈開，不送氣。"),
    "k": A("velar", "neutral", "up", [160, 85], "舌根＋軟顎", "送氣塞音", "舌根抵住軟顎，彈開時送出強氣流。"),
    "h": A("velarGap", "neutral", "up", [160, 88], "舌根＋軟顎", "擦音", "舌根靠近軟顎，留一條窄縫讓氣流擦出；上齒不要碰下唇。"),
    "j": A("palatal", "spread", "up", [92, 79], "舌面前部＋硬顎", "不送氣塞擦音", "舌尖抵住下齒背，舌面前部貼住硬顎，嘴角向兩旁展開。"),
    "q": A("palatal", "spread", "up", [92, 79], "舌面前部＋硬顎", "送氣塞擦音", "舌尖抵住下齒背，舌面前部貼住硬顎，送出強氣流。"),
    "x": A("palatal", "spread", "up", [92, 79], "舌面前部＋硬顎", "擦音", "舌面前部接近硬顎，氣流從縫中擦出，舌尖在下齒背後面。"),
    "zh": A("retro", "neutral", "up", [74, 80], "舌尖翹起＋硬顎前部", "不送氣塞擦音", "舌尖向上翹起，抵住齒齦後方的硬顎前部，再稍微放開，不送氣。"),
    "ch": A("retro", "neutral", "up", [74, 80], "舌尖翹起＋硬顎前部", "送氣塞擦音", "舌尖翹起抵住硬顎前部，放開時送出強氣流。"),
    "sh": A("retroGap", "neutral", "up", [73, 85], "舌尖翹起＋硬顎前部", "擦音", "舌尖翹起，接近（不碰到）硬顎前部，氣流從縫中擦出。"),
    "r": A("retroGap", "neutral", "up", [73, 85], "舌尖翹起＋硬顎前部", "濁擦音", "舌位和 sh 一樣翹起，但聲帶要振動，發出帶聲的「日」音。"),
    "z": A("dental", "spread", "up", [55, 100], "舌尖＋上齒背", "不送氣塞擦音", "舌尖平伸，抵住上齒背，然後稍微放開，不送氣；舌頭不要捲。"),
    "c": A("dental", "spread", "up", [55, 100], "舌尖＋上齒背", "送氣塞擦音", "舌尖平伸抵住上齒背，放開時送出強氣流。"),
    "s": A("dental", "spread", "up", [55, 100], "舌尖＋上齒背", "擦音", "舌尖平伸，接近上齒背，氣流從縫中擦出。"),
    "": A("rest", "neutral", "up", None, "（零聲母）", "直接發韻母", "沒有聲母，直接從韻母開始發音。"),
}
FIN = {
    "N": A("alveolar", "neutral", "down", [62, 87], "韻尾：舌尖＋上齒齦", "前鼻音 -n", "發完元音後，舌尖頂住上齒齦收音，軟顎下垂，氣流從鼻腔出。收音時舌尖在前。", "nasal"),
    "NG": A("velar", "neutral", "down", [160, 85], "韻尾：舌根＋軟顎", "後鼻音 -ng", "發完元音後，舌根抬起抵住軟顎，舌尖放下不碰上齒齦，氣流從鼻腔出。嘴巴保持微開。", "nasal"),
    "I": A("vI", "spread", "up", [96, 86], "舌面前部抬高", "前高元音 i（扁唇）", "舌面前部抬高接近硬顎，嘴角向兩邊展開。"),
    "Ü": A("vI", "round", "up", [96, 86], "舌面前部抬高＋圓唇", "前高元音 ü（圓唇）", "舌位和 i 完全相同，但嘴唇要撮圓、向前突出。可先發 i，舌頭不動，再把嘴唇圓起來。"),
    "U": A("vU", "round", "up", [152, 91], "舌根抬高＋圓唇", "後高元音 u", "舌根抬高，嘴唇收圓向前突出。"),
    "O": A("vO", "round", "up", [150, 97], "舌後部半高＋圓唇", "後半高元音 o", "舌頭後縮，嘴唇略圓。"),
    "E": A("vO", "spread", "up", [150, 97], "舌後部半高，不圓唇", "後半高元音 e", "舌位和 o 相近，但嘴唇不圓，嘴角略展開。"),
    "A": A("vA", "neutral", "up", [125, 111], "舌位最低", "低元音 a", "嘴巴張大，舌頭平放在最低的位置。"),
    "ER": A("vER", "neutral", "up", [77, 90], "舌尖微捲", "捲舌元音 er", "發 e 的同時把舌尖往上捲起。"),
    "ID": A("iD", "spread", "up", [56, 102], "舌尖＋上齒背", "舌尖前元音（資、此、思的 i）", "保持 z/c/s 的舌位，舌尖在上齒背後面，聲帶振動延長。"),
    "IR": A("iR", "neutral", "up", [74, 86], "舌尖翹起", "舌尖後元音（知、吃、詩的 i）", "保持 zh/ch/sh 的翹舌舌位，聲帶振動延長。"),
}


for _k, (_a, _b, _c) in _EN["ART_EN"].items():
    ART[_k].update(place_en=_a, manner_en=_b, how_en=_c)
for _k, (_a, _b, _c) in _EN["FIN_EN"].items():
    FIN[_k].update(place_en=_a, manner_en=_b, how_en=_c)


def fin_key(fin, ini):
    if fin.endswith("ng"): return "NG"
    if fin.endswith("n"): return "N"
    if fin == "i" and ini in ("z", "c", "s"): return "ID"
    if fin == "i" and ini in ("zh", "ch", "sh", "r"): return "IR"
    if "ü" in fin: return "Ü"
    if fin == "er": return "ER"
    if "a" in fin: return "A"
    if fin in ("o", "uo"): return "O"
    if fin in ("u", "ou", "iou"): return "U"
    if fin == "i": return "I"
    return "E"


ini_label = lambda i: i or L("零聲母", "no initial")

# ---------------------------------------------------------------- 錯誤規則
SUBST = {"zh": "z", "ch": "c", "sh": "s"}
RULES = [
    {"id": "retro2flat", "type": "ini", "acc": ["hk", "tw"], "test": lambda t, h: SUBST.get(t["ini"]) == h["ini"],
     "title": "翹舌音發成平舌音", "tip": "先把舌尖放在上齒背發 s，再把舌尖慢慢往後上方滑，越過齒齦停在硬顎前部，就會變成 sh。交替練「四 sì — 是 shì」「三 sān — 山 shān」。"},
    {"id": "flat2retro", "type": "ini", "acc": ["tw", "hk"], "test": lambda t, h: {v: k for k, v in SUBST.items()}.get(t["ini"]) == h["ini"],
     "title": "平舌音誤發成翹舌音（矯枉過正）", "tip": "z、c、s 的舌尖是平伸的，貼在上齒背後面，不需要捲。練「自 zì、此 cǐ、私 sī」時讓舌尖一直留在牙齒後面。"},
    {"id": "n2l", "type": "ini", "acc": ["hk", "tw"], "test": lambda t, h: t["ini"] == "n" and h["ini"] == "l",
     "title": "鼻音 n 發成邊音 l", "tip": "捏住鼻子試發 n：如果發不出來或聲音悶住，代表氣流確實走鼻腔，這就對了。練「牛奶 niúnǎi」「女 nǚ」。"},
    {"id": "l2n", "type": "ini", "acc": ["hk", "tw"], "test": lambda t, h: t["ini"] == "l" and h["ini"] == "n",
     "title": "邊音 l 發成鼻音 n", "tip": "發 l 時軟顎要抬起擋住鼻腔，捏住鼻子也應該能順利發出。練「藍 lán」「旅 lǚ」。"},
    {"id": "ng2n", "type": "fin", "acc": ["tw", "hk"], "test": lambda t, h: t["fin"].endswith("ng") and h["fin"].endswith("n") and not h["fin"].endswith("ng"),
     "title": "後鼻音 -ng 發成前鼻音 -n", "tip": "收音時舌尖不要碰上齒齦，改讓舌根往上抬碰軟顎，嘴巴保持微開。對比「金 jīn — 京 jīng」「陳 chén — 成 chéng」。"},
    {"id": "n2ng", "type": "fin", "acc": ["hk"], "test": lambda t, h: t["fin"].endswith("n") and not t["fin"].endswith("ng") and h["fin"].endswith("ng"),
     "title": "前鼻音 -n 發成後鼻音 -ng", "tip": "收音時用舌尖頂住上齒齦，結束時舌尖停在前面、嘴巴幾乎閉上。對比「飯 fàn — 放 fàng」。"},
    {"id": "u2i", "type": "fin", "acc": ["hk", "tw"], "test": lambda t, h: "ü" in t["fin"] and h["fin"] == t["fin"].replace("ü", "i"),
     "title": "撮口音 ü 發成 i（嘴唇沒有圓起來）", "tip": "先發長長的 i，舌頭保持不動，再把嘴唇慢慢撮圓向前，就變成 ü。練「義 yì → 譽 yù」。"},
    {"id": "r2y", "type": "ini", "acc": ["hk"], "skipFin": True, "test": lambda t, h: t["ini"] == "r" and h["ini"] == "",
     "title": "捲舌音 r 發成 y（零聲母）", "tip": "先發 sh，保持舌尖翹起的位置，再讓聲帶振動，就是 r。練「sh — r — 熱 rè」。"},
    {"id": "r2l", "type": "ini", "acc": ["tw"], "skipFin": True, "test": lambda t, h: t["ini"] == "r" and h["ini"] == "l",
     "title": "捲舌音 r 發成 l", "tip": "l 是舌尖碰齒齦後彈開；r 的舌尖翹得更後面，而且不碰上顎，留一條縫持續發聲。練「路口 lù — 入口 rù」。"},
    {"id": "hu2f", "type": "ini", "acc": ["hk"], "skipFin": True, "test": lambda t, h: t["ini"] == "h" and t["fin"].startswith("u") and h["ini"] == "f",
     "title": "h(u) 發成 f", "tip": "h 是舌根和軟顎之間的摩擦，上齒完全不碰下唇；接著嘴唇收圓發 u。練「花 huā — 發 fā」時用手指輕按下唇，確認牙齒沒碰到。"},
    {"id": "f2h", "type": "ini", "acc": ["tw"], "skipFin": True, "test": lambda t, h: t["ini"] == "f" and h["ini"] == "h",
     "title": "f 發成 h(u)", "tip": "f 要用上齒輕咬下唇內側，嘴唇不要收圓。對著鏡子練「飛 fēi」，確認看得到上齒碰著下唇。"},
    # ---- 英語母語者 English speakers ----
    {"id": "asp", "type": "ini", "acc": ["en"],
     "test": lambda t, h: {"b": "p", "p": "b", "d": "t", "t": "d", "g": "k", "k": "g", "z": "c", "c": "z", "zh": "ch", "ch": "zh", "j": "q", "q": "j"}.get(t["ini"]) == h["ini"]},
    {"id": "palatal2retro", "type": "ini", "acc": ["en"], "test": lambda t, h: {"j": "zh", "q": "ch", "x": "sh"}.get(t["ini"]) == h["ini"]},
    {"id": "retro2palatal", "type": "ini", "acc": ["en"], "test": lambda t, h: {"zh": "j", "ch": "q", "sh": "x"}.get(t["ini"]) == h["ini"]},
    {"id": "c2k", "type": "ini", "acc": ["en"], "test": lambda t, h: t["ini"] == "c" and h["ini"] == "k"},
    {"id": "c2s", "type": "ini", "acc": ["en"], "test": lambda t, h: t["ini"] == "c" and h["ini"] == "s"},
    {"id": "q2k", "type": "ini", "acc": ["en"], "test": lambda t, h: t["ini"] == "q" and h["ini"] == "k"},
    {"id": "x2s", "type": "ini", "acc": ["en"], "test": lambda t, h: t["ini"] == "x" and h["ini"] == "s"},
    {"id": "z2zh", "type": "ini", "acc": ["en"], "test": lambda t, h: t["ini"] == "z" and h["ini"] == "j"},
    {"id": "h2zero", "type": "ini", "acc": ["en"], "test": lambda t, h: t["ini"] == "h" and h["ini"] == ""},
    {"id": "z2s", "type": "ini", "acc": ["es"], "test": lambda t, h: t["ini"] == "z" and h["ini"] == "s"},
    {"id": "flat2palatal", "type": "ini", "acc": ["ja", "ko"], "test": lambda t, h: {"z": "j", "c": "q", "s": "x"}.get(t["ini"]) == h["ini"]},
    {"id": "f2p", "type": "ini", "acc": ["ko"], "test": lambda t, h: t["ini"] == "f" and h["ini"] in ("p", "b")},
    {"id": "l2r", "type": "ini", "acc": ["ja", "ko"], "test": lambda t, h: t["ini"] == "l" and h["ini"] == "r"},
    {"id": "u2u", "type": "fin", "acc": ["en", "es", "ja"], "test": lambda t, h: "ü" in t["fin"] and h["fin"] == t["fin"].replace("ü", "u")},
]
for _r in RULES:  # 中英文標題與練習提示（與網頁 App 共用同一份文字）
    _t = _EN["RULES"].get(_r["id"], {})
    for _k in ("title", "tip", "title_en", "tip_en"):
        if _k in _t:
            _r[_k] = _t[_k]
TYPICAL = {"hk": {"retro2flat", "n2l", "l2n", "n2ng", "ng2n", "u2i", "r2y", "hu2f"},
           "tw": {"retro2flat", "flat2retro", "ng2n", "f2h", "r2l", "n2l"},
           "en": {"asp", "palatal2retro", "retro2palatal", "c2k", "c2s", "q2k", "x2s", "z2zh", "h2zero", "u2u", "r2l", "ng2n", "retro2flat"},
           "es": {"asp", "retro2flat", "x2s", "z2s", "c2s", "c2k", "q2k", "r2l", "u2u", "ng2n", "palatal2retro", "retro2palatal"},
           "ja": {"retro2palatal", "flat2palatal", "n2ng", "ng2n", "r2l", "l2r", "f2h", "hu2f", "asp", "u2u", "u2i"},
           "ko": {"f2p", "r2l", "l2r", "retro2palatal", "flat2palatal", "retro2flat", "asp", "u2i"}}
ACC_NAME_ZH = {"hk": "港式", "tw": "台式", "en": "英語母語", "es": "西班牙語母語", "ja": "日語母語", "ko": "韓語母語"}
ACC_NAME_EN = {"hk": "Hong Kong (Cantonese)", "tw": "Taiwanese", "en": "English", "es": "Spanish", "ja": "Japanese", "ko": "Korean"}
acc_name = lambda a: L(ACC_NAME_ZH.get(a, a), ACC_NAME_EN.get(a, a))
TONE_TIP_EN = {1: "1st tone stays high and flat, like singing a high “laaa”. Do not let it drop at the end.", 2: "2nd tone rises from mid to high, like a surprised “Huh?”.",
               3: "3rd tone dips low then rises a little. Before another 3rd tone it becomes a 2nd tone (你好 is said ní hǎo).",
               4: "4th tone drops sharply from high to low, like a firm “No!”.", 0: "The neutral tone is short and light. Do not give it a full tone."}
TONE_TIP = {1: "第一聲高而平，像唱歌的高音「啦——」，從頭到尾不要掉下來。", 2: "第二聲從中間往上揚，像疑問的「嗯？」。",
            3: "第三聲先降到最低再微微上揚；在另一個第三聲前要變成第二聲（如「你好」讀 ní hǎo）。",
            4: "第四聲從最高快速降到最低，像肯定的「是！」。", 0: "輕聲要讀得短而輕，不要給它完整的聲調。"}


def align(A_, B):
    n, m = len(A_), len(B)
    def sub(a, b):
        si, sf = a["ini"] == b["ini"], a["fin"] == b["fin"]
        if si and sf: return 0 if a["tone"] == b["tone"] else .35
        if si or sf: return .6
        return 1.05
    D = [[0.0] * (m + 1) for _ in range(n + 1)]
    P = [[""] * (m + 1) for _ in range(n + 1)]
    for i in range(n + 1):
        for j in range(m + 1):
            if not i and not j: continue
            best, op = 1e9, ""
            if i and j:
                v = D[i - 1][j - 1] + sub(A_[i - 1], B[j - 1])
                if v < best: best, op = v, "s"
            if i:
                v = D[i - 1][j] + .8
                if v < best: best, op = v, "d"
            if j:
                v = D[i][j - 1] + .8
                if v < best: best, op = v, "i"
            D[i][j], P[i][j] = best, op
    out, i, j = [], n, m
    while i or j:
        op = P[i][j]
        if op == "s": out.append({"t": A_[i - 1], "h": B[j - 1]}); i -= 1; j -= 1
        elif op == "d": out.append({"t": A_[i - 1], "h": None}); i -= 1
        else: out.append({"t": None, "h": B[j - 1]}); j -= 1
    return out[::-1]


def diagnose(T, H, acc):
    pairs, errors, ok = align(T, H), [], 0
    for p in pairs:
        t, h = p["t"], p["h"]
        if not t: p["state"] = "extra"; continue
        if not h: p["state"] = "miss"; errors.append({"kind": "miss", "t": t}); continue
        di, df, dt = t["ini"] != h["ini"], t["fin"] != h["fin"], t["tone"] != h["tone"]
        if not (di or df or dt): p["state"] = "ok"; ok += 1; continue
        p["state"] = "bad"; skip_fin = False

        def pick(kind):  # 多條規則都符合時，優先用這個母語背景最典型的那一條
            m = [r for r in RULES if r["type"] == kind and r["test"](t, h)]
            return next((r for r in m if r["id"] in TYPICAL.get(acc, set())), m[0] if m else None)
        if di:
            r = pick("ini")
            skip_fin = bool(r and r.get("skipFin"))
            errors.append({"kind": "ini", "t": t, "h": h, "rule": r})
        if df and not skip_fin:
            r = pick("fin")
            errors.append({"kind": "fin", "t": t, "h": h, "rule": r})
        if dt and not di and not df:
            errors.append({"kind": "tone", "t": t, "h": h})
    score = round(ok / len(T) * 100) if T else 0
    return pairs, errors, score


# ---------------------------------------------------------------- SVG
STYLE = """<style>
.cav{fill:#E7EDF4}.anat{fill:none;stroke:#18212B;stroke-width:1.6;stroke-linecap:round;stroke-linejoin:round}
.tooth{fill:#fff;stroke:#18212B;stroke-width:1.2}.vel{fill:none;stroke:#C98B8B;stroke-width:7;stroke-linecap:round}
.vel.bad{stroke:#C4432B;stroke-width:2;stroke-dasharray:4 3}
.tg{fill:rgba(23,134,106,.18);stroke:#17866A;stroke-width:2;stroke-linejoin:round}.tg.bad{fill:rgba(196,67,43,.14);stroke:#C4432B;stroke-dasharray:5 3}
.tg.line{fill:none}.lip{fill:none;stroke:#18212B;stroke-width:2.4;stroke-linecap:round}.lip.ok{stroke:#17866A}
.lip.bad{stroke:#C4432B;stroke-dasharray:4 3;stroke-width:2}.flow{fill:none;stroke:#2B47B0;stroke-width:1.6;stroke-dasharray:3 3}
.flowh{fill:#2B47B0}.dot{fill:#17866A;stroke:#fff;stroke-width:1.5}.dot.bad{fill:#C4432B}.halo{fill:none;stroke:#17866A;stroke-width:1.5;opacity:.5}
.an{font-size:8px;fill:#5A6775;font-family:'Noto Sans TC','PingFang TC','Microsoft JhengHei',sans-serif;paint-order:stroke;stroke:#fff;stroke-width:2.5px}
.an.k{fill:#18212B;font-weight:700}.lead{stroke:#5A6775;stroke-width:.6;fill:none}
.tc-grid{stroke:#D3D9E0;stroke-width:.6}.tc-t{font-size:7px;fill:#5A6775;font-family:monospace}
.tc-ok{fill:none;stroke:#17866A;stroke-width:3;stroke-linecap:round}.tc-bad{fill:none;stroke:#C4432B;stroke-width:2.2;stroke-dasharray:5 3;stroke-linecap:round}
</style>"""


def cr(pts):
    f = lambda p: f"{p[0]:.1f},{p[1]:.1f}"
    d = "M" + f(pts[0])
    for i in range(len(pts) - 1):
        p0 = pts[i - 1] if i > 0 else pts[i]; p1 = pts[i]; p2 = pts[i + 1]; p3 = pts[i + 2] if i + 2 < len(pts) else p2
        c1 = [p1[0] + (p2[0] - p0[0]) / 6, p1[1] + (p2[1] - p0[1]) / 6]
        c2 = [p2[0] - (p3[0] - p1[0]) / 6, p2[1] - (p3[1] - p1[1]) / 6]
        d += f" C{f(c1)} {f(c2)} {f(p2)}"
    return d


def tongue_path(k):
    return cr([[60, 132]] + TONGUE[k] + [[176, 165], [172, 205]]) + " L108,205 C80,184 66,162 60,132 Z"


LIPS = {
    "neutral": ["M42,76 C36,80 32,88 34,95 C38,99 44,99 49,97", "M49,110 C42,108 35,110 34,117 C33,125 38,131 44,134"],
    "spread": ["M42,76 C38,82 35,89 37,96 C41,99 46,99 50,98", "M50,108 C44,106 38,108 37,114 C36,122 40,130 44,134"],
    "round": ["M42,76 C34,80 26,88 27,96 C30,100 38,100 46,99", "M46,108 C38,106 28,107 27,113 C27,122 34,130 44,134"],
    "closed": ["M42,76 C36,80 32,90 34,101 C40,103 46,103 50,102", "M50,102 C42,103 35,103 34,108 C33,120 38,130 44,134"],
    "labio": ["M42,76 C36,80 32,88 34,94 C38,97 44,97 48,95", "M52,104 C46,102 40,104 38,110 C36,120 39,130 44,134"],
}
VEL = {"up": "M148,77 C163,79 176,84 190,94", "down": "M148,77 C160,84 166,97 167,111"}
ANAT = """<path class="cav" d="M42,74 C52,58 60,52 80,49 C120,44 160,48 182,60 C192,66 198,74 199,82 L186,90 C172,80 160,76 148,77 C120,72 70,72 42,74 Z"/>
<path class="anat" d="M62,6 C58,24 50,40 40,52 C32,60 24,63 26,69 C28,74 36,75 42,76"/>
<path class="anat" d="M44,134 C38,146 40,162 52,170 C62,176 76,178 92,190 L100,214"/>
<path class="anat" d="M57,90 C59,86 62,84 68,82 C90,76 120,74 148,77"/>
<path class="anat" d="M200,74 C199,120 197,170 195,214"/>
<path class="tooth" d="M49,88 L56,88 L57,93 C57,98 55,103 52,106 L49,104 Z"/>
<path class="tooth" d="M50,108 L53,107 C56,112 57,118 57,126 L51,126 C50,120 50,114 50,108 Z"/>"""


def art_svg(right, wrong=None, labels=False, flow=False, title="口腔剖面發音部位圖"):
    s = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 230 214" role="img" aria-label="{html.escape(title)}">', STYLE, ANAT]
    same_vel = wrong and wrong["vel"] == right["vel"]
    same_lips = wrong and wrong["lips"] == right["lips"]
    if wrong:
        s.append(f'<path class="tg bad" d="{tongue_path(wrong["t"])}"/>')
        if not same_vel: s.append(f'<path class="vel bad" d="{VEL[wrong["vel"]]}"/>')
        if not same_lips: s += [f'<path class="lip bad" d="{d}"/>' for d in LIPS[wrong["lips"]]]
    s.append(f'<path class="vel" d="{VEL[right["vel"]]}"/>')
    s.append(f'<path class="tg{" line" if wrong else ""}" d="{tongue_path(right["t"])}"/>')
    s += [f'<path class="lip{" ok" if wrong and not same_lips else ""}" d="{d}"/>' for d in LIPS[right["lips"]]]
    if flow:
        if right.get("flow") == "nasal":
            s.append('<path class="flow" d="M188,140 C192,96 182,64 120,58 C82,55 52,62 22,68"/><polygon class="flowh" points="16,69 24,64 24,73"/>'
                     f'<text class="an k" x="{86 if LANG != "zh" else 92}" y="40">{L("氣流經鼻腔", "air through the nose")}</text>')
        else:
            s.append('<path class="flow" d="M188,140 C186,104 160,92 112,90 C80,90 52,98 22,100"/><polygon class="flowh" points="16,100 24,96 24,105"/>')
            if right.get("flow") == "lateral":
                s.append(f'<text class="an k" x="{84 if LANG != "zh" else 96}" y="140">{L("氣流從舌頭兩側流出", "air flows around the tongue sides")}</text>')
    if labels:
        labs = ([["nasal cavity", 108, 56], ["gum ridge", 40, 70, 61, 86], ["hard palate", 84, 72], ["soft palate", 150, 72, 163, 82], ["tip", 62, 124],
                 ["blade", 98, 124], ["back", 146, 146], ["throat", 201, 150], ["upper lip", 0, 86], ["lower lip", 0, 124]] if LANG != "zh" else
                [["鼻腔", 122, 56], ["齒齦", 50, 70, 61, 86], ["硬顎", 92, 72], ["軟顎", 160, 72, 163, 82], ["舌尖", 62, 124],
                 ["舌面", 98, 124], ["舌根", 146, 146], ["咽", 204, 150], ["上唇", 4, 86], ["下唇", 4, 124]])
        for t, x, y, *lead in labs:
            t = tx(t) if LANG != "zh" else t
            if lead: s.append(f'<path class="lead" d="M{x + 8},{y + 2} L{lead[0]},{lead[1]}"/>')
            s.append(f'<text class="an" x="{x}" y="{y}">{t}</text>')
    if wrong and wrong["c"] and (not right["c"] or wrong["c"] != right["c"]):
        s.append(f'<circle class="dot bad" cx="{wrong["c"][0]}" cy="{wrong["c"][1]}" r="4"/>')
    if right["c"]:
        s.append(f'<circle class="halo" cx="{right["c"][0]}" cy="{right["c"][1]}" r="7"/><circle class="dot" cx="{right["c"][0]}" cy="{right["c"][1]}" r="4.5"/>')
    s.append("</svg>")
    return "".join(s)


TT = {1: [[0, 5], [1, 5]], 2: [[0, 3], [1, 5]], 3: [[0, 2], [.45, 1], [1, 4]], 4: [[0, 5], [1, 1]], 0: [[0, 3], [1, 2.6]]}


def tone_svg(right, wrong=None):
    X = lambda t: 22 + t * 86
    Y = lambda l: 90 - (l - 1) * 19
    s = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 120 100" role="img" aria-label="五度標記聲調圖">', STYLE]
    for l in range(1, 6):
        s.append(f'<line class="tc-grid" x1="20" x2="110" y1="{Y(l)}" y2="{Y(l)}"/><text class="tc-t" x="8" y="{Y(l) + 2.5}">{l}</text>')
    path = lambda tn: cr([[X(.35 + t * .3 if tn == 0 else t), Y(l)] for t, l in TT[tn]])
    if wrong is not None: s.append(f'<path class="tc-bad" d="{path(wrong)}"/>')
    s.append(f'<path class="tc-ok" d="{path(right)}"/></svg>')
    return "".join(s)


def preset(key):
    kind, _, v = key.partition(":")
    if kind == "ini": return ART[v if v != "0" else ""]
    if kind == "fin":
        return FIN[{"n": "N", "ng": "NG", "i": "I", "ü": "Ü", "v": "Ü", "u": "U", "o": "O", "e": "E", "a": "A", "er": "ER", "-i": "ID", "zi": "ID", "zhi": "IR"}.get(v, v.upper())]
    raise SystemExit(f"不認得的圖示代號：{key}（例：ini:sh、fin:ng、tone:3）")


# ---------------------------------------------------------------- 報告
def esc(x): return html.escape(str(x))


def error_payload(e, acc):
    t, h = e["t"], e.get("h")
    if e["kind"] == "tone":
        return {"kind": "tone", "title": LF("{a}讀成了{b}", "{a} said as {b}", a=tone_name(t["tone"]), b=tone_name(h["tone"])),
                "typical_for_accent": acc in _EN["TONE_NOTE"], "target": t, "heard": h,
                "tip": L(TONE_TIP.get(t["tone"], ""), TONE_TIP_EN.get(t["tone"], "")), "right_chao": tone_chao(t["tone"]), "wrong_chao": tone_chao(h["tone"])}
    if e["kind"] == "miss":
        return {"kind": "miss", "title": LF("「{c}」沒有被聽到", "“{c}” was not heard", c=t["ch"]), "target": t, "heard": None,
                "tip": L("可能讀得太輕、太快，或和前後音連在一起。把每個字分開、放慢讀一次。", "It may have been too soft, too fast, or blended into the next syllable. Say each character separately and slowly.")}
    is_ini = e["kind"] == "ini"
    R = ART[t["ini"]] if is_ini else FIN[fin_key(t["fin"], t["ini"])]
    W = ART[h["ini"]] if is_ini else FIN[fin_key(h["fin"], h["ini"])]
    tp = ini_label(t["ini"]) if is_ini else t["fin"]
    hp = ini_label(h["ini"]) if is_ini else h["fin"]
    rule = e.get("rule")
    generic = (LF("聲母 {t} 讀成了 {h}", "Initial {t} said as {h}", t=tp, h=hp) if is_ini else LF("韻母 {t} 讀成了 {h}", "Final {t} said as {h}", t=tp, h=hp))
    return {"kind": e["kind"], "rule_id": rule["id"] if rule else None,
            "title": tr(rule, "title") if rule else generic,
            "typical_for_accent": bool(rule and rule["id"] in TYPICAL.get(acc, set())),
            "target": t, "heard": h, "target_part": tp, "heard_part": hp,
            "right": {k: tr(R, k) for k in ("place", "manner", "how")}, "wrong": {k: tr(W, k) for k in ("place", "manner", "how")},
            "tip": tr(rule, "tip") if rule else (
                LF("把「{c}」的聲母單獨拉長練習，對照右邊的位置圖，確認{p}的位置正確。", "Practise the initial of “{c}” on its own, slowly, and check the position diagram: {p}.", c=t["ch"], p=tr(R, "place")) if is_ini else
                LF("把「{c}」的韻母單獨拉長練習，對照右邊的位置圖，確認{p}的位置正確。", "Practise the final of “{c}” on its own, slowly, and check the position diagram: {p}.", c=t["ch"], p=tr(R, "place"))),
            "_R": R, "_W": W}


def card_html(p, acc, svgs):
    t, h = p["target"], p["heard"]
    pair = (f'<span class="pair"><s>{esc(h["ch"])} {esc(pm(h))}</s> → <b>{esc(t["ch"])} {esc(pm(t))}</b></span>' if h
            else f'<span class="pair"><b>{esc(pm(t))}</b></span>')
    kind = {"ini": L("聲母", "INITIAL"), "fin": L("韻母", "FINAL"), "tone": L("聲調", "TONE"), "miss": L("漏讀", "MISSED")}[p["kind"]]
    if p["kind"] == "tone":
        tag = (f'<span class="acc">{LF("{a}者最常見", "Most common for {a} speakers", a=acc_name(acc))}</span>' if p.get("typical_for_accent") else "")
    else:
        tag = (f'<span class="acc">{LF("{a}口音常見", "Typical for {a} speakers", a=acc_name(acc))}</span>' if p.get("typical_for_accent") else "")
    head = f'<header><span class="kind">{kind}</span><h3>{esc(p["title"])}</h3>{tag}{pair}</header>'
    if p["kind"] == "tone":
        a, b = tone_svg(t["tone"], h["tone"]), tone_svg(t["tone"])
        svgs += [(f'tone-compare-{t["tone"]}-vs-{h["tone"]}', a), (f'tone-{t["tone"]}', b)]
        figs = (f'<figure><p class="ft">{L("比較圖（五度標記）", "Comparison (5-level pitch scale)")}</p>{a}<figcaption><i class="sw bad"></i>{L("你的", "Yours")} {p["wrong_chao"]}　<i class="sw ok"></i>{L("正確", "Target")} {p["right_chao"]}</figcaption></figure>'
                f'<figure><p class="ft">{L("正確聲調走勢", "Target tone contour")}</p>{b}<figcaption>{esc(tone_name(t["tone"]))}{L("：調值 ", ": pitch ")}{p["right_chao"]}</figcaption></figure>')
        note = _EN["TONE_NOTE"].get(acc)
        why = f'<p>{esc(L(note[0], note[1]))}</p>' if note else ""
        body = f'{why}<p class="tip"><b>{L("練習：", "Practice: ")}</b>{esc(p["tip"])}</p>'
    elif p["kind"] == "miss":
        R = ART[t["ini"]]; F = FIN[fin_key(t["fin"], t["ini"])]
        a, b = art_svg(R, labels=True, flow=True), art_svg(F, flow=True)
        svgs += [(f'position-{t["py"]}-initial', a), (f'position-{t["py"]}-final', b)]
        figs = (f'<figure><p class="ft">{L("正確發音位置圖（聲母 ", "Target position (initial ")}{esc(ini_label(t["ini"]))}）</p>{a}<figcaption>{esc(tr(R, "place"))}</figcaption></figure>'
                f'<figure><p class="ft">{L("韻母 ", "Final ")}{esc(t["fin"])}</p>{b}<figcaption>{esc(tr(F, "manner"))}</figcaption></figure>')
        body = f'<p class="tip"><b>{L("建議：", "Tip: ")}</b>{esc(p["tip"])}</p>'
    else:
        R, W = p["_R"], p["_W"]
        same = R["t"] == W["t"] and R["lips"] == W["lips"] and R["vel"] == W["vel"]
        a = art_svg(R, None if same else W, title=f'比較圖：{p["heard_part"]} 與 {p["target_part"]}')
        b = art_svg(R, labels=True, flow=True, title=f'{p["target_part"]} 的正確發音位置')
        svgs += [(f'compare-{p["heard_part"]}-vs-{p["target_part"]}', a), (f'position-{p["target_part"]}', b)]
        figs = (f'<figure><p class="ft">{L("錯誤音 vs 正確音 比較圖", "What you said vs target")}</p>{a}<figcaption><i class="sw bad"></i>{L("你發的", "You said")} {esc(p["heard_part"])}: {esc(tr(W, "place"))}<br><i class="sw ok"></i>{L("正確", "Target")} {esc(p["target_part"])}: {esc(tr(R, "place"))}</figcaption></figure>'
                f'<figure><p class="ft">{L("正確發音位置圖：", "Correct position: ")}{esc(p["target_part"])}</p>{b}<figcaption>{L("● 綠點＝", "● Green dot = ")}{esc(tr(R, "place"))}</figcaption></figure>')
        lab = L("聲母", "Initial") if p["kind"] == "ini" else L("韻母", "Final")
        body = (f'<table><thead><tr><th></th><th>{L("你發的音", "You said")}</th><th>{L("正確的音", "Target")}</th></tr></thead><tbody>'
                f'<tr><th>{L("字／拼音", "Character / pinyin")}</th><td class="w">{esc(h["ch"])} {esc(pm(h))}</td><td class="r">{esc(t["ch"])} {esc(pm(t))}</td></tr>'
                f'<tr><th>{lab}</th><td class="w">{esc(p["heard_part"])}</td><td class="r">{esc(p["target_part"])}</td></tr>'
                f'<tr><th>{L("發音部位", "Place")}</th><td>{esc(tr(W, "place"))}</td><td>{esc(tr(R, "place"))}</td></tr>'
                f'<tr><th>{L("發音方法", "Manner")}</th><td>{esc(tr(W, "manner"))}</td><td>{esc(tr(R, "manner"))}</td></tr></tbody></table>'
                f'<p><b>{L("正確發法：", "How to say it: ")}</b>{esc(tr(R, "how"))}</p><p class="tip"><b>{L("練習：", "Practice: ")}</b>{esc(p["tip"])}</p>')
    return f'<article>{head}<div class="figs">{figs}</div>{body}</article>'


PAGE_CSS = """body{font-family:'Noto Sans TC','PingFang TC','Microsoft JhengHei',system-ui,sans-serif;background:#F2F4F6;color:#18212B;margin:0;line-height:1.6}
.wrap{max-width:900px;margin:0 auto;padding:24px 16px 48px}h1{font-size:24px;margin:0 0 4px}.sub{color:#5A6775;margin:0 0 20px}
.sum{background:#fff;border:1px solid #D3D9E0;border-radius:12px;padding:16px;margin-bottom:18px}.score{font-size:28px;font-weight:700;font-family:monospace}
.align{display:flex;flex-wrap:wrap;gap:6px;margin-top:10px}.al{border:1px solid #D3D9E0;border-radius:8px;padding:4px 8px;text-align:center;min-width:56px;font-size:12px;font-family:monospace}
.al .c{font-size:22px;font-family:'Noto Serif TC',serif}.al.ok{border-color:#17866A;background:rgba(23,134,106,.12)}.al.bad{border-color:#C4432B;background:rgba(196,67,43,.1)}.al.miss{border-style:dashed}
article{background:#fff;border:1px solid #D3D9E0;border-radius:12px;margin-bottom:16px;overflow:hidden}
article header{display:flex;flex-wrap:wrap;gap:8px 12px;align-items:center;padding:12px 16px;border-bottom:1px solid #D3D9E0;border-left:5px solid #C4432B}
article h3{margin:0;font-size:16px}.kind{font-size:11px;font-weight:700;background:rgba(196,67,43,.14);color:#C4432B;border-radius:4px;padding:2px 8px}
.acc{font-size:12px;color:#2B47B0;background:#E3E8F8;border-radius:999px;padding:2px 10px}.pair{margin-left:auto;font-family:monospace}.pair s{color:#C4432B}.pair b{color:#17866A}
.figs{display:grid;grid-template-columns:repeat(auto-fit,minmax(260px,1fr));gap:12px;padding:14px 16px}figure{margin:0;background:#F2F4F6;border-radius:10px;padding:10px}
figure svg{width:100%;height:auto;display:block}.ft{font-size:12px;font-weight:700;color:#5A6775;margin:0 0 4px}figcaption{font-size:12.5px;color:#5A6775;margin-top:6px}
.sw{display:inline-block;width:16px;border-top:3px solid;vertical-align:middle;margin-right:4px}.sw.ok{border-color:#17866A}.sw.bad{border-color:#C4432B;border-top-style:dashed}
table{width:calc(100% - 32px);margin:0 16px;border-collapse:collapse;font-size:13.5px}th,td{padding:6px 8px;border-bottom:1px solid #D3D9E0;text-align:left}td.w{color:#C4432B}td.r{color:#17866A}
article>p{margin:10px 16px}.tip{background:#E3E8F8;border-radius:8px;padding:10px 12px}.good{background:rgba(23,134,106,.15);color:#17866A;padding:14px;border-radius:10px;font-weight:600}"""


def report_html(target_text, heard_text, acc, pairs, payloads, score, svgs):
    chips = []
    for p in pairs:
        t, h = p["t"], p["h"]
        if not t: continue
        hh = "✓" if p["state"] == "ok" else (f'{esc(h["ch"])} {esc(pm(h))}' if h else L("沒聽到", "missed"))
        chips.append(f'<div class="al {p["state"]}"><div>{esc(pm(t))}</div><div class="c">{esc(t["ch"])}</div><div>{hh}</div></div>')
    cards = "".join(card_html(p, acc, svgs) for p in payloads) or f'<p class="good">{L("✓ 每個音節都正確，發音標準！", "✓ Every syllable is correct. Well done!")}</p>'
    return (f'<!doctype html><html lang="{"zh-Hant" if LANG == "zh" else LANG}"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">'
            f'<title>{L("普通話發音診斷報告", "Mandarin Pronunciation Report")}</title><style>{PAGE_CSS}</style></head><body><div class="wrap">'
            f'<h1>{L("普通話標準發音訓練與診斷", "Mandarin Pronunciation Training & Diagnosis")}</h1><p class="sub">{LF("{a}口音診斷 · 紅色虛線＝你發出的音，綠色實線＝正確的音", "Accent profile: {a} speakers · Red dashed = what you said, green solid = target", a=acc_name(acc))}</p>'
            f'<div class="sum"><div>{L("目標：", "Target: ")}<b>{esc(target_text)}</b>　{L("聽到：", "Heard: ")}<b>{esc(heard_text)}</b></div><div class="score">{score}{L(" 分", " / 100")}</div><div class="align">{"".join(chips)}</div></div>'
            f'{cards}</div></body></html>')


def clean(p):
    return {k: v for k, v in p.items() if not k.startswith("_")}


def main():
    ap = argparse.ArgumentParser(description="普通話標準發音訓練與診斷")
    ap.add_argument("--accent", choices=["hk", "tw", "en", "es", "ja", "ko"], default="hk", help="hk 港式、tw 台式、en 英語、es 西班牙語、ja 日語、ko 韓語母語者")
    ap.add_argument("--lang", choices=["zh", "en", "es", "ja", "ko"], default="zh", help="報告語言 report language")
    ap.add_argument("--target"); ap.add_argument("--target-py")
    ap.add_argument("--heard"); ap.add_argument("--heard-py")
    ap.add_argument("--out", default="report.html")
    ap.add_argument("--svg-dir"); ap.add_argument("--json", action="store_true")
    ap.add_argument("--chart"); ap.add_argument("--vs")
    a = ap.parse_args()
    global LANG
    LANG = a.lang

    if a.chart:
        kind = a.chart.split(":")[0]
        if kind == "tone":
            svg = tone_svg(int(a.chart.split(":")[1]), int(a.vs.split(":")[1]) if a.vs else None)
        else:
            svg = art_svg(preset(a.chart), preset(a.vs) if a.vs else None, labels=not a.vs, flow=not a.vs)
        out = a.out if a.out.endswith(".svg") else "chart.svg"
        open(out, "w", encoding="utf-8").write(svg)
        print(out); return

    if not (a.target or a.target_py) or not (a.heard or a.heard_py):
        ap.error("請提供目標讀音（--target 或 --target-py）與實際聽到的讀音（--heard 或 --heard-py）")
    T = syllables(a.target, a.target_py); H = syllables(a.heard, a.heard_py)
    pairs, errors, score = diagnose(T, H, a.accent)
    payloads = [error_payload(e, a.accent) for e in errors]
    svgs = []
    page = report_html(a.target or a.target_py, a.heard or a.heard_py, a.accent, pairs, payloads, score, svgs)
    open(a.out, "w", encoding="utf-8").write(page)
    if a.svg_dir:
        os.makedirs(a.svg_dir, exist_ok=True)
        seen = set()
        for name, svg in svgs:
            fn = re.sub(r"[^\w\-ü]+", "_", name) + ".svg"
            if fn in seen: continue
            seen.add(fn); open(os.path.join(a.svg_dir, fn), "w", encoding="utf-8").write(svg)
    if a.json:
        print(json.dumps({"accent": a.accent, "score": score, "target": T, "heard": H,
                          "alignment": [{"target": p["t"], "heard": p["h"], "state": p["state"]} for p in pairs],
                          "errors": [clean(p) for p in payloads], "report": os.path.abspath(a.out)}, ensure_ascii=False, indent=1))
    else:
        print(LF("分數 {s}；錯誤 {n} 項；報告：{r}", "Score {s}; {n} error(s); report: {r}", s=score, n=len(payloads), r=os.path.abspath(a.out)))


if __name__ == "__main__":
    main()
