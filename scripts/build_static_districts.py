#!/usr/bin/env python3
"""Static ecological district pages: 206 districts x 5 languages = 1,030.

Generated in CI by scripts/stage_site.py into _site/district/ (not
committed), plus the full sitemap.xml. Canonical page is Uzbek Latin
(latest orthography, Law ZRU-1184); variants .uzc/.kaa/.ru/.en.
Karakalpak district names unsourced (0/206): Uzbek Latin fallback,
never invented. Namangan city+district grid values are combined and
labelled. Boundaries candidate research geometry, not official.
v1.0.0 citations: headline rows show period/year + unit only, no
per-indicator source names; one discreet Sources link per page to
../data.html#sources (full citations once there); the headline
caveat stays in the row.
"""
import html, json, os, re, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BASE = "https://sobirbe.github.io/ochiq-ecoatlas"
LANGS = [  # key, suffix, hreflang, html lang, name field, label key
    ("uz", "", "uz", "uz", "name_uz_lat", "uz-Latn"),
    ("uzc", ".uzc", "uz-Cyrl", "uz-Cyrl", "name_uz_cyrl", "uz-Cyrl"),
    ("kaa", ".kaa", "kaa", "kaa", "name_uz_lat", "kaa"),
    ("ru", ".ru", "ru", "ru", "name_ru", "ru"),
    ("en", ".en", "en", "en", "name_en", "en"),
]
HEADLINES = [  # indicator id, decimals
    ("pm25_exposure_population_weighted", 1),
    ("chelsa_temperature_july_1981_2010", 1),
    ("vegetation_fraction_sentinel", 1),
    ("land_degradation_share_sdg1531", 1),
    ("baseline_water_stress", 2),
    ("population_context", 0),
    ("district_area_context", 0),
]
T = {
 "site": ["Oçiq EcoAtlas", "Очиқ EcoAtlas", "Ashıq EcoAtlas", "Открытый EcoAtlas", "Ochiq EcoAtlas"],
 "env": ["atrof-muhiti", "атроф-муҳити", "qorshaǵan ortalıǵı", "окружающая среда", "environment"],
 "headline": ["Asosiy ekologik körsatkiçlar", "Асосий экологик кўрсаткичлар", "Tiykarǵı ekologiyalıq kórsetkishler", "Ключевые экологические показатели", "Headline ecological indicators"],
 "profile": ["Interaktiv profil", "Интерактив профил", "Interaktiv profil", "Интерактивный профиль", "Interactive profile"],
 "report": ["Ekologik tahliliy hisobot", "Экологик таҳлилий ҳисобот", "Ekologiyalıq analitikalıq esabat", "Экологический аналитический отчёт", "Ecological analytical report"],
 "source": ["Manba", "Манба", "Derek", "Источник", "Source"],
 "period": ["Davr", "Давр", "Dáwir", "Период", "Period"],
 "nodata": ["Maʼlumot yöq", "Маълумот йўқ", "Maǵlıwmat joq", "Нет данных", "No data"],
 "combined": ["Namangan şahri va tumani birlaştirilgan (setka yiğindisi)", "Наманган шаҳри ва тумани бирлаштирилган (сетка йиғиндиси)", "Namangan qalası hám rayonu birlestirilgen (setka jıyındısı)", "Город Наманган и район объединены (агрегация по сетке)", "Namangan city and district combined (grid aggregate)"],
 "kaa_note": ["", "", "Rayon atları ózbek latınında: qaraqalpaqsha atlar ele dereklenbegen (0/206), oylap tabılmaydı.", "", ""],
 "cite": ["Iqtibos", "Иқтибос", "Sıltama", "Цитирование", "Citation"],
 "note": ["Har bir raqamda davr körsatilgan; töliq iqtiboslar Maʼlumotlar sahifasida. Çegaralar tadqiqot geometriyasi, rasmiy emas. Yetişmayotgan maʼlumot nol bilan töldirilmaydi.",
          "Ҳар бир рақамда давр кўрсатилган; тўлиқ иқтибослар Маълумотлар саҳифасида. Чегаралар тадқиқот геометрияси, расмий эмас. Етишмаётган маълумот ноль билан тўлдирилмайди.",
          "Hár bir sanda dáwir kórsetilgen; tolıq sıltamalar Maǵlıwmatlar betinde. Shegaralar izertlew geometriyası, rásmiy emes. Jetispeytuǵın maǵlıwmat nol menen toltırılmaydı.",
          "У каждой цифры указан период; полные ссылки — на странице данных. Границы — исследовательская геометрия, не официальная. Отсутствующие данные не заменяются нулями.",
          "Every figure shows its period; full citations are on the Data page. Boundaries are candidate research geometry, not official. Missing data is never filled with zero."],
 "nation": ["Özbekiston", "Ўзбекистон", "Ózbekstan", "Узбекистан", "Uzbekistan"],
 "loc_july": ["Iyul örtaça harorati (1981–2010)", "Июл ўртача ҳарорати (1981–2010)", "Iyul ortasha temperaturası (1981–2010)", "Средняя температура июля (1981–2010)", "Mean July temperature (1981–2010)"],
 "loc_open": ["Oçiş →", "Очиш →", "Ashıw →", "Открыть →", "Open →"],
 "loc_tap": ["Oçiş uçun yana bosing", "Очиш учун яна босинг", "Ashıw ushın qayta basıń", "Нажмите ещё раз, чтобы открыть", "Tap again to open"],
 "people": ["kişi", "киши", "adam", "человек", "people"],
 "sources": ["Manbalar", "Манбалар", "Derekler", "Источники", "Sources"],
 "candidate_geometry": ["nomzod geometriya", "номзод геометрия",
   "kandidat geometriya", "кандидатная геометрия", "candidate geometry"],
 # Headline caveats stay beside the figure (v0.9.1); full citations
 # live once on the Data page. Keyed by indicator id.
 "caveat_pm25_exposure_population_weighted": [
   "Sunʼiy yöldoşdan modellaştirilgan, aholi böyiça vaznlangan.",
   "Сунъий йўлдошдан моделлаштирилган, аҳоли бўйича вазнланган.",
   "Jasalma joldastan modellestirilgen, xalıq boyınsha salmaqlanǵan.",
   "Модельная спутниковая оценка, взвешенная по населению.",
   "Modelled satellite estimate, population-weighted."],
 "caveat_chelsa_temperature_july_1981_2010": [
   "Modellaştirilgan, stansiya ölçovi emas; baza ERA5 1991–2020 dan farq qiladi.",
   "Моделлаштирилган, станция ўлчови эмас; база ERA5 1991–2020 дан фарқ қилади.",
   "Modellestirilgen, stanciya ólshewi emes; baza ERA5 1991–2020 dan parıq qıladı.",
   "Модельная оценка, не станционное измерение; база отличается от ERA5 1991–2020.",
   "Modelled, not a station observation; baseline differs from ERA5 1991–2020."],
 "caveat_vegetation_fraction_sentinel": [
   "Ekin maydonlari ham kiradi.", "Экин майдонлари ҳам киради.",
   "Egin maydanları da kiredi.", "Пашня включена.", "Cropland is included."],
 "caveat_land_degradation_share_sdg1531": [
   "Modellaştirilgan; rasmiy UNCCD hisoboti emas.",
   "Моделлаштирилган; расмий UNCCD ҳисоботи эмас.",
   "Modellestirilgen; rásmiy UNCCD esabatı emes.",
   "Модельная оценка; не официальная отчётность UNCCD.",
   "Modelled; not official UNCCD reporting."],
 "caveat_baseline_water_stress": [
   "Modellaştirilgan havza, maydon böyiça taqsimlangan — tumanda ölçanmagan.",
   "Моделлаштирилган ҳавза, майдон бўйича тақсимланган — туманда ўлчанмаган.",
   "Modellestirilgen basseyn, maydan boyınsha bólistirilgen — rayonda ólshenbegen.",
   "Модельный бассейн, распределён по площади — в районе не измерялся.",
   "Modelled basin allocated by area — not measured in the district."],
 "caveat_district_area_context": [
   "Nomzod çegara geometriyasidan (ODbL) — rasmiy maydon emas.",
   "Номзод чегара геометриясидан (ODbL) — расмий майдон эмас.",
   "Kandidat shegara geometriyasınan (ODbL) — rásmiy maydan emes.",
   "Из кандидатной геометрии границ (ODbL) — не официальная площадь.",
   "From candidate boundary geometry (ODbL) — not an official area."],
}

def slugify(s):
    s = s.lower()
    for a, b in [("ö", "o"), ("ğ", "g"), ("ş", "sh"), ("ç", "ch")]:
        s = s.replace(a, b)
    s = re.sub(r"['‘’ʼʻ]", "", s)
    return re.sub(r"[^a-z0-9]+", "-", s).strip("-")

def load(rel):
    with open(os.path.join(ROOT, rel), encoding="utf-8") as fh:
        return json.load(fh)

def rings(geom):
    if geom["type"] == "Polygon":
        return [geom["coordinates"][0]]
    return [p[0] for p in geom["coordinates"]]

def _dp(pts, tol):
    """Douglas-Peucker on an open polyline (panel units)."""
    if len(pts) <= 2:
        return pts
    keep = [False] * len(pts)
    keep[0] = keep[-1] = True
    stack = [(0, len(pts) - 1)]
    while stack:
        a, b = stack.pop()
        if b - a < 2:
            continue
        ax, ay = pts[a]; bx, by = pts[b]
        dx, dy = bx - ax, by - ay
        norm = (dx * dx + dy * dy) ** 0.5 or 1e-9
        best, bi = tol, -1
        for i in range(a + 1, b):
            px, py = pts[i]
            dist = abs(dy * px - dx * py + bx * ay - by * ax) / norm
            if dist > best:
                best, bi = dist, i
        if bi > 0:
            keep[bi] = True
            stack.append((a, bi)); stack.append((bi, b))
    return [p for p, k in zip(pts, keep) if k]

def _dp_closed(core, tol):
    """DP on a closed ring (no repeated closing point): split at the
    point farthest from the first so the seam is not a forced corner."""
    if len(core) <= 3:
        return core
    x0, y0 = core[0]
    k = max(range(len(core)),
            key=lambda i: (core[i][0] - x0) ** 2 + (core[i][1] - y0) ** 2)
    if k == 0:
        return core
    return _dp(core[:k + 1], tol)[:-1] + _dp(core[k:] + [core[0]], tol)[:-1]

def _encode(pts):
    """Compact integer path: shorter of absolute (implicit lineto)
    and relative (l) encodings. pts are integer (x, y), ring open."""
    absolute = "M" + " ".join(f"{x} {y}" for x, y in pts) + "Z"
    rel, prev = "", pts[0]
    for x, y in pts[1:]:
        for v in (x - prev[0], y - prev[1]):
            t = str(v)
            if rel and not t.startswith("-") and rel[-1].isdigit():
                rel += " "
            rel += t
        prev = (x, y)
    relative = f"M{pts[0][0]} {pts[0][1]}l{rel}Z"
    return absolute if len(absolute) <= len(relative) else relative

def _ring_path(projected, tol):
    core = projected[:-1] if len(projected) > 1 \
        and projected[0] == projected[-1] else projected
    def rounded(pts):
        out = []
        for x, y in pts:
            p = (round(x), round(y))
            if not out or out[-1] != p:
                out.append(p)
        if len(out) > 1 and out[0] == out[-1]:
            out.pop()
        return out
    pts = rounded(_dp_closed(core, tol) if len(core) > 2 else core)
    if len(pts) < 3:
        # Tiny ring collapsed by simplification/rounding: fall back
        # to the full rounded source ring so it never disappears.
        pts = rounded(core)
    return _encode(pts) if pts else ""

def paths(feats, bbox, W, H, tol=0.5):
    """Project source rings to panel units, simplify with
    Douglas-Peucker at tol panel units (v0.9.0: nation 0.75
    (~0.5 rendered px on the small inset), region 0.75, district 0.5 — replaces stride decimation, which
    kept ~1 point per 20/60/110 regardless of shape), integer
    coordinates, compact encoding."""
    x0, x1, y0, y1 = bbox
    sc = min(W / (x1 - x0 or 1), H / (y1 - y0 or 1)) * 0.96
    ox, oy = (W - (x1 - x0) * sc) / 2, (H - (y1 - y0) * sc) / 2
    out = {}
    for f in feats:
        seg_all = []
        for r in rings(f["geometry"]):
            projected = [(ox + (p[0] - x0) * sc,
                          H - (oy + (p[1] - y0) * sc)) for p in r]
            seg_all.append(_ring_path(projected, tol))
        out[f["properties"]["map_group"]] = "".join(seg_all)
    return out

def bbox_of(feats, pad=0.0):
    pts = [p for f in feats for r in rings(f["geometry"]) for p in r]
    xs = [p[0] for p in pts]; ys = [p[1] for p in pts]
    dx, dy = (max(xs) - min(xs)) * pad, (max(ys) - min(ys)) * pad
    return (min(xs) - dx, max(xs) + dx, min(ys) - dy, max(ys) + dy)

_LOC_CACHE = {}
_PANEL_CACHE = {}  # nation paths once, region paths once per region
def _centroid(feat):
    """Area centroid of the largest polygon ring."""
    best, ba = None, -1
    for r in rings(feat["geometry"]):
        a = cx = cy = 0.0
        for i in range(len(r) - 1):
            cr = r[i][0] * r[i+1][1] - r[i+1][0] * r[i][1]
            a += cr; cx += (r[i][0] + r[i+1][0]) * cr
            cy += (r[i][1] + r[i+1][1]) * cr
        if abs(a) > ba:
            ba = abs(a); best = (cx / (3 * a), cy / (3 * a)) if a else r[0]
    return best

def locator(geo, code, region_code, li, name, rname, dlabels, rlabels,
            slugs=None, suffix="", tips=None):
    """Locator v5, same contract as the profile/report (assets/app.js):
    small nation map top-left, small region map top-right, district +
    region names centred between them (above the district map),
    enlarged district dominant and centred below with muted labelled
    neighbours; no caption under the district panel."""
    if code not in _LOC_CACHE:
        _LOC_CACHE[code] = _locator(geo, code, region_code)
    out = _LOC_CACHE[code]
    out = out.replace("{NATION}", html.escape(T["nation"][li]))
    out = out.replace("{NAME}", html.escape(name))
    out = out.replace("{RNAME}", html.escape(rname))
    out = re.sub(r"\{D:(\d+)\}",
                 lambda m: html.escape(dlabels.get(m.group(1), "")), out)
    out = re.sub(r"\{R:(\d+)\}",
                 lambda m: html.escape(rlabels.get(m.group(1), "")), out)
    # Neighbour interactivity (v0.8.3): static -> static, same
    # language. Href slug + language suffix; tooltip headline lines
    # (PM2.5 / July temperature / population) joined by | for
    # assets/locator.js and by "; " in title/aria-label.
    slugs, tips = slugs or {}, tips or {}
    out = out.replace("{SUF}", suffix)
    out = out.replace("{OPEN}", html.escape(T["loc_open"][li], quote=True))
    out = out.replace("{TAP}", html.escape(T["loc_tap"][li], quote=True))
    out = re.sub(r"\{SLUG:(\d+)\}",
                 lambda m: slugs.get(m.group(1), ""), out)
    out = re.sub(r"\{TIPPLAIN:(\d+)\}",
                 lambda m: html.escape(
                     tips.get(m.group(1), "").replace("|", "; "),
                     quote=True), out)
    out = re.sub(r"\{TIP:(\d+)\}",
                 lambda m: html.escape(tips.get(m.group(1), ""),
                                       quote=True), out)
    return out

def _locator(geo, code, region_code):
    feats = geo["features"]
    mine = [f for f in feats if code in f["properties"]["map_group"].split("+")]
    sibs = [f for f in feats if f["properties"]["map_group"][:4] == region_code]
    if "nat" not in _PANEL_CACHE:
        # 0.75 panel units on the 300-wide inset (~200px rendered)
        # is ~0.5 rendered px; 0.5 panel units missed the size target.
        _PANEL_CACHE["nat"] = paths(feats, bbox_of(feats), 300, 190, 0.75)
    if region_code not in _PANEL_CACHE:
        _PANEL_CACHE[region_code] = paths(sibs, bbox_of(sibs), 300, 190, 0.75)
    nat, reg = _PANEL_CACHE["nat"], _PANEL_CACHE[region_code]
    # District frame: tight crop on the main polygons, expanded to the
    # 1000x580 panel aspect (mirrors drawLocator in assets/app.js).
    W, H = 1000, 580
    polys = [r for f in mine for r in rings(f["geometry"])]
    areas = []
    for r in polys:
        areas.append(abs(sum(r[i][0]*r[i+1][1] - r[i+1][0]*r[i][1]
                             for i in range(len(r)-1)) / 2))
    tot = sum(areas) or 1
    keep = [r for r, a in zip(polys, areas) if a >= tot * 0.03] or polys
    pts = [p for r in keep for p in r]
    x0, x1 = min(p[0] for p in pts), max(p[0] for p in pts)
    y0, y1 = min(p[1] for p in pts), max(p[1] for p in pts)
    import math
    kx = math.cos((y0 + y1) / 2 * math.pi / 180)
    fw, fh = (x1 - x0) * kx * 1.16, (y1 - y0) * 1.16
    if fw / fh < W / H:
        fw = fh * W / H
    else:
        fh = fw * H / W
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    frame = (cx - fw / (2 * kx), cx + fw / (2 * kx), cy - fh / 2, cy + fh / 2)
    near = [f for f in feats
            if not (bbox_of([f])[1] < frame[0] or bbox_of([f])[0] > frame[1]
                    or bbox_of([f])[3] < frame[2] or bbox_of([f])[2] > frame[3])]
    # Projector matching paths(): uniform scale, centred.
    fx0, fx1, fy0, fy1 = frame
    sc = min(W / (fx1 - fx0), H / (fy1 - fy0)) * 0.96
    ox, oy = (W - (fx1 - fx0) * sc) / 2, (H - (fy1 - fy0) * sc) / 2
    proj = lambda p: (ox + (p[0] - fx0) * sc, H - (oy + (p[1] - fy0) * sc))
    big = paths(near, frame, W, H, 0.5)
    feats_by_group = {f["properties"]["map_group"]: f for f in feats}
    def svg(w, h, pd, cls, label, extra=""):
        parts = []
        for g, d in pd.items():
            codes = g.split("+")
            # Fill classes in assets/style.css (v0.9.0), not inline
            # style=fill per path (~232 paths/page): lf0 selected,
            # lf1 nation/own region, lf2 nation/other, lf3 region
            # inset, lf4 district panel/same region, lf5 district
            # panel/other region. On the <a>; the path inherits.
            if code in codes:
                fill_cls = "lf0"
            elif cls == "nat" and g[:4] == region_code:
                fill_cls = "lf1"
            elif cls == "nat":
                fill_cls = "lf2"
            elif cls == "reg":
                fill_cls = "lf3"
            elif g[:4] == region_code:
                fill_cls = "lf4"
            else:
                fill_cls = "lf5"
            # Neighbour link: enlarged panel + region inset carry the
            # full headline tooltip; the small nation inset is
            # name-only (picking map, keeps page weight down).
            # data-code/data-label/data-tip only on the enlarged
            # panel: assets/locator.js queries .loc-district only,
            # so the insets carry none (v0.9.0); data-open/data-tap
            # are hoisted to the district panel svg below. All 232
            # links, titles and aria-labels are kept.
            c0 = codes[0]
            if cls == "nat":
                title = f"{{D:{c0}}}"
                aria = f"{{D:{c0}}}. {{OPEN}}"
                data = ""
            elif cls == "reg":
                title = f"{{D:{c0}}} — {{TIPPLAIN:{c0}}}"
                aria = f"{{D:{c0}}} — {{TIPPLAIN:{c0}}}. {{OPEN}}"
                data = ""
            else:
                title = f"{{D:{c0}}} — {{TIPPLAIN:{c0}}}"
                aria = f"{{D:{c0}}} — {{TIPPLAIN:{c0}}}. {{OPEN}}"
                px, py = proj(_centroid(feats_by_group[g]))
                data = (f' data-code={c0} data-label="{{D:{c0}}}"'
                        f' data-tip="{{TIP:{c0}}}"'
                        f' data-cx={px / w * 100:.1f}'
                        f' data-cy={py / h * 100:.1f}')
            # Enlarged-panel links keep loc-neighbour (locator.js);
            # insets use the short ln class (same CSS). Unquoted
            # href/class/data values are valid HTML and save
            # ~30 bytes x ~232 links per page.
            a_cls = "loc-neighbour" if cls == "big" else "ln"
            parts.append(
                f'<a class="{a_cls} {fill_cls}" '
                f'href={{SLUG:{c0}}}{{SUF}}.html'
                f'{data} aria-label="{aria}">'
                f'<path d="{d}">'
                f'<title>{title}</title></path></a>')
        panel = (' data-open="{OPEN}" data-tap="{TAP}"'
                 if cls == "big" else "")
        return (f'<svg viewBox="0 0 {w} {h}" role="group" '
                f'aria-label="{label}"{panel}>'
                + "".join(parts) + extra + "</svg>")
    # Orange district dot on the nation inset.
    dot = ""
    if mine:
        dx, dy = proj(_centroid(mine[0]))
        # nation inset has its own projection; recompute against it
        nb = bbox_of(feats)
        nsc = min(300 / (nb[1]-nb[0]), 190 / (nb[3]-nb[2])) * 0.96
        nox = (300 - (nb[1]-nb[0]) * nsc) / 2
        noy = (190 - (nb[3]-nb[2]) * nsc) / 2
        c = _centroid(mine[0])
        dot = (f'<circle class="loc-dot" cx="{nox+(c[0]-nb[0])*nsc:.1f}" '
               f'cy="{190-(noy+(c[1]-nb[2])*nsc):.1f}" r="3.2"/>')
    # Neighbour labels with collision dropping (same-region district
    # names; other regions once by region name).
    sel_rect = [proj((x0, y1))[0], proj((x0, y1))[1],
                proj((x1, y0))[0], proj((x1, y0))[1]]
    cands = []
    for f in near:
        if code in f["properties"]["map_group"].split("+"):
            continue
        r = f["properties"]["map_group"][:4]
        b = bbox_of([f])
        vis = (max(0, min(b[1], fx1) - max(b[0], fx0)) *
               max(0, min(b[3], fy1) - max(b[2], fy0)))
        if not vis:
            continue
        token = ("{D:%s}" % f["properties"]["map_group"].split("+")[0]
                 if r == region_code else "{R:%s}" % r)
        cls = "neighbour-label" if r == region_code else "neighbour-region-label"
        anchors = [proj(_centroid(f)),
                   proj(((max(b[0], fx0) + min(b[1], fx1)) / 2,
                         (max(b[2], fy0) + min(b[3], fy1)) / 2))]
        cands.append((vis, token, cls, anchors, r,
                      f["properties"]["map_group"].split("+")[0]))
    cands.sort(key=lambda c: -c[0])
    placed, used, labels = [], set(), []
    for vis, token, cls, anchors, r, c0 in cands:
        if len(placed) >= 12:
            break
        if cls == "neighbour-region-label" and r in used:
            continue
        w_est, h_est = 150, 18  # label width estimate at 14px in panel units
        for x, y in anchors:
            if x - w_est/2 < 4 or x + w_est/2 > W - 4 or y - h_est/2 < 4 or y + h_est/2 > H - 4:
                continue
            rect = [x - w_est/2, y - h_est/2, x + w_est/2, y + h_est/2]
            if any(rect[0] < p[2]+4 and rect[2] > p[0]-4 and
                   rect[1] < p[3]+3 and rect[3] > p[1]-3 for p in placed):
                continue
            if sel_rect[0]+8 < x < sel_rect[2]-8 and sel_rect[1]+8 < y < sel_rect[3]-8:
                continue
            placed.append(rect); used.add(r)
            labels.append(f'<text class="{cls}" data-code={c0} '
                          f'x={x:.0f} y={y:.0f}>{token}</text>')
            break
    return (
        '<div class="locator-v5">'
        f'<figure class="loc-nation">{svg(300, 190, nat, "nat", "{NATION}", dot)}'
        '<figcaption>{NATION}</figcaption></figure>'
        '<div class="loc-names"><h1>{NAME}</h1>'
        '<p class="loc-region-name">{RNAME}</p></div>'
        f'<figure class="loc-region">{svg(300, 190, reg, "reg", "{RNAME}")}'
        '<figcaption>{RNAME}</figcaption></figure>'
        f'<figure class="loc-district">{svg(W, H, big, "big", "{NAME}", "".join(labels))}</figure>'
        '</div>')

def value(series, code):
    vals = series["values"]
    key = code if code in vals else next(
        (k for k in vals if code in k.split("+")), None)
    if key is None:
        return None, False
    v = vals[key]
    if isinstance(v, list):
        years = series.get("years") or []
        for i in range(len(v) - 1, -1, -1):
            if v[i] is not None:
                return (v[i], years[i] if i < len(years) else None), "+" in key
        return None, "+" in key
    return (v, None), "+" in key

_PERIOD_WORDS = {
    "modelled": ["modellaştirilgan", "моделлаштирилган",
                 "modellestirilgen", "модельный", "modelled"],
    "summer": ["yoz", "ёз", "jaz", "лето", "summer"],
    "window": ["oyna", "ойна", "ayna", "окно", "window"],
    "baseline": ["bazaviy", "базавий", "bazalıq", "базовый", "baseline"],
}
# Headline units in five languages (never the raw English registry
# unit on a localised static page).
_UNITS = {
    "µg/m³": ["µg/m³", "мкг/м³", "µg/m³", "мкг/м³", "µg/m³"],
    "°C": ["°C"] * 5,
    "%": ["%"] * 5,
    "% land degraded": ["% (degradatsiyalangan yer)",
                        "% (деградацияланган ер)",
                        "% (degradaciyalanǵan jer)",
                        "% деградированных земель", "% land degraded"],
    "score 0-5": ["ball (0–5)", "балл (0–5)", "ball (0–5)",
                  "балл (0–5)", "score (0–5)"],
    "people": ["kişi", "киши", "adam", "человек", "people"],
    "km²": ["km²", "км²", "km²", "км²", "km²"],
}

def period_short(ind, li):
    """Short period beside the figure: year span only for long
    English method-note periods (full text on the Data page);
    short period words localised."""
    p = ind.get("period") or ""
    if p == "candidate geometry":
        return T["candidate_geometry"][li]
    if len(p) > 24:
        years = re.findall(r"\d{4}\s*[\u2013-]\s*\d{4}|\d{4}", p)
        return years[0].replace("-", "\u2013") if years else ""
    out = p.replace("-", "\u2013")
    for en, words in _PERIOD_WORDS.items():
        out = re.sub(r"\b" + en + r"\b", words[li], out, flags=re.I)
    return out

def fmt(v, dec, li):
    s = f"{float(v):,.{dec}f}"
    if li in (0, 1, 2, 3):
        s = s.replace(",", " ").replace(".", ",")
    return s

def generate(out_root):
    names = load("data/district_names.json")
    registry = {i["id"]: i for i in load("data/registry.json")["indicators"]}
    geo = load("data/boundaries.geojson")
    regions = {r["code"]: r for r in names["regions"]}
    districts = names["districts"]
    assert len(districts) == 206
    series = {hid: load(registry[hid]["series_file"]) for hid, _ in HEADLINES}
    slugs, seen = {}, {}
    for d in districts:
        s = slugify(d["name_en"])
        if s in seen:
            s = f"{s}-{slugify(regions[d['region_code']]['name_en'])}"
        if s in seen:
            s = f"{s}-{d['soato_code']}"
        seen[s] = d["soato_code"]; slugs[d["soato_code"]] = s
    dlabels = [{d["soato_code"]: (d[f] or d["name_uz_lat"]) for d in districts}
               for _, _, _, _, f, _ in LANGS]
    # Neighbour tooltip headlines (v0.8.3): latest annual PM2.5,
    # July temperature normal 1981-2010, population — dated, never
    # zero-filled. Same trio as profile/report (assets/app.js).
    tip_series = {hid: load(registry[hid]["series_file"]) for hid in
                  ("pm25_exposure_population_weighted",
                   "chelsa_temperature_july_1981_2010",
                   "population_context")}
    def tip_lines(code, li):
        pm, _ = value(tip_series["pm25_exposure_population_weighted"], code)
        tp, _ = value(tip_series["chelsa_temperature_july_1981_2010"], code)
        pp, _ = value(tip_series["population_context"], code)
        pop_lab = registry["population_context"]["labels"][
            LANGS[li][5]]
        return "|".join([
            f"PM2.5 ({pm[1]}): {fmt(pm[0], 1, li)} µg/m³" if pm
            else f"PM2.5: {T['nodata'][li]}",
            f"{T['loc_july'][li]}: {fmt(tp[0], 1, li)} °C" if tp
            else f"{T['loc_july'][li]}: {T['nodata'][li]}",
            f"{pop_lab} ({pp[1]}): {fmt(pp[0], 0, li)} {T['people'][li]}"
            if pp else f"{pop_lab}: {T['nodata'][li]}"])
    tips = [{d["soato_code"]: tip_lines(d["soato_code"], li)
             for d in districts} for li in range(len(LANGS))]
    rlabels = [{r["code"]: (r[f] or r["name_uz_lat"]) for r in names["regions"]}
               for _, _, _, _, f, _ in LANGS]
    out = os.path.join(out_root, "district")
    os.makedirs(out, exist_ok=True)
    urls = []
    for d in districts:
        code, slug = d["soato_code"], slugs[d["soato_code"]]
        reg = regions[d["region_code"]]
        for li, (lk, suffix, hreflang, hlang, field, label_key) in enumerate(LANGS):
            name = d[field] or d["name_uz_lat"]
            rname = reg[field] or reg["name_uz_lat"]
            title = f"{name} — {T['env'][li]} | {T['site'][li]}"
            canon = f"{BASE}/district/{slug}.html"
            self_url = f"{BASE}/district/{slug}{suffix}.html"
            alts = "".join(
                f'<link rel="alternate" hreflang="{h}" href="{BASE}/district/{slug}{suf}.html">'
                for _, suf, h, *_ in LANGS)
            alts += f'<link rel="alternate" hreflang="x-default" href="{canon}">'
            rows, combined_any = [], False
            for hid, dec in HEADLINES:
                ind = registry[hid]
                got, combined = value(series[hid], code)
                combined_any = combined_any or combined
                if got is None:
                    val = T["nodata"][li]
                else:
                    v, yr = got
                    unit = _UNITS.get(ind["unit"], [ind["unit"]] * 5)[li]
                    val = f"{fmt(v, dec, li)} {html.escape(unit)}"
                    if yr:
                        val += f" ({yr})"
                caveat = T.get("caveat_" + hid, [""] * 5)[li]
                rows.append(
                    f"<tr><th>{html.escape(ind['labels'][label_key])}</th>"
                    f"<td>{val}</td>"
                    f"<td class='src'>{html.escape(period_short(ind, li))}"
                    + (f"<br>{html.escape(caveat)}" if caveat else "")
                    + "</td></tr>")
            lang_q = "uz" if lk == "uz" else ("uz-Cyrl" if lk == "uzc" else lk)
            desc = f"{name}, {rname}: PM2.5, temperature, vegetation, land degradation, water stress — {T['site'][li]}."
            page = f"""<!doctype html>
<html lang="{hlang}"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{html.escape(title)}</title>
<meta name="description" content="{html.escape(desc)}">
<link rel="canonical" href="{self_url}">
{alts}
<meta property="og:type" content="website">
<meta property="og:title" content="{html.escape(title)}">
<meta property="og:description" content="{html.escape(desc)}">
<meta property="og:url" content="{self_url}">
<meta property="og:image" content="{BASE}/og.png">
<meta name="twitter:card" content="summary_large_image">
<link rel="stylesheet" href="../assets/style.css?v=1.0.0">
</head><body><main class="static-district">
<p class="static-home"><a href="../index.html?lang={lang_q}">{html.escape(T['site'][li])}</a></p>
{locator(geo, code, d['region_code'], li, name, rname, dlabels[li], rlabels[li], slugs, suffix, tips[li])}
<h2>{html.escape(T['headline'][li])}</h2>
<table class="static-headlines">{''.join(rows)}</table>
{('<p>' + html.escape(T['combined'][li]) + '</p>') if combined_any else ''}
{('<p>' + html.escape(T['kaa_note'][li]) + '</p>') if T['kaa_note'][li] else ''}
<p><a href="../index.html?soato={code}&amp;lang={lang_q}">{html.escape(T['profile'][li])}</a> ·
<a href="../index.html?soato={code}&amp;report=analytical&amp;lang={lang_q}">{html.escape(T['report'][li])}</a></p>
<p class="static-note">{html.escape(T['note'][li])} <a class="srclink" href="../data.html?lang={lang_q}#sources">{html.escape(T['sources'][li])}</a></p>
<p class="static-note">{html.escape(T['cite'][li])}: {html.escape(T['site'][li])}, {html.escape(name)} ({code}), {self_url} (2026-12-26).</p>
</main><script src="../assets/locator.js?v=1.0.0" defer></script></body></html>
"""
            with open(os.path.join(out, f"{slug}{suffix}.html"), "w", encoding="utf-8") as fh:
                fh.write(page)
            urls.append((self_url, slug))
    # Sitemap: main pages + all 1,030 district pages with alternates.
    sm = ['<?xml version="1.0" encoding="UTF-8"?>',
          '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" '
          'xmlns:xhtml="http://www.w3.org/1999/xhtml">']
    for path in ["", "plates.html", "rankings.html", "analysis.html", "data.html", "aral.html"]:
        loc = f"{BASE}/{path}"
        alt = "".join(
            f'<xhtml:link rel="alternate" hreflang="{h}" href="{loc}?lang={q}"/>'
            for q, h in [("uz", "uz"), ("uz-Cyrl", "uz-Cyrl"), ("kaa", "kaa"),
                         ("ru", "ru"), ("en", "en")])
        sm.append(f"<url><loc>{loc}</loc><lastmod>2026-12-26</lastmod>{alt}"
                  f'<xhtml:link rel="alternate" hreflang="x-default" href="{loc}"/></url>')
    for self_url, slug in urls:
        alt = "".join(
            f'<xhtml:link rel="alternate" hreflang="{h}" href="{BASE}/district/{slug}{suf}.html"/>'
            for _, suf, h, *_ in LANGS)
        sm.append(f"<url><loc>{self_url}</loc><lastmod>2026-12-26</lastmod>{alt}"
                  f'<xhtml:link rel="alternate" hreflang="x-default" href="{BASE}/district/{slug}.html"/></url>')
    sm.append("</urlset>")
    with open(os.path.join(out_root, "sitemap.xml"), "w", encoding="utf-8") as fh:
        fh.write("\n".join(sm) + "\n")
    return len(urls)

if __name__ == "__main__":
    n = generate(sys.argv[1] if len(sys.argv) > 1 else os.path.join(ROOT, "_site"))
    print(f"Generated {n} static district pages + sitemap.xml")
