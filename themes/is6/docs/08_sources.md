# 来源与原始归档

## PRTS API
- `https://prts.wiki/api.php`，`action=parse&prop=wikitext|text&format=json&formatversion=2`
- 页面发现：`action=query&list=allpages&apprefix=岁的界园志异&aplimit=500`
- 请求头包含浏览器 User-Agent、Accept、Accept-Language、Referer `https://prts.wiki/`。

## 已归档页面（raw/pages）
- `raw/pages/关卡一览__活动关卡.wiki` (319,058 bytes)
- `raw/pages/岁的界园志异.wiki` (257,815 bytes)
- `raw/pages/岁的界园志异OST.wiki` (1,633 bytes)
- `raw/pages/岁的界园志异__事件一览.wiki` (208,299 bytes)
- `raw/pages/岁的界园志异__事件一览__代理人.wiki` (22,684 bytes)
- `raw/pages/岁的界园志异__关卡敌人数量速查.wiki` (9,562 bytes)
- `raw/pages/岁的界园志异__易与.wiki` (6,071 bytes)
- `raw/pages/岁的界园志异__深入探索.wiki` (40,587 bytes)
- `raw/pages/岁的界园志异__游览者列表.wiki` (31,017 bytes)
- `raw/pages/岁的界园志异__炎国干员速查.wiki` (77 bytes)
- `raw/pages/岁的界园志异__珍玩集册.wiki` (184,199 bytes)
- `raw/pages/岁的界园志异__藏钱木盒.wiki` (82,826 bytes)
- `raw/pages/岁的界园志异__见字图册.wiki` (221,145 bytes)
- `raw/pages/岁的界园志异__诡意行商.wiki` (23,618 bytes)
- `raw/pages/岁的界园志异__通宝.wiki` (4,428 bytes)
- `raw/pages/岁的界园志异__通宝图标.wiki` (1,696 bytes)
- `raw/pages/岁的界园志异__钱盒预览.wiki` (32,438 bytes)
- `raw/pages/岁的界园志异__钱盒预览__doc.wiki` (5,947 bytes)
- `raw/pages/岁的界园志异__雕伥速查.wiki` (12,246 bytes)
- `raw/pages/模板_ISEvent.wiki` (355 bytes)
- `raw/pages/模板_ISEvent__choose.wiki` (686 bytes)
- `raw/pages/模板_ISEvent__doc.wiki` (7,437 bytes)
- `raw/pages/模板_ISEvent__scene.wiki` (535 bytes)
- `raw/pages/模板_关卡装置.wiki` (11,385 bytes)
- `raw/pages/模板_收藏品.wiki` (3,251 bytes)
- `raw/pages/模板_收藏品__角标.wiki` (8,742 bytes)
- `raw/pages/模板_敌方情报.wiki` (6,074 bytes)
- `raw/pages/模板_普通关卡信息.wiki` (8,593 bytes)

## 已归档关卡页面（raw/stages）
共 97 个关卡 wikitext，索引见 `raw/stages_index.json`。

## 图片
- 收藏品/通宝图标：`https://torappu.prts.wiki/assets/roguelike_topic_itempic/{iconId}.png`
- 关卡地图：`https://torappu.prts.wiki/assets/map_preview/{关卡id}.png`
- 结局 CG / 岁时图标：PRTS 文件页经 API `imageinfo` 获取缩略图 URL。
- 下载清单见 `assets/images/manifest.json`。
