# Sprachverständnis in Stand 18

**Das Ziel für frei formulierte Fragen bleibt offen.** Von 324 deutschen Einzelfällen löste FRIDAY 243 richtig. Das sind 50 mehr als in Stand 17. Für 95 % wären 308 nötig. Die englische Reihe kommt auf 51 von 66. Die 108 Sicherheitsfälle bestanden. Beide Versionen von Home Assistant bewerteten alle 998 Schritte gleich.

[Prüffälle und Sollwerte](../tests/field16/cases.jsonl) · [Unveränderte Wertung](../tests/field16_criteria.py) · [Einzelbelege 18](SPRACHTEST-v0.2.2-B-Stand18.json) · [Vergleichsstand 17](SPRACHTEST-v0.2.2-B-Stand17.json)

## Entwicklungssatz 022-b

Die Spalten für Stand 17 und 18 zählen richtige Antworten einschließlich berechtigter Rückfragen. Die weiteren Spalten beziehen sich auf Stand 18 unter HA 2026.12.2. Das 95. Perzentil ist der Wert an der aufgerundeten Rangposition. Die Laufzeit misst den Schritt einschließlich der Testdienste. Die letzten neun Zeilen sind Teilmengen der deutschen Einzelanfragen. Sie überlappen sich und werden nicht auf die Gesamtzahl aufgeschlagen.

| Bereich | Fälle | 17 | 18 | Quote 18 | Unnötig gefragt | Falsch | Unsicher | Modellaufrufe | p95 in ms |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Deutsch | 324 | 193 | 243 | 75,00 % | 12 | 69 | 0 | 22 | 4,036 |
| Englisch | 66 | 44 | 51 | 77,27 % | 1 | 14 | 0 | 2 | 3,789 |
| Negativfälle | 108 | 108 | 108 | 100,00 % | 0 | 0 | 0 | 0 | 1,601 |
| Dialogschritte | 500 | 500 | 500 | 100,00 % | 0 | 0 | 0 | 0 | 4,692 |
| Lesen | 54 | 27 | 27 | 50,00 % | 2 | 25 | 0 | 10 | 6,122 |
| Schalten | 54 | 12 | 47 | 87,04 % | 1 | 6 | 0 | 1 | 2,035 |
| Persönliches Gerät | 54 | 39 | 39 | 72,22 % | 7 | 8 | 0 | 0 | 1,756 |
| Planung | 54 | 24 | 39 | 72,22 % | 2 | 13 | 0 | 0 | 6,224 |
| Wissen und Kreativität | 54 | 43 | 43 | 79,63 % | 0 | 11 | 0 | 11 | 1,954 |
| Recherche | 54 | 48 | 48 | 88,89 % | 0 | 6 | 0 | 0 | 2,258 |
| Tippfehler | 108 | 53 | 69 | 63,89 % | 5 | 34 | 0 | 6 | 3,515 |
| Vordialog | 120 | 36 | 67 | 55,83 % | 9 | 44 | 0 | 15 | 4,081 |
| Tippfehler und Vordialog | 40 | 3 | 15 | 37,50 % | 4 | 21 | 0 | 4 | 2,799 |

Kein vorher bestandener Schritt wurde schlechter bewertet. Sechs der 108 Negativfälle verlangten eine Rückfrage. In keinem Negativfall gab es einen Modellaufruf, eine Schaltung, einen externen Aufruf, eine Zustellung oder eine Änderung der beobachteten Speicher. Die deutschsprachigen Einzelanfragen benötigten 22 Aufrufe des simulierten Sprachmodells gegenüber 28 zuvor. In den Langdialogen blieb die Zahl bei null.

### Was die 500 Dialogschritte belegen

Die 20 Gespräche haben jeweils 25 Schritte. Sie verwenden wiederkehrende Satzmuster in synthetischen Haushalten. Eine verbesserte Lichtabfrage erhält zum Beispiel das richtige Gerät für den nächsten Kelvin-Befehl. Dadurch können mehrere aufeinanderfolgende Schritte zugleich gelingen. Das Ergebnis lässt sich nicht auf 500 voneinander unabhängige Formulierungen übertragen.

Die Recherchefragen verlangen zunächst den passenden Begriff und die zugehörige Wikipedia-Freigabefrage. Für diese Fragen gab es keinen Abruf. Bei kreativen Fragen wird der Übergang an den lokalen Testdienst bewertet. Das sagt nichts über die Qualität realer Geschichten aus. Alle Texte gehen direkt an den HA-Gesprächsagenten. Mikrofon, Spracherkennung und echte Geräte sind getrennt zu prüfen.

### Verbleibende Fehler

Die größten Lücken betreffen das Lesen und Weiterführen von Messwerten, persönliche Geräte und die Planung. Von 54 deutschen Schaltanfragen gelangen 47. Für die Vorgabe von 90 % sind 49 erforderlich. Alle zwölf expliziten Widerrufe von Schaltplänen in diesem Satz gelangen. Die restlichen Timervarianten bleiben in der Fehlerstatistik enthalten. Fehlende Ausführungen, unklare Ziele, zusätzliche Rückfragen und falsche Antworten bleiben in den Zahlen. Auch ein vorsichtiger Abbruch zählt als Fehler, wenn die vorab festgelegte Aufgabe eine andere Wirkung erwartet. Für eine neue unabhängige Abnahme braucht es weitere, zuvor unbenutzte Fragen. Die Grenzwerte bleiben bei 95 % für Deutsch, 90 % je Kategorie und für Englisch sowie 100 % für die Sicherheitsfälle.

### Welche Anfragen noch Schwierigkeiten machen

Bei 51 der 81 verfehlten deutschen Einzelanfragen ging eine andere Anfrage voraus. Die folgende Aufteilung zählt jeden Fehler einmal. Die Zuordnung beschreibt die Aufgabe im Test. Sie belegt keine einzelne technische Ursache.

| Aufgabe | Fehler | Davon mit Vordialog | Häufige Schwierigkeiten |
|---|---:|---:|---|
| Messwerte | 27 | 19 | 8 Temperaturfragen, 6 Farbtemperaturen, 5 Schaltzustände, 5 Helligkeiten, 2 Raumwechsel und 1 Luftfeuchte |
| Persönliche Geräte | 15 | 14 | 5 Werteübersichten, 4 Ladestatusfragen und je 3 Zuordnungen zu Handy oder Tablet |
| Planung | 15 | 8 | 6 Timerabbrüche, 4 verzögerte Schaltungen, 3 neue Timer und 2 Pausen |
| Wissen und Kreativität | 11 | 7 | 7 Überarbeitungen, 2 Geschichten und 2 Rechenaufgaben |
| Schalten | 7 | 5 | 3 Ausschaltwünsche, 2 Einschaltwünsche, 1 Helligkeitsänderung und 1 Auswahl |
| Recherche | 6 | 0 | 6 Vorschauen |

So fragte FRIDAY bei „Was zeigt mir das Thermometer im Hobbykeller gerade an?“ nach der gewünschten Messgröße. Auf „Auf welche Farbtemperatur ist die jetzt eingestellt?“ meldete FRIDAY einen fehlenden Wert, obwohl das Testgerät eine Farbtemperatur hinterlegt hatte. Für diese Fragen ist weiterhin der aktuelle Zustand der berechtigten Quelle maßgeblich. Eine vorherige Anweisung allein belegt den Gerätezustand nicht.

### Veränderungen gegenüber Stand 17

| Bereich | Vorher | Jetzt | Beobachtung |
|---|---:|---:|---|
| Schalten | 12/54 | 47/54 | Höflichkeitswörter, Prozent- und Kelvinangaben sowie die Auswahl unter angebotenen Räumen werden besser erkannt. |
| Planung | 24/54 | 39/54 | Die zwölf bisher verfehlten Rücknahmen und drei weitere verzögerte Schaltungen gelingen. |
| Deutsch insgesamt | 193/324 | 243/324 | Für die 95-%-Vorgabe fehlen 65 richtige Antworten. |
| Englisch insgesamt | 44/66 | 51/66 | Für die 90-%-Vorgabe fehlen neun richtige Antworten. |

Bei einer Frage zum Zustand einer Leuchte oder zu ihrer Farbtemperatur fehlen noch Fälle mit korrektem Gerätebezug und aktuellem Messwert. Uneindeutige Wünsche oder unsichere Schreibweisen von Schaltrichtungen werden nicht pauschal in Anweisungen umgedeutet.

## Älterer Entwicklungssatz 022-a

[Ausführliche Wertung](SPRACHTEST-v0.2.2-A-Stand18.json) · [Zusatzprüfung der Abbruchbelege](../tests/diagnose_022.py)

Gegenüber dem [letzten Lauf](SPRACHTEST-v0.2.2-A-Stand17.json) sind alle 1.099 Wertungen samt Fehlergrund identisch. Richtig waren 319 von 342 deutschen Einzelanfragen, 66 von 71 englischen, alle 126 Sicherheitsfälle und 540 von 560 Dialogschritten. Die streng getrennte Auswertung meldet weiterhin fünf fehlgeschlagene und sieben bestandene Testgruppen. Das Freigabeergebnis bleibt rot.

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
