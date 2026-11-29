# -*- coding: utf-8 -*-
"""네이버 원고 실측: 본문+소제목 기준(제목·줄바꿈·이미지 표기·상담 안내 제외)."""
import re, sys, json, importlib.util
def clean(body):
    t = re.sub(r"\{\{IMG:.*?\}\}", "", body)
    t = re.sub(r"^## ", "", t, flags=re.M)
    t = re.sub(r"^> ", "", t, flags=re.M)
    return t.replace("[[", "").replace("]]", "")
def stats(p):
    t = clean(p["body"])
    no_nl = t.replace("\n", "")
    kw = p["keyword"]
    return {"id": p["id"], "with_space": len(no_nl), "no_space": len(re.sub(r"\s", "", no_nl)),
            "kw_title": p["title"].count(kw), "kw_body": t.count(kw),
            "images": len(re.findall(r"\{\{IMG:", p["body"])),
            "highlights": len(re.findall(r"\[\[", p["body"])),
            "subheads": len(re.findall(r"^## ", p["body"], flags=re.M))}
if __name__ == "__main__":
    spec = importlib.util.spec_from_file_location("c", sys.argv[1]); c = importlib.util.module_from_spec(spec); spec.loader.exec_module(c)
    for p in c.POSTS:
        s = stats(p); print(json.dumps({**s, "type": p["length_type"], "title_len": len(p["title"])}, ensure_ascii=False))
