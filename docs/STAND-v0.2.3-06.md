# FRIDAY Local v0.2.3 · Arbeitsstand 06

14. Dezember 2026 · Interne Testversion · [Protokolle](LABOR-v0.2.3-06.txt) · [Matrix](MATRIX-v0.2.3-06.md) · [Green und Wiederherstellung](GREEN-v0.2.3-06.md)

Ausgang ist die vollständige ZIP 05 mit SHA-256 `66df3d86dd28edc0f30e9581930842b6836f96692028cb2fce825b9a3a1457c5`. Die ausgelieferte Komponente hat nach `tools/check_pi.py` den Fingerabdruck `3a3d8ab4d1737b265423753bfca003c63b828e21580e3c18a683482517c016db`. Domain, Versionsnummer, Lizenz, Grenzwerte und GitHub-Workflow bleiben erhalten.

## Welche Fehler sich nachstellen ließen

- Die sechs Entwicklungsdialoge aus Stand 05 ergaben anfangs zwei Erfolge und vier Fehler. Alle sechs bestehen jetzt und laufen auch regulär mit. `pyproject.toml` ergänzt die bisherige Dateisuche um genau diese Probe.
- Die höfliche Frage zu einem benannten Timer scheiterte vor der Ausführung. Der neue Pfad akzeptiert Pause und Fortsetzung nur für den passenden persönlichen Auftrag im gültigen Gespräch. Die Bindung berücksichtigt ID, gespeicherten Zustand, Gesprächsschritt und höchstens 30 Sekunden. Das Veto „Bitte nicht abbrechen“ erhält eine bereits geprüfte Referenz ohne Fristverlängerung. Es erteilt keine neue Löschfreigabe. Die Löschung im Test erzeugt einen einzelnen Beleg.
- Persönliche Vorlieben werden aus bestätigten eigenen Originalnotizen abgeleitet. Die lokale Suche verbindet beispielsweise Trinken mit Lieblingsgetränk und „Welches Obst mag ich am liebsten?“ mit Lieblingsobst. Das funktioniert in den geprüften Formen ohne Modell und ohne Umschreiben alter Daten. Bei zwei bis fünf kurzen passenden Notizen wird die angezeigte Reihenfolge an die Revision gebunden. Zum Löschen ist eine ausdrückliche Auswahl wie „Lösche Notiz 2“ nötig. Bei mehr als fünf oder über 100 Zeichen langen Treffern bleibt die manuelle Klärung. Die Zuordnung ist begrenzt und deckt beliebige Verben und Aussagen noch nicht ab.
- Die Langdialogprobe enthält 47 Gesprächspaare, den Bestätigungswechsel von 20 auf 21 und simulierte Modell- und Wikipedia-Antworten. Die persönliche Notiz blieb lokal. Ein anderer Test verdrängte das Gespräch mit 35 neuen Gesprächen. Der dauerhafte Fakt blieb erhalten.
- Der Feuchteanstieg von 0 % wurde mit 56 % Raumfeuchte verglichen. Auch Zielfeuchte und weitere Veränderungen wurden als Istwert behandelt. Die Metadaten unterscheiden mehr Änderungs- und Sollgrößen. Eine kurze Feuchtefolge übernimmt einen eindeutigen Vergleichsraum oder fragt nach. Die Historie erkennt jetzt auch gebeugte Superlative direkt vor „Wert“.
- Die erste Messreihe hatte neun Fehler bei 15 Fällen. Zwei davon betrafen die Testdaten. Die erste historische Meldung wiederholte den Startwert. Nur 4,17 % des vorgestrigen Zeitfensters waren belegt. Mit abweichendem Initialwert standen 100 % zur Verfügung. Die Grenze blieb bestehen. Danach sieben Fehler, anschließend ein Fehler und schließlich 15 bestandene Fälle. Der echte Test-Recorder mit künstlichen Daten ergab gestern im Mittel 750 ppm und maximal 900 ppm um 12 Uhr, heute maximal 790 ppm. Nach Themenwechsel folgten 21 °C gestern und 18,08 °C vorgestern.
- Sieben weitere Gegenproben ergaben zunächst vier Fehler. Bei einer Frage zum Anstieg erschien sogar der absolute Raumwert. Nach einem Rechteentzug wurde eine andere freigegebene Messung angeboten. Nach einer ersten Korrektur scheiterte noch das Vorlesen einer Sensor-ID. Zuletzt bestanden alle sieben Fälle. Die direkte Abfrage trennt benannte Änderungswerte und Sollwerte von Istwerten. Ein verlorener Bezug bei der kurzen Anschlussfrage führt zur Rückfrage.

## Einordnung der Läufe

Linux x86-64, Python 3.14.10. Die Reihen überschneiden sich und werden nicht addiert. Die funktionalen Läufe liefen teilweise gleichzeitig. Ihre Zeiten eignen sich nicht zur Vorhersage des GitHub-Durchlaufs. Der Reaktionstest läuft getrennt. Es wurden keine Prüffälle aus der bisherigen Hauptsuite entfernt.

| Codefassung | Ergebnis |
|---|---|
| Timer und persönliche Vorlieben | 2.208 Haupttests mit Core 2026.12.2, 1.563 Warnungen, 437,12 s mit zwei Prozessen. Zweigabdeckung zusammen mit Zeilen 91,24 %. access.py, admin.py und config_flow.py jeweils 100 %. Mit 2026.11.3 zusätzlich 316 ausgewählte Tests bestanden. |
| Zusätzlich Raum- und Verlaufsfragen | 331 ausgewählte Tests unter 2026.11.3 sowie 445 Vorprüfungen und der Neuladetest des entpackten Green-Pakets unter 2026.12.2 bestanden. |
| Letzter Nachtrag für direkt benannte Messwerte und verlorenen Raumbezug | 96 Fälle unter 2026.11.3 bestanden. Neuinstallation, Upgrade ab v0.2.2, separater HA-Prozessstart und Rücksicherung unter 2026.12.2 bestanden. Keine unerwarteten Sendungen. Vorliebe aus der alten Version abrufbar, neu gelöschter Eintrag auch nach Neustart abwesend. Ruff, Mypy für model.py und lokale Gitleaks-Prüfung bestanden. |

Die komplette Hauptsuite muss auf dem letzten Nachtrag erneut laufen. Ausstehend sind außerdem unbekannte deutsche Formulierungen, echte Gemma-Inferenz, Hardwarebetrieb, Zustellung, Green unter HAOS und die Langzeitmessungen. Die 95 % sind ein Ziel. Es gibt keine neue unabhängige Sprachquote und keine Freigabe für v0.3.0. Als Nächstes folgen die offenen Sensorfälle einschließlich negativer Änderungen sowie Statistik, Rechnen, Kreativdialog und Recherche. Keine Veröffentlichung und kein Zugriff auf die Wohnung.

## Ergänzende Prüfprotokolle

Der zweite vollständige Hauptlauf einschließlich der 15 Mess- und Verlaufsfälle bestand mit 2.223 Tests unter 2026.12.2, 1.592 Warnungen und 91,26 % Abdeckung einschließlich Zweigen. Die drei gesonderten Modulgrenzen lagen bei 100 %. Dieser Lauf dauerte mit vier lokalen Prozessen 344,70 Sekunden. Die sieben nachträglichen Gegenproben und die zugehörigen Änderungen in queries.py, router.py und den Sprachkatalogen kamen danach. Der GitHub-Workflow bleibt bei zwei Prozessen. Die Ausführung mit vier Prozessen im Labor liefert wegen zeitlicher Überschneidungen und unterschiedlicher Testmenge keinen kontrollierten Geschwindigkeitsvergleich.

Auf dem letzten Nachtrag bestanden in der entpackten Test-App alle 452 Vorprüfungen in 117,19 Sekunden und der separate Neuladetest in 2,34 Sekunden. Fingerabdruck vor und nach dem Durchlauf geprüft. Die Ausführung fand auf x86-64 statt.

Im anschließenden getrennten Reaktionstest auf Core 2026.12.2 bestanden alle drei Fälle. P07 mit FRIDAY ergab p95 von 1,208 ms für den Takt, 1,140 ms für Zustandsereignisse und 1,844 ms für Automationen. Die Differenzen zur Referenz betrugen −14,751, −14,833 und −18,029 ms bei einer Obergrenze von jeweils 50 ms. Die Referenz war langsamer. Ein einzelner Durchlauf belegt keinen Beschleunigungseffekt und widerlegt frühere Ausreißer nicht. Keine zweite P07-Messung mit 2026.11.3 in diesem Arbeitsblock.
