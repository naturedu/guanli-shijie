"""Build an offline, searchable reading index. Usage: python scripts/build_browser.py output.html"""

import argparse
import csv
from html import escape
import json
from pathlib import Path
import re
from urllib.parse import urlsplit


ROOT = Path(__file__).resolve().parents[1]
INPUTS = [ROOT / name for name in (
    "data/acknowledgements-2025.csv", "data/papers.csv", "references/peers.md"
)]
LINK = re.compile(r"\[([^\]\n]+)\]\((https?://[^\s)]+)\)")


def read_rows(path, fields):
    with path.open(encoding="utf-8-sig", newline="") as handle:
        reader = csv.DictReader(handle)
        missing = set(fields) - set(reader.fieldnames or [])
        if missing:
            raise ValueError(f"{path.name} 缺少列 {'、'.join(sorted(missing))}")
        rows = []
        for item in reader:
            if None in item or any(item[k] is None for k in fields):
                raise ValueError(f"{path.name} 第 {reader.line_num} 行列数错误")
            rows.append({k: item[k].strip() for k in fields})
        if not rows:
            raise ValueError(f"{path.name} 为空")
        return rows


def anchor(url, label):
    """Only allow ordinary public web links. Never put a local file URL in the page."""
    parsed = urlsplit(url)
    if (parsed.scheme not in ("https", "http") or not parsed.hostname or parsed.username
            or parsed.password or re.search(r'[\s<>"\\]', url)):
        return escape(label)
    return f'<a href="{escape(url)}" target="_blank" rel="noopener noreferrer">{escape(label)} ↗</a>'


def citation(value):
    if value.startswith(("https://", "http://")) and not re.search(r"\s", value):
        return anchor(value, "查看来源")
    doi = re.fullmatch(r"(?:doi[:：]\s*)?(10\.\d{4,9}/\S+)", value, re.I)
    if doi:
        return anchor("https://doi.org/" + doi[1], "DOI")
    output, start = [], 0
    for match in LINK.finditer(value):
        output.extend([escape(value[start:match.start()]), anchor(match[2], match[1])])
        start = match.end()
    return "".join(output) + escape(value[start:])


def load_index():
    people = read_rows(INPUTS[0], "序号 姓名 图 行 列 校对".split())
    papers = read_rows(INPUTS[1], "编号 年份 题名 作者 方法或视角 对读问题 来源 材料".split())
    for paper in papers:
        paper["来源"] = citation(paper["来源"])
        paper["姓名"] = [s.strip() for s in paper["作者"].split("、") if s.strip()]
    peers, section = [], ""
    for line in INPUTS[2].read_text(encoding="utf-8-sig").splitlines():
        line = line.strip()
        if line.startswith("## "):
            section = re.sub(r"^[一二三四五六七八九十]+、", "", line[3:])
        if not re.match(r"^\|\s*\*\*", line):
            continue
        cells = [s.strip() for s in re.split(r"(?<!\\)\|", line.strip("|"))]
        who = re.fullmatch(r"\*\*(.+?)\*\*\s*·\s*(.+)", cells[0])
        if not who or len(cells) != 3:
            raise ValueError("peers.md 中姓名行格式异常")
        peers.append(dict(姓名=who[1], 说明=who[2], 方向=section,
                          依据=citation(cells[1]), 问题=citation(cells[2])))
    if not peers:
        raise ValueError("peers.md 中没有可识别的同行记录")
    payload = json.dumps([people, peers, papers], ensure_ascii=False, separators=(",", ":"))
    if re.search(r"(?i)(?:file:/|[a-z]:[\\/]+(?:users|documents and settings)[\\/]|/(?:home|users)/)", payload):
        raise ValueError("输入内容中含本机路径，请先移除")
    return payload.replace("<", r"\u003c")


PAGE = r"""<!doctype html>
<html lang="zh-CN"><head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<meta name="referrer" content="no-referrer">
<meta http-equiv="Content-Security-Policy" content="default-src 'none'; script-src 'unsafe-inline'; style-src 'unsafe-inline'; base-uri 'none'; form-action 'none'">
<title>《管理世界》外审致谢与论文索引</title>
<style>
:root{--ink:#183831;--jade:#086453;--paper:#f7f6f0;--muted:#53665e;--line:#d6dcd4;--accent:#9f4124}
*{box-sizing:border-box}
body{background:var(--paper);color:var(--ink);margin:0;font:16px/1.7 system-ui,"Microsoft YaHei",sans-serif}
main{max-width:1170px;margin:auto;padding:0 30px 34px}
header{border-top:5px solid var(--ink);padding:25px 0 20px}
.top,.split,.bar,.pager,.links{display:flex;align-items:center;justify-content:space-between;gap:12px;flex-wrap:wrap}
.top{font-size:14px;color:var(--muted);letter-spacing:.07em}
.tag{background:#e3ede6;padding:3px 12px;border-radius:4px;color:var(--jade)}
h1,h2,h3{font-family:"Songti SC","Noto Serif CJK SC",SimSun,serif;line-height:1.4;margin:0}
h1{font-size:clamp(26px,4vw,42px);margin:16px 0 10px;letter-spacing:.02em}
h2{font-size:23px}h3{font-size:20px}p{margin:7px 0}a{color:var(--jade);text-underline-offset:4px}
button,input,select{color:inherit;font:inherit}button,select{cursor:pointer;background:none;border:none}
:focus-visible{outline:3px solid #e29854;outline-offset:3px}
.note{border-left:3px solid #bd5936;padding-left:12px;color:#73412e;font-size:15px}
.links{justify-content:flex-start;font-size:14px;gap:18px}
.search{background:#fff;border:1px solid #a5b9ae;border-radius:7px;display:flex;align-items:center;gap:12px;padding:12px 16px}
.search:focus-within{box-shadow:0 0 0 2px var(--jade)}
.search svg{flex-shrink:0}
#q{min-width:0;width:100%;flex:1;border:0;outline:0;background:none;font-size:17px}
.search label{display:flex;align-items:center;white-space:nowrap;font-size:15px}
input[type=checkbox]{accent-color:var(--jade);width:17px;height:17px;margin-right:7px}
.reset{color:var(--jade);font-weight:600;padding:2px 10px}
.hint,.meta,footer,.pager{font-size:14px;color:var(--muted)}
.hint{margin:7px 0 18px}
nav{display:flex;border-bottom:1px solid #bfcfc5;gap:24px}
nav button{padding:10px 5px;border-bottom:3px solid transparent;font-weight:600;display:flex;align-items:center;gap:8px}
nav button[aria-pressed=true]{border-color:var(--jade);color:var(--jade)}
nav span{font:600 14px/1.6 system-ui;font-variant-numeric:tabular-nums;background:#e2e9e3;border-radius:4px;padding:0 8px}
nav button[aria-pressed=true] span{color:#fff;background:var(--jade)}
.bar{margin:15px 0 10px}.bar select,.pager button,.outline{padding:5px 12px;border:1px solid #b3c6bb;font-size:14px;border-radius:5px}
button:hover:not(:disabled){background:#e7f1eb}button:disabled{opacity:.45;cursor:default}
.paper,.peer,.table,.blank{background:#fff;border:1px solid var(--line);border-radius:7px;overflow:hidden}
table{width:100%;border-collapse:collapse;font-variant-numeric:tabular-nums;text-align:left}
th{background:#e9eee9;font-size:14px}th,td{padding:10px 15px}td{border-top:1px solid #e5e9e5}
tbody tr:hover{background:#fbfbf6}.num{color:var(--muted);font:14px ui-monospace,monospace}
.name{font-weight:650;font-size:17px}.jump{color:var(--jade);text-decoration:underline;text-underline-offset:4px;padding:0 2px}
.pending{color:var(--accent);font-weight:600}.empty{color:#899790}
.cards{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:14px}
.peer,.paper{padding:19px 21px;overflow-wrap:anywhere;display:flex;flex-direction:column;gap:9px}
.peer p,.paper p{margin:0;font-size:15px}.challenge{border-top:1px solid var(--line);padding-top:9px}
.challenge strong{color:var(--accent);margin-right:.7em}
.paper .split:last-child,.peer .split:last-child{margin-top:auto;padding-top:6px;font-size:14px}
.byline{font-size:15px} .byline button{margin:0 3px 3px 0}
.blank{padding:34px 15px;text-align:center}.pager{justify-content:center;padding:19px 0}.pager[hidden]{display:none}
footer{margin-top:22px;padding-top:16px;border-top:1px solid var(--line)}
@media(max-width:760px){
main{padding:0 15px 25px}header{padding:16px 0}.top,.meta,.hint,.note,footer{font-size:13px}
.cards{grid-template-columns:1fr}.search{flex-wrap:wrap;gap:7px;padding:10px 12px}.search label{order:3;width:100%}
#q{font-size:16px}.reset{padding:2px 3px}nav{gap:0;justify-content:space-between}nav button{font-size:14px;gap:4px;padding:8px 2px}
nav span{padding:0 4px;font-size:13px}.peer,.paper{padding:16px}
.table{background:none;border:0}.table table,.table tbody{display:block}thead{position:absolute;clip:rect(0,0,0,0);overflow:hidden}
tr{display:grid;grid-template-columns:auto 1fr auto;gap:4px 10px;padding:12px;background:white;border:1px solid var(--line);border-radius:6px;margin-bottom:8px;align-items:center}
td{padding:0;border:0;font-size:14px}td:nth-child(3){grid-column:1/3;grid-row:2}td:nth-child(4){grid-column:3;grid-row:1;text-align:right}
td:nth-child(5){grid-column:3;grid-row:2;text-align:right}td:nth-child(6){grid-column:1/4}
td.empty{display:none}.pager{gap:8px}.pager button{padding:5px 8px}
}
</style></head>
<body><main>
<header>
<div class="top"><span>投稿研究资料　/　独立整理</span><span class="tag">离线检索</span></div>
<h1>《管理世界》外审致谢与论文索引</h1>
<p class="note">2025 年度致谢仅记录姓名。同名不能确认身份，也无法判断某篇稿件的匿名审稿人或送审概率。自查题由整理者拟定。</p>
</header>
<div class="links" style="margin-bottom:15px"><a href="https://github.com/naturedu/guanli-shijie/blob/main/references/index-guide.md" target="_blank" rel="noopener noreferrer">名单出处与校对说明 ↗</a><a href="https://github.com/naturedu/guanli-shijie/blob/main/references/rehearsals.md" target="_blank" rel="noopener noreferrer">三份模拟审稿示范 ↗</a></div>
<div class="search" role="search">
<svg width="21" height="21" viewBox="0 0 24 24" fill="none" stroke="#086453" stroke-width="2" aria-hidden="true"><circle cx="10" cy="10" r="7"/><path d="m15.5 15.5 6 6"/></svg>
<input id="q" aria-label="检索姓名、题名、主题或年份" placeholder="检索姓名、题名、主题或年份" autocomplete="off">
<label><input id="exact" type="checkbox">精确姓名</label><button id="reset" class="reset">重置</button>
</div>
<div class="hint">选择姓名可查看同名记录。勾选精确姓名时，仅匹配完整姓名和论文作者。点击各栏目切换结果。</div>
<nav aria-label="资料分类">
<button data-view="0">外审致谢 <span></span></button>
<button data-view="1">专题同行 <span></span></button>
<button data-view="2">论文选读 <span></span></button>
</nav>
<div class="bar"><div class="meta" id="status" role="status"></div><select id="filter" aria-label="筛选本栏"></select></div>
<div id="results"></div>
<div class="pager" id="pager" hidden><button id="prev">上一页</button><span id="page"></span><button id="next">下一页</button></div>
<footer><div class="links">
<a href="https://github.com/naturedu/guanli-shijie/blob/main/references/author-cases.md" target="_blank" rel="noopener noreferrer">作者投稿与退修经历 ↗</a>
<a href="https://github.com/naturedu/guanli-shijie/blob/main/references/case-study.md" target="_blank" rel="noopener noreferrer">案例研究方法 ↗</a>
</div><p>编号沿用原图录入顺序。专题同行按研究方向选取，论文只覆盖选读范围。未匹配到同名记录时，不能据此判断某人是否参与过评审或发表过其他研究。</p>
<p>检索全部在本页完成。标有 ↗ 的链接需联网打开。</p></footer>
<noscript>请使用启用 JavaScript 的浏览器打开此本地文件以检索资料。</noscript>
</main><script>
"use strict";
const data = __DATA__;
const $ = id => document.getElementById(id), tabs = [...document.querySelectorAll("nav button")];
const esc = s => String(s).replaceAll("&","&amp;").replaceAll("<","&lt;").replaceAll(">","&gt;").replaceAll('"',"&quot;");
const clean = s => s.normalize("NFKC").replace(/\s+/g,"").toLowerCase();
const names = r => (Array.isArray(r.姓名) ? r.姓名 : [r.姓名]).map(clean);
const index = data.map((rows,v)=>rows.map(r=>({
  r, names:names(r), text:clean((v===0?r.姓名:Object.values(r).join(" ")).replace(/<[^>]*>/g,""))
})));
const fields = ["校对","方向","年份"], options = ["全部校对状态","全部方向","全部年份"];
const sizes = [30,14,10], totals = data.map(rows=>rows.length);
let view=0, page=0, active=0;
function count(v,name){return index[v].filter(i=>i.names.includes(clean(name))).length}
function jump(v,name,label){
  return '<button class="jump" data-to="'+v+'" data-name="'+esc(name)+'">'+esc(label)+'</button>';
}
function spot(v){return /^图/.test(v)?v:"图"+v}
function roster(rows){
  return '<div class="table"><table><thead><tr><th>录入序</th><th>姓名</th><th>原图位置</th><th>校对</th><th>专题</th><th>论文作者同名</th></tr></thead><tbody>'+
  rows.map(r=>{
    const n=r.姓名,p=count(2,n),a=count(1,n);
    return '<tr><td class="num">'+esc(r.序号)+'</td><td class="name">'+jump(0,n,n)+'</td><td>'+esc(spot(r.图)+' · '+r.行+' 行 '+r.列+' 列')+
    '</td><td class="'+(/[待疑未]/.test(r.校对)?"pending":"meta")+'">'+esc(r.校对||"未标注")+
    '</td><td'+(a?">"+jump(1,n,"同行资料"):' class="empty">—')+
    '</td><td'+(p?">"+jump(2,n,p+" 篇同名"):' class="empty">—')+'</td></tr>';
  }).join("")+'</tbody></table></div>';
}
function peer(r){
  const n=r.姓名,p=count(2,n);
  return '<article class="peer"><div class="meta">'+esc(r.方向)+'</div><div class="split"><h2>'+esc(n)+'</h2><span class="meta">'+esc(r.说明)+'</span></div>'+
    '<p>'+r.依据+'</p><p class="challenge"><strong>自查</strong>'+r.问题+'</p><div class="split">'+
    (count(0,n)?jump(0,n,"定位致谢姓名"):"未见同名致谢")+(p?jump(2,n,p+" 篇作者同名"):"")+'</div></article>';
}
function paper(r){
  const authors=r.姓名.map(n=>jump(count(0,n)?0:2,n,n+(count(0,n)?"〔致谢同名〕":""))).join(" ");
  return '<article class="paper"><div class="split meta"><span>'+esc(r.年份)+' 年　·　'+esc(r.编号)+'</span><span>'+esc(r.方法或视角)+'</span></div>'+
    '<h3>'+esc(r.题名)+'</h3><div class="byline">'+authors+'</div><p class="challenge"><strong>对读</strong>'+esc(r.对读问题)+'</p>'+
    '<div class="split"><span class="meta">'+esc(r.材料)+'</span>'+r.来源+'</div></article>';
}
function setFilter(){
  const entries=[...new Set(data[view].map(r=>r[fields[view]]).filter(Boolean))];
  if(view===2)entries.sort().reverse();
  $("filter").replaceChildren(new Option(options[view],""),
    ...entries.map(s=>new Option(s,s)));
  $("filter").hidden=entries.length<2;
}
function render(auto=false){
  const q=clean($("q").value),exact=$("exact").checked;
  const lists=index.map(arr=>arr.filter(i=>!q||(exact?i.names.includes(q):i.text.includes(q))).map(i=>i.r));
  if(auto && !lists[view].length && lists.some(arr=>arr.length)){
    view=lists.findIndex(arr=>arr.length);setFilter();
  }
  tabs.forEach((tab,i)=>{
    tab.setAttribute("aria-pressed",String(i===view));
    tab.querySelector("span").textContent=lists[i].length;
  });
  const f=$("filter").value, rows=lists[view].filter(r=>!f||r[fields[view]]===f);
  const size=sizes[view], start=page*size, end=Math.min(start+size,rows.length);
  active=Math.ceil(rows.length/size);
  $("status").textContent=(rows.length?"显示 "+(start+1)+"–"+end+" 条　":"")+
     "匹配 "+rows.length+" 条　·　本栏共 "+totals[view]+" 条";
  const slice=rows.slice(start,end);
  $("results").innerHTML=!rows.length?'<div class="blank">本栏没有匹配结果。可切换栏目、放宽筛选或重置检索。</div>':
    view===0?roster(slice):'<div class="cards">'+slice.map(view===1?peer:paper).join("")+'</div>';
  $("pager").hidden=active<=1;
  $("page").textContent=(page+1)+" / "+active;
  $("prev").disabled=!page;$("next").disabled=page+1>=active;
}
function topResults(){document.querySelector("nav").scrollIntoView({block:"start"})}
function switchView(i){view=i;page=0;setFilter();render()}
function search(){page=0;$("filter").value="";render(true)}
tabs.forEach((tab,i)=>tab.onclick=()=>switchView(i));
$("q").oninput=search;$("exact").onchange=search;
$("reset").onclick=()=>{$("q").value="";$("exact").checked=false;switchView(0);$("q").focus()};
$("filter").onchange=()=>{page=0;render()};
$("prev").onclick=()=>{if(page>0){page--;render();topResults()}};
$("next").onclick=()=>{if(page+1<active){page++;render();topResults()}};
$("results").onclick=e=>{
  const button=e.target.closest("button[data-to]");
  if(!button)return;
  $("q").value=button.dataset.name;$("exact").checked=true;
  switchView(Number(button.dataset.to));document.querySelector(".search").scrollIntoView({block:"start"});
};
switchView(0);
</script></body></html>
"""


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="生成《管理世界》离线资料检索页")
    parser.add_argument("output", type=Path, help="输出的 .html 文件")
    args = parser.parse_args()
    target = args.output.resolve()
    if target.suffix.lower() not in (".htm", ".html"):
        parser.error("请指定 .html 或 .htm 输出文件")
    page = PAGE.replace("__DATA__", load_index())
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(page, encoding="utf-8")
    print(f"已生成 {target.name}")
