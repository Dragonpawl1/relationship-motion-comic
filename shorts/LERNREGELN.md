# Moki & Luma – Lernregeln (aus Freigabe-Feedback)

Diese Datei sammelt alles, was bei Testvideos korrigiert werden musste. **Story-KI, Renderer und Bilderstellung müssen diese Regeln einhalten**, damit dieselben Fehler nicht erneut auftreten. Neue Erkenntnisse werden hier ergänzt (Datum + Regel, keine wörtlichen Zitate).

Die Pipeline (v3) gibt diese Datei bei jeder neuen Story wörtlich an die Story-KI weiter. Die maschinenlesbare Fassung (Bildvokabular, Plätze, Story-Regeln) steht in `bibliothek.json` (Code-Paket in Supabase), ergänzt um freigegebene Bilder aus der Tabelle `shorts_bilder`.

**Referenzstandard:** `beispiele/referenz_01_handy.json` (Testvideo 8) wurde von Julius ohne Änderung zur Veröffentlichung freigegeben. Neue Storys orientieren sich an Aufbau, Nahaufnahmen, Ton- und Musikwechseln dieses Beispiels – aber NICHT an Ort, Bildern, Texten und Musik (siehe Abwechslung). Länge und Einstieg gelten seit 07.12. nach Abschnitt 11 (9–14 s, Konflikt ab Frame 0).

---

## 1. Figuren & Bilder
- Original-Design von Moki (oranger Kater, 3 Stirnstreifen, Ringelschwanz, blauer Hoodie) und Luma (weiße Füchsin, hohe Spitzohren, großer Schweif, pinker Hoodie, etwas kleiner) bleibt exakt. Bubu & Dudu nur als Vorbild für Posen, Stimmung, Gefühlsstärke.
- Nur **GPT Image 2.5 Flare über OpenArt** (`gpt-image-2-5-flare`), nie Nano Banana, nie andere Anbieter (Julius, 23.11.: ausschließlich OpenArt). Nur freigegebene Bilder kommen in die Bibliothek.
- **Neue Bilder automatisch (Julius, 23.11.):** Fehlt der Story-KI eine passende Pose, darf sie **bis zu 5 neue Bilder pro Story** anfordern (seit 28.12.) (eins pro fehlender Pose; `neue_bilder`: Name `E_paar_…`, `D_moki_…`, `D_luma_…` oder `P_…`, Beschreibung, Haltung, Stimmung, Orte). Die Pipeline erzeugt sie mit der **OpenArt-CLI** (Julius' Konto, je 12 Credits; die Ausgaben werden seit 28.12. so verteilt, dass das Guthaben bis zur nächsten Aufladung reicht), mit Moki, Luma und einem Paarbild als Referenz, auf hellgrünem Hintergrund (#D5F1CA), stellt sie automatisch frei und lässt sie von Gemini prüfen (Design wie die Referenz, genau 2 Arme/2 Beine, keine Schrift, sauber freigestellt). Vorhandene Bilder nur nehmen, wenn sie die Szene **exakt** zeigen (Gegenstand, Gesicht, Handlung, Kleidung). Passt keins und ist kein neues möglich, wird eine andere Geschichte geschrieben – nie ein unpassendes Bild (Abschnitt 13).
- **Freigabe neuer Bilder = Freigabe des Videos:** Das Video zeigt im Dashboard „🆕 neues Bild“. Gibt Julius es frei, kommen die Bilder dauerhaft in die Bibliothek; wird es abgelehnt oder läuft ab, werden sie gelöscht. Ziel: Die Bibliothek wächst mit jeder Story.
- Nie doppelte/verdrehte Gliedmaßen, keine gestreckten Gummi-Arme (Pfoten nah am Körper).
- Alltagsbilder: Gefühle max. 2/5, kleine Röte, keine Glitzer-/Herzaugen, keine realistische Haut-/Fellverformung.
- Pointen-Bilder (`P_`): Comic-Übertreibung erlaubt (Wutader, Comic-Tränen, Beule, Spiralaugen). Nur in der Eskalations-Strecke, max. 3 hintereinander (z. B. Wut → Kissenschlag → Betteln wie im Referenzvideo).
- Frech & flirty ja, sexuell nein.
- Hintergründe immer komplett deckend (kein Transparentes, kein Nebel/Glühen).

## 2. Geschichte (wichtigste Lektionen)
- Jede Szene muss die **Folge der vorherigen** sein. Wenn man zwischen zwei Szenen „warum?“ fragen kann, ist die Story falsch.
- **Rollen bleiben gleich (Julius, 23.11.):** Wer etwas will, will es die ganze Story lang. Sauer ist, wer es nicht bekommt bzw. dem Unrecht getan wurde. Entschuldigen oder wiedergutmachen muss, wer das Problem verursacht hat – nie die verärgerte Person. Kein plötzlicher Rollentausch. Die Story-KI legt die Rollen vorab fest (`rollen`: will_etwas, ist_sauer, entschuldigt_sich), eine zweite KI-Prüfung kontrolliert vor dem Rendern Rollen, Sprecher und Ablauf und schickt fehlerhafte Storys zurück.
- **Story-Bogen bei einem Wunsch (Julius, 24.11.):** Die erste Bitte ist **flirty und süß** (nicht schmollend, kein trauriger Ton). Nach dem Spannungs-/Wutmoment bekommt die Person **nie sofort**, was sie will: Erst wehrt sich der andere noch einmal, dann macht sie etwas Charmantes oder Cleveres, das überzeugt (Wangenkuss, Hundeblick, Deal), dann erst die Auflösung. Dialoge natürlich und witzig, keine platten Absagen wie „nope, walk yourself“.
- **Wendung und Mini-Pointe (Julius, 07.12.):** Die überzeugende Geste ist überraschend, clever oder geht komisch schief – nie die naheliegende. Nach der süßen Auflösung folgt eine kleine freche Schlusspointe (siehe Abschnitt 11). Sie macht Entschuldigung und Auflösung nicht rückgängig.
- **Moki darf auch sauer sein (Julius, 24.11.):** nicht immer Luma als die Verärgerte; die KI sieht, wer in den letzten Folgen sauer war, und wechselt ab.
- Sprechblasen-Seite passt zum Sprecher: links = Moki, rechts = Luma.
- Ablauf: Einstieg (Konflikt schon im Gange) → Reaktion (Nahaufnahme, Gefühl/Wunsch) → Eskalation → Pointe (`P_`) → Widerstand → überraschende überzeugende Geste → süßes Ende, das den Wunsch vom Anfang erfüllt → Mini-Pointe.
- Pro Szene **genau ein Element**: Sprechblase ODER Gedankenblase. Gedankenblasen nur in Nahaufnahmen einer Einzelfigur, damit klar ist, wer denkt.
- Figuren sprechen selbst (kurze englische Ich-Sätze), keine Erzähler-Untertitel. Titel nur in Szene 1 (+ ggf. Zwischentitel bei Ortswechsel). Keine Emojis im Text im Video (werden automatisch entfernt).
- Ein Ort pro Video; ein Ortswechsel nur mit Grund (z. B. „later that night“).
- Haltung bleibt über Schnitte logisch (wer sitzt, sitzt weiter, außer eine Szene zeigt das Aufstehen).
- Abgelehnte Videos: Der Ablehnungsgrund wird gespeichert und bei neuen Storys mitgegeben – dieselbe Art Video nicht noch einmal vorschlagen.
- **Notizen zur Freigabe** (Dashboard-Feld bei jedem Video, beliebig lang) gehen ebenfalls an die Story-KI: behalten, was gefällt, Wünsche umsetzen.
- Von Julius übernommene **Community-Vorschläge** werden bei jeder neuen Story mitgegeben und dort berücksichtigt, wo sie passen.

## 2a. Abwechslung zwischen den Videos (Julius, 21.–24.11.)
Wer durch die Videos scrollt, darf nicht das Gefühl haben, alles sieht oder hört sich gleich an. Die Pipeline prüft das automatisch:
- **Thema/Motiv:** Jede Folge bekommt ein Pflicht-Thema. Motive dürfen wiederkommen (so sehen wir, was funktioniert), aber **nicht direkt hintereinander**: die Themen der letzten 3 Folgen sind gesperrt. Seit 07.12. ist jede 2. normale Folge eine konkrete Paar-Macke (Abschnitt 11).
- **Erzählformat (24.11.):** nicht immer „When he …“/„POV“. 12 Formate im Wechsel (POV, Frage an die Zuschauer, „tag your partner“, „types of …“, Erwartung vs. Realität, Rollentausch, „rate this 1–10“, Geheimnis-Auflösung, Paar-Challenge, klassisch „when he/she …“ nur selten, seit 07.12. zusätzlich die Serien „Moki loses again“ und „Luma's revenge“); die Formate der letzten 4 Folgen sind gesperrt.
- **Ort:** Hauptort anders als in den letzten 3 Videos. **20 Orte** stehen zur Wahl: Sofa (Tag/Abend), Bett (Nacht/Morgen), Wohnzimmer (Tag/Abend), Küche, Bad, Flur, Schlafzimmer (Morgen/Nacht), Café, Restaurant, Park, Strand, Kirschblüten, Balkon bei Nacht, Schnee, Regenstraße, Rosa (neutral). Den Ort wählen, der zur Story passt.
- **Bilder:** höchstens 2 Bilder aus den letzten 3 Videos wiederholen; selten genutzte Bilder bevorzugen.
- **Musik:** Grundmusik anders als im letzten Video.
- **Ende:** nicht dreimal hintereinander dasselbe Ende (z. B. Bett-Kuscheln).
- **Texte:** keine Sprechblase und kein Titel doppelt.
- **Sounds:** wo es passt, andere Effekte als in den letzten Videos.
- **Thumbnails:** dasselbe Bild oder derselbe Hintergrund höchstens alle 7 Folgen als Cover (siehe 5).
- Ergänzend wechseln die A/B-Varianten (Hook-Stil, Konflikt: anger arc / caught red-handed / playful teasing, Ende, Stimme) automatisch.

## 3. Raum & Interaktion
- Figuren nutzen den Raum: Sitz-Szenen **auf dem Sofa** (Sofa-Hintergründe), nie frei auf dem Teppich.
- **Sitzende Figuren** nur auf `H_sofa_*`/`H_bett_*` oder draußen/neutral (Park, Strand, Kirschblüten, Balkon, Schnee, Rosa). In Küche, Café, Restaurant, Bad, Flur, Wohn- und Schlafzimmer nur **stehende** Figuren – die Pipeline lehnt sitzende Figuren dort automatisch ab.
- Bett-Szenen: Figuren liegen **im** Bett – Köpfe auf den Kissen des Betts, Körper **unter der Bettdecke** (Beulen für Körper/Füße). Niemals eine zweite Decke oder zusätzliche Kissen auf das Bett legen, niemals Figuren auf der Decke liegend.
- Größenverhältnis Figur ↔ Möbel muss stimmen (Bett nicht riesig im Vergleich zu den Figuren). Für Bett-Szenen deshalb komplette Szenenbilder (Figuren + Bett in einem Bild) statt freigestellter Figuren.
- Bett-Szenen werden als **Vollbild** gerendert (`"figur": null`, Sprechblase `mitte`, `kopf_y` 0.38). Verfügbar: `H_bett_nacht_kuscheln` (Standard fürs Ende), `H_bett_nacht_paar`, `H_bett_morgen_paar`. Freigestellte Figuren nie auf ein Bett setzen.
- Im Bett lieber **eng kuscheln** als nebeneinander liegen (Wange an Wange, Pfote über dem anderen).

## 4. Ton & Musik
- Soundeffekte im Cartoon-Stil (per KI erzeugt), passend zur Handlung; keine UI-/Technik-Sounds.
- **Sounds dürfen und sollen übertrieben sein.** Die Szenen sind sehr gefühlsgeladen (sehr wütend, sehr liebevoll …), die Töne müssen genauso viel Gefühl erzeugen. Jede emotionale Szene bekommt einen passenden Effekt, jede Aktion (z. B. Kissenschlag) wird hörbar vertont.
  - Zuordnung: Wut → `wut` (Flammen + Brodeln, **ohne Orchesterschlag**), Schlag → `kissen` (Whoosh + großes WUMMS), Heulen → `heulen` (echtes Kinder-Heulen „Waaah“ + Schluchzen), Kuss → `kuss` (lautes MWAH), süßes Ende → `kuscheln` + `liebe` (Decke, Seufzer, Harfe, „aww“), Herzen/flirty → `herzen`, Aufprall → `boom` (dumpfer Schlag, seit 07.12. automatisch auf jedem Pointen-Bild).
  - **Keine Trompete/Posaune (Julius, 24.11.):** Schmollen → `schmollen` ist jetzt ein weicher Doppelton statt der traurigen Posaune und wird **nur sehr selten** genutzt: nie in Szene 1, nicht wenn er in den letzten 3 Videos vorkam (automatische Prüfung). `schock` ebenfalls selten.
  - Mehrere Effekte pro Szene möglich: `"sfx": [["kuscheln", 0.1], ["liebe", 0.6]]`.
- **Stimme (07.12., A/B-Test):** Zur Sprechblase kann eine Kauderwelsch-Stimme laufen – pro Buchstabe ein kurzer weicher Ton, Moki tiefer, Luma höher. Sie ersetzt keine Effekte.
- Musik pro Stimmung; die Stimmung muss zum Titel passen (Track-Namen nach Anhören prüfen!).
- **Stimmungswechsel = Musikwechsel:** Wird eine Figur wütend, muss sich das hörbar ändern (Musik kippt in dramatisch-komische Wut-Musik + Effekt wie Feuer/Brodeln/Pfeifen). Nach der Auflösung wieder süße Musik.
  - Umsetzung: in der Wut-Szene `"musik": "wut"` + `"sfx": "wut"`, `wut` über den Streit halten, bei Versöhnung `"musik": "verliebt"`, im Bett `"musik": "nacht"`.
- Musik leiser als die Effekte; seit 07.12. ab Frame 0 hörbar und am Ende nur kurz ausgeblendet (Loop), Wechsel mit 0,35 s Überblendung.

## 5. Darstellung
- Figuren groß im Bild; Nahaufnahmen für Gefühle.
- Text und Sprechblasen dürfen sich nie überdecken; Sprechblasen auch nicht über Gesichter oder Herzen legen.
- Bewegung ohne Zittern; Herzen nur animiert, nie ins Bild gemalt. Seit 07.12. bewusst mehr Cartoon-Bewegung (Abschnitt 11).
- **Wasserzeichen:** jedes Video bekommt links unten (x 44, y 1430) eine dezente Pille mit dem TikTok-Namen (`@handle` aus Zernio, sonst „Moki & Luma“). Dort liegt es über der TikTok-Beschreibung und unter den Figuren; nichts Wichtiges in diesen Bereich legen.
- **Einheitliche Thumbnails (Julius, 24.11.):** Jedes Video bekommt ein Cover nach festem Muster: oben eine Farbfläche mit 2–4 Wörtern (`cover`, von der Story-KI), darunter die Cover-Szene (`cover_szene`), unten ein rundes Abzeichen mit Moki & Luma + Schriftzug. **Spalten-Farbkonzept:** drei Farben (Rosa, Honiggelb, Lavendel) im Wechsel nach Termin-Reihenfolge – im 3-spaltigen Profil-Raster (TikTok/Instagram) hat jede Spalte dieselbe Farbe. Alles Wichtige im 3:4-Ausschnitt (y 240–1680). Cover-Szene abwechslungsreich (mal Paar, mal Moki, mal süß/lustig, nicht immer ein wütendes Gesicht); dasselbe Bild/derselbe Hintergrund höchstens alle 7 Folgen. Cover geht an TikTok (Cover-Bild), Instagram (Reel-Cover) und YouTube (Thumbnail; Kanäle verifiziert).

## 6. Veröffentlichung & Ablauf
- **Termine (Julius, 24.11.):** täglich **4 Folgen** – 02:00, 14:00, 18:30, 22:30 Uhr (Berlin). Alle Termine mind. **3 Stunden** auseinander (TikTok-Empfehlung), höchstens 4 pro Tag.
  - **TikTok:** alle 4 Folgen (@mokiluma), **seit 08.12. komplett deutsch** (Video, Titel, Beschreibung, Hashtags, Cover).
  - **YouTube Haupt (@Moki-Luma, deutsch):** nur 02:00 und 18:30 („🕒 Uhrzeiten“ im Dashboard).
  - **YouTube 2 (@MokiLumaStories, englisch):** nur 14:00 und 22:30 („🎵 Nur-TikTok-Zeiten“ im Dashboard).
  - **Instagram Reels (@mokiluma, Creator-Konto):** alle 4 Folgen, **seit 08.12. komplett deutsch** – eigener Post mit der deutschen Fassung über Zernio 2 (YouTube 2 bekommt weiter das englische Video).
  - **YouTube MECE (Julius, 08.12.):** Jede TikTok-Folge landet auf genau EINEM YouTube-Kanal – 02:00 + 18:30 → @Moki-Luma (deutsch), 14:00 + 22:30 → @MokiLumaStories (englisch), keine Überschneidung, keine Lücke. Auch eine andere Sprachfassung derselben Folge ist dasselbe Video und darf nie auf dem anderen Kanal laufen (doppelte Sicherung im Code). Wochen-Zusammenstellungen gibt es nur auf YouTube, je Kanal eine eigene aus genau dessen Folgen (Abschnitt 8).
  - Neue Videos entstehen für Termine, die mindestens 2 Stunden entfernt sind (Freigabe ist bis 1 Stunde vorher möglich). Freigaben: ca. **28 pro Woche**.
- Komplett automatisch: Video erstellen → Freigabe im Time-Maxxing-Dashboard (bis 1 h vor dem Termin) → nach Freigabe postet die Pipeline über **Zernio** zur geplanten Uhrzeit: **Zernio 1** = TikTok + YouTube Haupt, **Zernio 2** (`zernio_key_2`) = Instagram + YouTube 2. Ohne Freigabe wird nichts gepostet.
- **Puffer:** im Dashboard einstellbar in Tagen (1–21; Anzahl Videos = Tage × Folgen pro Tag). Start mit **3 Tagen** für schnelle A/B-Lernschleifen, Ziel **14 Tage**, damit Julius alles auf einmal freigeben und auch mal offline sein kann.
- **Abgelehnte Videos** werden nach der Verarbeitung gelöscht (Video + Eintrag); nur der Ablehnungsgrund bleibt als Feedback. Für den frei gewordenen Termin entsteht automatisch ein neues Video.
- **Speicher:** veröffentlichte Videos 30 Tage nach dem Posten aus Supabase löschen (bleiben online, Daten und Statistik bleiben).
- **Statistik:** bei jedem Lauf (alle 2 Stunden) Views, Likes, Kommentare, Shares und Follower speichern (`shorts_stats`, auch Instagram und YouTube 2; die 3 Instagram-Follower vom alten Konto zählen als Startwert). Im Dashboard: **Posting-Streak pro Tag** (Tage mit mind. einem Post), Follower, Summen und je veröffentlichtem Video ein Kasten „📊 Zahlen“ (inkl. Sehzeit).
- **Sehzeit – nur echte Werte (Julius, 23.11.):** YouTube = echte Wiedergabezeit (`estimatedMinutesWatched` über Zernio; Kanal seit Kanalstart in 89-Tage-Abschnitten, je Video über daily-views; 2–3 Tage Verzögerung; wegen des knappen, bei Zernio geteilten Tageskontingents nur **einmal täglich um 09–10 UTC** abfragen, nach HTTP 429 im Lauf aufhören). TikTok = echte Sehzeit je Video über die Business-API von Zernio (TikTok seit 22.11. neu verbunden; 24–48 h Verzögerung, nur Posts der letzten 7 Tage). Keine Schätzungen anzeigen.
- **A/B-Tests:** Jede neue Story bekommt abwechselnd Varianten (Hook-Stil, Konflikt, Ende, erste Sekunde, Tempo, Szenenzahl, Kommentar-Anreiz, Sprechblasen-Anzeige, Stimme), ein Thema und ein Format – gespeichert als `merkmale`. Zusätzlich vergleicht das Dashboard die **Uhrzeiten** und **Themen**. Gewinner fließen als neue Regel hier ein.
- **Beschreibung:** Caption → Hashtags → ganz unten **eine kurze Schutz-Zeile** („© Moki & Luma – Originalfiguren. Reuploads nicht erlaubt.“, englisch auf dem englischen Kanal; seit 01.01.2027 statt des langen Absatzes, der volle Text steht im Kanalprofil). Instagram: max. 2.200 Zeichen. Hashtags nach Abschnitt 14. Caption-Inhalt seit 07.12. nach Abschnitt 11.

## 7. Community (Kommentare) – Julius, 22.11.
- Die Pipeline liest alle 2 Stunden neue Kommentare (TikTok, YouTube) der letzten 14 Tage.
- **Immer öffentlich ausblenden:** Beleidigungen, Hass, Belästigung, Drohungen, Body-Shaming, Anzügliches, Spam, Links, Werbung/Eigenwerbung, Betrug, Politik. TikTok: „hide“ (nur noch für den Verfasser sichtbar), YouTube: Moderationsstatus „rejected“ (für alle unsichtbar).
- **Antworten** (Schalter im Dashboard, derzeit an): kurz, warm, verspielt, in der Sprache des Kommentars, als Moki/Luma, keine Links, keine Versprechen, max. 15 pro Lauf, nie zweimal dieselbe Antwort.
- **Community-Vorschläge:** Kommentare mit konstruktiver Kritik oder konkreten Ideen erscheinen im Dashboard (Neu / Übernommen / Verworfen). Übernommene gehen an die Story-KI.

## 8. Wochen-Zusammenstellung & Monetarisierung (Julius, 22.11.)
- **TikTok Creator Rewards** zahlt nur für Videos **über 1 Minute** (Konto: 10.000 Follower, 100.000 Views in 30 Tagen, 18+; je Video mind. 1.000 For-You-Views, keine Duets/Stitches). Kurze Videos verdienen dort nichts direkt.
- Deshalb bleibt die tägliche Folge **kurz** für Reichweite und Watch-Time. Zusätzlich entsteht **jeden Sonntag um 12:00 Uhr** eine **Wochen-Zusammenstellung** (mind. 66 s): 2 s Einleitung („Moki & Luma – the whole week“) + die neuesten 4–8 noch nicht verwendeten Folgen in zeitlicher Reihenfolge.
- Schalter im Dashboard („🎞️ Wochen-Zusammenstellung“). Kommt wie jedes Video zur Freigabe; jede Folge wird nur in einer Zusammenstellung verwendet.
- **Seit 08.12. (Julius): nur YouTube, je Kanal getrennt.** @Moki-Luma bekommt eine deutsche Zusammenstellung („Die ganze Woche mit Moki & Luma“) nur aus seinen eigenen Folgen (02:00/18:30), @MokiLumaStories eine englische („The whole week with Moki & Luma“) nur aus seinen eigenen Folgen (14:00/22:30). Keine Folge in beiden, nie auf TikTok oder Instagram. Die alten Zusammenstellungen auf TikTok und Instagram wurden gelöscht.
- Eine abgelehnte Zusammenstellung gibt ihre Folgen wieder frei; Titel und Caption sind änderbar, ohne neu zu rendern.

## 9. Schutz der Figuren & Kanalauftritt (Julius, 22.11.)
- Rein KI-erstellte Bilder sind in Deutschland urheberrechtlich kaum geschützt (AG München, 13.02.2026). Entscheidend wird die **eingetragene Marke** „Moki & Luma“ (Wort + Bild).
- **Offizielle Anmeldung erst bei Popularität:** Das Dashboard zeigt eine Leiste „🛡️ Markenschutz“ und meldet sich, sobald **100.000 Views in 30 Tagen oder 10.000 Follower** erreicht sind. Dann: DPMA-Wortmarke (Klassen 41, 25, 28), Bildmarke, innerhalb 6 Monaten EUIPO.
- Bis dahin: Wasserzeichen in jedem Video, Schutz-Zeile in jeder Beschreibung, YouTube-Kanalwasserzeichen, eigener Gestaltungsanteil dokumentieren (Prompts, Versionen, diese Datei mit Datum).
- Kanalauftritt (Zielgruppe: junge Paare/Verliebte, vor allem 16–30): Name „Moki & Luma“, Slogan **„Little everyday stories“**. Seit 08.12. TikTok-Bio „Jeden Tag eine neue Folge 🧡🤍 / © Moki & Luma™ · all rights reserved“ und Instagram-Bio „Jeden Tag eine neue Folge Moki & Luma 🧡🤍 / © …“ (Serien-Versprechen, Abschnitt 12). YouTube-Beschreibung mit vollem Schutz-Absatz und Keywords; @MokiLumaStories verweist auf @Moki-Luma (Bonus-Folgen, keine Duplikate). Keine fremden Markennamen (z. B. „Bubu Dudu“) als Keywords oder Hashtags.
- TikTok-Konto **nicht** in ein Business-Konto umwandeln (Creator Rewards setzen ein persönliches Creator-Konto voraus).

## 10. Erste Sekunde (Optimierer, 29.11., Instagram-Daten Woche 1 – am 07.12. bestätigt, bleibt)
- **Kontrast (stark):** Szene 1 möglichst an einem hellen Ort (Tag/heller Innenraum), damit Titel und Figuren in der ersten Sekunde sofort lesbar sind. Nacht-/Abend-Hintergründe bevorzugt erst ab Szene 2, außer die Story spielt zwingend nachts. (Schlechtestes Video der Woche: dunkler Nachthimmel mit dunklem Titel, 89 % Wegwischer in den ersten 3 s.)
- **Spannung im ersten Bild:** Szene 1 zeigt, dass schon etwas passiert: die Macke/Tat ist im Gange (er hält schon ihr Stück Kuchen, sie trägt schon seinen Hoodie), beide Figuren einander zugewandt, die andere Figur reagiert sichtbar (Augenbraue hoch, staunt, ertappt). Schimpfen, Blockieren und Widerstand kommen wie bisher erst danach (Story-Bogen unverändert). Kein Schmollen, keine traurige Mimik in Szene 1.
- Das erste Bild soll nicht ausschließlich „alles ist gut“ zeigen (ruhiges Kuscheln, nebeneinander sitzen mit geschlossenen Augen, Händchenhalten ohne offenen Wunsch, eine einzelne müde Figur). Süße Kuschelmomente gehören ans Ende.
- Gilt zusätzlich zur A/B-Variante `erste_sekunde` und ersetzt sie nicht. Jedes Bild muss weiterhin exakt zur Szene passen; vorhandene Bilder nur, wenn sie exakt passen (Abschnitt 13).
- Beleg: 13 Instagram-Reels (24.–29.11.): Einstiege mit sichtbarem offenen Wunsch hatten im Median 52 % Wegwischer (Skip-Rate) und 362 Views, ruhige/süße Einstiege 76 % und 135 Views. Bestätigung 07.12.: Instagram-Median-Skip sank von 63,7 % (Woche 48) auf 57,2 % (Woche 49, 20 Reels).

## 10a. Paarbild in Szene 1 (Optimierer, 07.12.)
- Szene 1 zeigt **beide** Figuren in einem Paarbild (`E_paar_*` oder Vollbild), und ihre Reaktionen sind **sichtbar verschieden** und auf einen Blick lesbar: z. B. er spannt die Muskeln an – sie hebt die Augenbraue; er schwitzt verlegen – sie verschränkt die Arme (nur wenn die Story mit seinem Fehler beginnt, also „anger arc“).
- Kein Einzelfigur-Bild, kein ruhiges Kuscheln, keine neutralen Lächel-Gesichter in Szene 1. Passt kein vorhandenes Paarbild exakt, ein neues anfordern.
- Beleg: 35 Instagram-Reels (24.11.–05.12.): Einstiege mit nur einer Figur 0 von 5 über 200 Aufrufe (Median 142), Paar-Einstiege Median 163, alle 6 Videos über 300 Aufrufe starteten mit einem Paarbild mit gegensätzlichen Reaktionen (Muskeln 1.007 und 346, Jahrestag 909, Outfit 763, Huckepack 728, Schneeball 533).
- A/B `erste_sekunde`: Arm „cold open“ gestrichen (0 von 8 über 300 Aufrufe).

## 11. Engagement-Konzept (Julius, 07.12. – Soll-Stand aus Recherche und Vergleich mit erfolgreichen Paar-Cartoons)
Ziel: Zuschauer in der ersten Sekunde halten (bisher springen auf TikTok 43 % in der 1. Sekunde ab), bis zum Ende fesseln und zum Weiterschicken bringen („das bist DU“). Grundlage: Doc „Moki & Luma – Engagement: Ist-Stand und Soll-Stand“.

**Aufbau eines Videos (9–14 s, meist 10–12 s, 4–6 Szenen):**
1. **Frame 0 = Konflikt im Gange:** beide Figuren, die Macke passiert schon, verschiedene Reaktionen (Abschnitte 10/10a). Kein ruhiger Aufbau.
2. **Hook-Titel:** höchstens 7 Wörter, ohne Ton verständlich, benennt EINE konkrete Macke: „when he…“, „POV: …“ oder der „schuldige“ Satz als Zitat („just one bite“, „I'm not hungry“). Keine Frage an die Zuschauer.
3. **Bogen wie bisher**, aber die überzeugende Geste ist überraschend, clever oder geht komisch schief.
4. **Mini-Pointe:** Nach der süßen Auflösung eine kleine, harmlose, freche Schlusspointe (er klaut beim Umarmen doch noch einen Bissen und sie hebt die Augenbraue; sie trägt plötzlich seinen Hoodie; Rückgriff auf den Hook-Satz). Entschuldigung und Auflösung bleiben bestehen.
5. **Loop-Ende:** keine Zuschauer-Fragekarte mehr, kein ruhiger Nachlauf. Die letzte Szene ist kurz (1,6–2,2 s) und endet direkt auf der Pointe, damit das Video nahtlos neu startet. Feiertagsgruß bleibt (Abschnitt 6/Specials).

**Figuren-Bibel (feste, liebenswerte Macken – in jeder Folge):**
- **Moki:** verfressen und großspurig. Klaut Essen und wird immer erwischt, gibt an und scheitert, knickt bei Lumas hochgezogener Augenbraue sofort ein. Weich, dramatisch, liebenswert.
- **Luma:** die „Prinzessin“, die am Ende immer gewinnt. Hebt die Augenbraue, rächt sich clever und süß, klaut seinen Hoodie. Frech, selbstbewusst.
- Moki darf weiterhin auch mal der Verärgerte sein; die Macken bleiben gleich.

**Running Gags (jede 3. Folge einer, abwechselnd, leicht variiert):** Moki wird beim Essenklauen erwischt · Lumas Augenbraue, Moki gibt in „3…2…1“ nach · der Hoodie landet (wieder) bei Luma · Mokis Angeber-Pleite.

**Themen:** Jede 2. normale Folge ist eine konkrete, wiedererkennbare Paar-Macke: nur ein Bissen = ganzes Stück weg, „ich hab keinen Hunger“ und dann sein Essen essen, Decke klauen, „nur noch 5 Minuten“, Handy im Bett, Hoodie klauen, eiskalte Füße, „nur ein Schluck“ = Glas leer, Angeber-Pleite (Glas öffnen, alle Tüten auf einmal), schlechteste Fotos, kein Navi fragen, eifersüchtig aufs Kuscheltier. Konkret schlägt allgemein.

**Serien:** zwei wiederkehrende Formate – „Moki loses again“ (Moki will gewinnen/davonkommen/beeindrucken, Luma gewinnt) und „Luma's revenge“ (Moki macht etwas Freches, Luma rächt sich clever und süß). Der Plattform-Titel bekommt automatisch „<Serie> #N ·“ vorangestellt; der Titel im Video bleibt ein konkreter Hook.

**Caption:** Zeile 1 spielerischer Vorwurf („Caught him… 💀“) oder Insider-Satz in Ich-Form („he really thought I wouldn't notice“), Zeile 2 eine offene Frage („who is the Moki in your relationship?“, „does yours do this too?“). **Nie** „send this to…“, „tag your…“ oder „kommentiere ein Wort/Emoji“ – Instagram empfiehlt solche Aufforderungen nicht weiter.

**Darstellung (Renderer, automatisch):** Kamera-Zoom ab Frame 1 in Szene 1; kurzer Punch-in bei jeder neuen Szene (stärker bei Nahaufnahmen); Pointen-Bilder (`P_`) mit schnellem Zoom, Wackeln, kurzem weißen Blitz, Speed-Linien und dumpfem „Boom“; Figuren stauchen und strecken sich beim Erscheinen; knappe Überblendungen.

**Konflikt-Varianten (A/B):** anger arc · caught red-handed (bei einer Macke erwischt) · playful teasing. „Sweet surprise“ entfällt (schwächster Arm, Instagram-Median 151; bei Vergleichskanälen holen Konflikt-Clips bis zu 4-mal so viele Likes wie Versöhnungs-Clips).

**Messung:** TikTok nach 1 s ≥ 70 % / nach 3 s ≥ 50 %, Instagram-Skip ≤ 45 %, YouTube angesehen ≥ 60 %, Shares pro 1.000 Views ≥ 5 (TikTok) bzw. ≥ 10 (Instagram). Auswertung 14.12. und 21.12.; was nicht wirkt, wird hier wieder zurückgenommen.

## 12. Oberstes Ziel Follower & eine Sprache pro Plattform (Julius, 08.12.)
- **Oberstes Ziel ist Follower-Aufbau.** Jede Folge soll Fremde dazu bringen, mehr von genau diesen beiden sehen zu wollen: feste Macken sichtbar, Teil einer fortlaufenden Serie statt Einzelwitz, Ende im Sinne von „Moki versucht es wieder“. Ideen werden zuerst danach bewertet, ob ein Fremder folgen würde, danach, ob man sie dem Partner schickt. Keine Follow-/Like-/Share-Aufforderungen.
- **Sprachen:** TikTok und Instagram komplett **deutsch**; YouTube @Moki-Luma deutsch, @MokiLumaStories englisch (Abschnitt 6). Deutsche Titel/Caption nach denselben Regeln wie Abschnitt 11: freche Anklage oder Insider-Satz in Ich-Form + EINE offene Frage („Wer ist bei euch der Moki?“). Serienzeile auf Deutsch: „Moki verliert schon wieder #N 🧡 mehr Folgen auf unserer Seite“ bzw. „Lumas Rache #N …“.
- **Profil:** Bio mit Serien-Versprechen „Jeden Tag eine neue Folge 🧡🤍“; die 3 Videos mit den meisten Follows/Views oben anpinnen (TikTok im Web: TikTok Studio → Beiträge → ⋯ → „Oben fixieren“; Instagram: in der App); YouTube-Reihen als Playlists je Kanal (nach Aufnahme ins Partnerprogramm mit „Show“-Funktion).

## 13. Jede Sekunde extrem gut (Julius, 28.12.)
Gleiche Anzahl Videos, aber die Qualität muss über das ganze Video hinweg stimmen. Anlass: In der Warteschlange lagen Folgen, deren Bilder nicht zur Geschichte passten (Silvesterhut ohne Hut, „nur ein Schluck“ mit Kuchen und Schneeball, Einkäufe ohne Tüten, Schreien mit Schlafgesicht, viermal dieselbe Bettszene).
- **Zeigen statt behaupten:** Jeder Gegenstand, um den es im Titel oder in einer Zeile geht, ist im Bild dieser Szene deutlich zu sehen.
- **Gesicht = Text:** Wer schreit, sieht wütend oder erschrocken aus; wer bettelt, fleht; wer stichelt, grinst.
- **Eine Welt:** Kleidung, Gegenstände, Ort und Thema bleiben von der ersten bis zur letzten Szene gleich.
- **Kein Bild zweimal** in einem Video. Bettszenen zeigen nur ruhige, zufriedene Gesichter: höchstens eine, nur als letzte Szene.
- **Jede Szene bringt etwas Neues.** Die Mitte (Szene 2–4) steigert den Einsatz Schritt für Schritt und enthält eine Überraschung.
- **Die letzte Zeile ist die beste:** konkret, witzig, Rückgriff auf den Einstieg. Nichts Allgemeines wie „deal“ oder „never again“.
- **Endkontrolle:** Eine Prüf-KI sieht die echten Standbilder jeder Szene und benotet Einstieg, Mitte, Ende, Witz, Texte und Charme. Jede Note mindestens 7, Schnitt mindestens 8, sonst neue Bilder oder neue Geschichte.
- **Deutsch:** eigener Korrektur-Durchgang wie von einer Muttersprachlerin; Nomen und Satzanfänge groß.
- **Themen:** dasselbe Thema so spät wie möglich wieder (mindestens rund eine Woche), ähnliche Themen (z. B. alles rund ums Essenklauen) nicht kurz hintereinander.

## 14. Hashtags und Tags (Julius, 01.01.2027)
Muster der großen Paar-Cartoons: Name der Figuren + kurze Gattungs-Wörter (couple, cute, funny, love, cartoon, animation) + Thema der Folge. Die Pipeline setzt das automatisch (`sticker/tags.json`), die Story-KI liefert nur themenbezogene Hashtags.
- **TikTok + Instagram:** höchstens 5 Hashtags (Grenze der Plattformen): #mokiandluma #pärchen #cartoon + 2 zur Folge. Seriennummern als „Nr. 10“, nicht „#10“.
- **YouTube:** 10 Hashtags in der Beschreibung (3 zur Folge, dann Name und Gattung, zuletzt #shorts), höchstens 3 im Titel (Thema, Paar, shorts), unsichtbare Tags bis 480 Zeichen (Folge zuerst, dann Standard), Kategorie „Film & Animation“. Deutscher Kanal deutsch, englischer Kanal englisch.
- **Individuell je Folge:** Das erste Schlagwort nennt den Gegenstand oder das Ereignis (Zahnbürste, Lasagne, Gaming), nie nur ein Gefühl. Neue Themen und Drehbücher brauchen drei deutsche und drei englische Schlagworte.
- Im Dashboard von Hand geänderte Hashtags haben Vorrang.
- **Nie** fremde Figuren- oder Markennamen (Abschnitt 9) und keine themenfremden Reichweiten-Tags (#viral, #fyp).
- **Jedes Video:** Auch schon eingeplante Posts und bereits veröffentlichte YouTube-Videos bekommen Tags und Kategorie; bei veröffentlichten bleiben Titel und Beschreibung unverändert. Private Videos werden nie angefasst.

## 15. Standard bei jedem Post (Julius, 01.01.2027)
- **Erster Kommentar:** Unter jedem Video steht von uns eine leichte Frage, die man mit einem Wort oder Emoji beantworten kann („Eklig oder völlig egal? 🪥“). Sie ist eine andere als die Frage in der Caption und wiederholt sich nicht innerhalb weniger Wochen. An Feiertagen steht der Gruß davor. Neue Themen brauchen eine deutsche und eine englische Frage (`sticker/tags.json`, `kommentare`).
- **Playlists:** Jedes YouTube-Video kommt automatisch in seine Playlist: Serie (Moki verliert schon wieder, Lumas Rache), Gaming, Wochen-Zusammenstellung, sonst Alltag. Gaming-Folgen einer Serie stehen in beiden.
- **Songs:** TikTok-Videos laufen mit einem bekannten Song aus TikToks freigegebener Bibliothek (Liste von Hand ausgesucht, `sticker/songs.json`, z. B. „Sunset Lover“, „Ok I Like It“), leise im Hintergrund (25 von 100). Unsere eigene Musik ist in dieser Fassung aus, die Geräusche bleiben. Alle anderen Kanäle behalten unsere Musik. Nur neue Videos, nie nachträglich. Scheitert ein Post am Song, kommt er einmal mit unserer Musik. Nie Musik ohne Freigabe ins Video einbauen (Stummschaltung, Strike). Instagram nur, wenn das Konto in Zernio über Facebook angemeldet ist.

---
### Änderungsprotokoll
- 2026-11-21: Regeln 1–5 aus den Testvideos 1–6 abgeleitet (Story-Logik, Nahaufnahmen, Sofa/Bett-Interaktion, Musikwechsel bei Wut, Bett ohne Extra-Decke).
- 2026-11-21: Testvideo 7 – Frech-Track ersetzt, Nacht/Vermissen getauscht, Wut-Musik + Feuer-Effekt eingebaut, Bett als Vollbild-Kuschelszene („mehr kuscheln“ freigegeben).
- 2026-11-21: Testvideo 8 – neue, übertriebene KI-Sounds pro Szene (Schmollen, Wut, Kissenschlag, Heulen, Kuss, Liebe, Kuscheln, Herzen); Heul-Sound durch echtes Kinder-Heulen ersetzt.
- 2026-11-21: Testvideo 8 von Julius ohne Änderung zur Veröffentlichung freigegeben → Referenzstandard. Pointen-Regel an das Referenzvideo angepasst (max. 3 `P_` in der Eskalation).
- 2026-11-21: Pipeline v3 (Sticker-Renderer + Story-KI mit diesen Regeln + Posten über Zernio) aktiv.
- 2026-11-21: Puffer von 3 fertigen Videos, Abgelehnte automatisch löschen (Grund als Feedback), Statistik alle 6 h, A/B-Varianten pro Story.
- 2026-11-21: Täglich 18:30; Abwechslungs-Regeln (Ort, Bilder, Musik, Ende, Texte, Sounds) mit automatischer Prüfung.
- 2026-11-22: Vorrat im Dashboard einstellbar (Ziel 14 Tage), Speicher-Aufräumen nach 30 Tagen, Kommentar-Moderation (Ausblenden, Antworten) und Community-Vorschläge.
- 2026-11-22: Politik zur Ausblende-Liste ergänzt. Wochen-Zusammenstellung über 1 Minute (Creator Rewards) eingebaut, standardmäßig aus.
- 2026-11-22: Wasserzeichen in jedem Video, Schutz-Absatz unten in jeder Beschreibung, Markenschutz-Leiste im Dashboard (ab 100k Views/30 Tage oder 10k Follower), neues Profilbild/Banner/YouTube-Wasserzeichen.
- 2026-11-22: Kanalauftritt umgesetzt (TikTok-Bio, YouTube-Beschreibung + Keywords, Slogan „Little everyday stories“).
- 2026-11-22: Zwei Folgen täglich (18:30 + 02:00), Uhrzeiten im Dashboard, Uhrzeit-Vergleich in der Statistik. 16 vorhandene Hintergründe freigeschaltet (jetzt 20 Orte statt nur Sofa/Bett) + Sitzregel für Orte ohne Sitzplatz.
- 2026-11-22: Themen-Pool gegen gleiche Konzepte (Motive dürfen wiederkommen, nicht direkt hintereinander); A/B-Konflikt „clingy“ durch „sweet surprise“ ersetzt; Emojis aus Video-Text entfernt; Mindestvorlauf 2 h; Zahlen je Video im Dashboard, Statistik alle 2 h.
- 2026-11-23: Rollen bleiben über die Story gleich + zweite KI-Logikprüfung vor dem Rendern; Notizen zur Freigabe gehen an die Story-KI; Thema im A/B-Vergleich; Sehzeit nur noch mit echten Werten (YouTube Analytics einmal täglich, TikTok über Business-API), auch je Video.
- 2026-11-23: Neue Bilder automatisch über die OpenArt-CLI (gpt-image-2-5-flare, Gemini-Prüfung, Freigabe über die Video-Freigabe) – die Bildbibliothek wächst mit (`shorts_bilder`). Zugang von Julius im Dashboard übergeben. Limit: bei Bedarf bis zu 3 neue Bilder pro Tag.
- 2026-11-23/24: Nur-TikTok-Zeiten 14:00 + 22:30 (4 TikTok-Folgen täglich, mind. 3 h Abstand); Posting-Streak pro Tag statt pro Video.
- 2026-11-24: Zweiter YouTube-Kanal @MokiLumaStories (nur 14:00/22:30) und Instagram @mokiluma (alle Folgen) über Zernio 2; nie dasselbe Video auf beiden YouTube-Kanälen.
- 2026-11-24: Einheitliche Thumbnails mit Spalten-Farbkonzept, rundem Moki-&-Luma-Abzeichen und Cover-Abwechslung (gleiches Bild/Hintergrund max. alle 7 Folgen); YouTube-Thumbnail über Zernio.
- 2026-11-24: Trompete/Posaune entfernt (Schmollen = weicher Doppelton, sehr selten, nie in Szene 1; Wut ohne Orchesterschlag); Story-Bogen „flirty bitten → Widerstand → überzeugen → Auflösung“; Moki darf auch sauer sein; 10 Erzählformate im Wechsel; Notizen/Ablehnungsgründe ohne Längenbegrenzung.
- 2026-11-29: Abschnitt 10 „Erste Sekunde“ (Optimierer): heller erster Ort, sichtbarer offener Wunsch im ersten Bild, kein ruhiges Kuscheln als Einstieg – weiche Regel aus den Instagram-Skip-Raten der ersten Woche, Überprüfung 06.12.
- 2026-12-07: Abschnitt 10 bestätigt (Skip 63,7 % → 57,2 %); neuer Abschnitt 10a „Paarbild in Szene 1“ (Optimierer); A/B-Arm „cold open“ gestrichen; Saison-Themen Dezember und Specials Silvester/Neujahr im Code.
- 2026-12-07 abends: Abschnitt 11 „Engagement-Konzept“ (Julius): Konflikt ab Frame 0, Hook-Titel mit konkreter Macke, Wendung + Mini-Pointe, Loop-Ende ohne Fragekarte, Figuren-Bibel, Running Gags, Paar-Macken-Themen, Serien „Moki loses again“/„Luma's revenge“, Caption ohne Share-/Tag-Bitten, Cartoon-Bewegung und Boom im Renderer, Kauderwelsch-Stimme als A/B-Test, Konflikt „caught red-handed“ statt „sweet surprise“. Abschnitte 2, 2a, 4, 5, 6, 7, 10 entsprechend angepasst.
- 2026-12-08: Abschnitt 12 (Julius): oberstes Ziel Follower-Aufbau; TikTok + Instagram komplett deutsch (inkl. Titel, Beschreibung, Hashtags, Cover), YouTube bleibt DE/EN; Bios mit Serien-Versprechen. Abschnitte 6 und 9 angepasst.
- 2026-12-08 abends: YouTube MECE (Julius): jede Folge auf genau einem YouTube-Kanal, auch keine andere Sprachfassung auf dem anderen. TikTok-Pins über TikTok Studio. Abschnitte 6, 8 und 12 angepasst.
- 2026-12-08 nachts: Wochen-Zusammenstellung (Julius) nur noch auf YouTube, je Kanal eine eigene aus genau dessen Folgen (deutsch auf @Moki-Luma, englisch auf @MokiLumaStories); Zusammenstellungen auf TikTok und Instagram gelöscht. Abschnitte 6 und 8 angepasst.
- 2026-12-28: Abschnitt 13 „Jede Sekunde extrem gut“ (Julius): Endkontrolle auf echten Bildern, bis zu 5 neue Bilder pro Story mit Monatsbudget, kein Bild doppelt, Deutsch-Korrektorat, größerer Themenabstand. Abschnitte 1, 10 und 10a angepasst.
- 2027-01-01: Abschnitt 14 „Hashtags und Tags“ (Julius): feste Standard-Tags plus Schlagworte je Folge auf allen Kanälen, höchstens 5 Hashtags auf TikTok/Instagram, YouTube-Tags und Kategorie gesetzt. Neue Zuschauer-Kommentare auf TikTok und Instagram werden automatisch gelikt.
- 2027-01-01 nachmittags: Abschnitt 15 „Standard bei jedem Post“ (Julius): Frage als erster Kommentar, feste Playlists, leiser Trend-Song auf TikTok, kurze Schutz-Zeile statt langem Absatz; Tags auch für eingeplante und alte YouTube-Videos. Abschnitte 6, 9 und 14 angepasst.
