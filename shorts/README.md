# Moki & Luma – automatisierte Shorts & Reels

Läuft stündlich über GitHub Actions (`.github/workflows/shorts.yml`, Vorlage: `shorts/workflow-vorlage.yml`):

1. Plant die nächsten Termine (Testphase: wöchentlich, sonntags 18:30 Uhr Berlin).
2. Schreibt rund 3 Tage vorher eine Story mit Gemini (Regelwerk aus `shorts_playbook` in Supabase).
3. Rendert das Video mit `render.py`: 1080×1920, echte 60 FPS, Musik + Geräusche.
4. Prüft Technik (FPS, Format, Länge, Ton) und Bild (Gemini) und stellt das Video zur Freigabe ein.
5. Freigabe im Time-Maxxing-Dashboard (Business Pläne → Automatisierte Shorts & Reels → Serien).
6. Freigegebene Videos gehen geplant über Upload-Post raus.

Einziges GitHub-Secret: `SHORTS_PIPELINE_TOKEN`. Gemini- und Upload-Post-Schlüssel werden im Dashboard eingetragen.
Jeder Lauf schreibt ein Protokoll in die Supabase-Tabelle `shorts_runs`.

Ein Push in `shorts/` startet sofort einen Lauf.

Lokal testen: `python shorts/render.py shorts/beispiel.json test.mp4 --assets ./assets`
