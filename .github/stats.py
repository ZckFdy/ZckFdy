"""Render public GitHub activity. No credentials or private repositories required."""
from collections import Counter
from datetime import date, timedelta
from html import escape
from html.parser import HTMLParser
import json
from pathlib import Path
import statistics
from urllib.request import Request, urlopen

def fetch(url):
    req = Request(url, headers={"User-Agent": "ZckFdy-profile", "Accept-Language":"en-US"})
    with urlopen(req, timeout=30) as response:
        return response.read().decode()

class Calendar(HTMLParser):
    def __init__(self):
        super().__init__()
        self.cells, self.days, self.tip = {}, {}, None

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag == "td" and "data-date" in a:
            self.cells[a["id"]] = date.fromisoformat(a["data-date"])
        if tag == "tool-tip":
            self.tip = a.get("for")

    def handle_data(self, text):
        if self.tip in self.cells and "contribution" in text:
            number = text.strip().split()[0].replace(",", "")
            self.days[self.cells[self.tip]] = 0 if number == "No" else int(number)

    def handle_endtag(self, tag):
        if tag == "tool-tip":
            self.tip = None

cal = Calendar()
cal.feed(fetch("https://github.com/users/ZckFdy/contributions"))
days = cal.days
assert len(days) >= 365 and len(days) == (max(days)-min(days)).days+1
end = max(days)
start = end - timedelta(days=364)
dates = [start + timedelta(days=i) for i in range(365)]
values = [days[d] for d in dates]
total = sum(values)
active = sum(v>0 for v in values)
run = best = current = 0
for d in dates:
    run = run+1 if days[d] else 0
    best = max(best, run)
    if d != end or days[d]:
        current = run
user = json.loads(fetch("https://api.github.com/users/ZckFdy"))
repos = []
for page in range(1,101):
    batch = json.loads(fetch(f"https://api.github.com/users/ZckFdy/repos?type=owner&per_page=100&page={page}"))
    repos.extend(r for r in batch if not r["private"])
    if len(batch)<100:
        break
projects = [r for r in repos if not r["fork"] and r["name"].lower() != "zckfdy"]
counts = Counter(r["language"] or "Unclassified" for r in projects)
assert projects
print(end, total, active, current, best, counts)

mint, lilac, pink, ice = "#99e5d8","#c4adff","#f6c2d7","#a9dafa"
white, muted, line, panel = "#f0f6fa","#bac6d6","#3a4157","#171924"
svg = ['<svg xmlns="http://www.w3.org/2000/svg" width="960" height="540" viewBox="0 0 960 540">',
       f'<title>{total} contributions in 365 days, {current} day current streak, {best} day longest streak</title>']
def rect(x,y,w,h,c,r=0):
    svg.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" fill="{c}"/>')
def label(x,y,s,size=17,c=white,bold=500,anchor="start"):
    svg.append(f'<text x="{x}" y="{y}" font-family="Segoe UI,Arial,sans-serif" font-size="{size}" font-weight="{bold}" fill="{c}" text-anchor="{anchor}">{escape(str(s))}</text>')
def title(x,y,s):
    svg.append(f'<path d="M{x} {y-16}q2 8 9 10q-7 2-9 10q-2-8-9-10q7-2 9-10" fill="{mint}"/>')
    label(x+20,y,s,18,mint,700)
rect(0,0,370,314,panel,12)
rect(382,0,578,314,panel,12)
rect(0,326,960,214,panel,12)
title(29,36,"Activity log")
rect(22,53,326,1,line)
rows = [
    ("Public repositories",len(repos)), ("Stars on original repos",sum(r["stargazers_count"] for r in projects)),
    ("Followers",user["followers"]), ("Active days / 365",active),
    ("Last 7 days",sum(values[-7:])), ("Previous 7 days",sum(values[-14:-7])),
    ("Daily average",f"{statistics.mean(values):.2f}"), ("Peak day",f"{max(values)} contributions")]
for i,(k,v) in enumerate(rows):
    y = 82 + i*30
    rect(22,y-10,7,7,[mint,lilac,pink,ice][i%4],2)
    label(40,y,k,17,muted)
    label(347,y,v,17,white,650,"end")

title(413,36,"Project languages")
label(936,36,f"{len(projects)} non-fork projects",15,muted,500,"end")
groups = counts.most_common()
if len(groups)>4:
    groups=groups[:3]+[("Other",sum(v for k,v in groups[3:]))]
x=406
for i,(lang,num) in enumerate(groups):
    color=[mint,lilac,pink,ice][i]
    ratio=num/len(projects)
    w=530*ratio
    rect(round(x,2),58,max(1,round(w-2,2)),13,color,3)
    x+=w
    left=406+(i%2)*275
    top=99+(i//2)*27
    rect(left,top-11,10,10,color,5)
    label(left+18,top,lang,16)
    label(left+246,top,f"{ratio:.1%}",16,color,650,"end")
rect(406,145,530,1,line)
for x,val,name,color in [(485,total,"Contributions",ice),(671,current,"Current streak",mint),(856,best,"Longest streak",lilac)]:
    if x==671:
        svg.append(f'<circle cx="671" cy="205" r="43" stroke="{mint}" stroke-width="3" fill="#1d3037"/>')
    label(x,218,f"{val:,}",36,color,700,"middle")
    label(x,274,name,17,white,600,"middle")
    label(x,296,"365 days" if x==485 else ("day" if val==1 else "days"),14,muted,500,"middle")

title(29,360,"Contribution calendar")
label(934,360,start.strftime("%d %b %Y")+"  –  "+end.strftime("%d %b %Y"),16,muted,500,"end")
first=start-timedelta(days=(start.weekday()+1)%7)
for week in range(53):
    d=first+timedelta(days=7*week)
    if d.day<=7 and week<52:
        label(70+week*16.4,391,d.strftime("%b"),14,muted)
for i,text in [(1,"Mon"),(3,"Wed"),(5,"Fri")]:
    label(22,415+i*15,text,14,muted)
palette=["#2b3142","#35585e","#4b8e89","#83deca","#c4adff"]
for d in dates:
    col,row=divmod((d-first).days,7)
    x=round(70+col*16.4,1)
    v=days[d]
    rect(x,404+row*15,13,12,palette[sum(v>=t for t in [1,3,6,10])],3)
label(70,527,"Contributions per day",14,muted)
for i,t in enumerate(["0","1–2","3–5","6–9","10+"]):
    rect(590+i*72,516,12,12,palette[i],3)
    label(608+i*72,527,t,14,muted)
svg.append("</svg>")
Path("assets/activity.svg").write_text("\n".join(svg)+"\n",encoding="utf-8")
