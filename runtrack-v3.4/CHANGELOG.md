# CHANGELOG RUNTRACK PWA

## Version 3.4
Neu: Design-Modus Dunkel / Hell / Automatisch (folgt dem System, gespeichert, gilt für alle Seiten, Diagramme, Karte und Teilen-Bild); optionale Karte in den Laufdetails (OpenStreetMap-Kacheln, Standard AUS, Start/Ziel, Zoom +/−, automatisch eingepasst, Quellenangabe; ohne Netz bleibt die gezeichnete Strecke); Tempoverlauf (km/h und Pace-Spanne) in den Laufdetails; Jahresstatistik mit Jahresziel und Vorjahresvergleich; Cache v9.
Hinweis: Im hellen Modus bleibt der Streifen mit Uhr/Akku schwarz (iOS-Beschränkung bei Home-Bildschirm-Apps).

## Version 3.3
Performance (für lange Läufe und ältere iPhones): Zwischenspeicher des laufenden Laufs nur noch alle 10 s statt jede Sekunde (zusätzlich beim Verlassen der App), Live-Strecke auf max. ca. 150 Punkte reduziert (Live-Ansicht bei 1 h Lauf: 3,4 → 1,1 ms auf dem Desktop). Nach einem Absturz gehen so höchstens ca. 10 s Aufzeichnung verloren. Neu: tests/perf.py. Cache v8.

## Version 3.2
Kritischer Fehler behoben: `sw.js` (Service Worker) war in den Paketen ab Version 2.1 leer, dadurch hätte der Offline-Modus nicht funktioniert. Neu: Offline-Test (Start ohne Netz, Cache vollständig), Wiederherstellungstest nach Neustart mitten im Lauf, Dateiprüfung `tests/files.js` vor jedem Paket. Cache v7.

## Version 3.1
Neu: Pace-Ziel pro Lauf (allein oder mit Distanz/Zeit, live Ø-Pace gegen Ziel, Ergebnis gespeichert); Monats-Herausforderung (frei wählbare Läufe pro Monat, 0 = aus); Rückblick auf aktuellen und letzten Monat (Kilometer, Läufe, längster Lauf, Ø Pace); Feinschliff: sanfte Einblend-Animation beim Seitenwechsel (nicht während des Laufs), Glow im Hintergrund und an der aktiven Tab-Leiste; Cache v6.

## Version 3.0
Neu: Kilometer-Splits (live und im Lauf, Balken nach Tempo, schnellster Kilometer hervorgehoben); schnellster Kilometer als Rekord; neue Live-Ansicht (große Distanz, GPS-Status, Pace, Ø Pace, km/h, Anstieg ≈, Zielfortschritt, Splits, Strecke); "Halten zum Beenden" gegen versehentliches Beenden; Steuerung bleibt unten sichtbar; Wochenring auf dem Home-Tab; Monatsziel und Läufe-pro-Woche-Ziel (Einstellungen); Notiz pro Lauf; Entwicklung der letzten 12 Läufe (Pace und Distanz); Konstanz (Wochen mit Lauf); Backup-Version 3 mit Splits und Notizen (ältere Backups bleiben importierbar); Cache v5.
Bewusst nicht enthalten: Herzfrequenz, Kalorien, Schritte, Wetter, Hintergrund-GPS, Kartenkacheln (technisch nicht möglich oder gegen die Datenschutzvorgaben).

## Version 2.2
iPad: Layout bis 860 px Breite zentriert, 4-spaltige Kacheln, Hoch- und Querformat, iPad-GPS-Hinweis im Laufen-Tab, Cache v4

## Version 2.1
Kleinigkeiten: Backup-Erinnerung (nach 30 Tagen), Letztes-Backup-Anzeige, Installationshinweis in Safari, Versionsanzeige, Anleitung DEPLOY_PC.md, Cache v3

## Version 2
Neu
- Ziele pro Lauf: Distanz, Zeit oder beides (Soll-Pace, Vorsprung/Rückstand live), Ergebnis im Lauf gespeichert
- Sprachansage je Kilometer und bei Zielerreichung (Einstellung, standardmäßig aus)
- Teilen als RUNTRACK-Bild (1080x1350, nur Streckenform, keine Karte/Adresse)
- Trainingskalender (12 Wochen, Tag antippbar)
- Höhenmeter (Anstieg/Abstieg) und Höhenprofil aus GPS-Höhe
- Streckenansicht nach Tempo eingefärbt (rot langsam, grün schnell)
- Vergleich Woche/Monat gegen Vorzeitraum bis zum gleichen Zeitpunkt, Ø Läufe pro Woche, Ø km pro Lauf
Fehler behoben
- Auto-Pause zählte weiter Distanz: Punkte werden jetzt nur noch als Ankerpunkt geführt, nach dem Loslaufen gibt es keinen Sprung
- Wartezeit vor der Auto-Pause (8 s) wird nicht mehr als Laufzeit gezählt
- Pace/Geschwindigkeit nutzen ein eigenes Fenster aller genauen Punkte (auch in der Pause für das Fortsetzen)
- Detailansicht öffnete gescrollt; gleiche Backup-Datei ließ sich nicht erneut importieren
GPS
- Mindestschritt passt sich der Genauigkeit an (max(3 m, 40 % der Ungenauigkeit)); Startpunkt nur mit besser als 15 m; zwischengespeicherte alte Positionen werden ignoriert; Streckenvereinfachung erhält Höhenverlauf
Import/Export
- Backup-Version 2.1; Import prüft jeden Lauf (Zahlen, Grenzen, Koordinaten), begrenzt Größe, meldet Anzahl importiert/übersprungen; Export bei leerer Historie gesperrt
Tests
- 13 Unit-Tests, 25 End-zu-Ende-Tests (Auto-Pause, Ziel, Sprachansage, Höhe, Teilen, Export/Import, Neustart)

## Version 1
Grundfunktionen der PWA (siehe README).
