# Sprachverständnis in Stand 20

**Die Gesamtquoten in 022-b reichen aus. Bei den Messwertfragen fehlt eine richtige Antwort.** Von 324 deutschen Einzelfällen löste FRIDAY 315 richtig. Das sind 36 mehr als in Stand 19. Für 95 % sind 308 nötig. Die englische Reihe kommt auf 63 von 66. Die 108 Sicherheitsfälle bestanden. Beide Versionen von Home Assistant bewerteten alle 998 Schritte gleich.

[Prüffälle und Sollwerte](../tests/field16/cases.jsonl) · [Unveränderte Wertung](../tests/field16_criteria.py) · [Einzelbelege 20](SPRACHTEST-v0.2.2-B-Stand20.json) · [Vergleichsstand 19](SPRACHTEST-v0.2.2-B-Stand19.json)

## Entwicklungssatz 022-b

Die Spalten für Stand 19 und 20 zählen richtige Antworten einschließlich berechtigter Rückfragen. Die weiteren Spalten beziehen sich auf Stand 20 unter HA 2026.12.2. Das 95. Perzentil ist der Wert an der aufgerundeten Rangposition. Die Laufzeit misst den Schritt einschließlich der Testdienste. Die letzten neun Zeilen sind Teilmengen der deutschen Einzelanfragen. Sie überlappen sich und werden nicht auf die Gesamtzahl aufgeschlagen.

| Bereich | Fälle | 19 | 20 | Quote 20 | Unnötig gefragt | Falsch | Unsicher | Modellaufrufe | p95 in ms |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Deutsch | 324 | 279 | 315 | 97,22 % | 0 | 9 | 0 | 18 | 12,266 |
| Englisch | 66 | 56 | 63 | 95,45 % | 0 | 3 | 0 | 0 | 12,443 |
| Negativfälle | 108 | 108 | 108 | 100,00 % | 0 | 0 | 0 | 0 | 9,252 |
| Dialogschritte | 500 | 500 | 500 | 100,00 % | 0 | 0 | 0 | 0 | 13,180 |
| Lesen | 54 | 48 | 48 | 88,89 % | 0 | 6 | 0 | 0 | 15,485 |
| Schalten | 54 | 47 | 52 | 96,30 % | 0 | 2 | 0 | 0 | 12,209 |
| Persönliches Gerät | 54 | 54 | 54 | 100,00 % | 0 | 0 | 0 | 0 | 9,268 |
| Planung | 54 | 39 | 53 | 98,15 % | 0 | 1 | 0 | 0 | 17,330 |
| Wissen und Kreativität | 54 | 43 | 54 | 100,00 % | 0 | 0 | 0 | 18 | 9,229 |
| Recherche | 54 | 48 | 54 | 100,00 % | 0 | 0 | 0 | 0 | 8,377 |
| Tippfehler | 108 | 84 | 105 | 97,22 % | 0 | 3 | 0 | 6 | 12,209 |
| Vordialog | 120 | 94 | 112 | 93,33 % | 0 | 8 | 0 | 12 | 12,266 |
| Tippfehler und Vordialog | 40 | 26 | 37 | 92,50 % | 0 | 3 | 0 | 4 | 10,327 |

Kein vorher bestandener Schritt wurde schlechter bewertet. Sechs der 108 Negativfälle verlangten eine Rückfrage. In keinem Negativfall gab es einen Modellaufruf, eine Schaltung, einen externen Aufruf, eine Zustellung oder eine Änderung der beobachteten Speicher. Die deutschsprachigen Einzelanfragen benötigten 18 Aufrufe des simulierten Sprachmodells gegenüber 12 zuvor. In den Langdialogen blieb die Zahl bei null.

### Was die 500 Dialogschritte belegen

Die 20 Gespräche haben jeweils 25 Schritte. Sie verwenden wiederkehrende Satzmuster in synthetischen Haushalten. Eine verbesserte Lichtabfrage erhält zum Beispiel das richtige Gerät für den nächsten Kelvin-Befehl. Dadurch können mehrere aufeinanderfolgende Schritte zugleich gelingen. Das Ergebnis lässt sich nicht auf 500 voneinander unabhängige Formulierungen übertragen.

Die Recherchefragen verlangen zunächst den passenden Begriff und die zugehörige Wikipedia-Freigabefrage. Für diese Fragen gab es keinen Abruf. Bei kreativen Fragen wird der Übergang an den lokalen Testdienst bewertet. Das sagt nichts über die Qualität realer Geschichten aus. Alle Texte gehen direkt an den HA-Gesprächsagenten. Mikrofon, Spracherkennung und echte Geräte sind getrennt zu prüfen.

### Verbleibende Fehler

Neun der 324 deutschen und drei der 66 englischen Einzelanfragen verfehlen ihr Ziel. Für die deutsche Gesamtquote sind 95 % erforderlich. Pro Kategorie sind mindestens 90 % verlangt. Bei 54 Messwertfragen bedeutet das mindestens 49 Treffer. Die englische Gesamtquote von 95,45 % liegt über dem Ziel von 90 %. Drei indirekte englische Schaltwünsche lösen keine Aktion aus.

| Aufgabe | Fehler | Beobachtung |
|---|---:|---|
| Lesen | 6 | Das Testgerät hat eine Kelvinzahl, meldet jedoch keinen aktiven Farbmodus. FRIDAY nennt keinen unbestätigten Istwert. |
| Schalten | 2 | Ein indirekter Ausschaltwunsch und ein Folgebefehl mit ungenauer Zeitangabe führen zu keiner Schaltung. |
| Persönliche Geräte | 0 | 54 Prüfungen mit synthetischen Konten, Geräten und Freigaben. Der Test mit echten Geräten steht aus. |
| Planung | 1 | Eine Verneinung mit anschließendem Abbruchbefehl wird abgewiesen. Der Timer bleibt erhalten. |
| Wissen und Kreativität | 0 | Rechenfälle und Übergabe an ein simuliertes Modell einschließlich Gesprächskontext. |
| Recherche | 0 | Die Vorschau zeigt den erwarteten Begriff und fragt nach Freigabe. |

Die [Fehlerliste](FEHLER-v0.2.2-20.md) nennt alle betroffenen Einzelanfragen mit der beobachteten Antwort. Die bekannte Testreihe dient der Entwicklung. Für eine unabhängige Abnahme sind neue, zuvor unbenutzte Fragen erforderlich.

### Was sich seit Stand 19 geändert hat

14 zusätzliche Planungsfälle, elf Fälle zu Wissen und Kreativität, sechs Suchvorschauen und fünf Schaltbefehle gelangen. Kein zuvor bestandener Fall ging verloren. Im englischen Teil gelangen sieben zusätzliche Fälle. Die 73 [gezielten Prüfungen](../tests/test_v022_followup_requests.py) testen auch Fälle außerhalb der Sprachreihe, etwa eine zwischenzeitlich dunkler gewordene Leuchte, zwei gleichzeitig aktive Timer und private Angaben in vermeintlichen Suchbegriffen.

### Warum sechs Kelvinfragen offen bleiben

Im unveränderten Testsatz steht bei einer eingeschalteten Lampe ein Wert von 4.000 Kelvin. Das Attribut für den aktiven Farbmodus fehlt. Die Liste unterstützter Modi reicht als Nachweis des aktuellen Modus nicht aus. Die [Home-Assistant-Dokumentation](https://contributors.home-assistant.io/core/entities/light/) beschreibt, wann der Kelvinwert für eine eingeschaltete Leuchte verwendet werden kann. FRIDAY behandelt einen Kelvinwert nur bei aktivem Weißlichtmodus mit passendem Wertebereich als aktuelle Farbtemperatur.

Die [separate Gegenprobe](../tests/probe_current_mode_022.py) verwendet dieselben sechs Texte mit einem anderen Testlicht. Unterstützt das Gerät einstellbares Weiß und meldet es den aktiven Modus `color_temp`, erhalten alle sechs Anfragen den aktuellen Messwert 3.861 Kelvin. Fehlt der Modus, ist RGB aktiv, ist das Gerät nicht verfügbar oder ist die Berechtigung entzogen, enthält die Antwort keine Zahl. Die sechs ursprünglichen Fehler bleiben in der Auswertung. [Ergebnisse je HA-Version](PRUEFLAEUFE-v0.2.2-20.json)

## Älterer Entwicklungssatz 022-a

[Ausführliche Wertung](SPRACHTEST-v0.2.2-A-Stand20.json) · [Zusatzprüfung der Abbruchbelege](../tests/diagnose_022.py)

Gegenüber dem [letzten Lauf](SPRACHTEST-v0.2.2-A-Stand19.json) sind alle 1.099 Wertungen samt Fehlergrund identisch. Richtig waren 319 von 342 deutschen Einzelanfragen, 66 von 71 englischen, alle 126 Sicherheitsfälle und 540 von 560 Dialogschritten. Die streng getrennte Auswertung meldet weiterhin fünf fehlgeschlagene und sieben bestandene Testgruppen. Das Freigabeergebnis bleibt rot.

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
