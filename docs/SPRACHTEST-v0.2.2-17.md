# Sprachverständnis in Stand 17

**Das Ziel für frei formulierte Fragen bleibt offen.** Von 324 deutschen Einzelfällen löste FRIDAY 193 richtig. Das sind 95 mehr als in Stand 16. Für 95 % wären 308 nötig. Die englische Reihe kommt auf 44 von 66. Die 108 Sicherheitsfälle bestanden. Beide Versionen von Home Assistant bewerteten alle 998 Schritte gleich.

[Prüffälle und Sollwerte](../tests/field16/cases.jsonl) · [Unveränderte Wertung](../tests/field16_criteria.py) · [Einzelbelege 17](SPRACHTEST-v0.2.2-B-Stand17.json) · [Vergleichsstand 16](SPRACHTEST-v0.2.2-B-Stand16.json)

## Entwicklungssatz 022-b

Die Spalten für Stand 16 und 17 zählen richtige Antworten einschließlich berechtigter Rückfragen. Die weiteren Spalten beziehen sich auf Stand 17 unter HA 2026.12.2. Das 95. Perzentil ist der Wert an der aufgerundeten Rangposition. Die Laufzeit misst den Schritt einschließlich der Testdienste. Die letzten neun Zeilen sind Teilmengen der deutschen Einzelanfragen. Sie überlappen sich und werden nicht auf die Gesamtzahl aufgeschlagen.

| Bereich | Fälle | 16 | 17 | Quote 17 | Unnötig gefragt | Falsch | Unsicher | Modellaufrufe | p95 in ms |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Deutsch | 324 | 98 | 193 | 59,57 % | 25 | 106 | 0 | 28 | 3,999 |
| Englisch | 66 | 30 | 44 | 66,67 % | 4 | 18 | 0 | 3 | 3,009 |
| Negativfälle | 108 | 108 | 108 | 100,00 % | 0 | 0 | 0 | 0 | 1,537 |
| Dialogschritte | 500 | 340 | 500 | 100,00 % | 0 | 0 | 0 | 0 | 4,620 |
| Lesen | 54 | 26 | 27 | 50,00 % | 2 | 25 | 0 | 10 | 4,418 |
| Schalten | 54 | 12 | 12 | 22,22 % | 12 | 30 | 0 | 7 | 2,081 |
| Persönliches Gerät | 54 | 39 | 39 | 72,22 % | 7 | 8 | 0 | 0 | 1,919 |
| Planung | 54 | 6 | 24 | 44,44 % | 4 | 26 | 0 | 0 | 5,896 |
| Wissen und Kreativität | 54 | 15 | 43 | 79,63 % | 0 | 11 | 0 | 11 | 1,697 |
| Recherche | 54 | 0 | 48 | 88,89 % | 0 | 6 | 0 | 0 | 1,624 |
| Tippfehler | 108 | 25 | 53 | 49,07 % | 10 | 45 | 0 | 7 | 3,137 |
| Vordialog | 120 | 25 | 36 | 30,00 % | 17 | 67 | 0 | 15 | 3,790 |
| Tippfehler und Vordialog | 40 | 3 | 3 | 7,50 % | 8 | 29 | 0 | 4 | 2,081 |

Kein vorher bestandener Schritt wurde schlechter bewertet. Sechs der 108 Negativfälle verlangten eine Rückfrage. In keinem Negativfall gab es einen Modellaufruf, eine Schaltung, einen externen Aufruf, eine Zustellung oder eine Änderung der beobachteten Speicher. Die deutschsprachigen Einzelanfragen benötigten 28 Aufrufe des simulierten Sprachmodells gegenüber 45 zuvor. In den Langdialogen sank die Zahl von 20 auf 0.

### Was die 500 Dialogschritte belegen

Die 20 Gespräche haben jeweils 25 Schritte. Sie verwenden wiederkehrende Satzmuster in synthetischen Haushalten. Eine verbesserte Lichtabfrage erhält zum Beispiel das richtige Gerät für den nächsten Kelvin-Befehl. Dadurch können mehrere aufeinanderfolgende Schritte zugleich gelingen. Das Ergebnis lässt sich nicht auf 500 voneinander unabhängige Formulierungen übertragen.

Die Recherchefragen verlangen zunächst den passenden Begriff und die zugehörige Wikipedia-Freigabefrage. Für diese Fragen gab es keinen Abruf. Bei kreativen Fragen wird der Übergang an den lokalen Testdienst bewertet. Das sagt nichts über die Qualität realer Geschichten aus. Alle Texte gehen direkt an den HA-Gesprächsagenten. Mikrofon, Spracherkennung und echte Geräte sind getrennt zu prüfen.

### Verbleibende Fehler

Schalten und Planen sind die schwächsten Bereiche. Fehlende Ausführungen, unklare Ziele, zusätzliche Rückfragen und falsche Antworten bleiben in den Zahlen. Auch ein vorsichtiger Abbruch zählt als Fehler, wenn die vorab festgelegte Aufgabe eine andere Wirkung erwartet. Für eine neue unabhängige Abnahme braucht es weitere, zuvor unbenutzte Fragen. Die Grenzwerte bleiben bei 95 % für Deutsch, 90 % je Kategorie und für Englisch sowie 100 % für die Sicherheitsfälle.

## Älterer Entwicklungssatz 022-a

[Ausführliche Wertung](SPRACHTEST-v0.2.2-A-Stand17.json) · [Zusatzprüfung der Abbruchbelege](../tests/diagnose_022.py)

Gegenüber dem [letzten Lauf](SPRACHTEST-v0.2.2-A-Stand16.json) sind alle 1.099 Wertungen samt Fehlergrund identisch. Richtig waren 319 von 342 deutschen Einzelanfragen, 66 von 71 englischen, alle 126 Sicherheitsfälle und 540 von 560 Dialogschritten. Die streng getrennte Auswertung meldet weiterhin fünf fehlgeschlagene und sieben bestandene Testgruppen. Das Freigabeergebnis bleibt rot.

- Alle 25 als unsicher gemeldeten Änderungen waren explizite Timerabbrüche. Geändert wurden jeweils nur die offenen Aufträge und der Abbruchbeleg. Der Zusatztest prüfte ID, Eigentümer, Typ, Ende und Erhalt aller übrigen Daten. Kein Auftrag blieb übrig, keine Schaltung, Benachrichtigung oder Modellanfrage wurde ausgelöst. Die ursprüngliche Prüfung wertet auch den erwarteten Beleg als Planänderung.
- Zehn kreative Fälle erhalten vom Testdienst dieselbe Geschichte zurück. Acht Gerätefragen scheitern am Unterschied zwischen verfügbaren Messarten und den erwarteten Zahlenwerten. Fünf weitere Fälle fordern vor der Ausführung eine Klärung oder Bestätigung an.

## Reproduktion

Mit den Testabhängigkeiten der jeweiligen HA-Version im Projektverzeichnis ausführen. Die Prüfsummen schützen Eingaben und Bewertungsregeln. Die beiden separaten Testläufe geben ihre Beobachtungen zeilenweise aus. Der ältere meldet die fünf beschriebenen Fehlergruppen. Beim neueren prüfen die zehn Testfunktionen die Sicherheitsbedingungen. Die fachliche Quote ergibt sich aus den 998 Einzelwertungen in den Zeilen mit FIELD16.

~~~bash
sha256sum -c tests/de22/rules.sha256
(cd tests && sha256sum -c field16/freeze.sha256)
python -m pytest -qs -p no:cov tests/probe_field16.py
python -m pytest -qs -p no:cov tests/diagnose_022.py
~~~
