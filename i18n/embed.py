#!/usr/bin/env python3
"""把 i18n/{es,ja,ko}.json（鍵＝英文原文）嵌入 index.html 的 I18N 物件，並檢查缺漏。
用法：python3 i18n/embed.py ../zhengyin/index.html
先用 extract.py 產生最新的 en_strings.json，缺少翻譯的字串會列出來。"""
import json, re, sys, os, subprocess
here = os.path.dirname(os.path.abspath(__file__))
p = sys.argv[1]
subprocess.run([sys.executable, os.path.join(here, "extract.py"), p], check=True, cwd=here, stdout=subprocess.DEVNULL)
en = json.load(open(os.path.join(here, "en_strings.json"), encoding="utf8"))
out, bad = {}, []
for lang in ("es", "ja", "ko"):
    d = json.load(open(os.path.join(here, lang + ".json"), encoding="utf8"))
    for src, t in d.items():
        if set(re.findall(r"\{\w+\}", src)) != set(re.findall(r"\{\w+\}", t)): bad.append((lang, src[:40], "placeholder"))
        if src.count("<b>") != t.count("<b>") or src.count("<br>") != t.count("<br>"): bad.append((lang, src[:40], "html"))
    missing = [x for x in en if x not in d]
    if missing: bad.append((lang, "missing", missing))
    out[lang] = {k: v for k, v in d.items() if k in en}
if bad:
    print("問題：", json.dumps(bad, ensure_ascii=False, indent=1)); sys.exit(1)
s = open(p, encoding="utf8").read()
blob = json.dumps(out, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")
s2, n = re.subn(r"/\*I18N-START\*/.*?/\*I18N-END\*/", lambda m: "/*I18N-START*/" + blob + "/*I18N-END*/", s, flags=re.S)
assert n == 1
open(p, "w", encoding="utf8").write(s2)
print("embedded", {k: len(v) for k, v in out.items()})
