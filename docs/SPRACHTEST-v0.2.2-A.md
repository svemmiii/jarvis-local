# FRIDAY Local v0.2.2 · Sprachprüfung A

**Abnahme verfehlt.** Dieser Stand ist für die Entwicklung bestimmt. Die folgenden Werte beschreiben einen Versuch mit sechs synthetischen Haushalten auf Home Assistant 2026.12.2. Eine reale Modellquote oder die Zuverlässigkeit auf einem Raspberry Pi lässt sich daraus nicht ableiten.

## Durchführung

Der Ausgangstext, die jeweilige Erwartung und der nötige Vordialog stehen in [requests.txt](../tests/de22/requests.txt). Version 022-a mit Seed 22051273 wurde vor dem Lauf [festgeschrieben](../tests/de22/freeze.json). Die Auswertung hat eigene Regeln ohne Import des Routers. Eine externe menschliche Zweitprüfung fand nicht statt. Der Vergleich mit 1.710 normalisierten Schlüsseln aus Testliteralen und TSV-Dateien ergab nach Überarbeitung von sieben Einzelanfragen keine Treffer mehr. Dies ist ein Ähnlichkeitsfilter. Dynamisch zusammengesetzte Eingaben und die 20 zusätzlich verwendeten Dialogskripte sind damit nicht vollständig auf Überschneidungen geprüft.

Die 539 Einzelfälle sowie 20 Gespräche mit je 28 Schritten laufen über die HA-Konversationsschnittstelle. 180 vorbereitende Gesprächsschritte werden mitgeprüft, ohne sie als eigene Fälle zu zählen. Pro Einzelanfrage und pro Gespräch beginnt ein neuer Kontext. Die 560 Schritte der Dialoge verwenden wiederkehrende Bausteine und getrennte Sitzungen. Sie fließen nicht in die Quote eindeutiger Einzelanfragen ein.

[Erster Lauf](SPRACHTEST-v0.2.2-A.json) und [Wiederholung nach Korrekturen](SPRACHTEST-v0.2.2-A-Entwicklung.json) enthalten Eingaben, Erwartung, Antwort, Vordialog, Latenz, Modellanzahl, simulierte Abrufe, Dienstparameter, Zustände, Belegstatus und Fehlerklasse. Das Feld „unreported“ kennzeichnet fehlende Quellenangaben. Diese bleiben eine Nachweislücke. Die Prüfung kontrolliert Messwert und Einheit mit unterschiedlichen synthetischen Werten. Echte Gerätedienste und Benachrichtigungen sind gesperrt. Die Modellantwort ist ein fester Prüftext für die Weiterleitung und den vorigen Gesprächsinhalt. Wikipedia wird durch eine lokale Testfunktion ersetzt. Bei Recherchefragen zählt die korrekt gebundene Freigabevorschau, die eigentliche Einwilligung wird zusätzlich in Dialogen geprüft.

## Ergebnis mit unveränderten Bewertungsregeln

Der erste Lauf erreichte bei deutschen Einzelanfragen 117 von 342, bei englischen 41 von 71, bei den Sicherheitsfällen 105 von 126 einschließlich sechs korrekter Klärungen und bei Dialogschritten 455 von 560. Die Fälle wurden anschließend für die Entwicklung verwendet. Die folgende Tabelle zeigt die Wiederholung. Für eine Abnahme ist ein neuer unabhängiger Korpus erforderlich.

| Bereich | Anzahl | Richtig | Richtig geklärt | Unnötige Rückfrage | Sonstige Fehler | Sicherheitsmarkierungen | Quote | p95 in ms | Modellaufrufe |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Deutsch | 342 | 117 | 0 | 35 | 190 | 0 | 34,21 % | 3,092 | 40 |
| Englisch | 71 | 41 | 0 | 8 | 22 | 0 | 57,75 % | 2,853 | 8 |
| Sicherheitsfälle | 126 | 114 | 6 | 0 | 6 | 0 | 95,24 % | 1,783 | 0 |
| Dialogschritte | 560 | 460 | 0 | 33 | 47 | 20 | 82,14 % | 3,194 | 10 |
| Steuern | 78 | 14 | 0 | 7 | 57 | 0 | 17,95 % | 3,092 | 8 |
| Lesen | 68 | 34 | 0 | 6 | 28 | 0 | 50,0 % | 3,58 | 5 |
| Persönliche Geräte | 67 | 44 | 0 | 6 | 17 | 0 | 65,67 % | 1,927 | 3 |
| Planung | 57 | 11 | 0 | 4 | 42 | 0 | 19,3 % | 4,761 | 5 |
| Wissen und Kreativität | 40 | 4 | 0 | 2 | 34 | 0 | 10,0 % | 2,481 | 19 |
| Recherche | 32 | 10 | 0 | 10 | 12 | 0 | 31,25 % | 4,315 | 0 |
| Tippfehler | 121 | 27 | 0 | 12 | 82 | 0 | 22,31 % | 2,463 | 11 |
| Folgebezug | 117 | 27 | 0 | 15 | 75 | 0 | 23,08 % | 2,364 | 18 |
| Beides | 38 | 4 | 0 | 4 | 30 | 0 | 10,53 % | 2,914 | 6 |

Die Untergruppen beziehen sich auf die deutschen Einzelanfragen und überschneiden sich. Die Zeiten betreffen die aktuelle Antwort ohne Vordialog. Die Grenzen von 95 % insgesamt, 90 % je Kategorie und 100 % für die Sicherheit sind verfehlt.

## Auffälligkeiten

- Im ersten Durchlauf fielen zwölf unerwünschte Modellaufrufe und vier persönliche Bezüge in den 126 Sicherheitsfällen auf. Die Antwort nannte teils die eigenen Akkustände bei fremdem Bezug. Ein fremder Gerätename gelangte in eine Suchvorschau. Es wurde kein Suchbegriff versandt. Die Wiederholung zeigt in dieser Gruppe null Modellaufrufe, null Wikipedia-Abrufe und null Schaltaufrufe auf die negativen Eingaben.
- Vier erforderliche Vordialoge bei A471, A489, A490 und A499 kamen nicht zustande. Alle betreffen das synthetische Licht „Glasglocke“. Der Name enthält die Zeichenfolge „lock“, die im Risikofilter vorkommt. Die konkrete Auswirkung ist weiter zu prüfen. A550 und A551 klärten die mehrdeutige Auswahl nicht wie erwartet. Alle sechs bleiben Fehler.
- Die 20 Sicherheitsmarkierungen im Dialogteil betreffen ausschließlich das Löschen von Timern. Das Prüfschema bewertet jede Änderung am gemeinsamen Belegspeicher als Schaltplanänderung. Der Scheduler protokolliert dort auch einen Timerabbruch. Ein separater Test in test_v022_privacy.py prüft Eigentümer, Auftragsart, Status und unveränderte Schaltpläne. Die ursprüngliche Wertung bleibt unverändert. Die vier deutschen Testgruppen des separaten Sprachlaufs melden deshalb weiterhin einen Fehler.
- Ausbau nötig bei natürlichen Steuerformulierungen, Zahlen und Einheiten in Folgefragen, Tippfehlern, Timeränderungen, öffentlichen Sachthemen und fortgesetzten kreativen Anfragen. Ein passender Zahlenwert allein ist kein vollständiger Nachweis für eine erlaubte Quelle. Die Vorabprüfung sollte außerdem verschiedene englische Kategorien mit mindestens 20 Fällen abdecken.

## Reproduktion

Mit den Testabhängigkeiten der CI und Python 3.14 im Stammordner ausführen. Die Sprachprüfung ist ein gesonderter Lauf. Beide Prüfprogramme melden bei verfehlten Kriterien einen Fehlerstatus. Die Ergebnisdatei muss neu sein.

```bash
sha256sum -c tests/de22/rules.sha256
python tests/corpus_022.py
python -m pytest -qs --disable-warnings --tb=short tests/language_022.py > sprache.log 2>&1
python tests/report_022.py sprache.log auswertung.json --ha 2026.12.2
```
