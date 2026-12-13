"""與 app.js 的 lemmaCands() 相同：把變化形還原成可能的原形，用來查字典。"""
import re


def cands(k):
    k = k.lower().replace("’", "'")
    out = [k]
    if k.endswith("'s"): out.append(k[:-2])
    rules = [("ies", ["y"]), ("ied", ["y"]), ("ier", ["y"]), ("iest", ["y"]), ("ily", ["y"]),
             ("es", [""]), ("s", [""]), ("ed", ["", "e"]), ("d", [""]), ("ing", ["", "e"]),
             ("er", ["", "e"]), ("est", ["", "e"]), ("ly", [""]), ("ves", ["f", "fe"])]
    for suf, reps in rules:
        if k.endswith(suf) and len(k) - len(suf) >= 2:
            stem = k[:-len(suf)]
            for r in reps: out.append(stem + r)
            if suf in ("ed", "ing", "er", "est") and len(stem) >= 3 and stem[-1] == stem[-2]:
                out.append(stem[:-1])
    return out


def lookup_ok(w, D):
    return any(c in D for c in cands(w))
