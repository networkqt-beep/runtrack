# RUNTRACK (PWA)
Lauf-App ohne Konto, ohne Server, ohne Karten-Download. Alle Daten bleiben lokal im Browser.

## Kurzfassung: Kostenlos veröffentlichen (GitHub Pages, HTTPS inklusive)
1. Kostenloses Konto auf github.com → **New repository** `runtrack` (Public).
2. **Add file → Upload files**: alle Dateien dieses Ordners hochladen (index.html, core.js, sw.js, manifest.webmanifest, Ordner icons/). **Commit**.
3. **Settings → Pages → Build and deployment → Deploy from a branch → main / (root) → Save**.
4. Nach ca. 1–2 Minuten: `https://DEINNAME.github.io/runtrack/`

## Auf dem iPhone installieren
1. Adresse **in Safari** öffnen (nicht in einer anderen App).
2. Teilen-Symbol → **Zum Home-Bildschirm** → Hinzufügen.
3. App vom Home-Bildschirm starten, im Tab „Laufen“ auf Start tippen, Standort erlauben („Beim Verwenden“).

## Stand
Aktuelle Version: siehe CHANGELOG.md (Anzeige in der App unter Mehr). Installationsanleitung für den PC: DEPLOY_PC.md. Testbericht: TESTBERICHT.md.
Tests: `node test.js`, `node tests/files.js`, `python3 tests/e2e.py`, `tests/offline.py`, `tests/theme_map.py`, `tests/perf.py` (benötigen `pip install playwright` und `playwright install chromium`).

## Grenzen (iOS)
- Sprachansagen und Pace-Anzeige laufen nur bei sichtbarem Bildschirm und mit Ton (nicht im Stumm-Modus).
- Höhenwerte kommen vom GPS und sind ungefähr (±einige Meter); iPhone-Safari liefert sie nicht immer.
- Keine Herzfrequenz, Kalorien oder Schritte: Safari hat darauf keinen Zugriff.
- Bildschirm während des Laufs **nicht sperren**: Web-Apps bekommen im Hintergrund kein verlässliches GPS. RUNTRACK hält den Bildschirm wach (kostet Akku).
- Wird die App trotzdem beendet, bietet sie beim nächsten Start „Wiederherstellen“ an.
- Safari kann Daten nach längerer Nichtnutzung löschen: regelmäßig unter Mehr → „Läufe exportieren“ sichern.
- Nach Updates: App einmal komplett schließen und neu öffnen. Bei neuen Dateien in `sw.js` die Version `runtrack-v1` erhöhen.
