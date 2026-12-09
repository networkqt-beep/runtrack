# Anleitung für morgen am PC (ca. 15 Minuten, alles kostenlos)

## Vorbereitung (zu Hause erledigen)
- Diese ZIP auf USB-Stick, in die Cloud oder per E-Mail an dich mitnehmen.
- Du brauchst: eine E-Mail-Adresse, einen aktuellen Browser (Chrome, Edge oder Firefox).
- Sage dem PC-Besitzer Bescheid: Nach dem Hochladen die Konten-Anmeldung im Browser wieder abmelden.

## Schritt 1: Dateien vorbereiten
1. ZIP entpacken (Rechtsklick → „Alle extrahieren“).
2. Im Ordner müssen direkt liegen: `index.html`, `core.js`, `sw.js`, `manifest.webmanifest`, Ordner `icons`.
   Wichtig: Nicht den äußeren Ordner hochladen, sondern seinen **Inhalt**.
   (`tests`, `test.js`, `README.md`, `CHANGELOG.md` sind optional.)

## Schritt 2: GitHub-Konto
1. https://github.com → „Sign up“, kostenloses Konto anlegen, E-Mail bestätigen.
2. Der Benutzername wird Teil deiner Adresse (`DEINNAME.github.io`). Wähle ihn mit Bedacht, er ist öffentlich.

## Schritt 3: Repository
1. Oben rechts „+“ → „New repository“.
2. Name: `runtrack`, Sichtbarkeit **Public** (Pages ist in der Gratis-Version nur so zuverlässig), „Create repository“.
3. „uploading an existing file“ anklicken.
4. Alle Dateien **und** den Ordner `icons` ins Fenster ziehen. Warten, bis alle Dateien (auch die Bilder in `icons`) gelistet sind.
5. „Commit changes“.

## Schritt 4: Veröffentlichen
1. Repository → Settings → Pages.
2. „Source“: Deploy from a branch, Branch `main`, Ordner `/ (root)`, Save.
3. Nach 1–3 Minuten Seite neu laden: oben steht „Your site is live at https://DEINNAME.github.io/runtrack/“.

## Schritt 5: Prüfen (noch am PC)
- Adresse öffnen: Du siehst die schwarze RUNTRACK-Oberfläche.
- Alle fünf Tabs antippen. Unter Mehr → Version „3.4“ muss zu sehen sein.
- Fehlt etwas, siehe „Probleme“.

## Schritt 6: iPhone
1. Adresse **in Safari** öffnen (am einfachsten per AirDrop, Nachricht oder QR-Code an dich selbst).
2. Teilen → „Zum Home-Bildschirm“ → Hinzufügen.
3. App vom Home-Bildschirm starten, Tab „Laufen“, Start, Standort „Beim Verwenden“ erlauben.
4. Einmal kurz im Flugmodus öffnen: Die Oberfläche muss offline erscheinen.

## Erster Praxistest (draußen, 10 Minuten)
- Bildschirm an lassen, 3–5 Minuten gehen, einmal stehen bleiben (Auto-Pause) und weitergehen.
- Prüfen: Distanz plausibel? Pause hat nichts gezählt? Strecke gespeichert? Höhe vorhanden (ab 1 km)?
- Sprachansage in Mehr einschalten und ab 1 km testen (Ton an, kein Stumm-Modus).
- Danach Mehr → Läufe exportieren (Backup).

## Probleme
- **404 nach Veröffentlichung:** 2–3 Minuten warten. Prüfen, ob `index.html` direkt im Repository liegt (nicht in einem Unterordner).
- **Weiße Seite / Icons fehlen:** Ordner `icons` nicht hochgeladen oder falsch geschrieben (Groß-/Kleinschreibung zählt).
- **Alte Version auf dem iPhone:** App komplett schließen (nach oben wischen) und zweimal öffnen. Notfalls Home-Bildschirm-Icon löschen und neu hinzufügen. **Vorher Backup exportieren**, denn dabei werden die lokalen Daten gelöscht.
- **GPS fragt nicht:** iPhone → Einstellungen → Datenschutz → Ortungsdienste → Safari-Websites bzw. RUNTRACK auf „Beim Verwenden“.
- **Später aktualisieren:** Dateien im Repository ersetzen (Add file → Upload files, gleiche Namen überschreiben). Die Versionsnummer in `sw.js` (`runtrack-v9`) erhöhen, sonst bleibt der alte Cache aktiv.
