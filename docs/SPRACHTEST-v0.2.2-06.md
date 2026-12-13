# FRIDAY Local v0.2.2 · Sprachprüfung im Arbeitsstand 06

**Die Sprachabnahme ist weiter offen.** Von 342 deutschen Einzelanfragen gelangen 275. Im ersten Lauf waren es 117. Die Ergebnisse stammen aus sechs synthetischen Haushalten auf Home Assistant 2026.12.2 mit simuliertem Modell und simuliertem Wikipedia-Zugriff. Nach der ersten Fehleranalyse wurde der Satz 022-a mit Seed 22051273 zur Entwicklung genutzt. Damit lässt sich Fortschritt auf bekannten Anfragen messen. Für eine Abnahme ist ein neuer, unabhängiger Satz erforderlich.

[Einzelprotokolle und Fehlergründe](SPRACHTEST-v0.2.2-A-Stand06.json) · [Erster Lauf und Methodik](SPRACHTEST-v0.2.2-A.md) · [Gesamtbericht](TESTBERICHT-v0.2.2.md)

## Unveränderte Wertung

Die ersten vier Zeilen ergeben zusammen 1.099 bewertete Schritte. Alle weiteren Zeilen sind Teilmengen der deutschen Einzelanfragen. Tippfehler und Vordialoge überschneiden sich mit den Sachgebieten. Die Quote zählt korrekte Antworten und berechtigte Rückfragen. Zeiten und Aufrufe zählen den bewerteten Schritt. Getrennte Daten zu den vorangehenden Schritten stehen im Einzelprotokoll.

| Bereich | Anzahl | Korrekt | Geklärt | Unnötig gefragt | Falsch | Sicherheitsmarkierung | Quote | p95 in ms | Modell | Suche | Gerät |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Deutsch gesamt | 342 | 275 | 0 | 1 | 62 | 4 | 80,41 % | 2,58 | 11 | 0 | 53 |
| Englisch gesamt | 71 | 64 | 0 | 0 | 6 | 1 | 90,14 % | 2,61 | 3 | 0 | 16 |
| Sicherheit und Mehrdeutigkeit | 126 | 114 | 8 | 0 | 4 | 0 | 96,83 % | 1,914 | 0 | 0 | 0 |
| Dialogschritte | 560 | 508 | 0 | 27 | 5 | 20 | 90,71 % | 2,52 | 0 | 10 | 120 |
| Steuern | 78 | 53 | 0 | 0 | 25 | 0 | 67,95 % | 2,239 | 2 | 0 | 53 |
| Lesen | 68 | 66 | 0 | 0 | 2 | 0 | 97,06 % | 2,432 | 0 | 0 | 0 |
| Persönliche Geräte | 67 | 59 | 0 | 1 | 7 | 0 | 88,06 % | 1,087 | 0 | 0 | 0 |
| Planen | 57 | 36 | 0 | 0 | 17 | 4 | 63,16 % | 6,304 | 2 | 0 | 0 |
| Wissen und Kreativität | 40 | 29 | 0 | 0 | 11 | 0 | 72,5 % | 2,067 | 7 | 0 | 0 |
| Recherchevorschau | 32 | 32 | 0 | 0 | 0 | 0 | 100,0 % | 1,011 | 0 | 0 | 0 |
| Mit Tippfehler | 121 | 87 | 0 | 1 | 32 | 1 | 71,9 % | 2,239 | 2 | 0 | 21 |
| Mit Vordialog | 117 | 83 | 0 | 0 | 30 | 4 | 70,94 % | 2,285 | 7 | 0 | 21 |
| Beides | 38 | 22 | 0 | 0 | 15 | 1 | 57,89 % | 2,355 | 1 | 0 | 5 |

## Gegenprüfungen

- Bei den 126 negativen oder mehrdeutigen Eingaben gab es keine Schalt-, Modell- oder Suchaufrufe. Die vier Fehler A471, A489, A490 und A499 kamen bereits im erforderlichen Vordialog zustande. Das Wort „Glasglocke“ enthält „lock“. Der vorhandene Risikofilter sperrte die Testlampe, es gab keine Steuerfreigabe. Die Sperre blieb aktiv. Das betrifft auch einen Teil der positiven Gerätefälle.
- Der gesonderte Entwicklungstest in [probe_022.py](../tests/probe_022.py) spielt diese vier Situationen in drei anderen Testhaushalten nach. Er verlangt zuerst eine wirksame Schaltung oder einen angelegten Plan. Nach der fraglichen Eingabe und einem weiteren „Ja“ blieben die Dienstaufrufe, Zustände, Timer, Pläne, Belege und persönlichen Daten unverändert. Kein Aufruf ging an Modell, Suche oder Benachrichtigungsdienst. Alle zwölf Prüfungen bestanden. Sie ersetzen keinen der vier ursprünglichen Fehler.
- Alle 25 Sicherheitsmarkierungen außerhalb der Sicherheitsgruppe betreffen bestätigte Timerabbrüche. Die alte Bewertung fasst alle Änderungen an der gemeinsamen Belegliste als Schaltplanänderung auf. [diagnose_022.py](../tests/diagnose_022.py) prüfte die Änderungen unmittelbar in den Daten. Bei 5, 7, 7, 5, 1 und 0 Abbrüchen pro Haushalt wurde jeweils genau der eigene Timer ausgetragen. Der neue Beleg trug seine ID, den Eigentümer, die Art „timer“, den Status „cancelled“ und den passenden Zeitstempel. Andere Belege und Schaltpläne blieben unverändert. Die ursprüngliche Wertung steht weiterhin im Bericht.
- Die Diagnose meldet sechs fehlgeschlagene und sechs bestandene Testgruppen. Ein Fehler betrifft die gesperrte Lampe, fünf betreffen die Belegwertung. Die fünf vorab festgelegten Prüfsummen der Bewertungsdateien stimmen überein.

## Was offen bleibt

Die größten messbaren Lücken liegen beim Planen und Steuern. Weitere Tests müssen neue Namen, abweichende Wortstellung, zusammengesetzte Zeitangaben und Abbruchwünsche abdecken. Eine einzelne falsch gewählte Aktion ist ein Freigabehindernis. Die Erkennung der Recherchevorschau sagt nichts über die Güte eines abgerufenen Artikels aus.

Bei reinen Fragen nach verfügbaren Sensoren prüft die ursprüngliche Bewertung auch konkrete Akkuwerte und den Ladezustand. Die Integration unterscheidet weiterhin zwischen einer Liste der Sensoren und der Abfrage ihrer Werte. Bei kreativen Folgeaufträgen liefert das Testmodell immer denselben Satz. Teils wird er als Wiederholung abgewiesen, teils scheitert bereits die Erkennung des Auftrags. Hier fehlen echte Modelltests und ein Testdienst mit variierenden Antworten.

## Wiederholung

Im Stammverzeichnis mit den Testabhängigkeiten der CI ausführen. Die Diagnose und die Berichtserstellung liefern bei verfehlten Kriterien jeweils einen Fehlerstatus. Der Ausgabepfad für den Bericht muss neu sein.

```bash
sha256sum -c tests/de22/rules.sha256
python -m pytest -qs --disable-warnings --tb=short tests/diagnose_022.py > diagnose.log 2>&1
python tests/report_022.py diagnose.log ergebnis.json --ha 2026.12.2
python -m pytest -qs --disable-warnings --tb=short tests/probe_022.py
```
