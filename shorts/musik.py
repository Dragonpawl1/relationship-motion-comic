"""Komponiert pro Video eigene Musik, passend zu den Szenen (verspielt / schmollen / romantisch),
mit Akzenten auf Kuss und Schreck. Klang: echte Instrumente aus dem FluidR3-Soundfont.

musik.erzeugen(szenen, gesamt, ziel_wav, seed) -> True/False
"""
from __future__ import annotations

import random
import shutil
import struct
import subprocess
import tempfile
from pathlib import Path

SOUNDFONT_KANDIDATEN = [Path("/usr/share/sounds/sf2/FluidR3_GM.sf2"), Path("/usr/share/soundfonts/FluidR3_GM.sf2")]
TEMPO = 104
DUR = [0, 2, 4, 5, 7, 9, 11]
PROGRESSION = {"verspielt": [0, 4, 5, 3], "schmollen": [5, 2, 3, 4], "romantisch": [3, 4, 2, 5]}
# Kanal: (GM-Programm, Lautstaerke, Hall, Panorama)
KANAELE = {0: (45, 92, 40, 64),    # Pizzicato-Bass
           1: (49, 70, 80, 64),    # weiche Streicher
           2: (24, 88, 50, 44),    # Nylongitarre (Ukulele-Gefuehl)
           3: (46, 92, 75, 84),    # Harfe
           4: (9, 78, 70, 76),     # Glockenspiel
           5: (70, 96, 35, 60),    # Fagott (grummelig)
           6: (8, 80, 80, 70),     # Celesta
           7: (13, 90, 50, 64)}    # Xylophon
SCHLAGZEUG = 9


def soundfont() -> Path | None:
    return next((p for p in SOUNDFONT_KANDIDATEN if p.exists()), None)


def bereit() -> bool:
    """Installiert fluidsynth + Soundfont auf dem GitHub-Runner, falls noetig."""
    if shutil.which("fluidsynth") and soundfont():
        return True
    if not shutil.which("sudo") or not shutil.which("apt-get"):
        return False
    try:
        subprocess.run(["sudo", "apt-get", "update", "-qq"], check=False, timeout=180, capture_output=True)
        subprocess.run(["sudo", "apt-get", "install", "-y", "-qq", "fluidsynth", "fluid-soundfont-gm"], check=True, timeout=300,
                       capture_output=True)
    except Exception:  # noqa: BLE001
        return False
    return bool(shutil.which("fluidsynth") and soundfont())


# ---------------------------------------------------------------- MIDI schreiben
def _vlq(n: int) -> bytes:
    aus = [n & 0x7F]
    n >>= 7
    while n:
        aus.append((n & 0x7F) | 0x80)
        n >>= 7
    return bytes(reversed(aus))


def midi_schreiben(noten, pfad: Path, ppq: int = 480):
    """noten: Liste (start_s, dauer_s, kanal, tonhoehe, staerke)."""
    sek_pro_tick = 60 / TEMPO / ppq
    ev = []
    for kanal, (prog, vol, hall, pan) in KANAELE.items():
        ev += [(0, 0, bytes([0xC0 | kanal, prog])), (0, 1, bytes([0xB0 | kanal, 7, vol])),
               (0, 1, bytes([0xB0 | kanal, 91, hall])), (0, 1, bytes([0xB0 | kanal, 10, pan]))]
    ev += [(0, 1, bytes([0xB0 | SCHLAGZEUG, 7, 70])), (0, 1, bytes([0xB0 | SCHLAGZEUG, 91, 40]))]
    for start, dauer, kanal, ton, staerke in noten:
        a = int(max(0, start) / sek_pro_tick)
        b = max(a + 1, int((max(0, start) + dauer) / sek_pro_tick))
        ton, staerke = int(max(0, min(127, ton))), int(max(1, min(127, staerke)))
        ev.append((a, 3, bytes([0x90 | kanal, ton, staerke])))
        ev.append((b, 2, bytes([0x80 | kanal, ton, 0])))
    ev.sort(key=lambda e: (e[0], e[1]))
    spur, jetzt = bytearray(), 0
    tempo = int(60_000_000 / TEMPO)
    spur += b"\x00\xff\x51\x03" + tempo.to_bytes(3, "big")
    for t, _, daten in ev:
        spur += _vlq(t - jetzt) + daten
        jetzt = t
    spur += b"\x00\xff\x2f\x00"
    pfad.write_bytes(b"MThd" + struct.pack(">IHHH", 6, 0, 1, ppq) + b"MTrk" + struct.pack(">I", len(spur)) + bytes(spur))


# ---------------------------------------------------------------- Komposition
def stimmung(sz: dict) -> str:
    if sz.get("stimmung") in PROGRESSION:
        return sz["stimmung"]
    if sz.get("paar"):
        return "romantisch"
    grummel = {"schmollt", "dreht_weg", "wartet"}
    gefuehle = {"schmollt", "wuetend", "genervt", "traurig", "muede"}
    for f in sz.get("figuren", []):
        if f.get("aktion") in grummel or f.get("gefuehl") in gefuehle:
            return "schmollen"
    return "verspielt"


def akkord(grund: int, stufe: int, lage: int = 0):
    return [grund + lage + DUR[(stufe + k) % 7] + 12 * ((stufe + k) // 7) for k in (0, 2, 4)]


def tonleiter(grund: int, von: int, bis: int):
    return [n for n in range(von, bis + 1) if (n - grund) % 12 in DUR]


def komponieren(szenen, gesamt: float, seed: int):
    rnd = random.Random(seed)
    grund = rnd.choice([60, 62, 65, 67]) - 12        # C/D/F/G-Dur, Akkorde um die 4. Oktave
    schlag = 60 / TEMPO
    takt = 4 * schlag
    grenzen, t = [], 0.0
    for sz in szenen:
        grenzen.append((t, t + float(sz["dauer"]), stimmung(sz), sz))
        t += float(sz["dauer"])

    def stimmung_bei(zeit):
        for a, b, s, _ in grenzen:
            if a <= zeit < b:
                return s
        return grenzen[-1][2]

    noten = []
    rhythmen = [[(0, .5), (.5, .5), (1, 1), (2.5, .5), (3, 1)], [(0, 1), (1.5, .5), (2, .5), (2.5, .5), (3, 1)],
                [(0, .5), (1, .5), (1.5, .5), (2, 1.5), (3.5, .5)], [(0, 1.5), (1.5, .5), (2, .5), (3, 1)]]
    motiv = rnd.choice(rhythmen)
    kontur = [rnd.choice([-1, 1, 1, 2, -2, 0]) for _ in motiv]
    zaehler = {k: 0 for k in PROGRESSION}
    anzahl = int(gesamt / takt) + 2
    letzte_mel = grund + 24 + 4
    for nr in range(anzahl):
        t0 = nr * takt
        if t0 > gesamt + 0.2:
            break
        letzter = t0 + takt >= gesamt - 0.05
        for beat in range(4):                         # Stimmung darf auf jeder Zaehlzeit wechseln
            tb = t0 + beat * schlag
            s = stimmung_bei(tb + 0.01)
            if beat == 0 or s != stimmung_bei(tb - schlag + 0.01):
                prog = PROGRESSION[s]
                stufe = 0 if letzter else prog[zaehler[s] % len(prog)]
                if beat == 0:
                    zaehler[s] += 1
            ak = akkord(grund, stufe)
            bass = grund - 12 + DUR[stufe % 7]
            if s == "verspielt":
                if beat in (0, 2):
                    noten.append((tb, schlag * 0.8, 0, bass if beat == 0 else bass + 7, 92))
                for halb, staerke in ((0, 70), (0.5, 52)) if beat in (1, 3) else ((0, 76),):
                    for i, n in enumerate(ak + [ak[0] + 12]):
                        noten.append((tb + halb * schlag + i * 0.014, schlag * 0.45, 2, n, staerke - i * 3))
                noten.append((tb, 0.1, SCHLAGZEUG, 70, 34))
                noten.append((tb + schlag / 2, 0.1, SCHLAGZEUG, 70, 26))
                if beat in (1, 3):
                    noten.append((tb, 0.1, SCHLAGZEUG, 39, 30))
            elif s == "schmollen":
                folge = [bass, bass - 5, bass, bass - 3]
                noten.append((tb, schlag * 0.28, 5, folge[beat] + 12, 82))
                noten.append((tb + schlag / 2, schlag * 0.2, 0, ak[(beat + 1) % 3], 60))
                noten.append((tb, 0.08, SCHLAGZEUG, 76 if beat % 2 == 0 else 77, 40))
            else:  # romantisch
                if beat == 0 or s != stimmung_bei(tb - schlag + 0.01):
                    rest = takt - beat * schlag
                    for n in ak:
                        noten.append((tb, rest * 0.98, 1, n, 44))
                    noten.append((tb, rest * 0.98, 1, bass, 40))
                for i in range(2):
                    n = (ak + [x + 12 for x in ak])[(beat * 2 + i) % 6] + 12
                    noten.append((tb + i * schlag / 2, schlag * 1.4, 3, n, 70 - i * 6))
        # Melodie (verspielt: Glockenspiel, romantisch: Celesta), schmollen ohne Melodie
        s0 = stimmung_bei(t0 + 0.01)
        if s0 in ("verspielt", "romantisch") and not letzter:
            ak = akkord(grund, stufe)
            leiter = tonleiter(grund, grund + 21, grund + 38)
            kanal = 4 if s0 == "verspielt" else 6
            for (pos, laenge), schritt in zip(motiv if s0 == "verspielt" else motiv[::2], kontur):
                zeit = t0 + pos * schlag
                if zeit >= gesamt - 0.3:
                    break
                if pos in (0, 2):     # betonte Zeiten: naechster Akkordton
                    ziele = [n for n in leiter if (n - grund) % 12 in [(x - grund) % 12 for x in ak]]
                    letzte_mel = min(ziele, key=lambda n: abs(n - letzte_mel - schritt))
                else:
                    i = min(range(len(leiter)), key=lambda k: abs(leiter[k] - letzte_mel))
                    letzte_mel = leiter[max(0, min(len(leiter) - 1, i + schritt))]
                noten.append((zeit, laenge * schlag * (0.9 if s0 == "verspielt" else 1.6), kanal, letzte_mel, 80 if pos in (0, 2) else 66))
        if letzter:
            for n in akkord(grund, 0):
                noten.append((t0, takt * 1.2, 1, n, 48))
                noten.append((t0, takt * 1.2, 3, n + 12, 60))
            noten.append((t0, takt, 0, grund - 12, 80))
            break
    # Akzente
    for a, b, s, sz in grenzen:
        for g in sz.get("geraeusche", []):
            if g.get("art") == "kuss":
                tk = a + float(g.get("t", 0))
                leiter = tonleiter(grund, grund + 12, grund + 40)
                for i, n in enumerate(leiter[::1][:14]):
                    noten.append((tk - 0.05 + i * 0.03, 0.9, 3, n, 55 + i * 2))
                for i, n in enumerate(akkord(grund, 0, 36)):
                    noten.append((tk + 0.4 + i * 0.07, 1.2, 4, n, 70))
        for f in sz.get("figuren", []):
            if f.get("aktion") == "schmollt":
                tp = a + 0.15
                noten += [(tp, 0.22, 5, grund + 7 - 12, 96), (tp + 0.3, 0.45, 5, grund + 6 - 12, 96)]
            if f.get("aktion") == "erschrickt":
                ts = a + float(f.get("t", 0.4))
                for i, n in enumerate(reversed(tonleiter(grund, grund + 24, grund + 36))):
                    noten.append((ts + i * 0.035, 0.25, 7, n, 85))
    return noten


def erzeugen(szenen, gesamt: float, ziel_wav: Path, seed: int = 0) -> bool:
    if not bereit():
        return False
    with tempfile.TemporaryDirectory() as tmp:
        mid = Path(tmp) / "musik.mid"
        midi_schreiben(komponieren(szenen, gesamt, seed), mid)
        r = subprocess.run(["fluidsynth", "-ni", "-g", "0.7", "-r", "48000", "-F", str(ziel_wav), str(soundfont()), str(mid)],
                           capture_output=True, timeout=120)
    return r.returncode == 0 and Path(ziel_wav).exists() and Path(ziel_wav).stat().st_size > 10000
