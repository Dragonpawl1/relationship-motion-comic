"""Moki & Luma Pipeline: plant Termine, schreibt Stories (Gemini), rendert, prueft, stellt zur Freigabe ein und postet.

    python shorts/pipeline.py plan         # nur pruefen, ob gerendert werden muss (GitHub-Output "render")
    python shorts/pipeline.py ausfuehren   # alles erledigen

Umgebung: SHORTS_PIPELINE_TOKEN (GitHub-Secret). Alle anderen Schluessel (Gemini, Upload-Post) kommen
aus Supabase und werden im Dashboard eingetragen.
"""
from __future__ import annotations

import base64
import json
import os
import random
import shutil
import subprocess
import sys
import tempfile
import time
import traceback
import urllib.error
import urllib.request
import uuid
from datetime import datetime, timedelta, timezone
from pathlib import Path
from zoneinfo import ZoneInfo

HIER = Path(__file__).resolve().parent
SUPABASE_URL = "https://tkpwkhxtgyksuqbdpufx.supabase.co"
ANON = ("eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJpc3MiOiJzdXBhYmFzZSIsInJlZiI6InRrcHdraHh0Z3lrc3VxYmRwdWZ4Iiwicm9sZSI6ImFub24iLCJpYXQiOj"
        "E3ODM3Njg1MjIsImV4cCI6MjA5OTM0NDUyMn0.GNi0CxJvj1_0EO59T33xnO2YGQxvZYckU7Gv12cRHbU")
VORLAUF_STUNDEN = 72          # so frueh vor dem Termin wird das Video erstellt (Freigabe ab ca. 2 Tage vorher)
MAX_RENDER_PRO_LAUF = 2
GEMINI_MODELLE = ("gemini-flash-latest", "gemini-flash-lite-latest", "gemini-3.6-flash")
AKTIV = ("review_pending", "approved", "publishing", "published")
ASSETS = {  # Dateiname im Renderer -> Speicherort in Supabase
    "motion__v2__backgrounds__apartment_entrance.png": "assets-public/motion/v2/backgrounds/apartment_entrance.png",
    "motion__v2__backgrounds__kitchen.png": "assets-public/motion/v2/backgrounds/kitchen.png",
    "motion__v2__backgrounds__living_room.png": "assets-public/motion/v2/backgrounds/living_room.png",
    "motion__v11__couple-hug.mp4": "assets-private/motion/v11/couple-hug.mp4",
    "motion__v11__luma-wait-wave.mp4": "assets-private/motion/v11/luma-wait-wave.mp4",
    "motion__v5__couple-cheek-kiss.mp4": "assets-public/motion/v5/couple-cheek-kiss.mp4",
    "music__v5__soft-lofi-piano-mastered-cc0.mp3": "audio-private/music/v5/soft-lofi-piano-mastered-cc0.mp3",
    **{f"foley__v4__{n}.mp3": f"audio-private/foley/v4/{n}.mp3" for n in
       ("walking-in-socks", "door-open-close", "kiss-soft", "clothing-rustle", "blanket-movement", "waiting-foot-taps-v9")},
    **{f"motion__v2__cycles__{g.replace('/', '__')}__frame_{i:02d}.png": f"assets-public/motion/v2/cycles/{g}/frame_{i:02d}.png"
       for g in ("moki/walk", "luma/idle", "couple/reunion_hug") for i in range(1, 17)},
}
LOG: list[str] = []
ZUSAMMENFASSUNG: list[str] = []


def log(*teile):
    zeile = " ".join(str(t) for t in teile)
    LOG.append(f"{datetime.now(timezone.utc).strftime('%H:%M:%S')} {zeile}")
    print(zeile, flush=True)


# ---------------------------------------------------------------- HTTP
def edge(aktion: str, **daten):
    token = os.environ.get("SHORTS_PIPELINE_TOKEN", "")
    if not token:
        raise SystemExit("SHORTS_PIPELINE_TOKEN fehlt (GitHub -> Settings -> Secrets -> Actions)")
    anfrage = urllib.request.Request(f"{SUPABASE_URL}/functions/v1/shorts-pipeline", method="POST",
                                     data=json.dumps({"aktion": aktion, **daten}).encode("utf-8"),
                                     headers={"Content-Type": "application/json", "apikey": ANON, "Authorization": f"Bearer {ANON}",
                                              "x-pipeline-token": token})
    try:
        with urllib.request.urlopen(anfrage, timeout=90) as a:
            return json.loads(a.read().decode("utf-8"))
    except urllib.error.HTTPError as f:
        raise RuntimeError(f"shorts-pipeline/{aktion}: HTTP {f.code} {f.read().decode('utf-8', 'replace')[:300]}") from None


def herunterladen(url: str, ziel: Path):
    with urllib.request.urlopen(url, timeout=120) as a:
        ziel.write_bytes(a.read())


def gemini(schluessel: str, teile: list, temperatur: float = 0.95) -> dict:
    koerper = json.dumps({"contents": [{"role": "user", "parts": teile}],
                          "generationConfig": {"temperature": temperatur, "responseMimeType": "application/json"}}).encode("utf-8")
    letzter = ""
    for modell in GEMINI_MODELLE:
        for _ in range(2):
            anfrage = urllib.request.Request(f"https://generativelanguage.googleapis.com/v1beta/models/{modell}:generateContent",
                                             data=koerper, method="POST", headers={"Content-Type": "application/json", "x-goog-api-key": schluessel})
            try:
                with urllib.request.urlopen(anfrage, timeout=120) as a:
                    d = json.loads(a.read().decode("utf-8"))
                return json.loads(d["candidates"][0]["content"]["parts"][0]["text"])
            except urllib.error.HTTPError as f:
                letzter = f"{modell}: HTTP {f.code} {f.read().decode('utf-8', 'replace')[:200]}"
                if f.code == 429:
                    time.sleep(20)
                    continue
                break
            except (urllib.error.URLError, TimeoutError, KeyError, IndexError, json.JSONDecodeError) as f:
                letzter = f"{modell}: {f}"
                time.sleep(3)
    raise RuntimeError(f"Gemini fehlgeschlagen: {letzter}")


# ---------------------------------------------------------------- Termine
def naechste_slots(serie: dict, jetzt: datetime, horizont_h: int = VORLAUF_STUNDEN):
    tz = ZoneInfo(serie.get("zeitzone") or "Europe/Berlin")
    hh, mm = [int(x) for x in str(serie.get("post_zeit") or "18:30").split(":")[:2]]
    lokal = jetzt.astimezone(tz)
    aus = []
    for tag in range(0, 9):
        d = (lokal + timedelta(days=tag)).date()
        if serie.get("rhythmus") != "taeglich":
            # Python: Montag=0 ... Sonntag=6; Datenbank: Sonntag=0 ... Samstag=6
            if (d.weekday() + 1) % 7 != int(serie.get("post_tag", 0)):
                continue
        slot = datetime(d.year, d.month, d.day, hh, mm, tzinfo=tz)
        if jetzt + timedelta(hours=2) < slot <= jetzt + timedelta(hours=horizont_h):
            aus.append(slot)
    return aus


def aufgaben(start: dict):
    jetzt = datetime.fromisoformat(start["jetzt"].replace("Z", "+00:00"))
    eps = start["episoden"]
    neu, rerender, posten, pruefen, ablaufen = [], [], [], [], []
    for s in start["serien"]:
        if s.get("status") != "aktiv":
            continue
        belegt = {datetime.fromisoformat(e["geplant_fuer"].replace("Z", "+00:00")) for e in eps
                  if e["series_id"] == s["id"] and e["status"] in AKTIV}
        for slot in naechste_slots(s, jetzt):
            if not any(abs((slot - b).total_seconds()) < 60 for b in belegt):
                neu.append((s, slot))
    for e in eps:
        g = datetime.fromisoformat(e["geplant_fuer"].replace("Z", "+00:00"))
        demo = (e.get("story") or {}).get("demo") is True
        if e["status"] == "review_pending" and g < jetzt:
            ablaufen.append(e)
        elif e["status"] == "review_pending" and e.get("rerender_noetig") and not demo:
            rerender.append(e)
        elif e["status"] == "approved" and not demo and not (e.get("veroeffentlicht") or {}).get("auftrag"):
            posten.append(e)
        elif e["status"] == "publishing":
            pruefen.append(e)
    return jetzt, neu, rerender, posten, pruefen, ablaufen


# ---------------------------------------------------------------- Story
VOKABULAR = {
    "orte": ["flur", "kueche", "wohnzimmer"],
    "aktionen_einzeln": {"steht": "stands, breathing", "kommt_rein": "hops in from the side (field 'von': links|rechts)",
                         "huepft": "happy hopping", "winkt": "happy bouncy greeting", "schmollt": "turns away pouting with a little 'hmpf' cloud",
                         "erschrickt": "jumps in surprise at second 't'", "handy": "stares at a phone, distracted", "isst": "eats fries",
                         "schlaeft": "dozes, floating z's", "dreht_weg": "turns around", "kichert": "giggles", "wartet": "waits impatiently"},
    "gefuehle": {"normal": "neutral smile", "froh": "very happy, eyes closed", "verliebt": "in love, blushing", "schmollt": "pouting, angry brows",
                 "wuetend": "annoyed", "geschockt": "shocked, wide eyes, o-mouth", "traurig": "sad, teary eyes", "muede": "tired",
                 "schlaeft": "asleep", "kuss": "kissing face", "verlegen": "embarrassed, strong blush", "frech": "cheeky wink",
                 "bettelt": "puppy eyes, begging", "genervt": "unimpressed side-eye"},
    "paar_aktionen": {"umarmen": "they run into a hug", "wangenkuss": "Luma tiptoes and kisses Moki's cheek at 0.6 s (kiss sound + hearts automatic)",
                      "kuscheln": "cheek-to-cheek cuddle"},
    "effekte": "ONLY hearts {wer, t, art: 'herzen'}, max 1 per video on the sweetest moment. No other emojis.",
    "geraeusche": ["schritte", "tuer", "kuss", "rascheln", "decke", "tippen"],
    "stimmung": "optional music mood per scene: verspielt|schmollen|romantisch (default: automatic)",
}


def story_prompt(serie: dict, letzte: list, wunsch: str = "") -> str:
    return (
        f"You are the head writer of the viral animated couple series \"{serie['name']}\" for TikTok, Reels and Shorts.\n"
        "Characters: Moki (orange chubby cat, blue hoodie, the boyfriend) and Luma (snow-white fox, pink hoodie, the girlfriend). Adult, wholesome couple.\n"
        "Target: couples in love who send the video to their partner ('this is us'), comment and rewatch.\n\n"
        f"PLAYBOOK (follow strictly):\n{json.dumps(serie.get('playbook') or {}, ensure_ascii=False)}\n\n"
        f"Avoid repeating these recent videos (titles/hooks): {json.dumps(letzte, ensure_ascii=False)}\n"
        + (f"Extra wish: {wunsch}\n" if wunsch else "")
        + "\nRENDERER VOCABULARY (use ONLY these values, everything else is ignored):\n"
        + json.dumps(VOKABULAR, ensure_ascii=False)
        + "\n\nRULES:\n"
        "- First think of 5 different relatable ideas, score each 1-10 for 'would a couple send this to their partner', pick the best.\n"
        "- 2 to 4 scenes, total 8-12 seconds. Scene 1 must state the situation instantly (hook + first bubble before 0.6 s).\n"
        "- Each scene: either 'figuren' (1-2 single characters with actions) OR 'paar' (couple action), never both.\n"
        "- x positions: Moki around 0.33, Luma around 0.67 (0.24-0.76). Speech bubbles max 8 words, max 2 per scene, "
        "simple spoken English, timed so they never overlap (t + dauer).\n"
        "- The final scene is the warm payoff (often 'paar'), and its ending should loop naturally into the start.\n"
        "- Emotions are shown by FACIAL EXPRESSIONS, not emojis: give every character in 'figuren' a 'gefuehl' and switch it at the right moment "
        "with 'wechsel' [{t, gefuehl}] (e.g. normal -> geschockt -> verlegen). In 'paar' scenes you may set gefuehl_moki / gefuehl_luma.\n"
        "- Add fitting sounds (geraeusche). Max one hearts effect per video. Use 'punch' (seconds) on the punchline moment and kamera 'zoom_rein' for emotional build-up.\n"
        "- Hook (on-screen, first second): max 8 words, lowercase casual, max 1 emoji.\n"
        "- Caption: 1-2 short lines + one share/comment trigger, max 150 chars, no hashtags inside. Title: max 60 chars + 1 emoji.\n"
        "- Hashtags: 4-6 lowercase without #, include mokiandluma.\n\n"
        "Return JSON only:\n"
        '{"ideen":[{"idee":str,"score":int}],"thema":str,"titel":str,"hook":str,"caption":str,"hashtags":[str],'
        '"szenen":[{"ort":str,"dauer":number,"kamera":"ruhig|zoom_rein","punch":number|null,"stimmung":str|null,'
        '"figuren":[{"wer":"moki|luma","aktion":str,"gefuehl":str,"wechsel":[{"t":number,"gefuehl":str}],"x":number,"von":"links|rechts","t":number}],'
        '"paar":{"aktion":str,"x":0.5,"gefuehl_moki":str|null,"gefuehl_luma":str|null}|null,'
        '"sprechblasen":[{"wer":"moki|luma","text":str,"t":number,"dauer":number}],'
        '"effekte":[{"wer":"moki|luma","t":number,"art":"herzen"}],'
        '"geraeusche":[{"art":str,"t":number,"dauer":number}]}]}'
    )


def story_schreiben(schluessel: str, serie: dict, letzte: list):
    sys.path.insert(0, str(HIER))
    import render  # noqa: PLC0415
    fehler = ""
    for _ in range(3):
        d = gemini(schluessel, [{"text": story_prompt(serie, letzte) + (f"\nPrevious attempt failed validation: {fehler}" if fehler else "")}])
        try:
            spec = render.normalisieren({"hook": d.get("hook"), "szenen": d.get("szenen")})
            gesamt = sum(s["dauer"] for s in spec["szenen"])
            if not 6 <= gesamt <= 15:
                raise ValueError(f"Gesamtdauer {gesamt:.1f}s")
            if not any(s["sprechblasen"] for s in spec["szenen"]):
                raise ValueError("keine Sprechblasen")
            tags = [str(x).replace("#", "").replace(" ", "").lower() for x in (d.get("hashtags") or [])][:6]
            if "mokiandluma" not in tags:
                tags = (tags + ["mokiandluma"])[-6:]
            meta = {"titel": str(d.get("titel") or spec["hook"])[:100], "hook": spec["hook"], "caption": str(d.get("caption") or "")[:600],
                    "hashtags": tags, "thema": d.get("thema"), "ideen": d.get("ideen")}
            spec["musik_start"] = round(random.uniform(0, 18), 1)
            return spec, meta
        except (ValueError, TypeError) as f:
            fehler = str(f)
            log("Story ungueltig, neuer Versuch:", fehler)
    raise RuntimeError(f"Keine gueltige Story: {fehler}")


# ---------------------------------------------------------------- Rendern, pruefen, hochladen
def assets_bereit(ordner: Path):
    ordner.mkdir(parents=True, exist_ok=True)
    fehlend = {n: p for n, p in ASSETS.items() if not (ordner / n).exists() or (ordner / n).stat().st_size < 100}
    if not fehlend:
        return
    log(f"Lade {len(fehlend)} Dateien aus Supabase")
    urls = edge("asset_urls", pfade=list(fehlend.values()))["urls"]
    for n, p in fehlend.items():
        if urls.get(p):
            try:
                herunterladen(urls[p], ordner / n)
            except Exception as f:  # noqa: BLE001
                log("Download fehlgeschlagen:", n, f)


def technisch_pruefen(datei: Path) -> dict:
    d = json.loads(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "stream=codec_type,width,height,r_frame_rate:format=duration",
                                            "-of", "json", str(datei)]))
    v = next(s for s in d["streams"] if s["codec_type"] == "video")
    zaehler, nenner = [int(x) for x in v["r_frame_rate"].split("/")]
    return {"fps": round(zaehler / nenner, 2), "breite": v["width"], "hoehe": v["height"], "dauer": round(float(d["format"]["duration"]), 2),
            "ton": any(s["codec_type"] == "audio" for s in d["streams"])}


def bild_pruefen(schluessel: str, datei: Path, dauer: float) -> tuple[bool, str]:
    teile = [{"text": "These are 4 frames of a short cartoon video for TikTok (1080x1920) with two chubby cartoon characters "
                      "(orange cat Moki, white fox Luma). Report ONLY clear, real problems: text or speech bubble actually cut off by the image "
                      "edge (a small margin is fine), speech bubble covering a face, a character with extra or doubled legs or feet "
                      "(each must have exactly two), characters cut off or floating, garbled text, empty frame. If unsure, it is ok. "
                      'Return JSON {"ok": boolean, "probleme": [short German strings]}'}]
    with tempfile.TemporaryDirectory() as tmp:
        for i, t in enumerate([1.1, dauer * 0.4, dauer * 0.7, max(0.1, dauer - 0.4)]):
            ziel = Path(tmp) / f"{i}.jpg"
            subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", f"{t:.2f}", "-i", str(datei), "-frames:v", "1", "-vf", "scale=540:-1",
                            "-q:v", "4", str(ziel)], check=True)
            teile.append({"inline_data": {"mime_type": "image/jpeg", "data": base64.b64encode(ziel.read_bytes()).decode()}})
    try:
        r = gemini(schluessel, teile, temperatur=0.1)
        return bool(r.get("ok")), "; ".join(r.get("probleme") or [])
    except Exception as f:  # noqa: BLE001
        log("Bildpruefung nicht moeglich:", f)
        return True, ""


def rendern_und_hochladen(spec: dict, serie_slug: str, version: int, schluessel: str):
    sys.path.insert(0, str(HIER))
    import render  # noqa: PLC0415
    log("Eigene Musik:", "ja" if render.musik.bereit() else "nein, Ersatzmusik")
    with tempfile.TemporaryDirectory() as tmp:
        ziel = Path(tmp) / "video.mp4"
        t0 = time.time()
        render.Renderer(HIER / "assets").render(spec, ziel, Path(tmp))
        qa = technisch_pruefen(ziel)
        ok, probleme = bild_pruefen(schluessel, ziel, qa["dauer"]) if schluessel else (True, "")
        qa["bildpruefung"] = ok
        log(f"Gerendert in {time.time() - t0:.0f}s:", qa, probleme)
        pfad = f"shorts/{serie_slug}/{datetime.now(timezone.utc).strftime('%Y%m%d-%H%M')}-{uuid.uuid4().hex[:8]}-v{version}.mp4"
        url = edge("upload_url", pfad=pfad)["url"]
        anfrage = urllib.request.Request(url, data=ziel.read_bytes(), method="PUT", headers={"Content-Type": "video/mp4", "x-upsert": "true"})
        with urllib.request.urlopen(anfrage, timeout=300) as a:
            a.read()
        return pfad, qa, probleme


# ---------------------------------------------------------------- Posten (Upload-Post)
def upload_post(einst: dict, e: dict, serie: dict, video: Path, jetzt: datetime):
    plattformen = [p.strip() for p in (einst.get("upload_post_plattformen") or "youtube").split(",") if p.strip()]
    tags = " ".join("#" + t for t in (e.get("hashtags") or []))
    beschreibung = f"{e.get('caption') or ''}\n\n{tags}".strip()
    felder = [("user", einst["upload_post_user"]), ("title", (e.get("titel") or e.get("hook") or "")[:100]),
              ("description", beschreibung), ("youtube_title", f"{(e.get('titel') or '')[:90]} #shorts".strip()),
              ("youtube_description", beschreibung), ("privacyStatus", "public"), ("selfDeclaredMadeForKids", "false"),
              ("containsSyntheticMedia", "true"), ("tiktok_title", beschreibung[:2000]), ("privacy_level", "PUBLIC_TO_EVERYONE"),
              ("is_aigc", "true"), ("request_id", e["id"]), ("timezone", serie.get("zeitzone") or "Europe/Berlin")]
    felder += [("platform[]", p) for p in plattformen]
    felder += [("tags[]", t) for t in (e.get("hashtags") or [])]
    geplant = datetime.fromisoformat(e["geplant_fuer"].replace("Z", "+00:00"))
    if geplant > jetzt + timedelta(minutes=10):
        felder.append(("scheduled_date", geplant.astimezone(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")))
    grenze = uuid.uuid4().hex
    teile = []
    for k, v in felder:
        teile.append(f"--{grenze}\r\nContent-Disposition: form-data; name=\"{k}\"\r\n\r\n{v}\r\n".encode("utf-8"))
    teile.append(f"--{grenze}\r\nContent-Disposition: form-data; name=\"video\"; filename=\"video.mp4\"\r\nContent-Type: video/mp4\r\n\r\n".encode())
    teile.append(video.read_bytes())
    teile.append(f"\r\n--{grenze}--\r\n".encode())
    anfrage = urllib.request.Request("https://api.upload-post.com/api/upload", data=b"".join(teile), method="POST",
                                     headers={"Authorization": f"Apikey {einst['upload_post_key']}",
                                              "Content-Type": f"multipart/form-data; boundary={grenze}", "Idempotency-Key": e["id"]})
    with urllib.request.urlopen(anfrage, timeout=600) as a:
        return json.loads(a.read().decode("utf-8")), plattformen


def upload_post_status(einst: dict, request_id: str):
    anfrage = urllib.request.Request(f"https://api.upload-post.com/api/uploadposts/status?request_id={request_id}",
                                     headers={"Authorization": f"Apikey {einst['upload_post_key']}"})
    with urllib.request.urlopen(anfrage, timeout=60) as a:
        return json.loads(a.read().decode("utf-8"))


# ---------------------------------------------------------------- Ablauf
def plan():
    start = edge("start")
    _, neu, rerender, *_ = aufgaben(start)
    gemini_da = bool(start["einstellungen"].get("gemini_key"))
    braucht = bool((neu or rerender) and gemini_da)
    log(f"Plan: {len(neu)} neue Videos, {len(rerender)} neu rendern, Gemini {'ja' if gemini_da else 'FEHLT'}")
    if os.environ.get("GITHUB_OUTPUT"):
        with open(os.environ["GITHUB_OUTPUT"], "a") as f:
            f.write(f"render={'true' if braucht else 'false'}\n")


def ausfuehren():
    zus = ZUSAMMENFASSUNG
    start = edge("start")
    einst = start["einstellungen"]
    serien = {s["id"]: s for s in start["serien"]}
    jetzt, neu, rerender, posten, pruefen, ablaufen = aufgaben(start)
    schluessel = einst.get("gemini_key", "")
    for e in ablaufen:
        edge("episode_aktualisieren", id=e["id"], felder={"status": "expired"})
        zus.append(f"abgelaufen: {e.get('titel')}")
    renders = 0
    darf_rendern = bool(schluessel)
    if (neu or rerender) and not schluessel:
        zus.append("Gemini-Schluessel fehlt (im Dashboard eintragen)")
    if (neu or rerender) and schluessel and not shutil.which("ffmpeg"):
        zus.append("ffmpeg fehlt in diesem Lauf, rendere beim naechsten Lauf")
        darf_rendern = False
    if (neu or rerender) and darf_rendern:
        assets_bereit(HIER / "assets")
    for e in rerender:
        if renders >= MAX_RENDER_PRO_LAUF or not darf_rendern:
            break
        s = serien[e["series_id"]]
        spec = dict(e.get("story") or {})
        spec["hook"] = e.get("hook") or spec.get("hook")
        texte = list(e.get("untertitel") or [])
        for sz in spec.get("szenen", []):
            for b in sz.get("sprechblasen", []):
                if texte:
                    b["text"] = texte.pop(0)
        version = int(e.get("version") or 1) + 1
        pfad, qa, probleme = rendern_und_hochladen(spec, s["slug"], version, schluessel)
        edge("episode_aktualisieren", id=e["id"], felder={"video_path": pfad, "qa": qa, "rerender_noetig": False, "version": version, "story": spec,
                                                           "notiz": ("Bildpruefung: " + probleme) if probleme else None})
        renders += 1
        zus.append(f"neu gerendert: {e.get('titel')} (v{version})")
    for s, slot in neu:
        if renders >= MAX_RENDER_PRO_LAUF or not darf_rendern:
            break
        letzte = [f"{e.get('titel')} | {e.get('hook')}" for e in start["episoden"] if e["series_id"] == s["id"]][-20:]
        spec, meta = story_schreiben(schluessel, s, letzte)
        pfad, qa, probleme = rendern_und_hochladen(spec, s["slug"], 1, schluessel)
        untertitel = [b["text"] for sz in spec["szenen"] for b in sz["sprechblasen"]]
        r = edge("episode_anlegen", episode={"series_id": s["id"], "geplant_fuer": slot.isoformat(), "titel": meta["titel"], "hook": meta["hook"],
                                              "caption": meta["caption"], "hashtags": meta["hashtags"], "untertitel": untertitel,
                                              "story": {**spec, "thema": meta.get("thema"), "ideen": meta.get("ideen")}, "video_path": pfad, "qa": qa,
                                              "notiz": ("Bildpruefung: " + probleme) if probleme else None})
        renders += 1
        zus.append(f"neues Video fuer {slot.strftime('%d.%m. %H:%M')}: {meta['titel']}")
        log("Episode angelegt", r)
    if posten or pruefen:
        if not (einst.get("upload_post_key") and einst.get("upload_post_user")):
            if posten:
                zus.append(f"{len(posten)} freigegeben, Upload-Post noch nicht eingerichtet")
            return
        for e in posten:
            try:
                schluessel_pfad = f"renders-private/{e['video_path']}"
                url = edge("asset_urls", pfade=[schluessel_pfad])["urls"].get(schluessel_pfad)
                with tempfile.TemporaryDirectory() as tmp:
                    video = Path(tmp) / "v.mp4"
                    herunterladen(url, video)
                    antwort, plattformen = upload_post(einst, e, serien[e["series_id"]], video, jetzt)
                edge("episode_aktualisieren", id=e["id"], felder={"status": "publishing", "veroeffentlicht": {
                    "auftrag": antwort.get("job_id") or antwort.get("request_id") or e["id"], "request_id": e["id"],
                    "plattformen": plattformen, "geplant": antwort.get("scheduled_date")}})
                zus.append(f"an Upload-Post uebergeben: {e.get('titel')}")
            except Exception as f:  # noqa: BLE001
                log("Posten fehlgeschlagen:", e.get("titel"), f)
                zus.append(f"Posten fehlgeschlagen: {e.get('titel')}: {f}")
        for e in pruefen:
            try:
                st = upload_post_status(einst, (e.get("veroeffentlicht") or {}).get("request_id") or e["id"])
                ergebnisse = st.get("results") or {}
                links = {k: v.get("url") for k, v in ergebnisse.items() if isinstance(v, dict) and v.get("url")}
                fertig = str(st.get("status", "")).lower() in ("completed", "done", "success", "finished") or bool(ergebnisse and all(
                    isinstance(v, dict) and v.get("success") for v in ergebnisse.values()))
                if links or fertig:
                    edge("episode_aktualisieren", id=e["id"], felder={"status": "published",
                                                                       "veroeffentlicht": {**(e.get("veroeffentlicht") or {}), **links}})
                    zus.append(f"veroeffentlicht: {e.get('titel')}")
                elif str(st.get("status", "")).lower() in ("failed", "error"):
                    edge("episode_aktualisieren", id=e["id"], felder={"status": "failed", "notiz": f"Upload-Post: {json.dumps(st)[:300]}"})
            except Exception as f:  # noqa: BLE001
                log("Status nicht abrufbar:", e.get("titel"), f)


def main():
    modus = sys.argv[1] if len(sys.argv) > 1 else "ausfuehren"
    if modus == "plan":
        plan()
        return
    status = "ok"
    try:
        ausfuehren()
    except Exception as f:  # noqa: BLE001
        status = "fehler"
        log("FEHLER:", f)
        log(traceback.format_exc())
        ZUSAMMENFASSUNG.append(f"Fehler: {f}")
    finally:
        if os.environ.get("SHORTS_PIPELINE_TOKEN"):
            try:
                edge("lauf_melden", status=status, zusammenfassung=" | ".join(ZUSAMMENFASSUNG) or "nichts zu tun", log="\n".join(LOG))
            except Exception as f:  # noqa: BLE001
                print("Lauf konnte nicht gemeldet werden:", f)
    if status != "ok":
        sys.exit(1)


if __name__ == "__main__":
    main()
