"""Moki & Luma Pipeline - Startpunkt (v3).

    python shorts/pipeline.py plan         # pruefen, ob gerendert werden muss (GitHub-Output "render")
    python shorts/pipeline.py ausfuehren   # Stories schreiben, rendern, zur Freigabe stellen, Freigegebenes posten

Der eigentliche Code (pipeline_v3.py, sticker/sticker_render.py, sticker/bibliothek.json) liegt als kleines
Code-Paket in Supabase (assets-private/moki-luma/code-v1.zip) und wird bei jedem Lauf frisch geladen.
Figuren, Hintergruende, Musik und Sounds laedt pipeline_v3.py nur beim Rendern (assets-v1.zip).
Story-Regeln aus dem Feedback: shorts/LERNREGELN.md, freigegebene Beispiele: shorts/beispiele/.
"""
from __future__ import annotations

import json
import os
import runpy
import sys
import tempfile
import urllib.request
import zipfile
from pathlib import Path

HIER = Path(__file__).resolve().parent
SUPABASE_URL = "https://tkpwkhxtgyksuqbdpufx.supabase.co"
ANON = ("eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJpc3MiOiJzdXBhYmFzZSIsInJlZiI6InRrcHdraHh0Z3lrc3VxYmRwdWZ4Iiwicm9sZSI6ImFub24iLCJpYXQiOj"
        "E3ODM3Njg1MjIsImV4cCI6MjA5OTM0NDUyMn0.GNi0CxJvj1_0EO59T33xnO2YGQxvZYckU7Gv12cRHbU")
CODE_PAKET = "assets-private/moki-luma/code-v1.zip"


def code_laden():
    token = os.environ.get("SHORTS_PIPELINE_TOKEN", "")
    if not token:
        raise SystemExit("SHORTS_PIPELINE_TOKEN fehlt (GitHub -> Settings -> Secrets -> Actions)")
    anfrage = urllib.request.Request(f"{SUPABASE_URL}/functions/v1/shorts-pipeline", method="POST",
                                     data=json.dumps({"aktion": "asset_urls", "pfade": [CODE_PAKET]}).encode("utf-8"),
                                     headers={"Content-Type": "application/json", "apikey": ANON, "Authorization": f"Bearer {ANON}",
                                              "x-pipeline-token": token})
    with urllib.request.urlopen(anfrage, timeout=60) as a:
        url = json.loads(a.read().decode("utf-8"))["urls"].get(CODE_PAKET)
    if not url:
        raise SystemExit(f"Code-Paket fehlt in Supabase: {CODE_PAKET}")
    with tempfile.TemporaryDirectory() as tmp:
        z = Path(tmp) / "code.zip"
        with urllib.request.urlopen(url, timeout=120) as a:
            z.write_bytes(a.read())
        with zipfile.ZipFile(z) as zf:
            zf.extractall(HIER)


if __name__ == "__main__":
    code_laden()
    sys.argv[0] = str(HIER / "pipeline_v3.py")
    runpy.run_path(str(HIER / "pipeline_v3.py"), run_name="__main__")
