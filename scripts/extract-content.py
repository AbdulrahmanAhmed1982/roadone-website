#!/usr/bin/env python3
"""Extract structured site content from the client's content documents.

Source of truth: content/source/{ar,en}.md, converted from the client's .docx with
  pandoc -t gfm --wrap=none <file>.docx -o content/source/<lang>.md
(Arabic: then strip <span dir="rtl"> wrappers.)

Writes content/extracted.{ar,en}.json. Page copy that needs editorial shaping lives in
src/copy.mjs; this script only lifts the long, regular sections (services, FAQ,
industries, journey, about, articles, policies) so they stay word-for-word.
"""
import json, re, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "content" / "source"

def clean(s):
    s = s.replace("\\|", "|").replace("\\*", "*").replace("\\[", "[").replace("\\]", "]")
    s = s.replace("\\#", "#")
    s = re.sub(r"^>\s?", "", s)
    s = s.strip()
    s = re.sub(r"^[◆\-]\s*", "", s)
    s = s.replace("**", "")
    return s.strip()

def section(text, num):
    m = re.search(rf"^# {num} \\\|.*?$(.*?)(?=^# \d\d \\\||\Z)", text, re.S | re.M)
    return m.group(1) if m else ""

def blocks(body, level="## "):
    """Split body by headings of a level -> [(title, lines)]"""
    out, cur = [], None
    for line in body.split("\n"):
        if line.startswith(level) and not line.startswith(level + "#"):
            cur = [clean(line[len(level):]), []]
            out.append(cur)
        elif cur is not None:
            cur[1].append(line)
    return out

def paras(lines):
    res = []
    for l in lines:
        c = clean(l)
        if c and not set(c) <= set("-|: "):
            res.append(c)
    return res

def split_label(p, labels):
    for lab in labels:
        if p.startswith(lab):
            return p[len(lab):].strip(" :")
    return None

URL = re.compile(r"https?://\S+")

def refs_from(p):
    """'Label: Name: url | Name: url' -> [{name,url}]"""
    body = re.sub(r"^[^:]+?:\s*", "", p, count=1)
    out = []
    for chunk in re.split(r"\s+\|\s+", body):
        u = URL.search(chunk)
        if not u:
            continue
        name = chunk[: u.start()].strip().rstrip(":").strip()
        out.append({"name": name, "url": u.group(0).rstrip(".")})
    return out

def services(text, lang):
    res = []
    for title, lines in blocks(section(text, "05")):
        ps = paras([l for l in lines if not l.startswith("###")])
        inc_label = "What the engagement may include" if lang == "en" else None
        intro, includes, docs, nxt = [], [], "", ""
        mode = "intro"
        raw = [l for l in lines]
        for l in raw:
            if l.startswith("### ") or clean(l).startswith("What the engagement may include"):
                mode = "inc"; continue
            c = clean(l)
            if not c:
                continue
            d = split_label(c, ["Initial information/documents", "المستندات الأولية"])
            if d is not None:
                mode = "docs"
                if d: docs = d
                continue
            n = split_label(c, ["Next step", "دعوة الإجراء"])
            if n is not None:
                nxt = n; mode = "done"; continue
            if mode == "intro": intro.append(c)
            elif mode == "inc": includes.append(c)
            elif mode == "docs": docs = c
        res.append({"title": title, "intro": intro, "includes": includes, "documents": docs, "next": nxt})
    return res

def qa(text):
    return [{"q": t, "a": " ".join(paras(ls))} for t, ls in blocks(section(text, "09"))]

def industries(text):
    return [{"title": t, "text": " ".join(paras(ls))} for t, ls in blocks(section(text, "07"))]

def journey(text, lang):
    body = section(text, "08")
    steps = []
    if lang == "ar":
        for t, ls in blocks(body):
            steps.append({"title": re.sub(r"^\d+\.\s*", "", t), "text": paras(ls)[0]})
    else:
        for l in body.split("\n"):
            m = re.match(r"^\d+\.\s+(.*?\.)\s+(.*)$", l.strip())
            if m:
                steps.append({"title": m.group(1).rstrip("."), "text": m.group(2)})
    ps = paras(body.split("\n"))
    success = ""
    for p in ps:
        m = re.search(r"[“«](.+?)[”»]", p)
        if m and ("success" in p.lower() or "رسالة نجاح" in p):
            success = m.group(1)
    return steps, success

def about(text):
    body = section(text, "06")
    bl = blocks(body)
    head = body.split("\n## ")[0]
    intro = [p for p in paras(head.split("\n")) if "|" not in p]
    out = {"intro": intro}
    keys = ["vision", "mission", "values"]
    for k, (t, ls) in zip(keys, bl):
        ps = [p for p in paras(ls) if not p.startswith(("Editorial note", "ملاحظة تحريرية"))]
        out[k] = {"title": t, "text": " ".join(ps)}
    return out

def articles(text, lang):
    res = []
    for title, lines in blocks(section(text, "11")):
        title = re.sub(r"^(Article|المقال)\s*\d+\s*\|\s*", "", title)
        item = {"title": title, "category": "", "keywords": [], "sections": [], "cta": "", "refs": []}
        cur = None
        for l in lines:
            raw = l.strip()
            if not raw:
                continue
            is_head = raw.startswith("### ") or (raw.startswith("**") and raw.endswith("**"))
            c = clean(raw.lstrip("#").strip()) if raw.startswith("###") else clean(raw)
            if not item["category"] and ("Keywords" in c or "الكلمات المفتاحية" in c):
                c = c.strip("*")
                cat, _, kw = c.partition("|")
                item["category"] = cat.strip()
                kw = re.sub(r"^(Keywords|الكلمات المفتاحية)\s*:\s*", "", kw.strip())
                item["keywords"] = [k.strip() for k in re.split(r"[,،]", kw) if k.strip()]
                continue
            if is_head:
                cur = {"h": c, "p": []}
                item["sections"].append(cur)
                continue
            if c.startswith(("Call to action", "رابط الإجراء")):
                m = re.search(r"[“«](.+?)[”»]", c)
                item["cta"] = m.group(1) if m else c
                continue
            if c.startswith(("Official reference", "المرجع الرسمي", "المراجع الرسمية")):
                item["refs"] = refs_from(c)
                continue
            if cur is None:
                cur = {"h": "", "p": []}; item["sections"].append(cur)
            cur["p"].append(c)
        res.append(item)
    return res

def policies(text):
    out = {}
    for t, ls in blocks(section(text, "14")):
        ps = [p for p in paras(ls)]
        key = "privacy" if ("Privacy" in t or "الخصوصية" in t) else "terms"
        out[key] = {"title": t, "paras": ps}
    # trailing notice paragraph is attached to terms; split it off
    t = out.get("terms", {}).get("paras", [])
    if t and t[-1].startswith(("Notice", "تنبيه")):
        out["draftNotice"] = t.pop()
    return out

def contact(text):
    body = section(text, "10")
    ps = paras(body.split("\n"))
    out = {"bullets": []}
    for p in ps:
        m = re.search(r"[“«](.+?)[”»]", p)
        if p.startswith(("Page title", "عنوان الصفحة")) and m: out["title"] = m.group(1)
        elif p.startswith(("Introduction", "النص التعريفي")) and m: out["intro"] = m.group(1)
        else: out["bullets"].append(p)
    return out

def main():
    for lang in ("ar", "en"):
        text = (SRC / f"{lang}.md").read_text(encoding="utf-8")
        steps, success = journey(text, lang)
        data = {
            "services": services(text, lang),
            "faq": qa(text),
            "industries": industries(text),
            "journey": steps,
            "formSuccess": success,
            "about": about(text),
            "contact": contact(text),
            "articles": articles(text, lang),
            "policies": policies(text),
        }
        out = ROOT / "content" / f"extracted.{lang}.json"
        out.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
        print(lang, {k: len(v) if isinstance(v, (list, dict)) else 1 for k, v in data.items()})

if __name__ == "__main__":
    main()
