#!/usr/bin/env python3
"""把 i18n/{es,ja,ko}.tsv（對應 en_strings.json 的編號）嵌入 index.html 的 I18N 物件。
用法：python3 i18n/embed.py ../zhengyin/index.html"""
import json, re, sys, os
here = os.path.dirname(os.path.abspath(__file__))
en = json.load(open(os.path.join(here, "en_strings.json"), encoding="utf8"))
out, bad = {}, []
for lang in ("es", "ja", "ko"):
    d = {}
    for line in open(os.path.join(here, lang + ".tsv"), encoding="utf8"):
        line = line.rstrip("\n")
        if not line.strip(): continue
        i, t = line.split("\t", 1)
        i = int(i); src = en[i]
        if set(re.findall(r"\{\w+\}", src)) != set(re.findall(r"\{\w+\}", t)): bad.append((lang, i, "placeholder"))
        if src.count("<b>") != t.count("<b>") or src.count("<br>") != t.count("<br>"): bad.append((lang, i, "html"))
        # 前後空白與原文一致（原文尾端空格是用來接下一段文字）
        if src.endswith(" ") and not t.endswith(" ") and lang == "es": t += " "
        d[src] = t
    missing = [i for i, x in enumerate(en) if x not in d]
    if missing: bad.append((lang, "missing", missing))
    out[lang] = d
if bad:
    print("問題：", bad); sys.exit(1)
p = sys.argv[1]
s = open(p, encoding="utf8").read()
blob = json.dumps(out, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")
s2, n = re.subn(r"/\*I18N-START\*/.*?/\*I18N-END\*/", lambda m: "/*I18N-START*/" + blob + "/*I18N-END*/", s, flags=re.S)
assert n == 1
open(p, "w", encoding="utf8").write(s2)
print("embedded", {k: len(v) for k, v in out.items()}, len(blob), "bytes")
