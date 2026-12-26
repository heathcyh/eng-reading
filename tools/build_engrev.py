"""英文段考複習（翰林版）：讀 tools/engrev/*.txt → english_review.json（格式同 social.json）。
執行：python3 tools/build_engrev.py"""
import json, os, glob, datetime
H = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(H, "..", "english_review.json")
units, errs = [], []
for fn in sorted(glob.glob(os.path.join(H, "engrev", "*.txt"))):
    u = None
    for ln, raw in enumerate(open(fn, encoding="utf-8"), 1):
        L = raw.strip()
        if not L or L.startswith("//"): continue
        t, b = L[0], L[1:].strip()
        if t == "@":
            f = [x.strip() for x in b.split("|")]
            u = {"id": f[0], "sub": f[1], "no": f[2], "star": len(f) > 5 and f[5] == "*", "title": f[3], "range": f[4], "key": [], "table": [], "qs": [], "cards": [], "vocab": []}
            units.append(u)
        elif t == "#": u["key"].append({"h": b, "pts": []})
        elif t == "-": u["key"][-1]["pts"].append(b)
        elif t == "T": u["table"].append({"h": b, "rows": []})
        elif t == "|": u["table"][-1]["rows"].append([c.strip() for c in b.split("|")])
        elif t == "Q":
            f = [x.strip() for x in b.split("‖")]
            if len(f) != 6 or len(set(f[1:5])) != 4: errs.append(f"{fn}:{ln} 題目格式錯：{L[:60]}")
            u["qs"].append({"q": f[0], "opts": f[1:5], "exp": f[5] if len(f) > 5 else ""})
        elif t == "V":
            w, z = [x.strip() for x in b.split("|", 1)]; u["vocab"].append({"w": w, "z": z})
        elif t == "C":
            q, a = [x.strip() for x in b.split("‖")]; u["cards"].append({"q": q, "a": a})
        else: errs.append(f"{fn}:{ln} 無法辨識：{L[:40]}")
if errs: print("\n".join(errs)); raise SystemExit(1)
old = json.load(open(OUT, encoding="utf-8")) if os.path.exists(OUT) else {"version": 0}
d = {"version": old.get("version", 0) + 1, "updated": datetime.date.today().isoformat(),
     "title": "英文段考複習（翰林版）", "desc": "依翰林版國中英語第一冊（七上）進度：每課有文法重點、單字表、選擇題和問答卡。",
     "note": "題目依翰林七上各課的主題與文法句型編寫（非課本原文）；可勾選單元做模擬考，答錯的題目會進錯題本。",
     "starLabel": "第三次段考", "exam2": "第三次段考範圍：Unit 5 What's the Date?、Unit 6 There Are Some Elephants Over There。",
     "units": units}
json.dump(d, open(OUT, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print(f"✔ english_review.json v{d['version']}：{len(units)} 單元，{sum(len(u['qs']) for u in units)} 題、{sum(len(u['cards']) for u in units)} 張問答卡、{sum(len(u['vocab']) for u in units)} 個單字")
for u in units: print(" ", u["no"], len(u["qs"]), "題", len(u["cards"]), "卡", len(u["vocab"]), "字")
