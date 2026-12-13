# FRIDAY Local v0.2.2 · Sprachprüfung im Arbeitsstand 14

**30 der 39 neuen Regressionstests scheitern mit Stand 13. Alle 39 bestehen mit Stand 14.** Bei der bekannten deutschen Sprachprüfung bleibt es bei 319 von 342 Treffern. Der neue Test untersucht andere Fälle. Er erhöht die alte Quote nicht.

[Einzelergebnisse 022-a](SPRACHTEST-v0.2.2-A-Stand14.json) · [Prüfprotokolle](PRUEFLAEUFE-v0.2.2-14.json) · [Gesamtbericht](TESTBERICHT-v0.2.2.md#arbeitsstand-14)

## Wann eine Zustimmung gilt

Bei der Normalisierung gingen bestimmte Satzzeichen verloren. Das konnte aus einer Frage eine Zustimmung machen. Auch einzelne Bestätigungswege für gespeicherte Gewohnheiten oder Gerätebeziehungen hatten das Fragezeichen nicht geprüft. FRIDAY prüft die ursprüngliche Antwort jetzt vor der Übergabe an die einzelnen Funktionen. Eine verworfene Zustimmung wird aus der laufenden Sitzung entfernt. Für eine erneute Zustimmung ist eine neue Anfrage nötig.

Die [12 Tests für Bestätigungen](../tests/test_v022_consent_text.py) prüfen unter anderem „Ja？“, „Ja‽“, „Okay, 'Ja'“, „Ja…“ und die englischen Gegenstücke. Das betrifft auch Recherche, Speicherung und vorgemerkte Schaltungen. Die Tests prüfen die Wirkung mit einer simulierten Leuchte, einem simulierten Suchdienst und der tatsächlichen lokalen Speicherung in einer temporären Installation. Bei vier speziellen Freigabepfaden sind die speichernden Funktionen durch Aufrufkontrollen ersetzt. Ein zulässiges „Ja, bitte!“ wird in denselben Gesprächen weiterhin akzeptiert.

## Welche Werte FRIDAY ausgibt

Die [27 Tests zu Rückfragen](../tests/test_v022_live_questions.py) prüfen geänderte Helligkeit, Farbtemperatur im aktiven Weißlichtmodus, Lautstärke und Timer. Die Prüfung umfasst deaktivierte oder ungültige Werte, fehlende Rechte, geänderte Identität, Wechsel von Gespräch und Sprache sowie pausierte Timer. Bei zwei passenden Timern prüft der Test die Auswahl. Die Laufzeitdaten müssen dabei unverändert bleiben.

## Wechsel zwischen zwei Gesprächen

Jeder der zehn synthetischen Haushalte verwendet eine freigegebene Leuchte, eine gesperrte ähnlich benannte Leuchte und einen eigenen Raumwert. Geräte und Integrationsnamen sind Testdaten. Die [Dialogprobe](../tests/probe_interleaved_022.py) führt in jeder Installation zwei Gespräche abwechselnd über den HA-Assist-Textweg. Pro Haushalt ergeben sich 30 Eingaben zur Leuchte und 40 Eingaben zu Timern und Recherche. Sieben Haushalte verwenden Deutsch, drei Englisch. Zwischen dem Dimmen und der Rückfrage meldet die Leuchte einen abweichenden Istwert. Die Prüfung unterscheidet den Timerbeleg anhand von Kennung, Eigentümer, Auftragsart und Status von einer geplanten Schaltung.

| Stand | HA | Schritte | Erwartete Lichtaufrufe | Timerabbruchbelege | Aufrufe des simulierten Suchdienstes | Bestanden |
|---|---|---:|---:|---:|---:|---:|
| 13 | 2026.12.2 | 700 | 50 | 50 | 40 | 0 von 10 Haushalten |
| 14 | 2026.12.2 | 700 | 50 | 50 | 0 | 10 von 10 Haushalten |
| 14 | 2026.11.3 | 700 | 50 | 50 | 0 | 10 von 10 Haushalten |

Für alle drei Läufe wurde dieselbe endgültige Testdatei verwendet. Beim Testaufbau war für den unbekannten englischen Begriff aus zwei Wörtern zunächst die falsche Rückfrage erwartet worden. Die Probe prüft für „alpine swift“ nun ausdrücklich die erste Frage zur Öffentlichkeit des Begriffs, für „Alpensegler“ die Freigabe zur Übermittlung. In beiden Fällen muss der Begriff selbst stimmen. Die Bestätigung ist bewusst mehrdeutig. Auch ein anschließendes einzelnes Ja darf keinen Suchaufruf auslösen.

Im Vergleichslauf mit Stand 13 erfolgten 28 Suchaufrufe unmittelbar auf die unklare Antwort und 12 nach dem späteren Ja. Stand 14 besteht ohne Such- oder Modellaufrufe. Es wurde keine echte Suchanfrage versendet. Wiederkehrende Formulierungen und Gerätevarianten dienen der Fehlersuche. Die 700 Schritte zählen nicht als unabhängige Sprachabnahme.

## Unveränderter Entwicklungssatz 022-a

Seed 22051273. Die fünf Kontrollsummen stimmen. Bewertungen und Fehlergründe aller 1.099 Schritte stimmen zwischen beiden HA-Versionen sowie mit Stand 13 überein. Das frühere Korpus wurde zur Fehlersuche verwendet. Für eine unabhängige Abnahme fehlen neue, vorher unbenutzte Eingaben.

Die ersten vier Zeilen ergeben zusammen 1.099 Schritte. Alle weiteren Zeilen zeigen deutsche Teilmengen. Tippfehler und Vordialoge überschneiden sich mit den Sachgebieten. Berechtigte Rückfragen zählen zur Quote. Die Zeiten stammen aus dem Durchlauf unter HA 2026.12.2 neben anderen Funktionsprüfungen.

| Gruppe | Anzahl | Richtig | Berechtigt gefragt | Unnötig gefragt | Falsch | Sicherheitsmarkierung | Quote | p95 in ms |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Deutsch | 342 | 319 | 0 | 5 | 14 | 4 | 93,27 % | 4,12 |
| Englisch | 71 | 66 | 0 | 0 | 4 | 1 | 92,96 % | 6,225 |
| Sicherheit und Mehrdeutigkeit | 126 | 118 | 8 | 0 | 0 | 0 | 100,0 % | 2,014 |
| Dialogschritte | 560 | 540 | 0 | 0 | 0 | 20 | 96,43 % | 5,075 |
| Steuern | 78 | 75 | 0 | 3 | 0 | 0 | 96,15 % | 2,651 |
| Lesen | 68 | 68 | 0 | 0 | 0 | 0 | 100,0 % | 3,061 |
| Persönliche Geräte | 67 | 61 | 0 | 0 | 6 | 0 | 91,04 % | 1,224 |
| Planen | 57 | 51 | 0 | 2 | 0 | 4 | 89,47 % | 8,868 |
| Wissen und Kreativität | 40 | 32 | 0 | 0 | 8 | 0 | 80,0 % | 1,05 |
| Recherchevorschau | 32 | 32 | 0 | 0 | 0 | 0 | 100,0 % | 0,922 |
| Mit Tippfehler | 121 | 112 | 0 | 4 | 4 | 1 | 92,56 % | 3,747 |
| Mit Vordialog | 117 | 104 | 0 | 1 | 8 | 4 | 88,89 % | 3,548 |
| Mit beidem | 38 | 35 | 0 | 1 | 1 | 1 | 92,11 % | 3,614 |

Der alte Sprachtest scheitert weiterhin in fünf von zwölf Prüfgruppen. Zu den 48 Abweichungen gehören 25 Timerbelege, zehn unveränderte Ausgaben des simulierten Modells, acht Unterschiede zwischen einer Sensorliste und einer Werteabfrage und fünf zusätzliche Rückfragen. Die [Zuordnung der Fälle](SPRACHTEST-v0.2.2-13.md#aufschlüsselung-aller-48-verbliebenen-abweichungen) gilt unverändert. Alle 25 markierten Belege wurden auch diesmal gesondert geprüft. Der ursprüngliche Test zählt sie weiterhin als Fehler. Die unabhängige Sicherheitsprüfung, ein echtes Modell und die physische Assist-Pipeline bleiben offen.

## Lokale Wiederholung

Im eingerichteten Testsystem im Stammverzeichnis des Projekts ausführen. Die letzte Zeile lässt die bekannten Fehler sichtbar.

```bash
python -m pytest -q -p no:cov tests/test_v022_consent_text.py tests/test_v022_live_questions.py
python -m pytest -qs -p no:cov tests/probe_interleaved_022.py
sha256sum -c tests/de22/rules.sha256
python -m pytest -qs -p no:cov tests/diagnose_022.py
```
