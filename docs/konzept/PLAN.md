# Neue App: Konzept und Plan

Anklickbarer Entwurf: `docs/konzept/index.html`

## Entschieden

- Für alle Schwangeren, Ziel App Store und Play Store. Anbieter (privat oder Firma) noch offen, geplant wird für beides.
- Aufbau „Vier Welten“: **Baby**, **Termine**, **Essen**, **Ich**. Alle bisherigen Funktionen bleiben.
- Rund 30 Wörter pro Bildschirm, Bilder und Animation zuerst, Text erst nach dem Antippen.
- Keine Früchte mehr. Baby realistisch und animiert, Größe neben einer Hand.
- Farbwelt „Warmes Licht“.
- Baby als anatomisches 3D-Modell (Grundform MakeHuman, CC0), frei drehbar, Stufen Woche 6, 8, 10, 14, 20, 28, 40 mit weichem Übergang ab Woche 10. Größe und Form vor dem Start von Hebamme oder Ärztin prüfen lassen.
- Herzton: gedämpft, im üblichen Tempo der Woche (110 in Woche 6, 170 in Woche 10, 150 in Woche 14, 140 in Woche 20, 130 am Termin; Radiopaedia). Als nachgestellt kennzeichnen. Klang „Gedämpft“.
- Land Deutschland oder Frankreich, getrennt von der Sprache (DE, FR). Der deutsche Kalender steckt im Commit vor `2ae2d98`.
- Neu dabei: Checklisten, Arzt-Zettel, ausgearbeiteter Terminkalender mit eigenen Terminen und Übernahme in den Handy-Kalender.
- Nach der Geburt: Wochenbett, erste 8 Wochen.
- Neuer Name für beide Sprachen.

## Welt Termine (besprochen)

- So einfach wie möglich, gezeichnete Bilder statt Text. Oben der nächste Termin mit Bild und Tagen.
- Antippen zeigt Bild, einen Satz und drei Knöpfe: Erledigt, Handy, Frage.
- Eigener Termin: Bild für die Art (Ärztin, Hebamme, Kurs, Sonstiges), Tag, Uhrzeit, Ort.
- Erinnerung: am Abend vorher und kurz vorher, Standard 18:00 und 2 Stunden, beides einstellbar und abschaltbar.
- Zeiträume beider Länder vor dem Bau neu prüfen (Beispielwerte im Entwurf).

## Offen

1. Name: Wunsch „Mamalune“, wird aber in Frankreich schon genutzt (MamaLune, Schwangerschaftsbegleitung, mamalune.fr). Ähnlich und ohne Treffer: Lunamou, Lunabou, Bidoulune, Nestilune. Markenregister vor der Festlegung prüfen.
2. Termine: „Der Weg“ oder „Große Karten“
3. Noch genau zu besprechen: Essen, Ich, Baby ist da, Sofort anrufen, stiller Modus, erster Start

## Schritte

- [ ] 1. Grundlagen entscheiden
- [ ] 2. Gerüst unter eigener Adresse (alte App läuft weiter), erster Start, Sprachen, Übernahme der Daten
- [ ] 3. Welt Baby
- [ ] 4. Welt Termine: Kalender DE und FR, eigene Termine, Handy-Kalender (.ics mit Erinnerung), Arzt-Zettel
- [ ] 5. Welt Essen
- [ ] 6. Welt Ich: Trinken, Vitamine, Beschwerden, Checklisten
- [ ] 7. Wochenbett DE und FR (Inhalte recherchieren)
- [ ] 8. Testen, neue Prüflisten für Hebamme und Sage-femme, Wechsel
- [ ] 9. Stores: App-Hülle, Erinnerungen direkt vom Handy (Pi entfällt), Datenschutz, Impressum, Konten, Test, Einreichen

## Store-Regeln (Stand Dezember 2026)

- Apple 4.2: keine reine Webseite als App. Apple 1.4.1: medizinische Angaben werden strenger geprüft.
- Google: Medizin-Apps nur mit Firmenkonto. Einordnung als Ernährung und Wohlbefinden, keine Diagnose, keine Auswertung von Werten. Restrisiko bei der Prüfung.
- Google: neues privates Konto braucht 12 Testpersonen, 14 Tage am Stück.
- Kosten: Apple 99 USD im Jahr, Google einmalig 25 USD.
