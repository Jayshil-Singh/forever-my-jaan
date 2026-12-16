import json, re, base64
from pathlib import Path
from datetime import date, datetime
from zoneinfo import ZoneInfo
from urllib.request import Request, urlopen
from urllib.error import HTTPError
ROOT=Path(__file__).parent
THEMES={"Luxury Romance":("#210f20","#f4d4a5","#efb6bb"),"Midnight Universe":("#101329","#c1b8ff","#a98bfa"),"Rose Garden":("#49202b","#ffe4d9","#fa9ba7"),"Royal Elegance":("#102b26","#e9d29a","#a5c8b2"),"Ocean Love":("#092e43","#b8e8f4","#6cd1d5")}
PAGES=["Our story","Love letters","Play together","Our universe","Memories & music","Our future","Keepsake","Storybook","Time capsules"]
def defaults(c):
    return dict({"theme":"Luxury Romance","hidden_pages":[],"particles":True,"capsules":[],"media_order":[]},**c)
def validate(c):
    if not isinstance(c,dict): raise ValueError("Expected configuration object")
    for k in ("her_name","your_name","letter","surprise"):
        if not isinstance(c.get(k),str) or not c[k].strip(): raise ValueError(k+" is required")
    d=date.fromisoformat(c["anniversary"])
    if d>datetime.now(ZoneInfo("Pacific/Fiji")).date() or (d.month,d.day)==(2,29): raise ValueError("Anniversary must be past or today, excluding leap day")
    for k,n in (("reasons",15),("daily_notes",365),("coupons",1),("dreams",0)):
        v=c.get(k)
        if not isinstance(v,list) or len(v)<n or any(not isinstance(s,str) or not s.strip() for s in v): raise ValueError("Invalid "+k)
    if len(c["daily_notes"])!=365: raise ValueError("Exactly 365 daily notes required")
    if not c.get("timeline") or any(not isinstance(r,dict) or not all(isinstance(r.get(k),str) and r[k].strip() for k in ("title","text")) for r in c["timeline"]): raise ValueError("Invalid timeline")
    for k in ("open_when","captions"):
        if not isinstance(c.get(k),dict) or any(not isinstance(v,str) for v in c[k].values()): raise ValueError("Invalid "+k)
    if c["theme"] not in THEMES or any(p not in PAGES or p=="Our story" for p in c["hidden_pages"]): raise ValueError("Invalid theme or navigation")
    for row in c["capsules"]:
        date.fromisoformat(row["date"])
        if not all(isinstance(row.get(k),str) and row[k].strip() for k in ("title","message")): raise ValueError("Invalid capsule")
    return c
def load_local():
    return defaults(json.loads((ROOT/"config.json").read_text(encoding="utf-8")))
def unlocked(rows,today):
    return [r for r in rows if date.fromisoformat(r["date"])<=today]
class Store:
    def __init__(self,token):
        if not token: raise ValueError("Configure CMS_GITHUB_TOKEN")
        self.token=token
    def call(self,path,method="GET",body=None):
        req=Request("https://api.github.com/repos/Jayshil-Singh/forever-my-jaan/"+path,data=None if body is None else json.dumps(body).encode(),method=method,headers={"Authorization":"Bearer "+self.token,"Accept":"application/vnd.github+json","Content-Type":"application/json","X-GitHub-Api-Version":"2022-11-28","User-Agent":"ForeverMyJaan"})
        with urlopen(req,timeout=20) as res: return json.load(res)
    def read(self,path):
        return self.call("contents/"+path+"?ref=main")
    def put(self,path,data,sha=None):
        body={"message":"CMS update "+path,"branch":"main","content":base64.b64encode(data).decode()}
        if sha: body["sha"]=sha
        return self.call("contents/"+path,"PUT",body)
    def config(self):
        row=self.read("config.json")
        return validate(defaults(json.loads(base64.b64decode(row["content"])))),row["sha"]
    def publish(self,c,sha):
        validate(c)
        return self.put("config.json",json.dumps(c,ensure_ascii=False,indent=2).encode(),sha)
    def upload(self,name,data,category=None):
        if not re.fullmatch(r"[A-Za-z0-9_-]+\.(jpg|jpeg|png|webp|mp3|wav|ogg|mp4)",name,re.I) or len(data)>10*1024*1024 or not data: raise ValueError("Invalid filename or size (10 MB max)")
        if category is not None:
            if category not in MEDIA_TYPES or Path(name).suffix.lower().lstrip(".") not in MEDIA_TYPES[category]:
                raise ValueError("File type does not match folder")
        return self.put("assets/"+(category+"/" if category else "")+name,data)
    def media_list(self,category):
        if category not in MEDIA_TYPES: raise ValueError("Unknown folder")
        return [r["name"] for r in self.read("assets/"+category) if r["type"]=="file" and Path(r["name"]).suffix.lower().lstrip(".") in MEDIA_TYPES[category]]
MEDIA_TYPES={"photos":["jpg","jpeg","png","webp"],"videos":["mp4"],"music":["mp3","wav","ogg"],"voice":["mp3","wav","ogg"],"backgrounds":["jpg","jpeg","png","webp"]}
def media_files(category):
    types=MEDIA_TYPES[category]
    base=ROOT/"assets"
    nested=[p for p in (base/category).glob("*") if p.is_file() and p.suffix.lower().lstrip(".") in types]
    legacy=[p for p in base.glob("*") if p.is_file() and p.suffix.lower().lstrip(".") in types and (category!="voice" or p.stem=="voice") and (category!="music" or p.stem!="voice") and category!="backgrounds"]
    return sorted(nested+legacy)

