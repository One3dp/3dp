# 一言智造 ONE3DP · 3D打印工作站

面向家用 / 消费级 3D 打印创作者与玩家的中文资讯与工具站，由自媒体「一言智造」维护。内容只聚焦桌面级 FDM / 树脂 / 扫描等消费级设备与模型生态，不收录工业金属、航空航天等 B2B 内容。

站点：https://one3dp.github.io/3dp/
部署：GitHub Pages（`main` 分支根目录，无构建步骤，纯静态 HTML/CSS/JS）。

## 栏目

| 栏目 | 文件 | 说明 |
| --- | --- | --- |
| 每周热点 | `weekly.html` | 国内 + 国际合并页，每周六更新；分区展示资讯、模型榜、视频热点 |
| 国内每周热点 | `daily-report.html` | 南极熊、3D打印资源网等国内媒体资讯 + MakerWorld 国内区热门榜 + B站 / 抖音 / 小红书视频热点 |
| 国际每周热点 | `intl-report.html` | 国际媒体资讯 + MakerWorld 国际区 / Printables 模型榜 + YouTube 热门视频 |
| 每周趋势 | `weekly-trends.html` | 每周六 11:00 更新；硬件/软件 3 条 + 模型 3 条卡片点评，每条带「一言点评」与覆盖窗口 |
| 造物手记 | `blog.html` | 中文长文博客，分类 review / tutorial / model / notes，单篇在 `blog/` 下，转载编译注明原作者与出处 |
| 新机速测 | `new3dp.html` | 新机介绍与评测卡片入口，机器子页面如 `new3dp-h3c.html`、`new3dp-p3c.html` |
| 模型比赛 | `contests.html` | 跨平台模型比赛汇总（进行中/评审中、截止时间、每奖竞争），数据来自 MakerStats，`tools/contests-data.json` + `tools/build_contests.py` 生成 |
| 打印工具 | `index.html#tools` | 报价计算器、耗材管理等创作者小工具 |
| 资源中心 | `index.html#resources` | 耗材资料、模型比赛汇总等 |
| 社区交流 | `index.html#community` | 社区入口 |

全站统一导航：每周热点 / 每周趋势 / 造物手记 / 新机速测（`assets/site.js` 注入）。
「每日热点」已取消，`daily-hotspots.html` 与 `每日热点.html` 跳转 `weekly.html`。

## 更新节奏

- 每周六 09:00：国内、国际两期周报采集并推送各自页面，随后运行 `tools/merge_weekly.py` 重建合并页 `weekly.html` 并推送。
- 每周六 11:00：读当期合并页，挑硬件/软件 3 条 + 模型 3 条写趋势点评，推送 `weekly-trends.html`。
- 数据口径：所有卡片板块条数取 3 的倍数（资讯 9、模型榜 12、YouTube 18、视频榜 6/9、趋势 3+3），不足时向下取最接近的 3 的倍数，受限 0 条如实标注；资讯覆盖过去 7 天；模型榜与视频榜为采集时点实测数据（下载 / 点赞 / 播放量），封面下载校验后存站点本地 `assets/img/`，不热链远程图；数据源受限时在页内如实标注，不编造、不以其他榜单替代。

## 全站视觉规范

所有页面共用 `assets/site.css` + `assets/site.js`：纸白 / 墨黑 / 一抹朱橙，直角细线、无阴影，支持深浅主题（localStorage 键 `ONE3DP_theme`）。

新增页面时在 `</head>` 前引入 `assets/site.css`、在 `</body>` 前引入 `assets/site.js`（子目录用 `../assets/...`），即可自动获得统一顶栏、页脚、主题切换与回到顶部。首页 `index.html` 自带完整样式，不需要引入。

卡片统一结构：`imgbox + tag + date + h3 + 摘要 + pts chips + 来源链接`；条目从简，摘要 ≤100 字、要点 ≤3 条 × ≤40 字。

## 全站文案规范

| 项 | 统一写法 |
| --- | --- |
| 栏目名 | `每周热点` / `每周趋势` / `造物手记` / `新机速测` |
| 时间标签 | `近一周`（所有入口、按钮、副标题一致） |
| 副标题 | `近一周 · 每周更新 · 北京时间 UTC+8 · 覆盖窗口：…` |
| 页面标题 | `<栏目名> · <日期> · 3D打印工作台` |

## 维护脚本

- `tools/merge_weekly.py`：从仓库拉取 `daily-report.html` + `intl-report.html` 生成合并页 `weekly.html`，自动生成覆盖窗口。两个周六采集任务推送各自页面后都须运行并推送合并页。
- `tools/reapply-skin.py`：刷新脚本用旧模板重新生成页面后运行，补回皮肤引用、清理主标题 emoji、统一栏目名与时间口径。脚本幂等，可重复运行。

注意：GitHub Pages 多文件推送的构建会互相顶掉，尽量一次推送；推送后等最新构建完成再验证线上，数分钟内 404 / 旧版通常只是未部署完。
