# immich-geodata-zh

[![License: GPL-3.0](https://img.shields.io/badge/License-GPLv3-blue.svg)](LICENSE)
[![Latest release](https://img.shields.io/github/v/release/Chenghao999/immich-geodata-zh?label=release)](https://github.com/Chenghao999/immich-geodata-zh/releases/latest)
[![Update geodata](https://github.com/Chenghao999/immich-geodata-zh/actions/workflows/update.yml/badge.svg)](https://github.com/Chenghao999/immich-geodata-zh/actions/workflows/update.yml)
[![Immich](https://img.shields.io/badge/Immich-v4.0.1%2B-blue)](https://github.com/immich-app/immich)

**按實用主義思路製作的 Immich 中文地理數據（簡體 / 繁體）** —— 只翻譯真正有通行中文說法的部分，不硬翻會讓當地人和中文用戶都看不懂的地名。

[簡體中文](README.md) · 繁體中文 · [English summary](#english-summary) · 數據來源：GeoNames（CC BY 4.0）+ Natural Earth（公有領域）

---

## 為什麼我要這樣做

我有海外生活經歷，深知很多地名的“字面翻譯”和實際叫法差距很大：

- 在新西蘭，**Mission Bay** 當地居民、遊客和中文互聯網都直接叫 **Mission Bay**，沒有人叫它「教會灣」；
- **Auckland City** 大家直接叫 **City**，而不是翻譯出來的「奧克蘭大都會」；
- 類似地，很多英語地區的街區、小鎮、海灣、公園名，中文裡並沒有通行的譯名；硬翻雖然字面“正確”，但當地人看不懂、遊客不看英文也對不上、中文互聯網上也搜不到。

因此本項目遵循一條很簡單的原則：

> **中文地區（中國大陸、香港、澳門、臺灣）完整顯示中文；其他國家和地區只漢化國家名與省/州（admin1）一級，城市與區/街道保留英文原名。**

具體來說：

| 地區 | 處理方式 | 示例 |
| --- | --- | --- |
| **中國大陸** | **全部漢化**，使用官方行政區劃全稱（含市 / 區 / 縣 / 街道及民族自治全稱） | `中國 / 浙江省 / 杭州市 / 米市巷街道`、`中國 / 河南省 / 洛陽市 / 洛龍區`、`瀍河回族區` |
| **香港 / 澳門 / 臺灣** | 歸入 **中國**，按大陸官方命名完整中文 | `中國 / 香港特別行政區 / 香港 / 旺角`、`中國 / 澳門特別行政區 / 澳門 / 大堂區`、`中國 / 臺灣省 / 臺北 / 內湖` |
| **其他國家** | **只漢化國家 + 州/省/地區（admin1）**；城市與區/街道保留英文 | `日本 / 東京都 / Tokyo / Kabukicho`、`美國 / 加利福尼亞州 / San Francisco / Mission District`、`新西蘭 / 奧克蘭大區 / Auckland / Mission Bay` |

城市與街區不翻譯是有意的設計，不是沒做完。名字是給人看的：如果當地人、遊客和中文社區都不這麼叫，翻譯出來只會增加困惑。

## 和 immich-geodata-cn 的對照

[ZingLix/immich-geodata-cn](https://github.com/ZingLix/immich-geodata-cn) 是一個優秀的中文地理數據項目，本項目有相同的使用方式，但翻譯策略與數據來源不同：

| 方面 | immich-geodata-cn | **immich-geodata-zh（本項目）** |
| --- | --- | --- |
| 數據來源 | 高德 / Nominatim 在線 API + GeoNames | **只用原始 GeoNames / Natural Earth dump**，不調用在線 API、不復制第三方整理好的數據 |
| 中國大陸 | 高德 / Nominatim 標準化為 1–4 級行政區，可按粒度生成；會過濾行、增加額外數據點 | 官方行政區劃全稱（GeoNames `CN.txt` 的 ADM2 / ADM3 / ADM4），**不增刪 `cities500` 數據點** |
| 港澳臺 | 支持漢化 | 統一歸入中國，按大陸官方命名 |
| 其他國家 | 城市名也普遍翻譯成中文 | **只漢化國家與 admin1 省/州**；城市與區/街道**保留英文原名** |
| 點集與邊界 | 會過濾 admin1 缺失的行、追加全量數據，最近點邊界會隨之變化 | **保持 Immich 原始 `cities500` 點集不變**，不會改變最近點歸屬邊界 |
| 兼容性 | geodata + i18n-iso-countries | geodata + i18n-iso-countries（舊版 Immich 兼容包） |

## 兼容最新 Immich

本項目的數據文件格式與 **Immich v4.0.1（當前 Latest）** 的 `/build/geodata` 讀取方式一致（參考 `immich-app/immich` 的 `server/src/repositories/map.repository.ts`）：

- `cities500.txt` — 原始點集不變；中國大陸 / 港澳臺替換為中文名
- `admin1CodesASCII.txt` — 所有國家可用的 admin1 省/州名漢化（2,346 行）
- `admin2Codes.txt` — admin2 名稱漢化（6,772 行）
- `countryInfo.txt` — 所有國家名漢化（251 個國家；CN / HK / MO / TW 均為 `中國`）
- `ne_10m_admin_0_countries.geojson` — Natural Earth 國界多邊形（原樣複製）
- `geodata-date.txt` — 數據時間戳

同時提供 **`i18n-iso-countries.zip`**（`i18n-iso-countries/langs/en.json`，250 個國家中文化），用於兼容仍從 `node-i18n-iso-countries` 讀取國家名的舊版 Immich。

### 簡體中文 / 繁體中文

Immich 的 geodata 每種名稱只有一個顯示字段，不能根據界面語言自動切換地名，所以本項目同時提供兩套獨立數據包，按需要下載其中一套：

| 版本 | geodata | i18n 兼容包（舊版 Immich） | 說明 |
| --- | --- | --- | --- |
| 簡體中文 | `geodata.zip` | `i18n-iso-countries.zip` | 默認版本，數據由 GeoNames 中文名與大陸官方行政區劃全稱生成 |
| 繁體中文 | `geodata-zh-Hant.zip` | `i18n-iso-countries-zh-Hant.zip` | 由簡體版通過 OpenCC `s2t` 轉換字符，翻譯範圍和命名規則完全相同：`中國` / `香港特別行政區` / `澳門特別行政區` / `臺灣省`，`洛陽市` / `洛龍區` / `瀍河回族區` |

兩個 geodata 壓縮包解壓後都是 `geodata/` 文件夾，**二選一**掛載到 `/build/geodata` 即可；切換語言版本後同樣需要重新執行一次 metadata extraction。

### 安裝

1. 從 Releases 下載所需語言的 geodata 包（簡體 `geodata.zip`，繁體 `geodata-zh-Hant.zip`）與對應的 i18n 兼容包並解壓。
2. 在 Immich 的 `docker-compose.yml` 中掛載（以官方 `immich-server` 鏡像為例）：

```yaml
volumes:
  - ./geodata:/build/geodata
  - ./i18n-iso-countries/langs:/usr/src/app/server/node_modules/i18n-iso-countries/langs
```

3. 重啟 Immich，讓服務重新導入 geodata（日誌中會出現 `10000 geodata records imported`）。
4. **已有照片需要重新執行一次 metadata extraction**（Immich 管理後臺的 Jobs → Extract metadata），因為舊地名已經寫入 `asset_exif` 表，不會自動刷新。

> 數據只改了名稱，沒有增刪點，因此不會改變照片歸屬的最近點/邊界。若不想重新導入，也可以只替換文件後重新跑 metadata extraction。

### 從源碼構建

```bash
python3 -m pip install -r requirements.txt
python3 scripts/build_immich_geodata.py --src .geodata-src --download
```

輸出在 `dist/`：

- `dist/geodata/` 與 `dist/geodata.zip`（簡體中文；解壓後為 `geodata/` 文件夾）
- `dist/geodata-zh-Hant/` 與 `dist/geodata-zh-Hant.zip`（繁體中文；解壓後同樣是 `geodata/` 文件夾）
- `dist/i18n-iso-countries/` 與 `dist/i18n-iso-countries.zip`（舊版 Immich 簡體兼容包）
- `dist/i18n-iso-countries-zh-Hant/` 與 `dist/i18n-iso-countries-zh-Hant.zip`（舊版 Immich 繁體兼容包）

如果只需要簡體版，可加 `--skip-hant`。

首次運行需要下載 GeoNames dump（約 250 MB），之後會複用 `.geodata-src/` 緩存。也可以用 `--src <已有數據目錄>` 離線構建。

GitHub Actions 會在每週一自動檢查更新並重新生成 `auto-release`（也可在 Actions 頁面手動觸發 `workflow_dispatch`）。

## 翻譯細節

- **中國大陸**：從 GeoNames `CN.zip` 的 `ADM2 / ADM3 / ADM4` 官方名稱中提取帶行政後綴的全稱，匹配 `cities500` 的對應地點：
  - 地級市 / 直轄市：`洛陽市`、`杭州市`、`北京市`
  - 區 / 縣：`洛龍區`、`西湖區`、`東城區`
  - 街道 / 鎮：`米市巷街道`
  - 民族自治地區保留完整名稱：`瀍河回族區`
  - 省份使用官方全稱表（`浙江省`、`河南省`、`新疆維吾爾自治區` 等）。
- **其他國家與 admin1**：從 GeoNames `alternateNamesV2` 按 geonameid 匹配中文名（優先 `preferred`、非 `short`、非口語 / 歷史名）；匹配不到的保持英文，不猜測翻譯。
- **城市 / 街區（非中文地區）**：一律保留 `cities500` 原始英文名；這是本項目的核心原則。
- **繁體版**：在簡體版生成後，用 OpenCC `s2t` 將所有中文名稱轉換為繁體（與 QuickLook 插件一致），不改變翻譯範圍；大陸官方命名同樣按繁體字符輸出：`中國` / `香港特別行政區` / `澳門特別行政區` / `臺灣省`、`洛陽市` / `洛龍區` / `瀍河回族區`。
- 數據結構、中文名來源與 QuickLook Photo EXIF Preview 插件完全一致；插件也使用同一套翻譯規則。

## 數據來源與許可

- **GeoNames**（<https://www.geonames.org/>）：`cities500.zip`、`admin1CodesASCII.txt`、`admin2Codes.txt`、`countryInfo.txt`、`alternateNamesV2.zip`、`CN.zip`，許可 **CC BY 4.0** —— 本項目保留 GeoNames 署名。
- **Natural Earth**（<https://www.naturalearthdata.com/>）：`ne_10m_admin_0_countries.geojson`，**公有領域**。
- 本項目代碼以 **GNU General Public License v3.0（GPL-3.0）** 發佈（見 `LICENSE`）。
- 生成的數據文件（`geodata*.zip`、`i18n-iso-countries*.zip`）源自 GeoNames（CC BY 4.0，保留署名）與 Natural Earth（公有領域），遵循各自的上游許可。
- 本項目不包含也不調用高德 / Nominatim / 任何在線地理編碼 API 的數據。

## 已知限制

- `cities500` 只收錄人口大於 500 的居民點；偏遠地區仍按 Immich 25 km 規則回退到國家邊界。
- 部分小地區在 GeoNames 中沒有中文名，會回退英文。
- 不修改 Immich 的最近點算法：飛地 / 小國（如梵蒂岡）以及邊境地區仍可能出現歸屬誤差，這是 Immich 本身的行為。
- 中國大陸部分地點在 GeoNames 中只有拼音或別名不完整時，會按既有數據回退英文。

## English summary

**immich-geodata-zh** provides Chinese geodata for Immich (Simplified and Traditional) with a pragmatic translation policy. Mainland China uses **official full Chinese administrative names** (e.g. `洛陽市 / 洛龍區 / 瀍河回族區`) from the GeoNames China dump; Hong Kong / Macao / Taiwan are grouped under 中國 with the mainland official naming. For **all other countries only the country and admin1 (state / province) names are Chinese** — city and suburb names deliberately stay English, because literal translations often differ from what locals, tourists and the Chinese-language internet actually call them (e.g. **Auckland City** is called "City", not 奧克蘭大都會; **Mission Bay** is called Mission Bay, not 教會灣). The original `cities500` point set is kept unchanged, so nearest-point boundaries do not move. Two packages are published: Simplified (`geodata.zip`) and Traditional (`geodata-zh-Hant.zip`, converted with OpenCC `s2t`, with `i18n-iso-countries-zh-Hant.zip` for older Immich versions); extract whichever one you need to `geodata/` and mount it at `/build/geodata`. Data sources are only the original GeoNames dumps (CC BY 4.0) and Natural Earth (public domain); no AMap / Nominatim or third-party curated geodata is used. The code is licensed under **GPL-3.0**. The layout matches Immich v4.0.1 (`/build/geodata`); `i18n-iso-countries` compatibility packs are included for older versions.
