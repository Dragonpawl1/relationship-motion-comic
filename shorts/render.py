"""Moki & Luma Renderer: Szenenbeschreibung (JSON) -> MP4, 1080x1920, echte 60 FPS, mit Musik und Geraeuschen.

Aufruf:  python render.py spec.json ausgabe.mp4 --assets ./assets

Die Szenenbeschreibung kommt von der Story-KI und nutzt nur das feste Vokabular unten
(AKTIONEN, PAAR_AKTIONEN, ORTE, GERAEUSCHE). Unbekanntes wird auf sichere Werte gesetzt.
"""
from __future__ import annotations

import argparse
import json
import math
import random
import subprocess
import tempfile
import unicodedata
from functools import lru_cache
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

W, H, FPS = 1080, 1920, 60
BODEN = 1540                      # y der Fuesse
HIER = Path(__file__).resolve().parent
ORTE = {"flur": "motion__v2__backgrounds__apartment_entrance.png",
        "kueche": "motion__v2__backgrounds__kitchen.png",
        "wohnzimmer": "motion__v2__backgrounds__living_room.png"}
AKTIONEN = ["steht", "kommt_rein", "huepft", "winkt", "schmollt", "erschrickt", "handy", "isst",
            "schlaeft", "dreht_weg", "kichert", "wartet"]
PAAR_AKTIONEN = ["umarmen", "wangenkuss", "kuscheln"]
GERAEUSCHE = {"schritte": "foley__v4__walking-in-socks.mp3", "tuer": "foley__v4__door-open-close.mp3",
              "kuss": "foley__v4__kiss-soft.mp3", "rascheln": "foley__v4__clothing-rustle.mp3",
              "decke": "foley__v4__blanket-movement.mp3", "tippen": "foley__v4__waiting-foot-taps-v9.mp3"}
MUSIK = "music__v5__soft-lofi-piano-mastered-cc0.mp3"
EMOJI_FONT_KANDIDATEN = [HIER / "fonts" / "NotoColorEmoji.ttf", Path("/usr/share/fonts/truetype/noto/NotoColorEmoji.ttf")]
# Emojis, die eine Aktion automatisch mitbringt
AKTION_EMOJI = {"schmollt": "\U0001F4A2", "erschrickt": "❗", "handy": "\U0001F4F1", "isst": "\U0001F35F",
                "schlaeft": "\U0001F4A4", "kichert": "\U0001F92D", "wartet": "⏳"}
HERZEN = ["\U0001F497", "\U0001F496", "\U0001F495", "\U0001F497", "\U0001F49E"]
ZUSATZ = ("️", "‍")      # Variationsselektor und Verbinder haengen am Emoji


def ease(x: float) -> float:
    x = max(0.0, min(1.0, x))
    return x * x * (3 - 2 * x)


def back_out(x: float) -> float:
    x = max(0.0, min(1.0, x))
    c1, c3 = 1.70158, 2.70158
    return 1 + c3 * (x - 1) ** 3 + c1 * (x - 1) ** 2


# ---------------------------------------------------------------- Schriften und Emojis
class Schrift:
    def __init__(self):
        ersatz = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
        hook = HIER / "fonts" / "Montserrat.ttf"
        self.hook = ImageFont.truetype(str(hook) if hook.exists() else ersatz, 64)
        try:
            self.hook.set_variation_by_name("ExtraBold")
        except Exception:  # noqa: BLE001 - keine variable Schrift
            pass
        blase = HIER / "fonts" / "ComicRelief-Bold.ttf"
        self.blase = ImageFont.truetype(str(blase) if blase.exists() else ersatz, 50)
        pfad = next((p for p in EMOJI_FONT_KANDIDATEN if p.exists()), None)
        self.emoji = ImageFont.truetype(str(pfad), 109) if pfad else None

    @lru_cache(maxsize=256)
    def emoji_bild(self, zeichen: str, groesse: int) -> Image.Image | None:
        if not self.emoji:
            return None
        im = Image.new("RGBA", (160, 160), (0, 0, 0, 0))
        ImageDraw.Draw(im).text((8, 8), zeichen, font=self.emoji, embedded_color=True)
        bb = im.getbbox()
        if not bb:
            return None
        im = im.crop(bb)
        f = groesse / max(im.size)
        return im.resize((max(1, int(im.width * f)), max(1, int(im.height * f))), Image.LANCZOS)


def ist_emoji(z: str) -> bool:
    o = ord(z)
    return o >= 0x1F000 or 0x2600 <= o <= 0x27BF or o in (0x2764, 0x2763, 0x203C, 0x2049) or unicodedata.category(z) == "So"


def laeufe(text: str):
    """Teilt Text in (ist_emoji, stueck); Variationsselektoren/ZWJ haengen am Emoji."""
    aus, puffer, modus = [], "", None
    for z in text:
        if z in ZUSATZ and modus:
            puffer += z
            continue
        e = ist_emoji(z)
        if modus is None or e == modus:
            puffer += z
        else:
            aus.append((modus, puffer))
            puffer = z
        modus = e
    if puffer:
        aus.append((modus, puffer))
    return aus


def text_breite(s: Schrift, font, text: str, groesse: int) -> int:
    b = 0
    for e, t in laeufe(text):
        b += int(groesse * 1.1) * len([z for z in t if z not in ZUSATZ]) if e else int(font.getlength(t))
    return b


def umbrechen(s: Schrift, font, text: str, groesse: int, max_b: int, max_zeilen: int = 3):
    woerter, zeilen, akt = [], [], ""
    for w in text.split():   # Emoji-Woerter kleben am vorherigen Wort (kein Emoji allein in der Zeile)
        if woerter and all(ist_emoji(z) or z in ZUSATZ for z in w):
            woerter[-1] += " " + w
        else:
            woerter.append(w)
    for w in woerter:
        probe = (akt + " " + w).strip()
        if text_breite(s, font, probe, groesse) <= max_b or not akt:
            akt = probe
        else:
            zeilen.append(akt)
            akt = w
    if akt:
        zeilen.append(akt)
    return zeilen[:max_zeilen]


def zeichne_zeile(bild: Image.Image, s: Schrift, font, text: str, x: int, y: int, groesse: int, farbe, kontur=0, kontur_farbe=(0, 0, 0)):
    d = ImageDraw.Draw(bild)
    for e, t in laeufe(text):
        if e:
            for z in [c for c in t if c not in ZUSATZ]:
                em = s.emoji_bild(z, int(groesse * 1.0))
                if em:
                    bild.alpha_composite(em, (int(x + groesse * 0.05), int(y + groesse * 0.12)))
                x += int(groesse * 1.1)
        else:
            d.text((x, y), t, font=font, fill=farbe, stroke_width=kontur, stroke_fill=kontur_farbe)
            x += int(font.getlength(t))


# ---------------------------------------------------------------- Figuren
class Bibliothek:
    def __init__(self, ordner: Path):
        self.o = Path(ordner)
        self.hintergrund = {}
        for k, datei in ORTE.items():
            im = Image.open(self.o / datei).convert("RGB")
            f = max(W / im.width, H / im.height)
            im = im.resize((math.ceil(im.width * f), math.ceil(im.height * f)), Image.LANCZOS)
            left, top = (im.width - W) // 2, (im.height - H) // 2
            self.hintergrund[k] = im.crop((left, top, left + W, top + H))
        self.zyklen = {
            "moki": self._zyklus("motion__v2__cycles__moki__walk__frame_{:02d}.png"),
            "luma": self._zyklus("motion__v2__cycles__luma__idle__frame_{:02d}.png"),
            "kuscheln": self._zyklus("motion__v2__cycles__couple__reunion_hug__frame_{:02d}.png"),
        }
        self.clips = {}
        for name, datei, fps in [("umarmen", "motion__v11__couple-hug.mp4", 60), ("winkt_luma", "motion__v11__luma-wait-wave.mp4", 60),
                                 ("wangenkuss", "motion__v5__couple-cheek-kiss.mp4", 25)]:
            pfad = self.o / datei
            if pfad.exists():
                self.clips[name] = (self._clip_freistellen(pfad), fps)

    def _zyklus(self, muster: str):
        bilder = []
        for i in range(1, 17):
            p = self.o / muster.format(i)
            try:
                im = Image.open(p)
                im.load()
                bilder.append(im.convert("RGBA"))
            except Exception:  # noqa: BLE001 - defekte Einzelbilder ueberspringen
                continue
        if not bilder:
            raise SystemExit(f"Keine Bilder fuer {muster}")
        return bilder

    @staticmethod
    def _clip_freistellen(pfad: Path):
        info = json.loads(subprocess.check_output(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries",
                                                   "stream=width,height", "-of", "json", str(pfad)]))["streams"][0]
        w, h = info["width"], info["height"]
        roh = subprocess.check_output(["ffmpeg", "-v", "error", "-i", str(pfad), "-f", "rawvideo", "-pix_fmt", "rgb24", "-"])
        n = len(roh) // (w * h * 3)
        arr = np.frombuffer(roh, np.uint8)[: n * w * h * 3].reshape(n, h, w, 3).astype(np.int16)
        bilder = []
        for fr in arr:
            r, g, b = fr[..., 0], fr[..., 1], fr[..., 2]
            gruen = g - np.maximum(r, b)                      # wie stark Gruen ueberwiegt
            a = np.clip(255 - (gruen - 40) * 4, 0, 255)       # >104 Ueberhang = voll transparent
            g2 = np.where(gruen > 0, np.maximum(r, b) + np.minimum(gruen, 10), g)   # Gruenstich entfernen
            rgba = np.dstack([r, g2, b, a]).clip(0, 255).astype(np.uint8)
            bilder.append(Image.fromarray(rgba, "RGBA"))
        return bilder


class Figurenlager:
    """Zwischenspeicher fuer skalierte/gespiegelte Sprites."""

    def __init__(self):
        self.cache = {}

    def hole(self, schluessel, bild: Image.Image, skala: float, spiegeln: bool, sx: float = 1.0, sy: float = 1.0):
        k = (schluessel, round(skala * sx, 3), round(skala * sy, 3), spiegeln)
        if k not in self.cache:
            im = bild.transpose(Image.FLIP_LEFT_RIGHT) if spiegeln else bild
            im = im.resize((max(1, int(im.width * skala * sx)), max(1, int(im.height * skala * sy))), Image.LANCZOS)
            if len(self.cache) > 2500:
                self.cache.clear()
            bb = im.getbbox() or (0, 0, im.width, im.height)
            im.info["unten"] = im.height - bb[3]
            im.info["oben"] = bb[1]
            self.cache[k] = im
        return self.cache[k]


# ---------------------------------------------------------------- Szenen
SKALA_ZYKLUS = 0.96     # 820-px-Leinwand -> ca. 660 px sichtbare Figur
SKALA_CLIP = 1.02       # 778-px-Clip
SKALA_CLIP_V5 = 1.52    # 628-px-Clip (gleiche Figurengroesse wie Einzelszenen)
SKALA_KUSCHELN = 1.13   # reunion_hug-Zyklus auf ca. 660 px Figurhoehe


def figur_zustand(f: dict, t: float, dauer: float):
    """Gibt (x, y_offset, sx, sy, drehung, spiegeln, laeuft) fuer eine Einzelfigur zurueck."""
    akt = f.get("aktion", "steht")
    x_ziel = float(f.get("x", 0.5)) * W
    x, dy, sx, sy, rot, spiegeln = x_ziel, 0.0, 1.0, 1.0, 0.0, bool(f.get("spiegeln", False))
    atem = math.sin(t * 2 * math.pi * 0.55 + (1 if f["wer"] == "luma" else 0))
    sy, sx = 1 + 0.012 * atem, 1 - 0.006 * atem
    laeuft = False
    if akt == "kommt_rein":
        von = -260 if f.get("von", "links") == "links" else W + 260
        p = ease(t / 1.6)
        x = von + (x_ziel - von) * p
        laeuft = p < 1
        if laeuft:
            dy = -abs(math.sin(t * math.pi * 3.2)) * 18
    elif akt == "huepft" or akt == "kichert":
        frequenz = 2.2 if akt == "huepft" else 3.5
        hoehe = 60 if akt == "huepft" else 14
        ph = (t * frequenz) % 1.0
        dy = -math.sin(ph * math.pi) * hoehe
        if ph < 0.12 or ph > 0.92:
            sy, sx = 0.94, 1.05
    elif akt == "erschrickt":
        start = float(f.get("t", 0.4))
        if t >= start:
            p = (t - start) / 0.45
            if p < 1:
                dy = -math.sin(p * math.pi) * 90
                sy, sx = (1.08, 0.95) if p < 0.5 else (0.95, 1.04)
    elif akt == "schmollt":
        spiegeln = not spiegeln
        rot = math.sin(t * 22) * 1.6 if (t % 1.6) < 0.45 else 0
        dy = 0
    elif akt == "dreht_weg":
        spiegeln = t > 0.35
    elif akt == "schlaeft":
        rot = -7 + math.sin(t * 1.6) * 1.2
        sy = 1 + 0.02 * math.sin(t * 2.0)
    elif akt in ("handy", "isst"):
        rot = 3 if akt == "handy" else 0
        if akt == "isst":
            dy = -abs(math.sin(t * math.pi * 2.4)) * 8
    elif akt == "wartet":
        dy = -abs(math.sin(t * math.pi * 1.8)) * 6
    return x, dy, sx, sy, rot, spiegeln, laeuft


class Renderer:
    def __init__(self, assets: Path):
        self.bib = Bibliothek(assets)
        self.s = Schrift()
        self.lager = Figurenlager()
        self.assets = Path(assets)

    # -------- Sprite einer Figur zur Zeit t
    def figur_sprite(self, f: dict, t: float, dauer: float):
        wer = f["wer"]
        x, dy, sx, sy, rot, spiegeln, laeuft = figur_zustand(f, t, dauer)
        if wer == "luma" and f.get("aktion") == "winkt" and "winkt_luma" in self.bib.clips:
            bilder, fps = self.bib.clips["winkt_luma"]
            i = int((t + 0.9) * fps) % len(bilder)
            return self.lager.hole(("winkt", i), bilder[i], SKALA_CLIP, spiegeln, sx, sy), x, dy, rot
        zyklus = self.bib.zyklen[wer]
        if wer == "moki":
            i = int(t * 14) % len(zyklus) if laeuft else 0
        else:
            i = int(t * 9) % len(zyklus)
        return self.lager.hole((wer, i), zyklus[i], SKALA_ZYKLUS, spiegeln, sx, sy), x, dy, rot

    def paar_sprite(self, p: dict, t: float):
        art = p.get("aktion", "umarmen")
        x = float(p.get("x", 0.5)) * W
        if art in self.bib.clips:
            bilder, fps = self.bib.clips[art]
            i = min(int(t * fps), len(bilder) - 1)
            sk = SKALA_CLIP if fps == 60 else SKALA_CLIP_V5
            return self.lager.hole((art, i), bilder[i], sk, False), x
        zyklus = self.bib.zyklen["kuscheln"]
        i = int(t * 8) % len(zyklus)
        atem = 1 + 0.01 * math.sin(t * 3.4)
        return self.lager.hole(("kuscheln", i), zyklus[i], SKALA_KUSCHELN, False, 1, atem), x

    # -------- Sprechblase
    def sprechblase(self, text: str):
        zeilen = umbrechen(self.s, self.s.blase, text, 50, 620, 3)
        zh = 62
        b = max(text_breite(self.s, self.s.blase, z, 50) for z in zeilen) + 80
        h = zh * len(zeilen) + 56
        im = Image.new("RGBA", (b + 20, h + 20), (0, 0, 0, 0))
        d = ImageDraw.Draw(im)
        d.rounded_rectangle((10, 10, 10 + b, 10 + h), radius=44, fill=(255, 255, 255, 255), outline=(25, 25, 25, 255), width=6)
        for n, z in enumerate(zeilen):
            zb = text_breite(self.s, self.s.blase, z, 50)
            zeichne_zeile(im, self.s, self.s.blase, z, 10 + (b - zb) // 2, 10 + 24 + n * zh, 50, (25, 25, 25))
        return im

    # -------- Hook oben
    @lru_cache(maxsize=8)
    def hook_bild(self, text: str):
        zeilen = umbrechen(self.s, self.s.hook, text, 64, 900, 2)
        zh = 82
        im = Image.new("RGBA", (W, zh * len(zeilen) + 40), (0, 0, 0, 0))
        for n, z in enumerate(zeilen):
            zb = text_breite(self.s, self.s.hook, z, 64)
            zeichne_zeile(im, self.s, self.s.hook, z, (W - zb) // 2, 16 + n * zh, 64, (255, 255, 255), kontur=7, kontur_farbe=(20, 20, 20))
        return im

    # -------- ein Bild der Szene
    def szene_bild(self, sz: dict, t: float):
        dauer = float(sz["dauer"])
        bild = self.bib.hintergrund.get(sz.get("ort"), self.bib.hintergrund["wohnzimmer"]).convert("RGBA")
        koepfe = {}
        ebenen = []
        if sz.get("paar"):
            spr, x = self.paar_sprite(sz["paar"], t)
            ebenen.append((spr, x, 0.0, 0.0))
            sicht = spr.height - spr.info.get("unten", 0) - spr.info.get("oben", 0)
            koepfe["moki"] = (x - spr.width * 0.16, BODEN - sicht * 0.95)
            koepfe["luma"] = (x + spr.width * 0.16, BODEN - sicht * 0.88)
        for f in sz.get("figuren", []):
            spr, x, dy, rot = self.figur_sprite(f, t, dauer)
            ebenen.append((spr, x, dy, rot))
            sicht = spr.height - spr.info.get("unten", 0) - spr.info.get("oben", 0)
            koepfe[f["wer"]] = (x, BODEN + dy - sicht * 0.93)
        # Schatten, dann Figuren
        schatten = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        sd = ImageDraw.Draw(schatten)
        for spr, x, dy, rot in ebenen:
            bw = spr.width * 0.55
            weg = max(0.4, 1 + dy / 200)
            sd.ellipse((x - bw / 2 * weg, BODEN - 14, x + bw / 2 * weg, BODEN + 20), fill=(90, 60, 30, int(52 * weg)))
        bild.alpha_composite(schatten)
        for spr, x, dy, rot in ebenen:
            unten = spr.info.get("unten", 0)
            s = spr.rotate(rot, resample=Image.BICUBIC, expand=True) if abs(rot) > 0.2 else spr
            extra = (s.height - spr.height) / 2
            bild.alpha_composite(s, (int(x - s.width / 2), int(BODEN + dy - s.height + unten + extra + 6)))
        # Emojis an Figuren (Aktion + explizite Effekte)
        effekte = list(sz.get("effekte", []))
        for f in sz.get("figuren", []):
            if f.get("aktion") in AKTION_EMOJI:
                effekte.append({"emoji": AKTION_EMOJI[f["aktion"]], "wer": f["wer"],
                                "t": 0.3 if f["aktion"] != "erschrickt" else float(f.get("t", 0.4)),
                                "art": "halten" if f["aktion"] in ("handy", "isst") else "schweben"})
        for e in effekte:
            self.effekt(bild, e, t, koepfe)
        return bild, koepfe

    def effekt(self, bild, e, t, koepfe):
        start = float(e.get("t", 0))
        if t < start:
            return
        p = t - start
        kopf = koepfe.get(e.get("wer", "luma")) or (W / 2, 800)
        art = e.get("art", "schweben")
        z = e.get("emoji") or HERZEN[2]
        if art == "herzen":
            rnd = random.Random(hash((z, start)) & 0xFFFF)
            herz_emoji = z in HERZEN or z in ("❤️", "❤")
            for k in range(5):
                verz = k * 0.18
                if p < verz:
                    continue
                q = (p - verz) / 1.9
                if q > 1:
                    continue
                gr = int(80 + rnd.random() * 40)
                em = self.s.emoji_bild(HERZEN[k] if herz_emoji else z, gr)
                if not em:
                    continue
                em = em.copy()
                em.putalpha(em.getchannel("A").point(lambda a: int(a * (1 - max(0, q - 0.6) / 0.4))))
                x = kopf[0] + (k - 2) * 70 + math.sin(q * 5 + k) * 18
                y = kopf[1] + 60 - q * 360
                bild.alpha_composite(em, (int(x - em.width / 2), int(y)))
            return
        if art == "halten":
            em = self.s.emoji_bild(z, 120)
            if em:
                bild.alpha_composite(em, (int(kopf[0] + 70), int(kopf[1] + 330 + math.sin(t * 5) * 4)))
            return
        # schweben / plopp neben dem Kopf
        q = min(1.0, p / 0.3)
        gr = int(115 * back_out(q))
        if gr < 8:
            return
        em = self.s.emoji_bild(z, gr)
        if em:
            bild.alpha_composite(em, (int(kopf[0] + 120 - em.width / 2), int(kopf[1] - 30 - em.height / 2 + math.sin(t * 4) * 8)))

    # -------- ganzes Video
    def render(self, spec: dict, ziel: Path, arbeits: Path):
        spec = normalisieren(spec)
        szenen = spec["szenen"]
        gesamt = sum(float(s["dauer"]) for s in szenen)
        n_bilder = int(round(gesamt * FPS))
        video = arbeits / "_nur_bild.mp4"      # Zwischenstand ohne Ton (nie gleich dem Ziel)
        enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                                "-c:v", "libx264", "-preset", "medium", "-crf", "17", "-tune", "animation", "-pix_fmt", "yuv420p",
                                "-g", "120", "-r", str(FPS), "-fps_mode", "cfr", "-movflags", "+faststart", str(video)], stdin=subprocess.PIPE)
        hook = self.hook_bild(spec["hook"]) if spec.get("hook") else None
        blasen_cache = {}
        letzte, ton_ereignisse = None, []
        start = 0.0
        rgb = None
        for si, sz in enumerate(szenen):
            dauer = float(sz["dauer"])
            for g in sz.get("geraeusche", []):
                ton_ereignisse.append((g["art"], start + float(g.get("t", 0)), float(g.get("dauer", 2.0))))
            for b in sz.get("sprechblasen", []):
                ton_ereignisse.append(("plopp", start + float(b.get("t", 0)), 0.2))
            for k in range(int(round(dauer * FPS))):
                t = k / FPS
                bild, koepfe = self.szene_bild(sz, t)
                # Kamera: sanftes Hineinzoomen + Punch auf die Pointe
                zoom = 1.0
                if sz.get("kamera") == "zoom_rein":
                    zoom = 1.0 + 0.07 * ease(t / dauer)
                pt = sz.get("punch")
                if pt is not None and 0 <= t - float(pt) < 0.35:
                    zoom += 0.06 * math.sin((t - float(pt)) / 0.35 * math.pi)
                if zoom > 1.001:
                    fx, fy = W / 2, BODEN - 380
                    bw, bh = int(W * zoom), int(H * zoom)
                    gross = bild.resize((bw, bh), Image.BILINEAR)
                    lx, ly = int(fx * zoom - fx), int(fy * zoom - fy)
                    bild = gross.crop((lx, ly, lx + W, ly + H))
                # Sprechblasen
                for bi, b in enumerate(sz.get("sprechblasen", [])):
                    bt, bd = float(b.get("t", 0)), float(b.get("dauer", 1.8))
                    if not (bt <= t <= bt + bd):
                        continue
                    if (si, bi) not in blasen_cache:
                        blasen_cache[(si, bi)] = self.sprechblase(b["text"])
                    bl = blasen_cache[(si, bi)]
                    pin = back_out((t - bt) / 0.28)
                    pout = 1 - ease((t - (bt + bd - 0.18)) / 0.18) if t > bt + bd - 0.18 else 1
                    sk = max(0.05, pin * pout)
                    kx, ky = koepfe.get(b.get("wer", "moki"), (W / 2, 900))
                    cx = min(max(kx, bl.width / 2 + 70), W - bl.width / 2 - 120)
                    cy = max(ky - bl.height / 2 - 70, 470 + bl.height / 2)
                    d = ImageDraw.Draw(bild)
                    if sk > 0.6:   # Schwanz der Blase
                        unten = cy + bl.height / 2 * sk - 14
                        spitze = (kx + (14 if kx > cx else -14), ky - 18)
                        d.polygon([(cx - 26, unten), (cx + 26, unten), spitze], fill=(255, 255, 255, 255), outline=(25, 25, 25, 255))
                        d.line([(cx - 26, unten), spitze, (cx + 26, unten)], fill=(25, 25, 25, 255), width=6)
                    s = bl if abs(sk - 1) < 0.01 else bl.resize((max(1, int(bl.width * sk)), max(1, int(bl.height * sk))), Image.BILINEAR)
                    bild.alpha_composite(s, (int(cx - s.width / 2), int(cy - s.height / 2)))
                if hook is not None:
                    bild.alpha_composite(hook, (0, 250))
                # Szenenwechsel: kurze Blende
                rgb = bild.convert("RGB")
                if si > 0 and letzte is not None and t < 0.16:
                    rgb = Image.blend(letzte, rgb, ease(t / 0.16))
                enc.stdin.write(rgb.tobytes())
            letzte = rgb
            start += dauer
        enc.stdin.close()
        if enc.wait() != 0:
            raise SystemExit("Video-Encoding fehlgeschlagen")
        self.tonspur(arbeits, gesamt, ton_ereignisse, spec.get("musik_start"))
        subprocess.check_call(["ffmpeg", "-v", "error", "-y", "-i", str(video), "-i", str(arbeits / "ton.m4a"), "-map", "0:v", "-map", "1:a",
                               "-c:v", "copy", "-c:a", "copy", "-shortest", "-movflags", "+faststart", str(ziel)])
        return {"dauer": gesamt, "bilder": n_bilder}

    def tonspur(self, arbeits: Path, gesamt: float, ereignisse, musik_start=None):
        eingaben, filter_teile, mix = ["-i", str(self.assets / MUSIK)], [], []
        mstart = float(musik_start) if musik_start is not None else random.uniform(0, 18)
        filter_teile.append(f"[0:a]atrim=start={mstart:.2f}:duration={gesamt + 0.2:.2f},asetpts=PTS-STARTPTS,"
                            f"afade=t=in:d=0.4,afade=t=out:st={max(0, gesamt - 0.7):.2f}:d=0.7,volume=0.55[m]")
        mix.append("[m]")
        n, k = 1, 0
        for art, t0, dauer in ereignisse:
            ms = int(t0 * 1000)
            k += 1
            if art == "plopp":
                filter_teile.append(f"sine=f=880:d=0.09,afade=t=out:d=0.09,volume=0.10,adelay={ms}|{ms}[p{k}]")
                mix.append(f"[p{k}]")
            elif art in GERAEUSCHE and (self.assets / GERAEUSCHE[art]).exists():
                eingaben += ["-i", str(self.assets / GERAEUSCHE[art])]
                d = min(dauer, 4.0)
                filter_teile.append(f"[{n}:a]atrim=duration={d:.2f},afade=t=out:st={max(0, d - 0.25):.2f}:d=0.25,"
                                    f"volume=0.9,adelay={ms}|{ms}[g{k}]")
                mix.append(f"[g{k}]")
                n += 1
        fc = (";".join(filter_teile) + ";" + "".join(mix)
              + f"amix=inputs={len(mix)}:normalize=0:duration=first,loudnorm=I=-14:TP=-1.5:LRA=11,aresample=48000[a]")
        subprocess.check_call(["ffmpeg", "-v", "error", "-y", *eingaben, "-filter_complex", fc, "-map", "[a]", "-t", f"{gesamt:.2f}",
                               "-c:a", "aac", "-b:a", "192k", "-ar", "48000", str(arbeits / "ton.m4a")])


def normalisieren(spec: dict) -> dict:
    """Macht jede KI-Ausgabe renderbar: bekannte Werte, sinnvolle Grenzen."""
    aus = {"hook": str(spec.get("hook") or "")[:90], "szenen": [], "musik_start": spec.get("musik_start")}
    for sz in (spec.get("szenen") or [])[:5]:
        n = {"ort": sz.get("ort") if sz.get("ort") in ORTE else "wohnzimmer",
             "dauer": max(1.8, min(6.0, float(sz.get("dauer") or 3.0))),
             "kamera": sz.get("kamera") if sz.get("kamera") in ("ruhig", "zoom_rein") else "ruhig",
             "punch": sz.get("punch"), "figuren": [], "sprechblasen": [], "effekte": [], "geraeusche": []}
        paar = sz.get("paar")
        if isinstance(paar, dict) and paar.get("aktion") in PAAR_AKTIONEN:
            n["paar"] = {"aktion": paar["aktion"], "x": max(0.3, min(0.7, float(paar.get("x", 0.5))))}
        else:
            for f in (sz.get("figuren") or [])[:2]:
                if f.get("wer") not in ("moki", "luma"):
                    continue
                n["figuren"].append({"wer": f["wer"], "aktion": f.get("aktion") if f.get("aktion") in AKTIONEN else "steht",
                                     "x": max(0.22, min(0.78, float(f.get("x", 0.35 if f["wer"] == "moki" else 0.68)))),
                                     "von": f.get("von", "links"), "t": f.get("t", 0.4), "spiegeln": bool(f.get("spiegeln", False))})
        for b in (sz.get("sprechblasen") or [])[:2]:
            text = " ".join(str(b.get("text", "")).split()[:9])
            if text:
                n["sprechblasen"].append({"wer": b.get("wer") if b.get("wer") in ("moki", "luma") else "moki", "text": text,
                                          "t": max(0.0, float(b.get("t", 0.3))), "dauer": max(1.0, min(3.5, float(b.get("dauer", 1.8))))})
        for e in (sz.get("effekte") or [])[:3]:
            n["effekte"].append({"emoji": str(e.get("emoji") or HERZEN[2])[:2], "wer": e.get("wer", "luma"), "t": float(e.get("t", 0.5)),
                                 "art": e.get("art") if e.get("art") in ("herzen", "schweben", "halten") else "schweben"})
        for g in (sz.get("geraeusche") or [])[:3]:
            if g.get("art") in GERAEUSCHE:
                n["geraeusche"].append({"art": g["art"], "t": float(g.get("t", 0)), "dauer": float(g.get("dauer", 2.0))})
        if not n["figuren"] and "paar" not in n:
            n["figuren"] = [{"wer": "moki", "aktion": "steht", "x": 0.35}, {"wer": "luma", "aktion": "steht", "x": 0.68}]
        aus["szenen"].append(n)
    if not aus["szenen"]:
        raise ValueError("Keine Szenen")
    return aus


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("spec")
    ap.add_argument("ziel")
    ap.add_argument("--assets", default=str(HIER / "assets"))
    a = ap.parse_args()
    spec = json.loads(Path(a.spec).read_text(encoding="utf-8"))
    with tempfile.TemporaryDirectory() as tmp:
        r = Renderer(Path(a.assets)).render(spec, Path(a.ziel), Path(tmp))
    print(json.dumps(r))


if __name__ == "__main__":
    main()
