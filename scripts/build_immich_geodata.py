#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-only
"""Builds a Chinese-localised Immich geodata folder from the original GeoNames sources.

Immich's reverse geocoding reads these files from /build/geodata (see server/src/repositories/
map.repository.ts in immich-app/immich):
  cities500.txt, admin1CodesASCII.txt, admin2Codes.txt, countryInfo.txt,
  ne_10m_admin_0_countries.geojson, geodata-date.txt

Translation philosophy (the same as the QuickLook plugin):
  * Mainland China: official full administrative names from the GeoNames CN dump ADM2/ADM3/ADM4
    rows (e.g. 洛阳市 / 洛龙区 / 瀍河回族区, ethnic autonomous names preserved).
  * Hong Kong / Macao / Taiwan: grouped under 中国 with the mainland official naming
    (香港特别行政区 / 澳门特别行政区 / 台湾省).
  * All other countries: only the country name and admin1 (state / province / region) name are
    Chinese (from GeoNames alternateNamesV2); city and suburb names intentionally stay English,
    because literal translations often differ from what locals, tourists and the Chinese-language
    internet actually call them (e.g. Auckland City, Mission Bay).
  * The original cities500 point set is kept unchanged (no rows added or removed, so Immich's
    nearest-point boundaries do not move).

Files produced in the geodata folder:
  * cities500.txt          CN / HK / MO / TW rows localised as above; other rows unchanged
  * admin1CodesASCII.txt   all admin1 names localised to Chinese where a GeoNames Chinese name exists
  * admin2Codes.txt        admin2 names localised to Chinese where a GeoNames Chinese name exists
  * countryInfo.txt        Country column localised to Chinese for all countries (CN/HK/MO/TW = 中国)
  * ne_10m_admin_0_countries.geojson, geodata-date.txt, README.txt
Also writes a Traditional Chinese (zh-Hant) copy of the whole geodata folder and i18n pack, built
by converting the Simplified Chinese names with OpenCC s2t (same policy, mainland official names).
Older Immich versions that read node-i18n-iso-countries langs/en.json get compatibility packs for
both scripts.

Data sources: GeoNames dumps (CC BY 4.0) and Natural Earth (public domain).
Requires: numpy, shapely, opencc-python-reimplemented, pypinyin (same as build_geo_data.py).

Usage:
  python3 scripts/build_immich_geodata.py --src .geodata-src --download
  -> writes dist/geodata/ + dist/geodata.zip, dist/geodata-zh-Hant/ + dist/geodata-zh-Hant.zip,
     dist/i18n-iso-countries/ + .zip and dist/i18n-iso-countries-zh-Hant/ + .zip
"""

import argparse
import datetime
import io
import json
import os
import shutil
import sys
import urllib.request
import zipfile

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import geodata_common as bg  # noqa: E402

GEONAMES_DUMP = "https://download.geonames.org/export/dump/"
NE10M_URL = ("https://raw.githubusercontent.com/nvkelso/natural-earth-vector/master/"
             "geojson/ne_10m_admin_0_countries.geojson")
FILES = [
    ("cities500.zip", GEONAMES_DUMP + "cities500.zip"),
    ("admin1CodesASCII.txt", GEONAMES_DUMP + "admin1CodesASCII.txt"),
    ("admin2Codes.txt", GEONAMES_DUMP + "admin2Codes.txt"),
    ("countryInfo.txt", GEONAMES_DUMP + "countryInfo.txt"),
    ("alternateNamesV2.zip", GEONAMES_DUMP + "alternateNamesV2.zip"),
    ("CN.zip", GEONAMES_DUMP + "CN.zip"),
    ("ne_10m_admin_0_countries.geojson", NE10M_URL),
]
CITY_ZH_COUNTRIES = {"CN", "HK", "MO", "TW"}
COUNTRY_ZH = {"CN": "中国", "HK": "中国", "MO": "中国", "TW": "中国"}
REGION_ZH = {"HK": "香港特别行政区", "MO": "澳门特别行政区", "TW": "台湾省"}


def ensure_files(src, download):
    os.makedirs(src, exist_ok=True)
    for name, url in FILES:
        path = os.path.join(src, name)
        if os.path.exists(path):
            continue
        if not download:
            sys.exit("Missing %s (use --download or place it in %s)" % (name, src))
        print("Downloading", url)
        tmp = path + ".part"
        urllib.request.urlretrieve(url, tmp)
        os.replace(tmp, path)


def build_cities500(src, out_path, cn_admins, hant_path=None):
    adm2, adm3, adm4 = cn_admins
    changed = 0
    total = 0
    with zipfile.ZipFile(os.path.join(src, "cities500.zip")) as z:
        with z.open("cities500.txt") as raw, \
                io.TextIOWrapper(raw, encoding="utf-8") as fin, \
                open(out_path, "w", encoding="utf-8", newline="") as fout:
            fout_hant = (open(hant_path, "w", encoding="utf-8", newline="")
                         if hant_path else None)
            try:
                for line in fin:
                    cols = line.rstrip("\n").split("\t")
                    hant_line = line
                    if len(cols) >= 15 and cols[8] in CITY_ZH_COUNTRIES:
                        total += 1
                        iso = cols[8]
                        ascii_name = cols[2].strip() or cols[1].strip()
                        zh = None
                        if iso == "CN":
                            feature = cols[7].strip()
                            short_zh = bg.choose_chinese_name(cols[3], ascii_name, prefer_full=False)
                            full_zh = bg.choose_chinese_name(cols[3], ascii_name, prefer_full=True)
                            admin1 = cols[10].strip()
                            admin2 = cols[11].strip()
                            official = None
                            if feature in ("PPLC", "PPLA", "PPLA2"):
                                official = adm2.get((admin1, admin2))
                            elif feature == "PPLA3":
                                for key_name in (short_zh, full_zh):
                                    official = official or adm3.get((admin1, admin2, key_name))
                                    official = official or adm4.get((admin1, admin2, key_name))
                            else:
                                for key_name in (short_zh, full_zh):
                                    official = official or adm4.get((admin1, admin2, key_name))
                                    official = official or adm3.get((admin1, admin2, key_name))
                            zh = official or full_zh or short_zh
                        else:
                            zh = bg.choose_chinese_name(cols[3], ascii_name)
                        if zh:
                            cols[1] = zh
                            cols[2] = zh
                            changed += 1
                            line = "\t".join(cols) + "\n"
                            if fout_hant:
                                hant_cols = list(cols)
                                hant_cols[1] = hant_cols[2] = bg.to_traditional(zh)
                                hant_line = "\t".join(hant_cols) + "\n"
                    fout.write(line)
                    if fout_hant:
                        fout_hant.write(hant_line)
            finally:
                if fout_hant:
                    fout_hant.close()
    print("cities500.txt: %d / %d China-region rows localised" % (changed, total))


def collect_wanted_ids(src):
    ids = set()
    with open(os.path.join(src, "countryInfo.txt"), encoding="utf-8") as f:
        for line in f:
            if line.startswith("#") or not line.strip():
                continue
            cols = line.rstrip("\n").split("\t")
            if len(cols) > 16 and cols[16].strip():
                ids.add(cols[16].strip())
    with open(os.path.join(src, "admin1CodesASCII.txt"), encoding="utf-8") as f:
        for line in f:
            cols = line.rstrip("\n").split("\t")
            if len(cols) > 3 and cols[3].strip():
                ids.add(cols[3].strip())
    with open(os.path.join(src, "admin2Codes.txt"), encoding="utf-8") as f:
        for line in f:
            cols = line.rstrip("\n").split("\t")
            if len(cols) > 3 and cols[3].strip():
                ids.add(cols[3].strip())
    return ids


def build_admin1(src, out_path, alt_zh, hant_path=None):
    changed = 0
    with open(os.path.join(src, "admin1CodesASCII.txt"), encoding="utf-8") as fin, \
            open(out_path, "w", encoding="utf-8", newline="") as fout:
        fout_hant = open(hant_path, "w", encoding="utf-8", newline="") if hant_path else None
        try:
            for line in fin:
                cols = line.rstrip("\n").split("\t")
                hant_line = line
                if len(cols) >= 2:
                    key = cols[0].strip()
                    iso = key.split(".", 1)[0]
                    zh = None
                    if iso == "CN":
                        zh = bg.CN_ADMIN1_ZH.get(key)
                    elif iso in REGION_ZH:
                        zh = REGION_ZH[iso]
                    elif len(cols) > 3:
                        zh = alt_zh.get(cols[3].strip())
                    if zh:
                        cols[1] = zh
                        cols[2] = zh
                        changed += 1
                        line = "\t".join(cols) + "\n"
                        if fout_hant:
                            hant_cols = list(cols)
                            hant_cols[1] = hant_cols[2] = bg.to_traditional(zh)
                            hant_line = "\t".join(hant_cols) + "\n"
                fout.write(line)
                if fout_hant:
                    fout_hant.write(hant_line)
        finally:
            if fout_hant:
                fout_hant.close()
    print("admin1CodesASCII.txt: %d rows localised" % changed)


def build_admin2(src, out_path, alt_zh, hant_path=None):
    changed = 0
    with open(os.path.join(src, "admin2Codes.txt"), encoding="utf-8") as fin, \
            open(out_path, "w", encoding="utf-8", newline="") as fout:
        fout_hant = open(hant_path, "w", encoding="utf-8", newline="") if hant_path else None
        try:
            for line in fin:
                cols = line.rstrip("\n").split("\t")
                hant_line = line
                if len(cols) > 3:
                    zh = alt_zh.get(cols[3].strip())
                    if zh:
                        cols[1] = zh
                        cols[2] = zh
                        changed += 1
                        line = "\t".join(cols) + "\n"
                        if fout_hant:
                            hant_cols = list(cols)
                            hant_cols[1] = hant_cols[2] = bg.to_traditional(zh)
                            hant_line = "\t".join(hant_cols) + "\n"
                fout.write(line)
                if fout_hant:
                    fout_hant.write(hant_line)
        finally:
            if fout_hant:
                fout_hant.close()
    print("admin2Codes.txt: %d rows localised" % changed)


def build_country_info(src, out_path, country_zh, hant_path=None):
    changed = 0
    with open(os.path.join(src, "countryInfo.txt"), encoding="utf-8") as fin, \
            open(out_path, "w", encoding="utf-8", newline="") as fout:
        fout_hant = open(hant_path, "w", encoding="utf-8", newline="") if hant_path else None
        try:
            for line in fin:
                hant_line = line
                if not line.startswith("#") and line.strip():
                    cols = line.rstrip("\n").split("\t")
                    if cols and cols[0] in country_zh:
                        zh = country_zh[cols[0]]
                        if zh:
                            cols[4] = zh
                            changed += 1
                            line = "\t".join(cols) + "\n"
                            if fout_hant:
                                hant_cols = list(cols)
                                hant_cols[4] = bg.to_traditional(zh)
                                hant_line = "\t".join(hant_cols) + "\n"
                fout.write(line)
                if fout_hant:
                    fout_hant.write(hant_line)
        finally:
            if fout_hant:
                fout_hant.close()
    print("countryInfo.txt: %d countries localised" % changed)


def build_i18n_pack(out_dir, country_zh, hant_country_zh=None):
    """Compatibility packs for older Immich versions reading i18n-iso-countries langs/en.json.

    Writes the Simplified pack as i18n-iso-countries.zip and, when hant_country_zh is given, the
    Traditional copy as i18n-iso-countries-zh-Hant.zip."""
    countries = {iso: name for iso, name in sorted(country_zh.items())
                 if name and iso not in ("AN", "CS")}
    packs = [("i18n-iso-countries", "i18n-iso-countries.zip", countries)]
    if hant_country_zh is not None:
        countries_hant = {iso: bg.to_traditional(name) for iso, name in countries.items()}
        packs.append(("i18n-iso-countries-zh-Hant", "i18n-iso-countries-zh-Hant.zip", countries_hant))
    for folder, zip_name, names in packs:
        langs_dir = os.path.join(out_dir, folder, "langs")
        os.makedirs(langs_dir, exist_ok=True)
        path = os.path.join(langs_dir, "en.json")
        with open(path, "w", encoding="utf-8") as f:
            json.dump({"locale": "en", "countries": names}, f, ensure_ascii=False, indent=2)
        zip_path = os.path.join(out_dir, zip_name)
        if os.path.exists(zip_path):
            os.remove(zip_path)
        with zipfile.ZipFile(zip_path, "w", zipfile.ZIP_DEFLATED) as z:
            z.write(path, arcname=folder + "/langs/en.json")
        print("wrote %s and %s (%d countries)" % (langs_dir, zip_path, len(names)))


def write_geodata_readme(path, traditional=False):
    lang = ("Traditional Chinese (zh-Hant) names, converted from the Simplified Chinese build "
            "with OpenCC s2t" if traditional else "Simplified Chinese names")
    text = (
        "Immich geodata with Chinese names (%s).\n" % lang +
        "Mainland China: official full administrative names (e.g. 洛阳市 / 洛龙区 / 瀍河回族区).\n"
        "Hong Kong / Macao / Taiwan: under 中国 with the mainland official naming.\n"
        "Other countries: only country and admin1 region names are Chinese; city and suburb names\n"
        "stay English on purpose (literal translations often differ from how people actually call them).\n"
        "Generated from original GeoNames dumps (CC BY 4.0) and Natural Earth (public domain).\n"
        "Mount this folder at /build/geodata in the immich-server container, e.g.\n"
        "  - ./geodata:/build/geodata\n"
        "The original cities500 point set is unchanged; only names were localised.\n")
    if traditional:
        text = bg.to_traditional(text)
    with open(path, "w", encoding="utf-8") as f:
        f.write(text)


def zip_geodata(folder, zip_path, arc_root):
    if os.path.exists(zip_path):
        os.remove(zip_path)
    with zipfile.ZipFile(zip_path, "w", zipfile.ZIP_DEFLATED) as z:
        for name in sorted(os.listdir(folder)):
            path = os.path.join(folder, name)
            if os.path.isfile(path):
                z.write(path, arcname=arc_root + "/" + name)
    print("wrote %s and %s" % (folder, zip_path))


def main():
    repo_root = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
    parser = argparse.ArgumentParser(description=__doc__,
                                     formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--src", default="/tmp/geodata",
                        help="directory containing the GeoNames / Natural Earth downloads")
    parser.add_argument("--out", default=os.path.join(repo_root, "dist", "geodata"),
                        help="output geodata folder (zipped to <out>.zip with a geodata/ root)")
    parser.add_argument("--download", action="store_true",
                        help="download missing source files into --src")
    parser.add_argument("--i18n-out", default=os.path.join(repo_root, "dist"),
                        help="output parent folder for the optional i18n-iso-countries compatibility pack")
    parser.add_argument("--skip-i18n", action="store_true", help="do not build the i18n-iso-countries packs")
    parser.add_argument("--hant-out", default=os.path.join(repo_root, "dist", "geodata-zh-Hant"),
                        help="output geodata folder for the Traditional Chinese copy")
    parser.add_argument("--skip-hant", action="store_true", help="do not build the Traditional Chinese copy")
    args = parser.parse_args()

    ensure_files(args.src, args.download)
    os.makedirs(args.out, exist_ok=True)
    hant_out = None if args.skip_hant else args.hant_out
    if hant_out:
        os.makedirs(hant_out, exist_ok=True)
    alt_zh = bg.load_alternate_zh(args.src, collect_wanted_ids(args.src))

    # Country names: CN / HK / MO / TW -> 中国; all other countries from GeoNames alternate names.
    country_zh = {}
    with open(os.path.join(args.src, "countryInfo.txt"), encoding="utf-8") as f:
        for line in f:
            if line.startswith("#") or not line.strip():
                continue
            cols = line.rstrip("\n").split("\t")
            iso = cols[0].strip()
            gid = cols[16].strip() if len(cols) > 16 else ""
            if iso in COUNTRY_ZH:
                country_zh[iso] = COUNTRY_ZH[iso]
            else:
                country_zh[iso] = alt_zh.get(gid)

    cn_admins = bg.load_cn_admin_names(args.src)
    build_cities500(args.src, os.path.join(args.out, "cities500.txt"), cn_admins,
                    os.path.join(hant_out, "cities500.txt") if hant_out else None)
    build_admin1(args.src, os.path.join(args.out, "admin1CodesASCII.txt"), alt_zh,
                 os.path.join(hant_out, "admin1CodesASCII.txt") if hant_out else None)
    build_admin2(args.src, os.path.join(args.out, "admin2Codes.txt"), alt_zh,
                 os.path.join(hant_out, "admin2Codes.txt") if hant_out else None)
    build_country_info(args.src, os.path.join(args.out, "countryInfo.txt"), country_zh,
                       os.path.join(hant_out, "countryInfo.txt") if hant_out else None)
    for out_dir, traditional in ((args.out, False), (hant_out, True)):
        if not out_dir:
            continue
        shutil.copyfile(os.path.join(args.src, "ne_10m_admin_0_countries.geojson"),
                        os.path.join(out_dir, "ne_10m_admin_0_countries.geojson"))
        now = datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%S+00:00")
        with open(os.path.join(out_dir, "geodata-date.txt"), "w", encoding="utf-8") as f:
            f.write(now + "\n")
        write_geodata_readme(os.path.join(out_dir, "README.txt"), traditional=traditional)

    # Both zips extract to a folder named geodata/ so either can be mounted at /build/geodata.
    zip_path = args.out.rstrip("/\\") + ".zip"
    zip_geodata(args.out, zip_path, os.path.basename(args.out.rstrip("/\\")))
    if hant_out:
        zip_geodata(hant_out, hant_out.rstrip("/\\") + ".zip", "geodata")
    if not args.skip_i18n:
        build_i18n_pack(args.i18n_out, country_zh, hant_country_zh=country_zh if hant_out else None)

if __name__ == "__main__":
    main()
