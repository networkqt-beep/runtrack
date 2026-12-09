# Testbericht RUNTRACK 3.4

## 1. Automatisch getestet (Unit-Tests, `node test.js`: 14 bestanden)
Entfernung (Haversine), Genauigkeitsfilter, Duplikate, GPS-Sprünge, Rauschen, Auto-Pause/Fortsetzen, Streckenvereinfachung (auch mit Höhe), Höhenmeter, Wochenserie, Abzeichen, aktive Wochen.

## 2. Mit simuliertem GPS im Browser getestet (`python3 tests/e2e.py`: 38 bestanden)
Chromium mit nachgebildetem GPS und schneller Uhr, iPhone-Fenstergröße:
- Auto-Pause: Distanz bleibt in der Pause konstant, kein Sprung nach dem Loslaufen
- Start, Pause, "Halten zum Beenden" (kurzer Druck beendet nicht), Speichern, Löschen
- Trainingsziel (Distanz + Zeit), Zielansage, Sprachansage je Kilometer (Sprachausgabe nachgebildet)
- Kilometer-Splits (live und gespeichert), Höhenmeter, Höhenprofil, Notiz (inkl. Sonderzeichen)
- Pace-Ziel (live und gespeichert), Monats-Herausforderung, Rückblick
- Historie, Detailseite, Statistik, Kalender, Vergleich, Trend, Konstanz, Rekorde, Wochenring
- Teilen-Bild (PNG erzeugt), Export, Import (Duplikat, defekte Läufe, Müll-Datei, erneutes Wählen)
- Neustart: Läufe bleiben erhalten; keine JavaScript-Fehler

Zusätzlich (`python3 tests/offline.py`, 7 bestanden): Service Worker aktiv, Cache vollständig (7 Dateien), Start ohne Netz, alle Tabs offline bedienbar, Wiederherstellung nach Neustart mitten im Lauf, Weiterlaufen ohne Distanzlücke. Dateiprüfung `node tests/files.js`.

Design/Karte/Jahr (`python3 tests/theme_map.py`, 14 bestanden): Auto/Hell/Dunkel inkl. Systemwechsel und Speicherung, keine Kachel-Anfrage bei ausgeschalteter Karte, Kacheln/Zoom/Start-Ziel bei eingeschalteter Karte (Kachelserver nachgebildet, echte OSM-Kacheln nicht abgerufen), Offline-Rückfall auf gezeichnete Strecke, Tempoverlauf, Jahresstatistik und Jahresziel.

Zusätzlich geprüft (Skript, nicht in der Testdatei): iPad-Layout Hoch/Quer ohne Querscrollen.

## 3. Auf einem echten iPhone: NOCH NICHT getestet
Das konnte ich hier nicht. Bitte beim Praxistest prüfen (siehe DEPLOY_PC.md):
- echte GPS-Genauigkeit und Distanz auf bekannter Strecke (z. B. 1 km Messstrecke)
- Bildschirm-Wachhalten (Wake Lock) im Home-Bildschirm-Modus
- Sprachausgabe (Ton, Stumm-Schalter), Halten-zum-Beenden mit Finger
- Offline-Start im Flugmodus, Teilen-Menü, Datei-Export
- Höhenwerte (iPhone-Safari liefert sie nicht immer)

## Bekannte Einschränkungen
- Kein GPS bei gesperrtem Bildschirm oder App im Hintergrund (iOS-Beschränkung)
- Kein Herzfrequenz, Kalorien, Schritte, Wetter (kein Zugriff in Safari)
- Keine Karte unter der Strecke (würde Standort an Kartenserver senden)
- GPS-Genauigkeit typisch einige Meter; Splits und Höhenmeter sind Näherungen
- Daten liegen nur im Browser-Speicher: regelmäßig exportieren

## Bekannte Schwachstellen und Risiken (Stand 3.3)
- Absturz oder Beenden der App durch iOS: bis zu ca. 10 s Aufzeichnung gehen verloren, der Rest ist wiederherstellbar
- Wake Lock im Home-Bildschirm-Modus: in älteren iOS-Versionen unzuverlässig, dann dimmt/sperrt der Bildschirm und das GPS stoppt (nur echter Test klärt das)
- Speicher: Läufe liegen in localStorage (ca. 5 MB). Reicht für mehrere hundert Läufe; bei vollem Speicher meldet die App einen Fehler. Regelmäßig exportieren
- Safari kann Website-Daten nach ca. 7 Tagen Nichtnutzung im normalen Browser löschen; installierte Home-Bildschirm-Apps sind weniger betroffen, ein Backup bleibt trotzdem nötig
- Höhenwerte, Splits und Pace sind GPS-Näherungen (Tunnel, Hochhäuser, Wald verschlechtern sie)
- Performance-Messung nur auf dem Desktop (Richtwert), nicht auf einem alten iPhone
- Karte: nutzt den öffentlichen OSM-Kachelserver (Nutzungsrichtlinie: moderate private Nutzung, Quellenangabe, kein Massenabruf). Kacheln werden nicht vorgeladen oder zwischengespeichert. Eingeschaltet erfährt OSM den ungefähren Kartenausschnitt deiner Strecke
- Kein Verschieben der Karte (nur Zoom), echte Karten-Optik auf dem iPhone ungeprüft
