"""Build the profile panel from public repository metadata only."""
import json
from collections import Counter
from html import escape
from pathlib import Path
from urllib.request import Request, urlopen

repos = []
page = 1
while True:
    url = f"https://api.github.com/users/ZckFdy/repos?type=owner&per_page=100&page={page}"
    with urlopen(Request(url, headers={"User-Agent": "ZckFdy-profile"}), timeout=30) as res:
        batch = json.load(res)
    repos.extend(r for r in batch if not r["private"] and not r["fork"] and r["name"].lower() != "zckfdy")
    if len(batch) < 100:
        break
    page += 1

counts = Counter(r["language"] or "Unclassified" for r in repos)
assert repos
print(counts)
svg = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 960 195" width="960" height="195">',
       '<rect width="960" height="195" fill="#151d27" rx="9"/>',
       '<path d="M0 46 H960 M326 46 V195" stroke="#384657"/>',
       '<path d="M19 14 h9 l-8 17 h-9z M33 14h9l-8 17h-9z M47 14h9l-8 17h-9z" fill="#ffbf32"/>']
def label(x,y,s,size=17,color="#dfe8ef",bold=500,anchor="start"):
    svg.append(f'<text x="{x}" y="{y}" font-family="Segoe UI,Arial,sans-serif" font-size="{size}" font-weight="{bold}" fill="{color}" text-anchor="{anchor}">{escape(str(s))}</text>')

label(68,29,"GITHUB   /   PUBLIC PROJECTS",16,"#ffbf32",700)
label(934,29,"ZCKFDY    //    07",15,"#aebdcc",600,"end")
label(24,113,len(repos),54,"#ffffff",700)
label(25,146,"Repositories",19)
label(25,172,"Excludes forks and this profile",15,"#acb9c9")
label(354,78,"Primary language by repository",19,"#fff",600)
groups=counts.most_common()
if len(groups)>4:
    groups=groups[:3]+[("Other",sum(v for k,v in groups[3:]))]
x=354
for i,(lang,num) in enumerate(groups):
    color=["#ffbf32","#85bde6","#6cd2b0","#e29ac8"][i]
    w=580*num/len(repos)
    svg.append(f'<rect x="{x:.2f}" y="95" width="{max(1,w-3):.2f}" height="16" fill="{color}"/>')
    x+=w
    left=354+(i%2)*296
    top=141+(i//2)*31
    svg.append(f'<rect x="{left}" y="{top-12}" width="11" height="11" fill="{color}"/>')
    label(left+19,top,lang,17)
    label(left+263,top,num,17,color,700,"end")
svg.append('</svg>')
Path("assets/activity.svg").write_text("\n".join(svg)+"\n",encoding="utf-8")
