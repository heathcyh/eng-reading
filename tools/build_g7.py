"""國一短文題庫（g7-101 ～ g7-200）：讀 tools/g7/*.txt，檢查後合併進 content.json。
執行：python3 tools/build_g7.py

檔案格式（每篇以 @ 開頭）：
  @ g7-101 | English Title | 中文標題
  > 第一段英文，克漏字用 {答案} 挖空
  > 第二段英文
  = 第 1 句中文翻譯（句數要和 App 切句相同）
  c 正解 / 錯1 / 錯2 / 錯3 # 中文解析          ← 依 {} 出現順序
  q English question? ｜ 題目中文
  + 正確選項 ｜ 中文
  - 錯誤選項 ｜ 中文（共 3 個）
  x 中文解析
  d word=n. 中文; word2=v. 中文              ← 本篇補充字典（可省略）
"""
import json, os, re, glob, sys, datetime
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
HERE = os.path.dirname(os.path.abspath(__file__))
P = os.path.join(HERE, "..", "content.json")


def split_sents(par):  # 與 app.js 的 splitSents 相同邏輯
    out, start = [], 0
    for m in re.finditer(r'[.!?]+["”]?(\s+|$)', par):
        end = m.end(); seg = par[start:end]
        if re.search(r'\b(Mr|Mrs|Ms|Dr)\.\s*$', seg): continue
        nxt = par[end:]
        if nxt and re.match(r'^[a-z]', nxt): continue
        out.append(seg); start = end
    if start < len(par) and par[start:].strip(): out.append(par[start:])
    merged = []
    for s in out:
        if merged and re.match(r"^\s*[A-Z][\w']*( [A-Z][\w']*)? (asks|says|said|asked|answered)\.\s*$", s): merged[-1] += s
        else: merged.append(s)
    return merged


def bar(s):
    a, _, b = s.partition("｜")
    return a.strip(), b.strip()


def parse_file(fn):
    out, p, q = [], None, None
    for ln, raw in enumerate(open(fn, encoding="utf-8"), 1):
        line = raw.rstrip("\n").strip()
        if not line or line.startswith("//"): continue
        tag, body = line[0], line[1:].strip()
        where = f"{os.path.basename(fn)}:{ln}"
        if tag == "@":
            i, t, z = [x.strip() for x in body.split("|")]
            p = {"id": i, "level": 7, "title": t, "zh": z, "paras": [], "tr": [], "cloze": [], "qs": [], "dict": {}, "_at": where}
            out.append(p); q = None
        elif tag == ">": p["paras"].append(body)
        elif tag == "=": p["tr"].append(body)
        elif tag == "c":
            opts, _, exp = body.partition("#")
            p["cloze"].append({"opts": [o.strip() for o in opts.split("/")], "exp": exp.strip()})
        elif tag == "q":
            e, z = bar(body); q = {"q": e, "zh": z, "opts": [], "oz": [], "exp": ""}; p["qs"].append(q)
        elif tag in "+-":
            e, z = bar(body)
            if tag == "+": q["opts"].insert(0, e); q["oz"].insert(0, z)
            else: q["opts"].append(e); q["oz"].append(z)
        elif tag == "x": q["exp"] = body
        elif tag == "d":
            for kv in body.split(";"):
                if "=" in kv:
                    k, v = kv.split("=", 1); p["dict"][k.strip().lower()] = v.strip()
        else:
            raise SystemExit(f"{where} 無法辨識的行：{line}")
    return out


def check(p, errs):
    tag = f"{p['id']}（{p['_at']}）"
    text = "\n".join(p["paras"])
    blanks = re.findall(r"\{([^}]+)\}", text)
    if len(blanks) != len(p["cloze"]): errs.append(f"{tag} 挖空 {len(blanks)} 個、cloze {len(p['cloze'])} 題")
    for b, c in zip(blanks, p["cloze"]):
        if b != c["opts"][0]: errs.append(f"{tag} 挖空 {{{b}}} 與正解 {c['opts'][0]} 不同")
        if len(c["opts"]) != 4 or len(set(c["opts"])) != 4: errs.append(f"{tag} 克漏字 {b} 選項不是 4 個不同的")
    n = sum(len(split_sents(par)) for par in p["paras"])
    if n != len(p["tr"]):
        errs.append(f"{tag} 切句 {n} 句、翻譯 {len(p['tr'])} 句")
        for par in p["paras"]:
            for s in split_sents(par): errs.append("     · " + s.strip())
    for q in p["qs"]:
        if len(q["opts"]) != 4 or len(q["oz"]) != 4 or not q["zh"] or not all(q["oz"]):
            errs.append(f"{tag} 題目「{q['q']}」選項或中文不完整")
        if len(set(q["opts"])) != 4: errs.append(f"{tag} 題目「{q['q']}」選項重複")
        if not q["exp"]: errs.append(f"{tag} 題目「{q['q']}」缺解析")


def main():
    files = sorted(glob.glob(os.path.join(HERE, "g7", "set*.txt")))
    ps = [p for f in files for p in parse_file(f)]
    errs, ids = [], set()
    for p in ps:
        if p["id"] in ids: errs.append("重複 id " + p["id"])
        ids.add(p["id"]); check(p, errs)
    if errs:
        print("\n".join(errs)); raise SystemExit(f"✖ {len(errs)} 個問題")
    c = json.load(open(P, encoding="utf-8"))
    # 補充總字典
    dfile = os.path.join(HERE, "g7", "dict.txt")
    if os.path.exists(dfile):
        for line in open(dfile, encoding="utf-8"):
            line = line.strip()
            if "=" in line and not line.startswith("//"):
                k, v = line.split("=", 1); c["dict"].setdefault(k.strip().lower(), v.strip())
    # 國一 g7-101～g7-200 以 tools/g7/set*.txt 為準：不在檔案裡的舊篇一併移除
    keep = [x for x in c["passages"] if x["id"] not in ids and not re.fullmatch(r"g7-(1\d\d|200)", x["id"])]
    new = []
    for p in ps:
        o = {"id": p["id"], "level": 7, "title": p["title"], "zh": p["zh"], "text": "\n".join(p["paras"]),
             "cloze": p["cloze"], "qs": p["qs"], "tr": p["tr"]}
        if p["dict"]: o["dict"] = p["dict"]
        new.append(o)
    # 簡單版新文章排在國一舊文章前面，題組先出簡單的
    at = next((i for i, x in enumerate(keep) if x.get("level") == 7), len(keep))
    keep = keep[:at] + new + keep[at:]
    c["passages"] = keep
    c["version"] = c.get("version", 0) + (0 if "--nobump" in sys.argv else 1)
    c["updated"] = datetime.date.today().isoformat()
    json.dump(c, open(P, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(f"✔ {len(ps)} 篇國一新文章；content.json v{c['version']}，共 {len(keep)} 篇")
    # 列出查不到的字（App 會先試原形還原）
    from lemma import lookup_ok
    miss = {}
    for p in ps:
        D = dict(c["dict"]); D.update(p["dict"])
        for w in re.findall(r"[A-Za-z]+(?:['’-][A-Za-z]+)*", "\n".join(p["paras"]) + " " + " ".join(q["q"] + " " + " ".join(q["opts"]) for q in p["qs"]) + " " + " ".join(" ".join(x["opts"]) for x in p["cloze"])):
            if not lookup_ok(w, D): miss[w.lower()] = miss.get(w.lower(), 0) + 1
    print(f"查無翻譯 {len(miss)} 個字")
    open(os.path.join(HERE, "g7", "missing.txt"), "w").write("\n".join(sorted(miss)))


if __name__ == "__main__":
    main()
