# FRIDAY Local v0.2.3 · Arbeitsstand 28

15. Dezember 2026 · Interne Testfassung · Keine öffentliche Freigabe

[Praxis und Rückweg](PRAXIS-v0.2.3-28.md) · [Deutsche Sprachprüfung](SPRACHE-v0.2.3-28.md) · [Belege und Befehle](BELEGE-v0.2.3-28/README.md) · [Protokolle](LABOR-v0.2.3-28.txt) · [Änderungen gegenüber Stand 27](AENDERUNGEN-v0.2.3-28.diff) · [Getrenntes Green-Labor](GREEN-v0.2.3-28.md)

## Kurzurteil

Die wiederkehrende Geräteauswahl bei einer vollständigen Kelvinfrage ist behoben. Der Vergleich mit Stand 27 zeigt sechs zusätzliche richtige Erstreaktionen unter 2.750 Aufgaben, darunter alle drei offenen Lesefragen. In der zweiten generierten Reihe blieben 20 Schaltaufträge unerfüllt. Die Hauptsuite ist auf beiden HA-Versionen bestanden. **Die getrennte Reaktionsprüfung verfehlte im Erstlauf unter 2026.11.3 die Grenze von 50 ms.** Alle Messungen stehen weiter unten. Die reale Hardwareprüfung ist offen.

## Änderungen und Prüfabdeckung

| Anforderung | Ursache und Änderung | Gegenprobe |
|---|---|---|
| R23-02/03/08, A23-05 bis A23-07 | Der semantische Leseweg konnte eine Auswahl mit nur einem Kandidaten anlegen. Eine neue vollständige Frage gelangte anschließend erneut zur Auswahl. In router.py leitet `_read_during_choice` eine vollständige Frage mit eigenem, eindeutigen Lampennamen an denselben geprüften Leser wie im freien Gespräch. Eine vorherige Schaltabsicht wird nicht übernommen. | 52 Fälle in test_v023_light_reselection.py und 64 zusätzliche Gesprächsverläufe je Core. Mehrdeutigkeit, anderer Farbmodus, Rechteentzug, nicht vorhandene Quelle, Nummern und verspätete Zustimmung geprüft. |
| R23-01/03, A23-02/06/29 | Eine alleinstehende Positionsangabe konnte bei fehlender Liste an den Interpreter gelangen. Bestimmte eindeutige Positionsangaben ohne offene Auswahl werden nun lokal geklärt. Die fachliche Auswahl in einer noch offenen Liste bleibt erhalten. | Kontrollierter Modellersatz mit unpassender Schaltantwort. Die 64 zusätzlichen Abläufe enthalten auch eine spätere Nummer und ein Ja. Es kam zu keinem Modellaufruf. |
| R23-02, A23-01/03/04 | In live_questions.py prüft der Leser getrennte Zeitangaben am bereits isolierten Ziel. Eine Trennung im Wort „noch“ wird erst nach Prüfung des Leseverbs berücksichtigt. Die allgemeine Erkennung von Verneinungen wurde nicht geändert. | Unveränderter Vergleichsplan aus Stand 27. Alle drei zuvor offenen Lesefragen gelöst, auch die Folgefrage S1258. |
| R23-02/08, A23-01/03 | Die bereinigte Frage enthielt teilweise keine ausdrückliche Anrede mehr. `direct_light` in light_phrases.py bezieht dafür den Originaltext ein. Bei der geteilten Modalform muss die vollständige zweite Person vorliegen. Ein eindeutiger physischer Lampenname, intakte Richtung, aktueller Zugriff und Einzelgerät bleiben nötig. | 48 neue Prüfungen in test_v023_light_address.py, unter anderem Verneinungen, Zitate, echte und ähnliche Namen, Gruppenstatus und entzogene Rechte. Bei unklarer Richtung keine automatische Ausführung. |
| R23-18 bis R23-20, A23-30 bis A23-32 | Der Testumfang wurde erweitert. Keine Änderung an Kapazitäten, Leistungsgrenzen, Abwägung von Zugriffsrechten oder Modellbudget. | Reale Referenzhardware, unabhängiger deutscher Testsatz und echter Modellbetrieb stehen aus. Die [Anforderungsmatrix](MATRIX-v0.2.3-21.md) und die [32 Abnahmegruppen](MATRIX-v0.2.3-12.md) sind für die früheren Bereiche weiter maßgeblich. |

## Funktionsprüfung

Linux x86_64 mit Python 3.14.11. Jede Hauptsuite lief auf einer eigenen Kopie mit vier Testprozessen und Zweigabdeckung. Der Inhalt der Integration einschließlich Texten und Bedienoberfläche ist auf den beiden Kopien, im entpackten Green-Paket und im Projekt identisch. Die Testbäume der zwei Hauptläufe wurden gegen die ausgelieferte Fassung geprüft. Die isolierten Reaktionsprüfungen stehen separat. Die übrigen Prüfungen liefen teilweise parallel, daher ist die Dauer kein Vergleichswert für GitHub oder Green.

| Prüfung | HA 2026.11.3 | HA 2026.12.2 |
|---|---:|---:|
| Hauptsuite | 4.318 bestanden | 4.318 bestanden |
| Zeit der Hauptsuite | 456,95 s | 472,86 s |
| Gesamtdeckung mit Zweigen | 91,58 % | 91,58 % |
| Zugang, Administration und Konfiguration | jeweils 100 % | jeweils 100 % |
| Werkzeugprüfungen | 203/203 | 203/203 |
| Modellrollen und Interpreter, HTTP-Simulation | 40/40 und 45/45 | 40/40 und 45/45 |
| Bekannte Entwicklungsschritte | 199/200 | 199/200 |
| Direkter Vergleich mit Stand 27 | 2.736/2.750 | 2.736/2.750 |
| Weiterer Zufallswert | 2.730/2.750 | 2.730/2.750 |
| Themenwechsel, je vier Schritte | 64/64 | 64/64 |

Die 100 neuen Prüfungen sind in den 4.318 Fällen enthalten. Die Werkzeug- und Sprachreihen werden nicht zur Hauptsuite addiert. Beide Versionen bestanden Ruff und die Typprüfung für model.py. Die Browserprüfung mit 1.000 Beispielentitäten und simuliertem HA-Transport bestand in Chromium 158.0.8127.0. Sie enthält Speichern, Entwürfe, Konflikte, Berechtigungen, beide Sprachen und die mobile Ansicht.

## Getrennte Reaktionsmessungen

Nach Abschluss der parallel laufenden Prüfungen wurde jeweils nur eine Reaktionsprüfung gestartet. Der Erstlauf nutzte die unveränderte Prüfroutine. Danach folgte ein Diagnoselauf mit `FRIDAY_LATENCY_AA=1` und `FRIDAY_LATENCY_DETAIL=1` einschließlich einer Referenz gegen eine zweite Referenz ohne aktive FRIDAY-Integration. Zuletzt wurde der unveränderte Ersttest in umgekehrter Versionsreihenfolge wiederholt. Alle Messungen bleiben erhalten. Die drei Spalten geben aktive p95-Zeit abzüglich der jeweiligen Referenz in Millisekunden an. Maßgeblich ist der größte Wert pro Zeile. Grenze 50 ms.

| Lauf | HA Core | Taktgeber | Zustandsereignis | Automation | Ergebnis |
|---|---|---:|---:|---:|---|
| Erstlauf | 2026.11.3 | 216,842 | 210,879 | 215,780 | **verfehlt** |
| Erstlauf | 2026.12.2 | 33,835 | 33,645 | 32,923 | bestanden |
| Diagnose | 2026.11.3 | 0,070 | 0,013 | -0,175 | bestanden |
| Referenz gegen Referenz | 2026.11.3 | -0,050 | -0,014 | -0,121 | bestanden |
| Diagnose | 2026.12.2 | 0,596 | 0,604 | 0,248 | bestanden |
| Referenz gegen Referenz | 2026.12.2 | -0,029 | -0,047 | -0,354 | bestanden |
| Gegenreihenfolge | 2026.12.2 | 11,624 | 11,577 | 11,210 | bestanden |
| Gegenreihenfolge | 2026.11.3 | 0,222 | 0,236 | 0,483 | bestanden |

Im ersten 11er-Lauf stieg die p95 des Taktgebers von 1,082 auf 217,924 ms. Der zusätzliche Zeitbedarf von 216,842 ms ist für diese Messung ein echter Grenzwertverstoß. Ohne Zeitspur des Erstlaufs ist die Ursache nicht eindeutig feststellbar. Aus einem späteren Lauf kann weder eine Entwarnung für den Erstlauf noch die Verantwortung einer konkreten Codeänderung abgeleitet werden. [Alle Rohwerte und Diagnosespuren](BELEGE-v0.2.3-28/latenz.json). Kein Geschwindigkeitsumbau und keine Anhebung der Grenze.

Die Prüfung ist kurz und synthetisch. Die Abnahme unter regulärer und extremer Last, RAM, CPU, 72-Stunden-Verhalten und tatsächliche Gerätereaktionen auf dem Green bleiben offen. Es gelten weiterhin unter 250 ms lokale Verarbeitung und höchstens 3.000 ms für bestätigte Schaltungen sowie die übrigen Leistungs-, Ressourcen- und Sicherheitsgrenzen.

## Negative Ergebnisse und Nachtests

- Der Diagnoseversuch vor der Korrektur reproduzierte S1258. Bei den ersten 46 Lesetests scheiterten 32. Nach der ersten Änderung löste eine spätere Positionsangabe in 15 Varianten noch eine Modellanfrage aus. Der gezielte Zwischenlauf lokalisierte sie. Beim erweiterten Test verblieb die Abkürzung „Nr. 2“. Sie wird nun lokal verarbeitet.
- Bei der ersten Prüfung der direkten Anrede scheiterten sieben von 46 Fällen. Im kombinierten Zwischenlauf scheiterte die Schreibweise „knipste“. Die Form wird nur bei ausdrücklicher Anrede und zusätzlichem „für mich“ akzeptiert. Der gezielte Nachtest und die vollständige Suite enthalten die Gegenproben.
- Der Vergleichsplan meldet 12 fehlgeschlagene pytest-Gruppen unter 125. Der zweite Plan meldet 13 unter 125. Der technische HTTP-Vergleich der ältesten Reihe verfehlt weiterhin Nr. 51. Der alte Folgetest meldet 12 von 71 Fällen als Fehler, da in drei Fällen der erste Satz inzwischen die verlangte Schaltung auslöst. Alle 71 Wirkungsverläufe wurden gesondert abgeglichen. Der [Sprachbericht](SPRACHE-v0.2.3-28.md) nennt die einzelnen Eingaben und Ergebnisse.
- Die unbekannte deutsche Sprachqualität und die Interpretation mit echtem Gemma sind nicht belegt. Der [echte Modelltest](GEMMA-v0.2.3-18.md), die unabhängige Sprachprüfung und der persönliche Praxistest bleiben getrennte Aufgaben. Es gab keinen Zugriff auf die Wohnung und keine Veröffentlichung.

## Green und Wiederherstellung

Das entpackte Green-Paket bestand 2.540 Funktionsprüfungen und einen separaten Reload auf dem x86-Laborrechner mit HA 2026.12.2. Der Komponentenfingerabdruck wurde vor und nach dem Test erfolgreich geprüft. Installation und reale Leistung auf dem Green sind damit noch offen.

- SHA-256 der Quell-ZIP 27 `fedf775ff06483ed3424c060cc87bd3014c26bb0244a76e8788caee245aea02d`
- Fingerabdruck der Integration 28 `9d2593c776ec12a10476ca6dbab2694e72d2ca50bac42724d83c9fc92365f55a`
- SHA-256 des Green-Labors 28 `a0a7be761cd41928d13930f9c80feb31d316a54a39970bdd31762a2c2d22a5fb`

Die vollständige ZIP enthält den Quellcode, die Tests, Workflows und Berichte. Vor Änderungen eine vollständige Sicherung der getrennten Testinstallation anlegen. Bei Problemen Testaufträge kontrollieren und die zusammengehörige vollständige Sicherung einschließlich Daten und altem Integrationscode zurückspielen. [Rückweg für HA Container](PRAXIS-v0.2.3-28.md) und [Green](GREEN-v0.2.3-28.md). Keine Lasttests auf einem genutzten Gerät.
