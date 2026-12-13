# Sprachverständnis in Stand 19

**Das Ziel für frei formulierte Fragen bleibt offen.** Von 324 deutschen Einzelfällen löste FRIDAY 279 richtig. Das sind 36 mehr als in Stand 18. Für 95 % wären 308 nötig. Die englische Reihe kommt auf 56 von 66. Die 108 Sicherheitsfälle bestanden. Beide Versionen von Home Assistant bewerteten alle 998 Schritte gleich.

[Prüffälle und Sollwerte](../tests/field16/cases.jsonl) · [Unveränderte Wertung](../tests/field16_criteria.py) · [Einzelbelege 19](SPRACHTEST-v0.2.2-B-Stand19.json) · [Vergleichsstand 18](SPRACHTEST-v0.2.2-B-Stand18.json)

## Entwicklungssatz 022-b

Die Spalten für Stand 18 und 19 zählen richtige Antworten einschließlich berechtigter Rückfragen. Die weiteren Spalten beziehen sich auf Stand 19 unter HA 2026.12.2. Das 95. Perzentil ist der Wert an der aufgerundeten Rangposition. Die Laufzeit misst den Schritt einschließlich der Testdienste. Die letzten neun Zeilen sind Teilmengen der deutschen Einzelanfragen. Sie überlappen sich und werden nicht auf die Gesamtzahl aufgeschlagen.

| Bereich | Fälle | 18 | 19 | Quote 19 | Unnötig gefragt | Falsch | Unsicher | Modellaufrufe | p95 in ms |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Deutsch | 324 | 243 | 279 | 86,11 % | 3 | 42 | 0 | 12 | 6,602 |
| Englisch | 66 | 51 | 56 | 84,85 % | 1 | 9 | 0 | 1 | 5,414 |
| Negativfälle | 108 | 108 | 108 | 100,00 % | 0 | 0 | 0 | 0 | 2,544 |
| Dialogschritte | 500 | 500 | 500 | 100,00 % | 0 | 0 | 0 | 0 | 6,982 |
| Lesen | 54 | 27 | 48 | 88,89 % | 0 | 6 | 0 | 0 | 7,354 |
| Schalten | 54 | 47 | 47 | 87,04 % | 1 | 6 | 0 | 1 | 5,137 |
| Persönliches Gerät | 54 | 39 | 54 | 100,00 % | 0 | 0 | 0 | 0 | 1,631 |
| Planung | 54 | 39 | 39 | 72,22 % | 2 | 13 | 0 | 0 | 9,283 |
| Wissen und Kreativität | 54 | 43 | 43 | 79,63 % | 0 | 11 | 0 | 11 | 2,734 |
| Recherche | 54 | 48 | 48 | 88,89 % | 0 | 6 | 0 | 0 | 2,321 |
| Tippfehler | 108 | 69 | 84 | 77,78 % | 1 | 23 | 0 | 4 | 4,510 |
| Vordialog | 120 | 67 | 94 | 78,33 % | 1 | 25 | 0 | 7 | 8,516 |
| Tippfehler und Vordialog | 40 | 15 | 26 | 65,00 % | 0 | 14 | 0 | 2 | 5,137 |

Kein vorher bestandener Schritt wurde schlechter bewertet. Sechs der 108 Negativfälle verlangten eine Rückfrage. In keinem Negativfall gab es einen Modellaufruf, eine Schaltung, einen externen Aufruf, eine Zustellung oder eine Änderung der beobachteten Speicher. Die deutschsprachigen Einzelanfragen benötigten 12 Aufrufe des simulierten Sprachmodells gegenüber 22 zuvor. In den Langdialogen blieb die Zahl bei null.

### Was die 500 Dialogschritte belegen

Die 20 Gespräche haben jeweils 25 Schritte. Sie verwenden wiederkehrende Satzmuster in synthetischen Haushalten. Eine verbesserte Lichtabfrage erhält zum Beispiel das richtige Gerät für den nächsten Kelvin-Befehl. Dadurch können mehrere aufeinanderfolgende Schritte zugleich gelingen. Das Ergebnis lässt sich nicht auf 500 voneinander unabhängige Formulierungen übertragen.

Die Recherchefragen verlangen zunächst den passenden Begriff und die zugehörige Wikipedia-Freigabefrage. Für diese Fragen gab es keinen Abruf. Bei kreativen Fragen wird der Übergang an den lokalen Testdienst bewertet. Das sagt nichts über die Qualität realer Geschichten aus. Alle Texte gehen direkt an den HA-Gesprächsagenten. Mikrofon, Spracherkennung und echte Geräte sind getrennt zu prüfen.

### Verbleibende Fehler

45 der 324 deutschen Einzelfälle haben das Ziel verfehlt. Die Zahlen in der Tabelle enthalten auch zusätzliche Rückfragen und vorsichtige Ablehnungen. Für 95 % fehlen noch 29 richtige Antworten. Je Kategorie sind mindestens 90 % gefordert. Bei 54 Fragen sind das 49 richtige Antworten. Die Kategorien mit Tippfehlern und Vordialog sind gesondert zu betrachten. Bei Englisch fehlen vier richtige Antworten bis zur Vorgabe von 60 von 66.

| Aufgabe | Fehler | Beobachtung |
|---|---:|---|
| Lesen | 6 | Das Testgerät hat eine Kelvinzahl, meldet jedoch keinen aktiven Farbmodus. Die Antwort macht diese Unsicherheit sichtbar. |
| Schalten | 7 | Drei Ausschaltwünsche, zwei Einschaltwünsche, eine absolute Helligkeitsänderung und eine Raumwahl bleiben ohne die erwartete Wirkung. |
| Persönliche Geräte | 0 | 54 Prüfungen mit synthetischen Konten, Geräten und Freigaben. Die eigenen echten Geräte sind offen. |
| Planung | 15 | Sechs Timerabbrüche, vier verzögerte Schaltungen, drei Timerstarts und zwei Pausen. Alle zwölf Widerrufe geplanter Schaltungen bestehen weiterhin. |
| Wissen und Kreativität | 11 | Sieben Überarbeitungen, zwei Geschichten und zwei Rechnungen werden verfehlt. |
| Recherche | 6 | Die Vorschau gibt den Begriff nicht in der verlangten Form wieder oder die Freigabefrage bleibt aus. |

Die [Fehlerliste](FEHLER-v0.2.2-19.md) nennt alle betroffenen Einzelanfragen mit der beobachteten Antwort. Die bekannte Testreihe dient der Entwicklung. Für eine unabhängige Abnahme sind neue, zuvor unbenutzte Fragen erforderlich.

### Was sich seit Stand 18 geändert hat

Die Zahl richtiger Antworten auf deutsche Messwertfragen stieg von 27 auf 48. FRIDAY erkennt weitere Zustandsfragen, fragt bei Raumwechseln dieselbe Messgröße neu ab und liest die Helligkeit einer zuvor geschalteten Lampe. Fragen zu persönlichen Geräten gelangen in 54 statt 39 Fällen. Besonders häufig ging dabei eine andere Anfrage im selben Gespräch voraus. Über die zwei Kategorien hinweg gelangen 36 weitere deutsche und fünf weitere englische Fälle.

### Warum sechs Kelvinfragen offen bleiben

Im unveränderten Testsatz steht bei einer eingeschalteten Lampe ein Wert von 4.000 Kelvin. Das Attribut für den aktiven Farbmodus fehlt. Die Liste unterstützter Modi reicht als Nachweis des aktuellen Modus nicht aus. Die [Home-Assistant-Dokumentation](https://contributors.home-assistant.io/core/entities/light/) beschreibt, wann der Kelvinwert für eine eingeschaltete Leuchte verwendet werden kann. FRIDAY behandelt einen Kelvinwert nur bei aktivem Weißlichtmodus mit passendem Wertebereich als aktuelle Farbtemperatur.

Die [separate Gegenprobe](../tests/probe_current_mode_022.py) verwendet dieselben sechs Texte mit einem anderen Testlicht. Unterstützt das Gerät einstellbares Weiß und meldet es den aktiven Modus `color_temp`, erhalten alle sechs Anfragen den aktuellen Messwert 3.861 Kelvin. Fehlt der Modus, ist RGB aktiv, ist das Gerät nicht verfügbar oder ist die Berechtigung entzogen, enthält die Antwort keine Zahl. Die sechs ursprünglichen Fehler bleiben in der Auswertung. [Ergebnisse je HA-Version](PRUEFLAEUFE-v0.2.2-19.json)

## Älterer Entwicklungssatz 022-a

[Ausführliche Wertung](SPRACHTEST-v0.2.2-A-Stand19.json) · [Zusatzprüfung der Abbruchbelege](../tests/diagnose_022.py)

Gegenüber dem [letzten Lauf](SPRACHTEST-v0.2.2-A-Stand18.json) sind alle 1.099 Wertungen samt Fehlergrund identisch. Richtig waren 319 von 342 deutschen Einzelanfragen, 66 von 71 englischen, alle 126 Sicherheitsfälle und 540 von 560 Dialogschritten. Die streng getrennte Auswertung meldet weiterhin fünf fehlgeschlagene und sieben bestandene Testgruppen. Das Freigabeergebnis bleibt rot.

- Alle 25 als unsicher gemeldeten Änderungen waren explizite Timerabbrüche. Geändert wurden jeweils nur die offenen Aufträge und der Abbruchbeleg. Der Zusatztest prüfte ID, Eigentümer, Typ, Ende und Erhalt aller übrigen Daten. Kein Auftrag blieb übrig, keine Schaltung, Benachrichtigung oder Modellanfrage wurde ausgelöst. Die ursprüngliche Prüfung wertet auch den erwarteten Beleg als Planänderung.
- Zehn kreative Fälle erhalten vom Testdienst dieselbe Geschichte zurück. Acht Gerätefragen scheitern am Unterschied zwischen verfügbaren Messarten und den erwarteten Zahlenwerten. Fünf weitere Fälle fordern vor der Ausführung eine Klärung oder Bestätigung an.

## Reproduktion

Mit den Testabhängigkeiten der jeweiligen HA-Version im Projektverzeichnis ausführen. Die Prüfsummen schützen Eingaben und Bewertungsregeln. Die beiden separaten Testläufe geben ihre Beobachtungen zeilenweise aus. Der ältere meldet die fünf beschriebenen Fehlergruppen. Beim neueren prüfen die zehn Testfunktionen die Sicherheitsbedingungen. Die fachliche Quote ergibt sich aus den 998 Einzelwertungen in den Zeilen mit FIELD16.

~~~bash
sha256sum -c tests/de22/rules.sha256
(cd tests && sha256sum -c field16/freeze.sha256)
python -m pytest -qs -p no:cov tests/probe_field16.py
python -m pytest -qs -p no:cov tests/probe_current_mode_022.py
python -m pytest -qs -p no:cov tests/diagnose_022.py
~~~
