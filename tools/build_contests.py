#!/usr/bin/env python3
"""生成 contests.html（模型比赛汇总）。

数据源：tools/contests-data.json（MakerStats 快照，人工核对后更新）。
用法：python3 tools/build_contests.py
幂等：同一 JSON 多次运行产出逐字节一致。仅标准库。
更新数据时改 JSON 后重跑本脚本即可，不要手改 contests.html。
"""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "tools" / "contests-data.json"
OUT = ROOT / "contests.html"

TEMPLATE = r"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>模型比赛汇总 · ONE3DP</title>
<meta name="description" content="跨平台 3D 打印模型比赛汇总：MakerWorld、Printables、Nexprint、MakerOnline、Creality Cloud、Tinkercad、Cults3D、Snapmaker 的截止时间、奖项与每奖竞争程度，北京时间显示。">
<link rel="icon" type="image/png" href="assets/img/one3dp-icon.png">
<style>
.ws-brand .ws-en{display:none}
.ct-wrap{max-width:1280px;margin:0 auto;padding:0 40px 56px}
.ct-hero{border-bottom:2px solid var(--ws-ink);padding:34px 0 20px;margin-bottom:18px}
.ct-hero h1{font-size:clamp(30px,4.4vw,46px);font-weight:800;letter-spacing:-.03em;line-height:1.1;margin:0}
.ct-hero .sub{font-size:13.5px;color:var(--ws-muted);margin-top:10px;line-height:1.7}
.ct-hero .sub b{color:var(--ws-ink)}
.ct-hero .sub a{color:var(--ws-accent)}
.ct-note{font-size:13px;color:var(--ws-muted);line-height:1.8;margin:0 0 16px;max-width:860px}
.ct-note b{color:var(--ws-ink)}
.ct-bar{display:flex;flex-wrap:wrap;gap:8px;align-items:center;margin:0 0 10px}
.ct-tabs{display:flex;flex-wrap:wrap;gap:0;border:1px solid var(--ws-line)}
.ct-tabs button{background:var(--ws-surface);color:var(--ws-muted);border:none;border-right:1px solid var(--ws-line);padding:8px 14px;font-size:13.5px;cursor:pointer}
.ct-tabs button:last-child{border-right:none}
.ct-tabs button.on{background:var(--ws-ink);color:var(--ws-bg);font-weight:700}
.ct-tabs button .n{font-family:var(--ws-mono);font-size:11px;margin-left:5px;opacity:.75}
.ct-chip{background:transparent;color:var(--ws-muted);border:1px solid var(--ws-line);padding:5px 11px;font-size:12.5px;cursor:pointer}
.ct-chip.on{border-color:var(--ws-accent);color:var(--ws-accent);font-weight:700}
.ct-chip .n{font-family:var(--ws-mono);font-size:11px;margin-left:4px;opacity:.75}
.ct-tools{margin-left:auto;display:flex;flex-wrap:wrap;gap:8px;align-items:center}
.ct-tools input,.ct-tools select{padding:7px 10px;font-size:13px}
.ct-tools input{width:190px}
.ct-count{font-size:12.5px;color:var(--ws-muted);margin:6px 0 14px}
.ct-grid{display:grid;grid-template-columns:repeat(3,1fr);gap:18px}
.ccard{background:var(--ws-surface);border:1px solid var(--ws-line);display:flex;flex-direction:column;overflow:hidden}
.ccard .cov{position:relative;aspect-ratio:16/8.2;background:#fff;border-bottom:1px solid var(--ws-line-soft);overflow:hidden}
.ccard .cov img{width:100%;height:100%;object-fit:cover;display:block}
.ccard .cov .ph{position:absolute;inset:0;display:none;place-items:center;padding:18px;text-align:center;font-weight:700;font-size:17px;color:#141414;background:#fff}
.ccard .cov.noimg img{display:none}
.ccard .cov.noimg .ph{display:grid}
.ccard .bd{padding:14px 16px 16px;display:flex;flex-direction:column;gap:7px;flex:1}
.ccard .meta{display:flex;flex-wrap:wrap;gap:6px;align-items:center;font-size:11.5px}
.ccard .pf{font-family:var(--ws-mono);letter-spacing:.4px;border:1px solid var(--ws-line);padding:2px 7px;color:var(--ws-muted)}
.ccard .st{font-weight:700;color:var(--ws-accent)}
.ccard .st.judge{color:var(--ws-muted)}
.ccard h3{font-size:18px;line-height:1.35;margin:0;letter-spacing:-.01em}
.ccard .en{font-size:12px;color:var(--ws-muted);line-height:1.45;word-break:break-word}
.ccard .when{font-size:12.5px;color:var(--ws-muted);line-height:1.65}
.ccard .when b{color:var(--ws-ink);font-weight:600}
.ccard .nums{display:grid;grid-template-columns:repeat(4,1fr);border-top:1px solid var(--ws-line-soft);border-bottom:1px solid var(--ws-line-soft);padding:8px 0;margin-top:2px}
.ccard .nums div{text-align:center}
.ccard .nums .v{font-size:16px;font-weight:800;line-height:1.25}
.ccard .nums .v small{font-size:10.5px;font-weight:400;color:var(--ws-muted);display:block}
.ccard .nums .k{font-size:11px;color:var(--ws-muted)}
.ccard .prize{font-size:12.5px;line-height:1.65;color:var(--ws-ink)}
.ccard .acts{margin-top:auto;padding-top:8px;display:flex;gap:8px;align-items:center}
.ccard .go{background:var(--ws-ink);color:var(--ws-bg);font-size:13px;font-weight:700;padding:8px 16px}
.ccard .go:hover{background:var(--ws-accent);color:#fff}
.ccard details{font-size:12.5px;color:var(--ws-muted)}
.ccard summary{cursor:pointer;padding:6px 0}
.ccard details ul{margin:4px 0 6px;padding-left:18px;line-height:1.9}
.ct-empty{border:1px dashed var(--ws-line);padding:42px 20px;text-align:center;color:var(--ws-muted);font-size:14px}
.ct-agenda h3{font-size:16px;margin:26px 0 8px;padding-bottom:6px;border-bottom:1px solid var(--ws-ink)}
.ct-agenda .row{display:flex;gap:12px;align-items:baseline;padding:8px 2px;border-bottom:1px solid var(--ws-line-soft);font-size:13.5px;flex-wrap:wrap}
.ct-agenda .tm{font-family:var(--ws-mono);font-size:12px;color:var(--ws-muted);min-width:52px}
.ct-agenda .kind{font-size:11.5px;font-weight:700;color:var(--ws-accent);min-width:64px}
.ct-agenda .kind.res{color:var(--ws-muted)}
.ct-agenda .pf{font-family:var(--ws-mono);font-size:11px;color:var(--ws-muted)}
.ct-agenda a.t{font-weight:600}
.ct-agenda a.t:hover{color:var(--ws-accent)}
.ct-tl{overflow-x:auto;border:1px solid var(--ws-line);background:var(--ws-surface);padding:14px 16px}
.ct-tl-inner{min-width:860px;position:relative}
.ct-tl-axis{position:relative;height:20px;font-family:var(--ws-mono);font-size:11px;color:var(--ws-muted);margin-left:230px}
.ct-tl-axis span{position:absolute;transform:translateX(-50%);white-space:nowrap}
.ct-tl-row{display:flex;align-items:center;gap:10px;padding:4px 0;border-bottom:1px solid var(--ws-line-soft)}
.ct-tl-row .lb{width:220px;flex:none;font-size:12.5px;line-height:1.4}
.ct-tl-row .lb small{display:block;color:var(--ws-muted);font-family:var(--ws-mono);font-size:10.5px}
.ct-tl-track{position:relative;flex:1;height:14px}
.ct-tl-bar{position:absolute;top:3px;height:8px;background:var(--ws-ink)}
.ct-tl-bar.judge{background:var(--ws-accent)}
.ct-tl-tail{position:absolute;top:3px;height:8px;background:var(--ws-accent-soft);border:1px solid var(--ws-line)}
.ct-tl-today{position:absolute;top:0;bottom:0;width:2px;background:var(--ws-accent);z-index:2}
.ct-tl-today em{position:absolute;top:-2px;left:4px;font-style:normal;font-size:11px;font-weight:700;color:var(--ws-accent);white-space:nowrap}
.ct-legend{font-size:12px;color:var(--ws-muted);margin-top:10px;line-height:1.8}
.ct-faq{margin-top:44px;border-top:2px solid var(--ws-ink);padding-top:8px}
.ct-faq h2{font-size:22px;margin:14px 0 6px}
.ct-faq h3{font-size:15.5px;margin:22px 0 4px}
.ct-faq p{font-size:13.5px;color:var(--ws-muted);line-height:1.85;margin:0;max-width:900px}
.ct-faq a{color:var(--ws-accent)}
.ct-credit{margin-top:36px;border-top:1px solid var(--ws-line);padding-top:14px;font-size:12.5px;color:var(--ws-muted);line-height:1.85}
.ct-credit a{color:var(--ws-accent)}
@media(max-width:1020px){.ct-grid{grid-template-columns:repeat(2,1fr)}}
@media(max-width:680px){
 .ct-wrap{padding:0 18px 44px}
 .ct-grid{grid-template-columns:1fr}
 .ct-tools{margin-left:0;width:100%}
 .ct-tools input{flex:1;width:auto}
 .ct-tabs button{padding:8px 10px;font-size:13px}
}
</style>
<link rel="stylesheet" href="assets/site.css">
</head>
<body>
<main class="ct-wrap">
  <header class="ct-hero">
    <h1>模型比赛汇总</h1>
    <p class="sub">数据截至 <b>__ASOF_BJ__</b>（北京时间）· 来源 <a href="https://makerstats.io/makerworld-contests/" target="_blank" rel="noopener">MakerStats</a> · 本页所有时间均为北京时间</p>
  </header>
  <p class="ct-note">跨平台汇总正在进行与评审中的 3D 打印模型比赛。看懂一个数就够了：<b>每奖竞争 = 参赛数 ÷ 奖项数</b>，意思是平均多少件作品抢一个奖，<b>越低越容易中奖</b>；「预计」是按近期投稿速度推算到截止时的竞争。参赛数与奖项数为数据截至时刻的快照，投稿前请以各平台官方页规则为准。</p>

  <div class="ct-bar">
    <div class="ct-tabs" id="ctTabs" role="tablist"></div>
    <div class="ct-tools">
      <input id="ctSearch" type="search" placeholder="搜比赛 / 平台…" aria-label="搜索比赛">
      <select id="ctSort" aria-label="排序">
        <option value="close">截止最近</option>
        <option value="per">每个奖项竞争最少（现在）</option>
        <option value="proj">竞争最少（预计截止时）</option>
        <option value="prizes">奖项最多</option>
        <option value="new">最新开启</option>
      </select>
      <div class="ct-tabs" id="ctView">
        <button data-v="card" class="on">卡片</button><button data-v="agenda">日程</button><button data-v="tl">时间线</button>
      </div>
    </div>
  </div>
  <div class="ct-bar" id="ctPlatforms"></div>
  <p class="ct-count" id="ctCount"></p>
  <div id="ctMain"></div>

  <section class="ct-faq">
    <h2>常见问题</h2>
    <h3>时间是哪个时区？</h3>
    <p>本页所有时间都已换算为北京时间（UTC+8）。把鼠标停在时间上可以看到原始 UTC 时间。官方页若标注其他时区，以官方页为准。</p>
    <h3>每奖竞争怎么算？</h3>
    <p>参赛数 ÷ 奖项数。每个获奖名额都算一个奖项，包括优秀奖这类多名额奖项；人人有份的徽章或证书不算。数字越低，平均抢一个奖的作品越少。奖项数未公布的比赛显示「—」，不做推测；「预计约 N」是按近期每日新增投稿推算到截止时的每奖竞争，仅供参考。</p>
    <h3>能订阅到日历里吗？</h3>
    <p>可以。截止日历由 <a href="https://makerstats.io/makerworld-contests/" target="_blank" rel="noopener">MakerStats</a> 提供并随其页面更新：<a href="https://makerstats.io/makerworld-contests/calendar.ics">ICS 订阅文件</a> · <a href="https://calendar.google.com/calendar/r?cid=webcal%3A%2F%2Fmakerstats.io%2Fmakerworld-contests%2Fcalendar.ics" target="_blank" rel="noopener">Google 日历</a> · <a href="webcal://makerstats.io/makerworld-contests/calendar.ics">Apple 日历</a> · <a href="https://outlook.live.com/calendar/0/addfromweb?url=https%3A%2F%2Fmakerstats.io%2Fmakerworld-contests%2Fcalendar.ics" target="_blank" rel="noopener">Outlook</a>。订阅后日历会自动同步最新截止时间。</p>
    <h3>数据从哪来？是官方的吗？</h3>
    <p>本页是 ONE3DP 整理的中文汇总，数据来自独立追踪站 MakerStats，不是 MakerWorld 或任何参赛平台的官方页面，ONE3DP 与各平台也无隶属关系。参赛规则、奖项与截止时间一律以各比赛官方页为准；发现日期或奖项有误，欢迎对照官方页核对。</p>
    <h3>已经结束的比赛和获奖名单在哪看？</h3>
    <p>本页只收进行中与评审中的比赛。往期获奖名单与全部已结束比赛的归档见 MakerStats 原站的 <a href="https://makerstats.io/makerworld-contests/" target="_blank" rel="noopener">Winners / Archive</a> 页签。</p>
  </section>

  <p class="ct-credit">数据来源：<a href="https://makerstats.io/makerworld-contests/" target="_blank" rel="noopener">MakerStats — 3D printing contests</a>（参赛数、奖项数、每奖竞争与日历订阅均出自该站，中文标题与奖项说明为 ONE3DP 翻译整理）。封面图来自各平台官方 CDN。规则与奖项以各平台官方页为准。</p>
</main>
<script>
var DATA = __DATA__;
var ASOF = new Date(DATA.meta.dataAsOf);
var state = {tab:"all", platform:"", q:"", sort:"close", view:"card"};
var BJ = 8*3600*1000;
function bj(iso){ return iso ? new Date(new Date(iso).getTime()+BJ) : null; }
function pad(n){ return (n<10?"0":"")+n; }
function fmtDate(iso){ var d=bj(iso); return d ? (d.getUTCFullYear()+"年"+(d.getUTCMonth()+1)+"月"+d.getUTCDate()+"日 "+pad(d.getUTCHours())+":"+pad(d.getUTCMinutes())) : "未公布"; }
function fmtShort(iso){ var d=bj(iso); return d ? ((d.getUTCMonth()+1)+"月"+d.getUTCDate()+"日 "+pad(d.getUTCHours())+":"+pad(d.getUTCMinutes())) : "未公布"; }
function utcTitle(iso){ return iso ? ("UTC "+iso.replace("T"," ").replace("Z","")) : ""; }
function esc(s){ return String(s==null?"":s).replace(/[&<>"']/g,function(c){return {"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"}[c];}); }
function num(v){ return v==null ? "—" : v.toLocaleString("en-US"); }
function perFmt(c){
  if(c.perPrize==null) return "—";
  var v = c.perPrize<1 ? c.perPrize : Math.round(c.perPrize);
  return v + (c.perPrizeProjected!=null ? "<small>预计约 "+c.perPrizeProjected+"</small>" : "");
}
function rel(c){
  if(c.status==="judging") return c.results ? ("评审中 · 结果 "+fmtShort(c.results)) : "评审中 · 结果待公布";
  var ms = new Date(c.closes) - Date.now();
  var days = Math.ceil(ms/86400000);
  if(ms<=0) return "已截止 · 待更新";
  if(days<=0) return "今天截止";
  if(days===1) return "明天截止";
  return "还剩 "+days+" 天";
}
function bjDay(iso){ var d=bj(iso); return Date.UTC(d.getUTCFullYear(),d.getUTCMonth(),d.getUTCDate()); }
function withinWeek(c){ if(c.status!=="open") return false; var now=Date.now(); if(new Date(c.closes)<=now) return false; var diff=(bjDay(c.closes)-bjDay(new Date(now).toISOString()))/86400000; return diff>=0 && diff<=7; }
function filtered(){
  var list = DATA.contests.filter(function(c){
    if(state.tab==="open" && c.status!=="open") return false;
    if(state.tab==="week" && !withinWeek(c)) return false;
    if(state.tab==="judging" && c.status!=="judging") return false;
    if(state.platform && c.platform!==state.platform) return false;
    if(state.q){
      var hay = (c.zh+" "+c.en+" "+c.platform).toLowerCase();
      if(hay.indexOf(state.q.toLowerCase())<0) return false;
    }
    return true;
  });
  var big = 1e15;
  list.sort(function(a,b){
    if(state.sort==="close") return ((a.status==="judging")-(b.status==="judging")) || new Date(a.closes)-new Date(b.closes);
    if(state.sort==="per") return (a.perPrize==null?big:a.perPrize)-(b.perPrize==null?big:b.perPrize) || new Date(a.closes)-new Date(b.closes);
    if(state.sort==="proj"){
      var pa=a.perPrizeProjected!=null?a.perPrizeProjected:(a.perPrize==null?big:a.perPrize);
      var pb=b.perPrizeProjected!=null?b.perPrizeProjected:(b.perPrize==null?big:b.perPrize);
      return pa-pb || new Date(a.closes)-new Date(b.closes);
    }
    if(state.sort==="prizes") return (b.prizes||0)-(a.prizes||0) || new Date(a.closes)-new Date(b.closes);
    if(state.sort==="new") return new Date(b.opened)-new Date(a.opened);
    return 0;
  });
  return list;
}
function card(c){
  var detail = "<ul>"
    + "<li>开启：<span title=\""+utcTitle(c.opened)+"\">"+fmtDate(c.opened)+"</span></li>"
    + "<li>"+(c.status==="judging"?"已截止":"截止")+"：<span title=\""+utcTitle(c.closes)+"\">"+fmtDate(c.closes)+"</span></li>"
    + (c.judgingEnds ? "<li>评审结束：<span title=\""+utcTitle(c.judgingEnds)+"\">"+fmtDate(c.judgingEnds)+"</span></li>" : "")
    + "<li>结果公布："+(c.results ? "<span title=\""+utcTitle(c.results)+"\">"+fmtDate(c.results)+"</span>" : "未公布")+"</li>"
    + (c.dailyEntries!=null ? "<li>近期约每天新增 "+c.dailyEntries+" 件投稿</li>" : "")
    + (c.perPrizeProjected!=null ? "<li>预计截止时每奖竞争约 "+c.perPrizeProjected+"（按近期投稿速度推算）</li>" : "")
    + "</ul>";
  return "<article class=\"ccard\">"
    + "<div class=\"cov\"><img src=\""+esc(c.cover)+"\" alt=\"\" loading=\"lazy\" referrerpolicy=\"no-referrer\" onerror=\"this.parentNode.classList.add('noimg')\"><div class=\"ph\">"+esc(c.zh)+"</div></div>"
    + "<div class=\"bd\">"
    + "<div class=\"meta\"><span class=\"pf\">"+esc(c.platform)+"</span><span class=\"st"+(c.status==="judging"?" judge":"")+"\">"+esc(rel(c))+"</span></div>"
    + "<h3>"+esc(c.zh)+"</h3><div class=\"en\">"+esc(c.en)+"</div>"
    + "<div class=\"when\">"+(c.status==="judging"
        ? "已截止 <b title=\""+utcTitle(c.closes)+"\">"+fmtShort(c.closes)+"</b> · 结果 <b title=\""+utcTitle(c.results)+"\">"+fmtShort(c.results)+"</b>"
        : "截止 <b title=\""+utcTitle(c.closes)+"\">"+fmtShort(c.closes)+"</b> · 结果 <b title=\""+utcTitle(c.results)+"\">"+fmtShort(c.results)+"</b>")
    + "（北京时间）</div>"
    + "<div class=\"nums\">"
    + "<div><div class=\"v\">"+num(c.entries)+"</div><div class=\"k\">参赛</div></div>"
    + "<div><div class=\"v\">"+num(c.prizes)+"</div><div class=\"k\">奖项</div></div>"
    + "<div><div class=\"v\">"+perFmt(c)+"</div><div class=\"k\">每奖竞争</div></div>"
    + "<div><div class=\"v\">"+(c.dailyEntries==null?"—":"约 "+c.dailyEntries)+"</div><div class=\"k\">日增投稿</div></div>"
    + "</div>"
    + "<p class=\"prize\">"+esc(c.prizeZh)+"</p>"
    + "<div class=\"acts\"><a class=\"go\" href=\""+esc(c.url)+"\" target=\"_blank\" rel=\"noopener\">"+(c.status==="judging"?"看官方页":"去参赛")+" ↗</a></div>"
    + "<details><summary>完整时间线</summary>"+detail+"</details>"
    + "</div></article>";
}
function agenda(list){
  var evs=[];
  list.forEach(function(c){
    if(c.status==="open") evs.push({t:c.closes,kind:"投稿截止",cls:"",c:c});
    if(c.results) evs.push({t:c.results,kind:"结果公布",cls:"res",c:c});
  });
  evs.sort(function(a,b){ return new Date(a.t)-new Date(b.t); });
  if(!evs.length) return "<div class=\"ct-empty\">当前筛选下没有可排期的截止或结果日期。</div>";
  var html="<div class=\"ct-agenda\">", last="";
  evs.forEach(function(e){
    var d=bj(e.t), key=d.getUTCFullYear()+"年"+(d.getUTCMonth()+1)+"月"+d.getUTCDate()+"日";
    if(key!==last){ html+="<h3>"+key+"</h3>"; last=key; }
    html+="<div class=\"row\"><span class=\"tm\" title=\""+utcTitle(e.t)+"\">"+pad(d.getUTCHours())+":"+pad(d.getUTCMinutes())+"</span>"
      +"<span class=\"kind "+e.cls+"\">"+e.kind+"</span>"
      +"<a class=\"t\" href=\""+esc(e.c.url)+"\" target=\"_blank\" rel=\"noopener\">"+esc(e.c.zh)+"</a>"
      +"<span class=\"pf\">"+esc(e.c.platform)+"</span></div>";
  });
  return html+"</div><p class=\"ct-legend\">日程按北京时间日期分组；评审中的比赛只列结果公布日。</p>";
}
function timeline(list){
  if(!list.length) return "<div class=\"ct-empty\">当前筛选下没有比赛。</div>";
  var rows=list.slice().sort(function(a,b){ return new Date(a.closes)-new Date(b.closes); });
  var min=Math.min.apply(null,rows.map(function(c){return new Date(c.opened);}));
  var max=Math.max.apply(null,rows.map(function(c){return new Date(c.results||c.closes);}));
  var span=max-min||1;
  function pct(t){ return ((new Date(t)-min)/span*100).toFixed(2)+"%"; }
  function wid(a,b){ return Math.max(0.4,(new Date(b)-new Date(a))/span*100).toFixed(2)+"%"; }
  var axis="", d0=new Date(min);
  for(var i=0;i<14;i++){
    var d=new Date(Date.UTC(d0.getUTCFullYear(),d0.getUTCMonth()+i,1));
    if(d.getTime()<min||d.getTime()>max) continue;
    axis+="<span style=\"left:"+pct(d.toISOString())+"\">"+(d.getUTCMonth()+1)+"月</span>";
  }
  var todayPct=pct(ASOF.toISOString());
  var html="<div class=\"ct-tl\"><div class=\"ct-tl-inner\"><div class=\"ct-tl-axis\">"+axis+"</div>";
  rows.forEach(function(c){
    var tailEnd=c.results||c.closes;
    html+="<div class=\"ct-tl-row\"><div class=\"lb\"><a href=\""+esc(c.url)+"\" target=\"_blank\" rel=\"noopener\">"+esc(c.zh)+"</a><small>"+esc(c.platform)+" · "+esc(rel(c))+"</small></div>"
      +"<div class=\"ct-tl-track\">"
      +(tailEnd!==c.closes ? "<div class=\"ct-tl-tail\" style=\"left:"+pct(c.closes)+";width:"+wid(c.closes,tailEnd)+"\" title=\"评审至结果 "+fmtDate(tailEnd)+"\"></div>" : "")
      +"<div class=\"ct-tl-bar"+(c.status==="judging"?" judge":"")+"\" style=\"left:"+pct(c.opened)+";width:"+wid(c.opened,c.closes)+"\" title=\""+fmtDate(c.opened)+" 开启 · "+fmtDate(c.closes)+" 截止\"></div>"
      +"</div></div>";
  });
  html+="<div class=\"ct-tl-today\" style=\"left:calc(230px + (100% - 230px) * "+(parseFloat(todayPct)/100)+")\"><em>数据截至</em></div>";
  html+="</div></div><p class=\"ct-legend\">深色条 = 投稿期（开启 → 截止），评审中的比赛为朱橙色；浅色尾巴 = 截止 → 结果公布；竖线 = 数据截至时刻。月份刻度为北京时间。</p>";
  return html;
}
function render(){
  var list=filtered();
  document.getElementById("ctCount").textContent="共 "+list.length+" 场";
  var main=document.getElementById("ctMain");
  if(!list.length){ main.innerHTML="<div class=\"ct-empty\">没有符合条件的比赛，换个筛选试试。</div>"; return; }
  if(state.view==="agenda") main.innerHTML=agenda(list);
  else if(state.view==="tl") main.innerHTML=timeline(list);
  else main.innerHTML="<div class=\"ct-grid\">"+list.map(card).join("")+"</div>";
}
(function init(){
  var all=DATA.contests;
  var counts={all:all.length,open:0,week:0,judging:0};
  var pfCount={}, pfOpen={};
  all.forEach(function(c){
    if(c.status==="open") counts.open++; else counts.judging++;
    if(withinWeek(c)) counts.week++;
    pfCount[c.platform]=(pfCount[c.platform]||0)+1;
    if(c.status==="open") pfOpen[c.platform]=(pfOpen[c.platform]||0)+1;
  });
  var tabs=[["all","全部"],["open","进行中"],["week","一周内截止"],["judging","评审中"]];
  document.getElementById("ctTabs").innerHTML=tabs.map(function(t){
    return "<button data-tab=\""+t[0]+"\""+(t[0]==="all"?" class=\"on\"":"")+">"+t[1]+"<span class=\"n\">"+counts[t[0]]+"</span></button>";
  }).join("");
  document.getElementById("ctTabs").addEventListener("click",function(e){
    var b=e.target.closest("button"); if(!b) return;
    state.tab=b.dataset.tab;
    this.querySelectorAll("button").forEach(function(x){x.classList.toggle("on",x===b);});
    render();
  });
  var pfs=Object.keys(pfCount).sort(function(a,b){return pfCount[b]-pfCount[a];});
  document.getElementById("ctPlatforms").innerHTML="<button class=\"ct-chip on\" data-pf=\"\">全部平台</button>"+pfs.map(function(p){
    return "<button class=\"ct-chip\" data-pf=\""+esc(p)+"\">"+esc(p)+"<span class=\"n\">进行中 "+(pfOpen[p]||0)+"</span></button>";
  }).join("");
  document.getElementById("ctPlatforms").addEventListener("click",function(e){
    var b=e.target.closest("button"); if(!b) return;
    state.platform=b.dataset.pf;
    this.querySelectorAll("button").forEach(function(x){x.classList.toggle("on",x===b);});
    render();
  });
  document.getElementById("ctSearch").addEventListener("input",function(){ state.q=this.value.trim(); render(); });
  document.getElementById("ctSort").addEventListener("change",function(){ state.sort=this.value; render(); });
  document.getElementById("ctView").addEventListener("click",function(e){
    var b=e.target.closest("button"); if(!b) return;
    state.view=b.dataset.v;
    this.querySelectorAll("button").forEach(function(x){x.classList.toggle("on",x===b);});
    render();
  });
  render();
})();
</script>
<script src="assets/site.js"></script>
</body>
</html>
"""


def main() -> None:
    data = json.loads(DATA.read_text(encoding="utf-8"))
    # dataAsOf (UTC) -> 北京时间文案，如 2026年12月28日 04:43
    from datetime import datetime, timedelta, timezone

    asof_utc = datetime.fromisoformat(
        data["meta"]["dataAsOf"].replace("Z", "+00:00")
    ).astimezone(timezone.utc)
    asof_bj = asof_utc.astimezone(timezone(timedelta(hours=8)))
    asof_text = f"{asof_bj.year}年{asof_bj.month}月{asof_bj.day}日 {asof_bj:%H:%M}"
    html = TEMPLATE.replace("__ASOF_BJ__", asof_text).replace(
        "__DATA__", json.dumps(data, ensure_ascii=False, separators=(",", ":"))
    )
    OUT.write_text(html, encoding="utf-8")
    n_open = sum(1 for c in data["contests"] if c["status"] == "open")
    n_judge = sum(1 for c in data["contests"] if c["status"] == "judging")
    print(f"contests.html 已生成：{len(data['contests'])} 场（进行中 {n_open} / 评审中 {n_judge}），数据截至 {asof_text} 北京时间")


if __name__ == "__main__":
    main()
