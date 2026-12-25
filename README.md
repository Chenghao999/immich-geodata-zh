# immich-geodata-zh

[![License: GPL-3.0](https://img.shields.io/badge/License-GPLv3-blue.svg)](LICENSE)
[![Latest release](https://img.shields.io/github/v/release/Chenghao999/immich-geodata-zh?label=release)](https://github.com/Chenghao999/immich-geodata-zh/releases/latest)
[![Update geodata](https://github.com/Chenghao999/immich-geodata-zh/actions/workflows/update.yml/badge.svg)](https://github.com/Chenghao999/immich-geodata-zh/actions/workflows/update.yml)
[![Immich](https://img.shields.io/badge/Immich-v4.0.1%2B-blue)](https://github.com/immich-app/immich)

**按实用主义思路制作的 Immich 中文地理数据（简体 / 繁体）** —— 只翻译真正有通行中文说法的部分，不硬翻会让当地人和中文用户都看不懂的地名。

简体中文 · [繁體中文](README.zh-TW.md) · [English summary](#english-summary) · 数据来源：GeoNames（CC BY 4.0）+ Natural Earth（公有领域）

---

## 为什么我要这样做

我有海外生活经历，深知很多地名的“字面翻译”和实际叫法差距很大：

- 在新西兰，**Mission Bay** 当地居民、游客和中文互联网都直接叫 **Mission Bay**，没有人叫它「教会湾」；
- **Auckland City** 大家直接叫 **City**，而不是翻译出来的「奥克兰大都会」；
- 类似地，很多英语地区的街区、小镇、海湾、公园名，中文里并没有通行的译名；硬翻虽然字面“正确”，但当地人看不懂、游客不看英文也对不上、中文互联网上也搜不到。

因此本项目遵循一条很简单的原则：

> **中文地区（中国大陆、香港、澳门、台湾）完整显示中文；其他国家和地区只汉化国家名与省/州（admin1）一级，城市与区/街道保留英文原名。**

具体来说：

| 地区 | 处理方式 | 示例 |
| --- | --- | --- |
| **中国大陆** | **全部汉化**，使用官方行政区划全称（含市 / 区 / 县 / 街道及民族自治全称） | `中国 / 浙江省 / 杭州市 / 米市巷街道`、`中国 / 河南省 / 洛阳市 / 洛龙区`、`瀍河回族区` |
| **香港 / 澳门 / 台湾** | 归入 **中国**，按大陆官方命名完整中文 | `中国 / 香港特别行政区 / 香港 / 旺角`、`中国 / 澳门特别行政区 / 澳门 / 大堂区`、`中国 / 台湾省 / 台北 / 内湖` |
| **其他国家** | **只汉化国家 + 州/省/地区（admin1）**；城市与区/街道保留英文 | `日本 / 东京都 / Tokyo / Kabukicho`、`美国 / 加利福尼亚州 / San Francisco / Mission District`、`新西兰 / 奥克兰大区 / Auckland / Mission Bay` |

城市与街区不翻译是有意的设计，不是没做完。名字是给人看的：如果当地人、游客和中文社区都不这么叫，翻译出来只会增加困惑。

## 和 immich-geodata-cn 的对照

[ZingLix/immich-geodata-cn](https://github.com/ZingLix/immich-geodata-cn) 是一个优秀的中文地理数据项目，本项目有相同的使用方式，但翻译策略与数据来源不同：

| 方面 | immich-geodata-cn | **immich-geodata-zh（本项目）** |
| --- | --- | --- |
| 数据来源 | 高德 / Nominatim 在线 API + GeoNames | **只用原始 GeoNames / Natural Earth dump**，不调用在线 API、不复制第三方整理好的数据 |
| 中国大陆 | 高德 / Nominatim 标准化为 1–4 级行政区，可按粒度生成；会过滤行、增加额外数据点 | 官方行政区划全称（GeoNames `CN.txt` 的 ADM2 / ADM3 / ADM4），**不增删 `cities500` 数据点** |
| 港澳台 | 支持汉化 | 统一归入中国，按大陆官方命名 |
| 其他国家 | 城市名也普遍翻译成中文 | **只汉化国家与 admin1 省/州**；城市与区/街道**保留英文原名** |
| 点集与边界 | 会过滤 admin1 缺失的行、追加全量数据，最近点边界会随之变化 | **保持 Immich 原始 `cities500` 点集不变**，不会改变最近点归属边界 |
| 兼容性 | geodata + i18n-iso-countries | geodata + i18n-iso-countries（旧版 Immich 兼容包） |

## 兼容最新 Immich

本项目的数据文件格式与 **Immich v4.0.1（当前 Latest）** 的 `/build/geodata` 读取方式一致（参考 `immich-app/immich` 的 `server/src/repositories/map.repository.ts`）：

- `cities500.txt` — 原始点集不变；中国大陆 / 港澳台替换为中文名
- `admin1CodesASCII.txt` — 所有国家可用的 admin1 省/州名汉化（2,346 行）
- `admin2Codes.txt` — admin2 名称汉化（6,772 行）
- `countryInfo.txt` — 所有国家名汉化（251 个国家；CN / HK / MO / TW 均为 `中国`）
- `ne_10m_admin_0_countries.geojson` — Natural Earth 国界多边形（原样复制）
- `geodata-date.txt` — 数据时间戳

同时提供 **`i18n-iso-countries.zip`**（`i18n-iso-countries/langs/en.json`，250 个国家中文化），用于兼容仍从 `node-i18n-iso-countries` 读取国家名的旧版 Immich。

### 简体中文 / 繁體中文

Immich 的 geodata 每种名称只有一个显示字段，不能根据界面语言自动切换地名，所以本项目同时提供两套独立数据包，按需要下载其中一套：

| 版本 | geodata | i18n 兼容包（旧版 Immich） | 说明 |
| --- | --- | --- | --- |
| 简体中文 | `geodata.zip` | `i18n-iso-countries.zip` | 默认版本，数据由 GeoNames 中文名与大陆官方行政区划全称生成 |
| 繁體中文 | `geodata-zh-Hant.zip` | `i18n-iso-countries-zh-Hant.zip` | 由简体版通过 OpenCC `s2t` 转换字符，翻译范围和命名规则完全相同：`中國` / `香港特別行政區` / `澳門特別行政區` / `臺灣省`，`洛陽市` / `洛龍區` / `瀍河回族區` |

两个 geodata 压缩包解压后都是 `geodata/` 文件夹，**二选一**挂载到 `/build/geodata` 即可；切换语言版本后同样需要重新执行一次 metadata extraction。

### 安装

1. 从 Releases 下载所需语言的 geodata 包（简体 `geodata.zip`，繁體 `geodata-zh-Hant.zip`）与对应的 i18n 兼容包并解压。
2. 在 Immich 的 `docker-compose.yml` 中挂载（以官方 `immich-server` 镜像为例）：

```yaml
volumes:
  - ./geodata:/build/geodata
  - ./i18n-iso-countries/langs:/usr/src/app/server/node_modules/i18n-iso-countries/langs
```

3. 重启 Immich，让服务重新导入 geodata（日志中会出现 `10000 geodata records imported`）。
4. **已有照片需要重新执行一次 metadata extraction**（Immich 管理后台的 Jobs → Extract metadata），因为旧地名已经写入 `asset_exif` 表，不会自动刷新。

> 数据只改了名称，没有增删点，因此不会改变照片归属的最近点/边界。若不想重新导入，也可以只替换文件后重新跑 metadata extraction。

### 从源码构建

```bash
python3 -m pip install -r requirements.txt
python3 scripts/build_immich_geodata.py --src .geodata-src --download
```

输出在 `dist/`：

- `dist/geodata/` 与 `dist/geodata.zip`（简体中文；解压后为 `geodata/` 文件夹）
- `dist/geodata-zh-Hant/` 与 `dist/geodata-zh-Hant.zip`（繁體中文；解压后同样是 `geodata/` 文件夹）
- `dist/i18n-iso-countries/` 与 `dist/i18n-iso-countries.zip`（旧版 Immich 简体兼容包）
- `dist/i18n-iso-countries-zh-Hant/` 与 `dist/i18n-iso-countries-zh-Hant.zip`（旧版 Immich 繁體兼容包）

如果只需要简体版，可加 `--skip-hant`。

首次运行需要下载 GeoNames dump（约 250 MB），之后会复用 `.geodata-src/` 缓存。也可以用 `--src <已有数据目录>` 离线构建。

GitHub Actions 会在每周一自动检查更新并重新生成 `auto-release`（也可在 Actions 页面手动触发 `workflow_dispatch`）。

## 翻译细节

- **中国大陆**：从 GeoNames `CN.zip` 的 `ADM2 / ADM3 / ADM4` 官方名称中提取带行政后缀的全称，匹配 `cities500` 的对应地点：
  - 地级市 / 直辖市：`洛阳市`、`杭州市`、`北京市`
  - 区 / 县：`洛龙区`、`西湖区`、`东城区`
  - 街道 / 镇：`米市巷街道`
  - 民族自治地区保留完整名称：`瀍河回族区`
  - 省份使用官方全称表（`浙江省`、`河南省`、`新疆维吾尔自治区` 等）。
- **其他国家与 admin1**：从 GeoNames `alternateNamesV2` 按 geonameid 匹配中文名（优先 `preferred`、非 `short`、非口语 / 历史名）；匹配不到的保持英文，不猜测翻译。
- **城市 / 街区（非中文地区）**：一律保留 `cities500` 原始英文名；这是本项目的核心原则。
- **繁体版**：在简体版生成后，用 OpenCC `s2t` 将所有中文名称转换为繁体（与 QuickLook 插件一致），不改变翻译范围；大陆官方命名同样按繁体字符输出：`中國` / `香港特別行政區` / `澳門特別行政區` / `臺灣省`、`洛陽市` / `洛龍區` / `瀍河回族區`。
- 数据结构、中文名来源与 QuickLook Photo EXIF Preview 插件完全一致；插件也使用同一套翻译规则。

## 数据来源与许可

- **GeoNames**（<https://www.geonames.org/>）：`cities500.zip`、`admin1CodesASCII.txt`、`admin2Codes.txt`、`countryInfo.txt`、`alternateNamesV2.zip`、`CN.zip`，许可 **CC BY 4.0** —— 本项目保留 GeoNames 署名。
- **Natural Earth**（<https://www.naturalearthdata.com/>）：`ne_10m_admin_0_countries.geojson`，**公有领域**。
- 本项目代码以 **GNU General Public License v3.0（GPL-3.0）** 发布（见 `LICENSE`）。
- 生成的数据文件（`geodata*.zip`、`i18n-iso-countries*.zip`）源自 GeoNames（CC BY 4.0，保留署名）与 Natural Earth（公有领域），遵循各自的上游许可。
- 本项目不包含也不调用高德 / Nominatim / 任何在线地理编码 API 的数据。

## 已知限制

- `cities500` 只收录人口大于 500 的居民点；偏远地区仍按 Immich 25 km 规则回退到国家边界。
- 部分小地区在 GeoNames 中没有中文名，会回退英文。
- 不修改 Immich 的最近点算法：飞地 / 小国（如梵蒂冈）以及边境地区仍可能出现归属误差，这是 Immich 本身的行为。
- 中国大陆部分地点在 GeoNames 中只有拼音或别名不完整时，会按既有数据回退英文。

## English summary

**immich-geodata-zh** provides Chinese geodata for Immich (Simplified and Traditional) with a pragmatic translation policy. Mainland China uses **official full Chinese administrative names** (e.g. `洛阳市 / 洛龙区 / 瀍河回族区`) from the GeoNames China dump; Hong Kong / Macao / Taiwan are grouped under 中国 with the mainland official naming. For **all other countries only the country and admin1 (state / province) names are Chinese** — city and suburb names deliberately stay English, because literal translations often differ from what locals, tourists and the Chinese-language internet actually call them (e.g. **Auckland City** is called "City", not 奥克兰大都会; **Mission Bay** is called Mission Bay, not 教会湾). The original `cities500` point set is kept unchanged, so nearest-point boundaries do not move. Two packages are published: Simplified (`geodata.zip`) and Traditional (`geodata-zh-Hant.zip`, converted with OpenCC `s2t`, with `i18n-iso-countries-zh-Hant.zip` for older Immich versions); extract whichever one you need to `geodata/` and mount it at `/build/geodata`. Data sources are only the original GeoNames dumps (CC BY 4.0) and Natural Earth (public domain); no AMap / Nominatim or third-party curated geodata is used. The code is licensed under **GPL-3.0**. The layout matches Immich v4.0.1 (`/build/geodata`); `i18n-iso-countries` compatibility packs are included for older versions.
