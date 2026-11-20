"""Moki & Luma Figuren-Rig.

Keine KI-Bildzyklen mehr (die zappeln und hatten doppelte Beine), sondern je Figur ein
geprueftes Standbild. Gesichter werden neu gezeichnet (Gefuehle, Blinzeln, Sprechen),
Bewegung entsteht weich ueber Transformationen.
"""
from __future__ import annotations

import math
import subprocess
from functools import lru_cache
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

TINTE = (26, 24, 24, 255)
ROT_MUND = (196, 58, 62, 255)
ZUNGE = (240, 128, 128, 255)
RAND = 150          # seitlicher Puffer, damit Drehungen nichts abschneiden
S = 3               # Ueberabtastung fuer glatte Linien

# Koordinaten im Original-Sprite (600 x 820)
POSEN = {
    "moki": {"datei": "motion__v2__cycles__moki__walk__frame_01.png",
             "augen": [(221, 236), (370, 236)], "rx": 21, "ry": 23.5,
             "nase": (296, 255), "nase_b": 22, "mund": (296, 267), "k": 1.0,
             "wangen": [(182, 270), (410, 270)], "wange": (34, 22), "rot": (236, 86, 60),
             "loeschen": [(258, 245, 335, 312)], "patch": (140, 170, 460, 340),
             "saum": 546, "fuss_oben": 684, "bein": 58, "beine": (196, 291, 309, 404), "klar_bis": 430, "huefte": (173, 426),
             "hose": (66, 66, 67), "pfote": "orange", "hals": 362, "bauch": 492},
    "luma": {"datei": "motion__v2__cycles__luma__idle__frame_01.png",
             "augen": [(238, 269), (360.5, 269)], "rx": 18, "ry": 20,
             "nase": (298.5, 284), "nase_b": 21, "mund": (298.5, 297), "k": 0.9,
             "wangen": [(206, 300), (391, 300)], "wange": (30, 20), "rot": (255, 110, 120),
             "loeschen": [(264, 273, 334, 335)], "patch": (165, 205, 435, 360),
             "saum": 550, "fuss_oben": 686, "bein": 56, "beine": (207, 288, 312, 393), "klar_bis": 398, "huefte": (187, 413),
             "hose": (70, 70, 69), "pfote": "weiss", "hals": 378, "bauch": 505},
}

GEFUEHLE = {
    "normal":    {"augen": "offen", "mund": "laecheln"},
    "froh":      {"augen": "zu_froh", "mund": "lachen", "rot": 0.25},
    "verliebt":  {"augen": "zu_froh", "mund": "grinsen", "rot": 0.85},
    "schmollt":  {"augen": "halb", "brauen": "boese", "mund": "schmollen", "rot": 0.45, "blick": (1, 0)},
    "wuetend":   {"augen": "offen", "brauen": "boese", "mund": "flach", "rot": 0.35},
    "geschockt": {"augen": "schreck", "mund": "o"},
    "traurig":   {"augen": "feucht", "brauen": "traurig", "mund": "traurig", "traene": True},
    "muede":     {"augen": "halb", "mund": "flach"},
    "schlaeft":  {"augen": "zu", "mund": "klein_o"},
    "kuss":      {"augen": "zu", "mund": "kuss", "rot": 0.6},
    "verlegen":  {"augen": "zu_froh", "mund": "wellig", "rot": 1.0, "striche": True},
    "frech":     {"augen": "zwinkern", "mund": "grinsen", "rot": 0.2},
    "bettelt":   {"augen": "feucht", "brauen": "traurig", "mund": "klein_o", "rot": 0.3},
    "genervt":   {"augen": "halb", "mund": "flach", "blick": (1, 0)},
}
STANDARD_GEFUEHL = {"steht": "normal", "kommt_rein": "froh", "huepft": "froh", "winkt": "froh", "schmollt": "schmollt",
                    "erschrickt": "geschockt", "handy": "normal", "isst": "froh", "schlaeft": "schlaeft",
                    "dreht_weg": "genervt", "kichert": "frech", "wartet": "genervt"}
SPRECHBAR = {"laecheln", "lachen", "flach", "traurig", "schmollen", "grinsen", "wellig"}


# ---------------------------------------------------------------- Bildvorbereitung
def ausbessern(arr: np.ndarray, maske: np.ndarray, runden: int = 400) -> np.ndarray:
    """Fuellt die Maske glatt aus der Umgebung (Diffusion)."""
    a = arr.astype(np.float32).copy()
    ring = np.zeros_like(maske)
    for dy in (-2, 0, 2):
        for dx in (-2, 0, 2):
            ring |= np.roll(np.roll(maske, dy, 0), dx, 1)
    ring &= ~maske
    a[maske] = a[ring].mean(0)
    for _ in range(runden):
        mittel = (np.roll(a, 1, 0) + np.roll(a, -1, 0) + np.roll(a, 1, 1) + np.roll(a, -1, 1)) / 4
        a[maske] = mittel[maske]
    return a


def wachsen(m: np.ndarray, r: int) -> np.ndarray:
    aus = m.copy()
    for dy in range(-r, r + 1):
        for dx in range(-r, r + 1):
            if dy * dy + dx * dx <= r * r:
                aus |= np.roll(np.roll(m, dy, 0), dx, 1)
    return aus


def gesicht_leeren(im: Image.Image, p: dict) -> Image.Image:
    a = np.array(im.convert("RGBA")).astype(np.float32)
    h, w = a.shape[:2]
    maske = np.zeros((h, w), bool)
    yy, xx = np.mgrid[0:h, 0:w]
    for cx, cy in p["augen"]:
        maske |= ((xx - cx) / (p["rx"] + 5)) ** 2 + ((yy - cy) / (p["ry"] + 5)) ** 2 <= 1
    for x0, y0, x1, y1 in p["loeschen"]:
        reg = np.zeros((h, w), bool)
        reg[y0:y1, x0:x1] = True
        farbe = a[..., :3]
        dunkel = farbe.max(-1) < 95
        roetlich = (farbe[..., 0] > 140) & (farbe[..., 1] < 150) & (farbe[..., 2] < 160)
        maske |= wachsen(reg & (dunkel | roetlich), 3) & reg
    x0, y0, x1, y1 = p["patch"]
    teil = a[y0:y1, x0:x1]
    teil[...] = ausbessern(teil, maske[y0:y1, x0:x1])
    return Image.fromarray(a.clip(0, 255).astype(np.uint8), "RGBA")


def knuffig(im: Image.Image, p: dict) -> Image.Image:
    """Bubu-&-Dudu-Proportionen: kurze Stummelbeine (ein sauberes Segment je Bein, nie doppelt) und runder Bauch.
    Die Originale hatten Hose + zweites Beinstueck (wirkte wie doppelte Beine/Fuesse)."""
    a = np.array(im.convert("RGBA"))
    h, w = a.shape[:2]
    s0, f0, L = p["saum"], p["fuss_oben"], p["bein"]
    neu = np.zeros_like(a)
    neu[:s0] = a[:s0]
    neu[s0:s0 + L] = np.array(Image.fromarray(a[s0:f0]).resize((w, L), Image.LANCZOS))   # Schwanz bleibt (gestaucht)
    rest = a[f0:]
    neu[s0 + L:s0 + L + len(rest)] = rest
    lx0, lx1, rx0, rx1 = p["beine"]
    neu[s0 - 1:min(h, s0 + L + 45), p["huefte"][0] - 3:p["klar_bis"]] = 0
    aus = Image.fromarray(neu, "RGBA")
    # neue Beine: ein Stueck vom Saum bis in die Pfoten
    cx, yt, yb = (lx1 + rx0) / 2, s0 - 5, s0 + L + 12
    h0, h1 = p["huefte"]
    ox, oy = h0 - 20, yt - 10
    lage = Image.new("RGBA", ((h1 - h0 + 40) * S, (yb - yt + 30) * S), (0, 0, 0, 0))
    d = ImageDraw.Draw(lage)
    pt = lambda pts: [((x - ox) * S, (y - oy) * S) for x, y in pts]  # noqa: E731
    umriss = [(h0, yt), (h0 + 4, s0 + 8), (lx0, s0 + 20), (lx0 + 4, yb), (lx1 - 1, yb), (lx1, s0 + 17), (cx, s0 + 8), (rx0, s0 + 17),
              (rx0 + 1, yb), (rx1 - 4, yb), (rx1, s0 + 20), (h1 - 4, s0 + 8), (h1, yt)]
    d.polygon(pt(umriss), fill=p["hose"] + (255,))
    d.line(pt(umriss + [umriss[0]]), fill=TINTE, width=6 * S, joint="curve")
    aus.alpha_composite(lage.resize((h1 - h0 + 40, yb - yt + 30), Image.LANCZOS), (ox, oy))
    # Original-Pfoten nach oben versetzt wieder drauf
    reg = a[f0 - 2:min(h, f0 + 42)].astype(int)
    if p["pfote"] == "orange":
        farbe = (reg[..., 0] > 170) & (reg[..., 1] > 95) & (reg[..., 2] < 120) & (reg[..., 3] > 100)
    else:
        farbe = (reg[..., :3].min(-1) > 150) & (reg[..., 3] > 100)
    farbe[:, :lx0 - 15] = False
    farbe[:, rx1 + 15:] = False
    pf = reg.copy()
    pf[~(wachsen(farbe, 6) & (reg[..., 3] > 40))] = 0
    aus.alpha_composite(Image.fromarray(pf.astype(np.uint8), "RGBA"), (0, s0 + L - 2))
    # runder Bauch: Zeilen ab dem Hals weich verbreitern
    b = np.array(aus).astype(np.float32)
    b[..., :3] *= b[..., 3:4] / 255
    y0, yb2, unten = p["hals"], p["bauch"], h
    ys = np.arange(y0, unten)
    hoch = np.clip((ys - y0) / (yb2 - y0), 0, 1)
    hoch = hoch * hoch * (3 - 2 * hoch)
    runter = np.clip((ys - yb2) / max(1, (unten - yb2)), 0, 1)
    prof = np.where(ys < yb2, hoch, 1 - 0.45 * runter * runter * (3 - 2 * runter))
    f = 1 + 0.11 * prof
    mitte = 300.0
    xs = mitte + (np.arange(w)[None, :] - mitte) / f[:, None]
    x0i = np.clip(np.floor(xs).astype(int), 0, w - 1)
    x1i = np.clip(x0i + 1, 0, w - 1)
    tx = (xs - np.floor(xs))[..., None]
    zeilen = b[y0:unten]
    ri = np.arange(len(ys))[:, None]
    b[y0:unten] = zeilen[ri, x0i] * (1 - tx) + zeilen[ri, x1i] * tx
    al = np.maximum(b[..., 3:4], 1e-3)
    b[..., :3] = np.where(b[..., 3:4] > 0, b[..., :3] * 255 / al, 0)
    return Image.fromarray(b.clip(0, 255).astype(np.uint8), "RGBA")


def gruen_freistellen(rgb: np.ndarray) -> Image.Image:
    fr = rgb.astype(np.int16)
    r, g, b = fr[..., 0], fr[..., 1], fr[..., 2]
    gruen = g - np.maximum(r, b)
    a = np.clip(255 - (gruen - 40) * 4, 0, 255)
    g2 = np.where(gruen > 0, np.maximum(r, b) + np.minimum(gruen, 10), g)
    return Image.fromarray(np.dstack([r, g2, b, a]).clip(0, 255).astype(np.uint8), "RGBA")


def letztes_bild(pfad: Path) -> Image.Image:
    roh = subprocess.check_output(["ffmpeg", "-v", "error", "-sseof", "-0.05", "-i", str(pfad), "-frames:v", "1",
                                   "-f", "rawvideo", "-pix_fmt", "rgb24", "-"])
    seite = int(round(math.sqrt(len(roh) / 3)))
    info = subprocess.check_output(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height",
                                    "-of", "csv=p=0", str(pfad)]).decode().strip().split(",")
    w, h = int(info[0]), int(info[1]) if len(info) > 1 else seite
    return gruen_freistellen(np.frombuffer(roh, np.uint8)[: w * h * 3].reshape(h, w, 3))


# ---------------------------------------------------------------- Zeichnen
def kurve(d: ImageDraw.ImageDraw, p0, p1, p2, breite, farbe=TINTE, n=18):
    pts = []
    for i in range(n + 1):
        t = i / n
        pts.append(((1 - t) ** 2 * p0[0] + 2 * (1 - t) * t * p1[0] + t * t * p2[0],
                    (1 - t) ** 2 * p0[1] + 2 * (1 - t) * t * p1[1] + t * t * p2[1]))
    d.line(pts, fill=farbe, width=int(breite), joint="curve")
    for x, y in (pts[0], pts[-1]):
        d.ellipse((x - breite / 2, y - breite / 2, x + breite / 2, y + breite / 2), fill=farbe)


def auge(d, cx, cy, rx, ry, art, lw, seite, blick=(0, 0)):
    bx, by = blick[0] * rx * 0.22, blick[1] * ry * 0.18
    if art in ("offen", "feucht", "halb"):
        g = 1.08 if art == "feucht" else 1.0
        x, y, ex, ey = cx + bx, cy + by, rx * g, ry * g
        d.ellipse((x - ex, y - ey, x + ex, y + ey), fill=TINTE)
        hr = ex * (0.36 if art == "feucht" else 0.3)
        d.ellipse((x + ex * 0.22 - hr, y - ey * 0.42 - hr, x + ex * 0.22 + hr, y - ey * 0.42 + hr), fill=(255, 255, 255, 255))
        if art == "feucht":
            k = ex * 0.17
            d.ellipse((x - ex * 0.35 - k, y + ey * 0.32 - k, x - ex * 0.35 + k, y + ey * 0.32 + k), fill=(255, 255, 255, 255))
            d.chord((x - ex * 0.8, y + ey * 0.2, x + ex * 0.8, y + ey * 1.0), 20, 160, fill=(150, 205, 245, 230))
    elif art == "schreck":
        ex, ey = rx * 1.12, ry * 1.12
        d.ellipse((cx - ex, cy - ey, cx + ex, cy + ey), fill=(255, 255, 255, 255), outline=TINTE, width=int(lw))
        pr = rx * 0.32
        d.ellipse((cx - pr, cy - pr, cx + pr, cy + pr), fill=TINTE)
    elif art == "zu_froh":
        kurve(d, (cx - rx, cy + ry * 0.25), (cx, cy - ry * 1.05), (cx + rx, cy + ry * 0.25), lw * 1.15)
    elif art == "zu":
        kurve(d, (cx - rx, cy - ry * 0.05), (cx, cy + ry * 0.75), (cx + rx, cy - ry * 0.05), lw * 1.1)
    return None


def braue(d, cx, cy, rx, ry, art, lw, seite):
    innen = 1 if seite == 0 else -1          # Richtung zur Gesichtsmitte
    y0 = cy - ry * 1.55
    if art == "boese":
        a, b = (cx - innen * rx * 0.9, y0 - ry * 0.25), (cx + innen * rx * 0.7, y0 + ry * 0.3)
    else:
        a, b = (cx - innen * rx * 0.9, y0 + ry * 0.25), (cx + innen * rx * 0.7, y0 - ry * 0.25)
    kurve(d, a, ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2), b, lw * 1.05)


def nase(d, nx, ny, b, lw):
    h = b * 0.55
    d.polygon([(nx - b / 2, ny - h * 0.45), (nx + b / 2, ny - h * 0.45), (nx, ny + h * 0.55)], fill=TINTE)
    d.line([(nx - b / 2, ny - h * 0.45), (nx + b / 2, ny - h * 0.45), (nx, ny + h * 0.55), (nx - b / 2, ny - h * 0.45)],
           fill=TINTE, width=int(lw * 0.9), joint="curve")


def mund(d, mx, my, art, k, lw, offen=0.0):
    w = 32 * k
    if art in ("laecheln", "lachen", "grinsen") or (art in ("wellig",) and offen > 0):
        oeffnung = {"laecheln": 0.55, "lachen": 1.0, "grinsen": 0.0, "wellig": 0.0}[art]
        oeffnung = max(oeffnung * (0.35 if offen > 0 else 1), offen)
        if oeffnung > 0.05:
            tiefe, breite = (14 + 26 * oeffnung) * k, (10 + 9 * oeffnung) * k
            box = (mx - breite, my - tiefe * 0.35, mx + breite, my + tiefe)
            d.chord(box, 0, 180, fill=ROT_MUND, outline=TINTE, width=int(lw * 0.9))
            if oeffnung > 0.3:
                d.chord((mx - breite * 0.62, my + tiefe * 0.35, mx + breite * 0.62, my + tiefe * 0.98), 0, 180, fill=ZUNGE)
        d.line([(mx, my - 9 * k), (mx, my)], fill=TINTE, width=int(lw))
        breit = 1.15 if art == "grinsen" else 1.0
        kurve(d, (mx, my), (mx - w * 0.45 * breit, my + 13 * k), (mx - w * breit, my - 3 * k), lw)
        kurve(d, (mx, my), (mx + w * 0.45 * breit, my + 13 * k), (mx + w * breit, my - 3 * k), lw)
        return
    d.line([(mx, my - 9 * k), (mx, my + 1 * k)], fill=TINTE, width=int(lw))
    if offen > 0.05 and art in SPRECHBAR:
        r = (7 + 9 * offen) * k
        d.ellipse((mx - r * 0.9, my + 6 * k, mx + r * 0.9, my + 6 * k + 2 * r), fill=ROT_MUND, outline=TINTE, width=int(lw * 0.9))
        return
    if art == "schmollen":
        kurve(d, (mx - 15 * k, my + 17 * k), (mx, my + 3 * k), (mx + 15 * k, my + 17 * k), lw)
    elif art == "flach":
        kurve(d, (mx - 16 * k, my + 11 * k), (mx, my + 12 * k), (mx + 16 * k, my + 11 * k), lw)
    elif art == "traurig":
        kurve(d, (mx - 20 * k, my + 20 * k), (mx, my + 4 * k), (mx + 20 * k, my + 20 * k), lw)
    elif art in ("o", "klein_o"):
        rx, ry = (11, 14) if art == "o" else (6, 7)
        d.ellipse((mx - rx * k, my + 5 * k, mx + rx * k, my + (5 + 2 * ry) * k), fill=ROT_MUND, outline=TINTE, width=int(lw * 0.9))
    elif art == "kuss":
        kurve(d, (mx - 3 * k, my + 3 * k), (mx + 15 * k, my + 7 * k), (mx - 1 * k, my + 13 * k), lw)
        kurve(d, (mx - 1 * k, my + 13 * k), (mx + 15 * k, my + 19 * k), (mx - 3 * k, my + 23 * k), lw)
    elif art == "wellig":
        pts = [(mx - 22 * k + i * 44 * k / 16, my + 12 * k + math.sin(i / 16 * math.pi * 3) * 4 * k) for i in range(17)]
        d.line(pts, fill=TINTE, width=int(lw), joint="curve")


class Figuren:
    """Liefert fertige Figurenbilder (mit Gesicht) in Original-Leinwand + Puffer."""

    def __init__(self, assets: Path):
        self.assets = Path(assets)
        self.basis, self.fell, self.fuss = {}, {}, {}
        for wer, p in POSEN.items():
            im = Image.open(self.assets / p["datei"]).convert("RGBA")
            im = knuffig(im, p)
            leer = gesicht_leeren(im, p)
            gross = Image.new("RGBA", (im.width + 2 * RAND, im.height), (0, 0, 0, 0))
            gross.alpha_composite(leer, (RAND, 0))
            self.basis[wer] = gross
            bb = gross.getbbox()
            self.fuss[wer] = ((bb[0] + bb[2]) / 2, bb[3])
            fx, fy = p["augen"][0]
            self.fell[wer] = tuple(int(v) for v in np.array(leer)[int(fy), int(fx), :3])
        umarmung = letztes_bild(self.assets / "motion__v11__couple-hug.mp4")
        umarmung = umarmung.filter(ImageFilter.UnsharpMask(radius=2, percent=60, threshold=2))
        bb = umarmung.getbbox()
        self.umarmung = umarmung
        self.umarmung_fuss = ((bb[0] + bb[2]) / 2, bb[3])

    @lru_cache(maxsize=512)
    def bild(self, wer: str, gefuehl: str, zu: bool = False, offen: float = 0.0, blick: tuple = (0, 0)) -> Image.Image:
        """Figur mit Gesicht. zu = Blinzeln, offen = Mundoeffnung beim Sprechen (0..1)."""
        p = POSEN[wer]
        g = GEFUEHLE.get(gefuehl, GEFUEHLE["normal"])
        x0, y0, x1, y1 = p["patch"]
        lage = Image.new("RGBA", ((x1 - x0) * S, (y1 - y0) * S), (0, 0, 0, 0))
        d = ImageDraw.Draw(lage)
        o = lambda x, y: ((x - x0) * S, (y - y0) * S)  # noqa: E731
        lw = 6.2 * S * p["k"] ** 0.5
        # Wangenroete
        rot = g.get("rot", 0.0)
        if rot > 0:
            wl = Image.new("RGBA", lage.size, (0, 0, 0, 0))
            wd = ImageDraw.Draw(wl)
            for cx, cy in p["wangen"]:
                (ax, ay), (bw, bh) = o(cx, cy), (p["wange"][0] * S * 1.15, p["wange"][1] * S * 1.15)
                wd.ellipse((ax - bw, ay - bh, ax + bw, ay + bh), fill=p["rot"] + (int(150 * rot),))
            lage.alpha_composite(wl.filter(ImageFilter.GaussianBlur(5 * S)))
            if g.get("striche"):
                for cx, cy in p["wangen"]:
                    ax, ay = o(cx, cy)
                    for i in (-1, 0, 1):
                        d.line([(ax + (i * 11 - 5) * S, ay + 6 * S), (ax + (i * 11 + 5) * S, ay - 6 * S)], fill=(205, 60, 60, 230), width=int(3.5 * S))
        augen_art = g["augen"]
        blick = g.get("blick", blick) if blick == (0, 0) else blick
        for i, (cx, cy) in enumerate(p["augen"]):
            art = augen_art
            if augen_art == "zwinkern":
                art = "offen" if i == 0 else "zu_froh"
            if zu and art in ("offen", "feucht", "halb", "schreck"):
                art = "zu"
            ax, ay = o(cx, cy)
            if art == "halb":   # Halb-Lid: Auge oben abschneiden statt mit Fell zu uebermalen
                ebene = Image.new("RGBA", lage.size, (0, 0, 0, 0))
                d2 = ImageDraw.Draw(ebene)
                auge(d2, ax, ay, p["rx"] * S, p["ry"] * S, "offen", lw, i, blick)
                x, y = ax + blick[0] * p["rx"] * S * 0.22, ay + blick[1] * p["ry"] * S * 0.18
                ex, ey, innen = p["rx"] * S, p["ry"] * S, (1 if i == 0 else -1)
                schraeg = ey * 0.22
                d2.polygon([(x - ex * 1.4, y - ey * 1.5), (x + ex * 1.4, y - ey * 1.5), (x + ex * 1.4, y - ey * 0.08 + innen * schraeg * 1.3),
                            (x - ex * 1.4, y - ey * 0.08 - innen * schraeg * 1.3)], fill=(0, 0, 0, 0))
                lage.alpha_composite(ebene)
                d.line([(x - ex * 1.08, y - ey * 0.08 - innen * schraeg * 1.0), (x + ex * 1.08, y - ey * 0.08 + innen * schraeg * 1.0)],
                       fill=TINTE, width=int(lw))
            else:
                auge(d, ax, ay, p["rx"] * S, p["ry"] * S, art, lw, i, blick)
            if g.get("brauen"):
                braue(d, ax, ay, p["rx"] * S, p["ry"] * S, g["brauen"], lw, i)
            if g.get("traene") and i == 1:
                tx, ty = ax + p["rx"] * S * 0.2, ay + p["ry"] * S * 1.25
                d.ellipse((tx - 5 * S, ty, tx + 5 * S, ty + 12 * S), fill=(130, 195, 245, 240))
                d.polygon([(tx - 4.5 * S, ty + 4 * S), (tx + 4.5 * S, ty + 4 * S), (tx, ty - 6 * S)], fill=(130, 195, 245, 240))
        nx, ny = o(*p["nase"])
        mx, my = o(*p["mund"])
        mund(d, mx, my, g["mund"], p["k"] * S, lw, offen)
        nase(d, nx, ny, p["nase_b"] * S, lw)
        lage = lage.resize((x1 - x0, y1 - y0), Image.LANCZOS)
        im = self.basis[wer].copy()
        im.alpha_composite(lage, (x0 + RAND, y0))
        return im


# ---------------------------------------------------------------- kleine Requisiten (gezeichnet statt Emoji)
@lru_cache(maxsize=8)
def requisit(art: str, groesse: int = 150) -> Image.Image:
    g = groesse * S
    im = Image.new("RGBA", (g, g), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    lw = int(5 * S)
    if art == "handy":
        d.rounded_rectangle((g * 0.28, g * 0.08, g * 0.72, g * 0.92), radius=g * 0.08, fill=(48, 52, 64, 255), outline=TINTE, width=lw)
        d.rounded_rectangle((g * 0.34, g * 0.16, g * 0.66, g * 0.82), radius=g * 0.04, fill=(150, 215, 255, 255))
        for i in range(3):
            d.rounded_rectangle((g * 0.38, g * (0.24 + i * 0.16), g * 0.62, g * (0.32 + i * 0.16)), radius=g * 0.02, fill=(255, 255, 255, 220))
    elif art == "pommes":
        for i in range(7):
            x = g * (0.26 + i * 0.075)
            d.rounded_rectangle((x, g * (0.08 + (i % 3) * 0.05), x + g * 0.07, g * 0.6), radius=g * 0.02, fill=(255, 205, 70, 255), outline=(190, 120, 20, 255), width=int(2.5 * S))
        d.polygon([(g * 0.2, g * 0.42), (g * 0.8, g * 0.42), (g * 0.7, g * 0.95), (g * 0.3, g * 0.95)], fill=(225, 50, 45, 255), outline=TINTE)
        d.line([(g * 0.2, g * 0.42), (g * 0.8, g * 0.42), (g * 0.7, g * 0.95), (g * 0.3, g * 0.95), (g * 0.2, g * 0.42)], fill=TINTE, width=lw, joint="curve")
    elif art == "wolke":   # "hmpf"-Dampfwoelkchen beim Schmollen
        for cx, cy, r in ((0.35, 0.55, 0.2), (0.55, 0.45, 0.24), (0.72, 0.58, 0.17), (0.5, 0.65, 0.2)):
            d.ellipse((g * (cx - r) - lw, g * (cy - r) - lw, g * (cx + r) + lw, g * (cy + r) + lw), fill=TINTE)
        for cx, cy, r in ((0.35, 0.55, 0.2), (0.55, 0.45, 0.24), (0.72, 0.58, 0.17), (0.5, 0.65, 0.2)):
            d.ellipse((g * (cx - r), g * (cy - r), g * (cx + r), g * (cy + r)), fill=(255, 255, 255, 255))
    return im.resize((groesse, groesse), Image.LANCZOS)
