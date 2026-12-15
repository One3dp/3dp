/* ============================================================
   ONE3DP · 3D PRINT WORKSTATION — 全站统一行为层
   为归档日报页等无导航页面补齐统一顶栏 / 页脚 / 主题切换 / 回到顶部
   不改动任何页面原有的业务逻辑
   ============================================================ */
(function () {
  'use strict';

  var me = document.currentScript;
  var src = (me && me.src) ? me.src : '';
  var match = src.match(/^(.*\/)assets\/site\.js(\?.*)?$/);
  var base = match ? match[1] : '';
  var THEME_KEY = 'ONE3DP_theme';

  function theme() {
    return document.body.getAttribute('data-theme') || 'light';
  }
  function setTheme(t) {
    document.body.setAttribute('data-theme', t);
    try { localStorage.setItem(THEME_KEY, t); } catch (e) {}
  }

  /* 归档页 / 跳转页没有主题脚本，这里统一补上持久化 */
  try {
    var saved = localStorage.getItem(THEME_KEY);
    if (!document.body.hasAttribute('data-theme') || !document.querySelector('.tbtn, .icon-btn')) {
      if (saved === 'dark' || saved === 'light') setTheme(saved);
      else if (!document.body.hasAttribute('data-theme')) setTheme('light');
    }
  } catch (e) {}

  function el(html) {
    var d = document.createElement('div');
    d.innerHTML = html;
    return d.firstElementChild;
  }

  /* ---------- 统一顶栏：仅当页面本身没有导航时注入 ---------- */
  if (!document.querySelector('.topnav, .masthead, .ws-masthead')) {
    var head = el(
      '<header class="ws-masthead">' +
        '<div class="ws-inner">' +
          '<a class="ws-brand" href="' + base + 'index.html">' +
            '<img src="' + base + 'assets/img/one3dp-icon.png" alt="一言" style="width:34px;height:34px;border-radius:50%;vertical-align:-9px;margin-right:8px">一言智造' +
            '<span class="ws-en">ONE3DP</span>' +
          '</a>' +
          '<nav class="ws-nav" aria-label="主导航">' +
            '<a href="' + base + 'daily-report.html">国内每周</a>' +
            '<a href="' + base + 'intl-report.html">国际每周</a>' +
            '<a href="' + base + 'weekly-trends.html">每周趋势</a>' +
            '<a href="' + base + 'blog.html">造物随笔</a>' +
            '<a href="' + base + 'new3dp.html">新机速测</a>' +
          '</nav>' +
          '<div class="ws-actions">' +
            '<button class="ws-btn" id="wsThemeBtn" title="切换深浅色" aria-label="切换深浅色">◐</button>' +
            '<a class="ws-btn" href="' + base + 'index.html" title="返回首页" aria-label="返回首页">↗</a>' +
          '</div>' +
        '</div>' +
      '</header>'
    );
    document.body.insertBefore(head, document.body.firstChild);
    var tb = document.getElementById('wsThemeBtn');
    if (tb) tb.addEventListener('click', function () { setTheme(theme() === 'dark' ? 'light' : 'dark'); });
  }

  /* ---------- 统一页脚 ---------- */
  if (!document.querySelector('.ws-footer')) {
    var old = document.querySelector('.footer');
    if (old) old.style.display = 'none';
    var foot = el(
      '<footer class="ws-footer">' +
        '<div class="ws-wrap">' +
          '<div class="ws-footer-top">' +
            '<div class="ws-word">MAKE IT <span>REAL.</span></div>' +
            '<div class="ws-footer-links">' +
              '<a href="https://space.bilibili.com/1384210206" target="_blank" rel="noopener">B 站</a>' +
              '<a href="https://www.douyin.com/user/self" target="_blank" rel="noopener">抖音</a>' +
              '<a href="https://www.xiaohongshu.com/user/profile/5c9d41ed000000001102b987" target="_blank" rel="noopener">小红书</a>' +
              '<a href="https://github.com/One3dp/3dp" target="_blank" rel="noopener">GitHub</a>' +
              '<a href="' + base + 'history.html">历史归档</a>' +
            '</div>' +
          '</div>' +
          '<div class="ws-meta">' +
            '<span>© 2026 一言智造 ONE3DP · 3D PRINT WORKSTATION</span>' +
            '<a href="' + base + 'index.html">返回首页 ↑</a>' +
          '</div>' +
        '</div>' +
      '</footer>'
    );
    document.body.appendChild(foot);
  }

  /* ---------- 回到顶部 ---------- */
  if (!document.querySelector('.ws-to-top')) {
    var top = el('<button class="ws-to-top" title="回到顶部" aria-label="回到顶部">↑</button>');
    document.body.appendChild(top);
    window.addEventListener('scroll', function () {
      if (window.scrollY > 480) top.classList.add('show');
      else top.classList.remove('show');
    }, { passive: true });
    top.addEventListener('click', function () {
      window.scrollTo({ top: 0, behavior: 'smooth' });
    });
  }

  /* ---------- 当前栏目高亮 ---------- */
  var here = location.pathname.split('/').pop() || 'index.html';
  document.querySelectorAll('.topnav .navtabs a, .ws-nav a').forEach(function (a) {
    var href = a.getAttribute('href') || '';
    if (href.split('#')[0].split('/').pop() === here) a.classList.add('active');
  });
})();

/* 卡片题图跳转来源 2026-12-14 */
document.addEventListener('DOMContentLoaded',function(){
  document.querySelectorAll('.card').forEach(function(card){
    var src=card.querySelector('a.src')||card.querySelector('.body a[href]');
    if(!src)return;
    var box=card.querySelector('.imgbox');
    if(box){box.style.cursor='pointer';box.addEventListener('click',function(){window.open(src.href,'_blank','noopener');});}
    var h=card.querySelector('h3');
    if(h){h.style.cursor='pointer';h.addEventListener('click',function(){window.open(src.href,'_blank','noopener');});}
  });
});

/* 模型卡题图跳转 2026-12-14 */
document.addEventListener('DOMContentLoaded',function(){
  document.querySelectorAll('.mcard,.vcard').forEach(function(card){
    var src=card.querySelector('h4 a[href],h3 a[href],a.src,.mbody a[href],.vbody a[href],.info a[href]');
    if(!src)return;
    var box=card.querySelector('.mimg,.vimg,.imgbox')||card.querySelector('img');
    if(box){box.style.cursor='pointer';box.addEventListener('click',function(){window.open(src.href,'_blank','noopener');});}
  });
});

// 红色线条图标（借鉴造物矩阵风格）
(function(){
var I={
 box:'<path d="M12 2l9 5v10l-9 5-9-5V7l9-5z"/><path d="M3 7l9 5 9-5M12 12v10"/>',
 flame:'<path d="M12 2c1 4-4 6-4 10a4.5 4.5 0 0 0 9 0c0-2-1-3.5-2-5-.3 1.2-1 2-2 2.5C13.5 6 13 4 12 2z"/>',
 trend:'<path d="M3 17l6-6 4 4 8-8"/><path d="M15 7h6v6"/>',
 pen:'<path d="M12 20h9"/><path d="M16.5 3.5a2.1 2.1 0 0 1 3 3L7 19l-4 1 1-4L16.5 3.5z"/>',
 printer:'<path d="M6 9V3h12v6"/><rect x="3" y="9" width="18" height="8" rx="2"/><path d="M6 14h12v7H6z"/>',
 tool:'<path d="M14.7 6.3a4.5 4.5 0 0 0-6 6L3 18v3h3l5.7-5.7a4.5 4.5 0 0 0 6-6L14 13l-3-3 3.7-3.7z"/>',
 download:'<path d="M12 3v12M6 11l6 6 6-6M4 21h16"/>',
 video:'<rect x="2" y="5" width="15" height="14" rx="2"/><path d="M17 10l5-3v10l-5-3"/>',
 layers:'<path d="M12 2l10 6-10 6L2 8l10-6z"/><path d="M2 14l10 6 10-6"/>',
 calc:'<rect x="5" y="2" width="14" height="20" rx="2"/><path d="M8 6h8M8 11h.01M12 11h.01M16 11h.01M8 15h.01M12 15h.01M16 15h.01"/>'
};
function ic(n){return '<span class="ws-ic"><svg viewBox="0 0 24 24">'+I[n]+'</svg></span>';}
var map=[['每周热点','flame'],['每周趋势','trend'],['行业趋势','trend'],['模型趋势','box'],['造物随笔','pen'],['新机速测','printer'],['打印工具','tool'],['常用工具','tool'],['报价','tool'],['耗材','layers'],['模型比赛','flame'],['入口','trend'],['在线工具','tool'],['切片软件','layers'],['模型网站','box'],['AI 建模','layers'],['最新文章','pen'],['机器卡片','printer'],['对照总览','layers'],['国内每周热点','flame'],['国际每周热点','flame'],['资源中心','box'],['行业资讯','flame'],['创作中心','pen'],['写作发布','pen'],['采购渠道','tool'],['社区交流','trend'],['讨论社区','trend'],['视频社区','trend'],['改造空间','tool'],['创客空间','printer']];
document.querySelectorAll('h2,h3,h4,.col-h,.sub-h').forEach(function(el){
  if(el.querySelector('.ws-ic'))return;
  var t=el.textContent;
  for(var i=0;i<map.length;i++){if(t.indexOf(map[i][0])>=0){el.insertAdjacentHTML('afterbegin',ic(map[i][1]));break;}}
});
})();

// favicon 换一言图标
(function(){var b=location.pathname.indexOf('/blog/')>=0?'../':'';var l=document.querySelector('link[rel="icon"]')||document.createElement('link');l.rel='icon';l.type='image/png';l.href=b+'assets/img/one3dp-icon.png';document.head.appendChild(l);})();
// 品牌方块换一言头像 + 红方块隐藏
(function(){var b=location.pathname.indexOf('/blog/')>=0?'../':'';
document.querySelectorAll('.ws-mark,.mark').forEach(function(m){var i=document.createElement('img');i.src=b+'assets/img/one3dp-icon.png';i.alt='一言';i.style.cssText='width:34px;height:34px;border-radius:50%;vertical-align:-9px;margin-right:8px';m.replaceWith(i);});
document.querySelectorAll('.hc-sq,.dot').forEach(function(s){s.style.display='none';});})();
// 左侧页面导航（自动收集 h2）
(function(){
  var hs=[...document.querySelectorAll('h2.sec, .sect-h h2')].filter(function(h){return h.textContent.trim().length>1;});
  if(hs.length<2)return;
  var nav=document.createElement('nav');nav.className='ws-sidenav';
  var pt=(document.querySelector('h1')||{}).textContent||'页面导航';nav.innerHTML='<div class="ws-sidenav-t">'+pt.trim()+'</div>'+hs.map(function(h,i){
    if(!h.id)h.id='sec-'+i;
    var t=h.textContent.trim().replace(/^\d+\s*/,'').replace(/[（(].*$/,'').trim();return '<a href="#'+h.id+'">'+t+'</a>';
  }).join('');
  document.body.appendChild(nav);
})();
// 首页入口卡图标
(function(){
  var P={'国内每周':'<path d="M12 2c1 4-4 6-4 10a4.5 4.5 0 0 0 9 0c0-2-1-3.5-2-5-.3 1.2-1 2-2 2.5C13.5 6 13 4 12 2z"/>','国际每周':'<circle cx="12" cy="12" r="10"/><path d="M2 12h20M12 2a15 15 0 0 1 0 20 15 15 0 0 1 0-20z"/>','每周热点':'<path d="M12 2c1 4-4 6-4 10a4.5 4.5 0 0 0 9 0c0-2-1-3.5-2-5-.3 1.2-1 2-2 2.5C13.5 6 13 4 12 2z"/>','每周趋势':'<path d="M3 17l6-6 4 4 8-8"/><path d="M15 7h6v6"/>','造物随笔':'<path d="M12 20h9"/><path d="M16.5 3.5a2.1 2.1 0 0 1 3 3L7 19l-4 1 1-4L16.5 3.5z"/>','新机速测':'<path d="M6 9V3h12v6"/><rect x="3" y="9" width="18" height="8" rx="2"/><path d="M6 14h12v7H6z"/>'};
  document.querySelectorAll('.hot-card b').forEach(function(b){
    var k=b.textContent.trim(); if(P[k]&&!b.querySelector('.ws-ic')) b.insertAdjacentHTML('afterbegin','<span class="ws-ic"><svg viewBox="0 0 24 24">'+P[k]+'</svg></span>');
  });
})();

// 导航：每周热点拆国内每周/国际每周
(function(){var b=location.pathname.indexOf('/blog/')>=0?'../':'';
document.querySelectorAll('a[href$="weekly.html"]').forEach(function(a){
  if(a.closest('.hot-stack'))return;
  if(a.textContent.trim()!=='每周热点')return;
  var a1=a.cloneNode(false);a1.href=b+'daily-report.html';a1.textContent='国内每周';a1.classList.toggle('active',location.pathname.indexOf('daily-report')>=0);
  var a2=a.cloneNode(false);a2.href=b+'intl-report.html';a2.textContent='国际每周';a2.classList.toggle('active',location.pathname.indexOf('intl-report')>=0);
  a.replaceWith(a1,a2);
});})();
