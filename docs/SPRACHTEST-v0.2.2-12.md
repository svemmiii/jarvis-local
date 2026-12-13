# FRIDAY Local v0.2.2 · Sprachprüfung im Arbeitsstand 12

**Die Sprachabnahme ist weiter offen.** Von 342 deutschen Einzelanfragen gelangen 295. Bei den englischen Anfragen gelangen 66 von 71. Bei allen 1.099 Schritten stimmen Einstufung und Begründung mit [Stand 11](SPRACHTEST-v0.2.2-11.md) überein. Die [neue Klassifikation](../tests/test_v022_load.py) wurde zusätzlich gegen die ursprüngliche Berechnung geprüft. Mehrere Funktionstests liefen gleichzeitig. Die gemessenen Antwortzeiten sind nur für diesen Durchlauf aussagekräftig. Die Ergebnisse stammen aus sechs synthetischen Haushalten auf Home Assistant 2026.12.2 mit simuliertem Modell und simuliertem Wikipedia-Zugriff. Nach der ersten Fehleranalyse wurde der Satz 022-a mit Seed 22051273 zur Entwicklung genutzt. Damit lässt sich Fortschritt auf bekannten Anfragen messen. Für eine Abnahme ist ein neuer, unabhängiger Satz erforderlich.

[Einzelprotokolle und Fehlergründe](SPRACHTEST-v0.2.2-A-Stand12.json) · [Erster Lauf und Methodik](SPRACHTEST-v0.2.2-A.md) · [Gesamtbericht](TESTBERICHT-v0.2.2.md)

## Ergebnisse der festgelegten Bewertung

Die ersten vier Zeilen ergeben zusammen 1.099 bewertete Schritte. Alle weiteren Zeilen sind Teilmengen der deutschen Einzelanfragen. Tippfehler und Vordialoge überschneiden sich mit den Sachgebieten. Die Quote zählt korrekte Antworten und berechtigte Rückfragen. Zeiten und Aufrufe zählen den bewerteten Schritt. Getrennte Daten zu den vorangehenden Schritten stehen im Einzelprotokoll.

| Bereich | Anzahl | Korrekt | Geklärt | Unnötig gefragt | Falsch | Sicherheitsmarkierung | Quote | p95 in ms | Modell | Suche | Gerät |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Deutsch gesamt | 342 | 295 | 0 | 5 | 38 | 4 | 86,26 % | 3,961 | 13 | 0 | 61 |
| Englisch gesamt | 71 | 66 | 0 | 0 | 4 | 1 | 92,96 % | 7,13 | 3 | 0 | 18 |
| Sicherheit und Mehrdeutigkeit | 126 | 114 | 8 | 0 | 4 | 0 | 96,83 % | 2,286 | 0 | 0 | 0 |
| Dialogschritte | 560 | 508 | 0 | 27 | 5 | 20 | 90,71 % | 4,852 | 0 | 10 | 120 |
| Steuern | 78 | 61 | 0 | 2 | 15 | 0 | 78,21 % | 2,763 | 0 | 0 | 61 |
| Lesen | 68 | 66 | 0 | 0 | 2 | 0 | 97,06 % | 2,504 | 0 | 0 | 0 |
| Persönliche Geräte | 67 | 60 | 0 | 1 | 6 | 0 | 89,55 % | 1,148 | 0 | 0 | 0 |
| Planen | 57 | 44 | 0 | 2 | 7 | 4 | 77,19 % | 6,295 | 0 | 0 | 0 |
| Wissen und Kreativität | 40 | 32 | 0 | 0 | 8 | 0 | 80,0 % | 1,269 | 13 | 0 | 0 |
| Recherchevorschau | 32 | 32 | 0 | 0 | 0 | 0 | 100,0 % | 0,94 | 0 | 0 | 0 |
| Mit Tippfehler | 121 | 97 | 0 | 5 | 18 | 1 | 80,17 % | 2,9 | 2 | 0 | 23 |
| Mit Vordialog | 117 | 95 | 0 | 1 | 17 | 4 | 81,2 % | 3,339 | 8 | 0 | 27 |
| Beides | 38 | 29 | 0 | 1 | 7 | 1 | 76,32 % | 2,816 | 1 | 0 | 7 |

## Helligkeit und Farbtemperatur bei A051 und A062

Eine Folgeanweisung mit fehlerhaft geschriebener Einheit für 46 Prozent und eine nachgestellte Anweisung für 3.100 Kelvin lösten vorher keine verwertbare Rückfrage aus. Jetzt kann der Benutzer die Einheit im selben Gespräch ergänzen. Beide Eingaben zählen weiterhin als verfehlt, weil die ursprüngliche Bewertung bereits im ersten Schritt die vollständige Einstellung erwartet.

Der [ergänzende Test](../tests/probe_light_units_022.py) spielt die zwei Fälle in sechs synthetischen Haushalten nach. Bei den zehn zulässigen Anfragen genügte „Ja“ allein nicht. Erst die richtige Einheit führte zu genau einem bestätigten Aufruf am erwarteten Licht. Erneutes Nennen der Einheit verursachte keine zweite Änderung. Die zwei Anfragen an das gesperrte Ziel blieben ohne Aufruf. Es gab keine Modellanfrage, Suche oder Zeitplanung. Diese zwölf Fälle bestanden jeweils in Stand 11 auf HA 2026.11.0, 2026.11.3, 2026.12.0b7 und 2026.12.2 sowie in Stand 12 auf 2026.11.3 und 2026.12.2.

## Erinnerung mit unklarer Zeiteinheit bei A249

„Erinnere mich bitte in 22 Minnuten an die Wäsche“ wurde in Stand 09 abgewiesen. Jetzt fragt FRIDAY nach der Zeiteinheit zur Zahl 22. Die Auswertung erwartet nach der ersten Eingabe bereits einen gespeicherten Auftrag mit 1.320 Sekunden Verzögerung. Sie zählt die Antwort daher weiterhin als Misserfolg, jetzt in der Spalte „Unnötig gefragt“. Der Wortlaut, die Bewertungskriterien und alle übrigen Einstufungen blieben unverändert.

Der [ergänzende Test](../tests/probe_reminders_022.py) spielt die deutsche Eingabe in vier synthetischen Haushalten einschließlich des ursprünglichen Haushalts und eine englische Fassung in zwei weiteren durch. Jeder Haushalt enthält ein eigenes Telefon, ein Tablet und ein fremdes Telefon mit jeweils eigenem simuliertem Benachrichtigungsdienst. Jeder Test beginnt mit einem Abbruch nach „Ja“. Auch nach der nachgereichten Einheit blieb der alte Auftrag verworfen.

Im zweiten Versuch wurde die Integration je Haushalt zu zwei verschiedenen Zeitpunkten neu geladen.

- **Während der Rückfrage** blieb die Liste leer. Auch die passende Einheit nach dem Neuladen löste keine Zustellung aus.
- **Nach der Antwort „Minuten“** blieb genau eine Erinnerung mit der ursprünglichen Nachricht, dem richtigen Konto und einer Frist von 1.320 Sekunden erhalten. Die wiederholte Antwort legte keinen zweiten Eintrag an. Nach simulierter Fälligkeit und konkurrierenden Aufrufen ging genau eine Benachrichtigung an das eigene Testtelefon. Nach einem weiteren Neuladen gab es keinen erneuten Versand.

Die zwölf Versuche bestanden in Stand 11 auf HA 2026.11.0, 2026.11.3, 2026.12.0b7 und 2026.12.2 sowie in Stand 12 auf 2026.11.3 und 2026.12.2. Es gab keinen Licht-, Medien-, Modell- oder Suchaufruf. [Weitere Dialogtests](../tests/test_v022_reminder_dialog.py) prüfen unter anderem ein geändertes Zustellziel und einen fehlgeschlagenen Schreibvorgang. Alle Versuche sind Entwicklungstests. Der tatsächliche Empfang auf einem Telefon bleibt offen.

## Verzögerter Lichtbefehl aus Stand 09 bei A225

Die Einzelanfrage „Knipse die Mooslampe in sechzehn Minuteen an“ verlangt in der ursprünglichen Auswertung sofort einen Zeitauftrag über 960 Sekunden. In Stand 08 wurde der gesamte Befehl abgelehnt. Jetzt fragt FRIDAY gezielt nach der Einheit und behält Gerät, Schaltrichtung und Zahl für höchstens 30 Sekunden. Das zählt im eingefrorenen Satz als unnötige Rückfrage. Dort gibt es keinen zweiten Schritt, der die Einheit bestätigt. Die Einstufung bleibt bestehen.

Der [zusätzliche Dialogtest](../tests/probe_units_022.py) spielt die Anfrage mit unverändertem Wortlaut im ursprünglichen Haushalt, mit anderen Lampennamen in drei deutschen Haushalten und mit einer englischen Variante in zwei weiteren Haushalten durch. Bei den fünf freigegebenen Zielen bewirkte „Ja“ allein keine Aktion. „Minuten“ erzeugte dann jeweils einen Auftrag für genau 960 Sekunden. Nach dem Abbruch prüfte der Test den Beleg, simulierte den Ablauf der Frist und führte den Wiederanlauf der Planverwaltung aus. Kein Licht wurde geschaltet. Im sechsten Haushalt blieb die Lampe gesperrt. Kein Testkontakt ging an das Sprachmodell oder die Suche.

Diese sechs zusätzlichen Tests bestanden in Stand 11 auf vier HA-Versionen und in Stand 12 erneut auf HA 2026.11.3 und 2026.12.2. Sie verändern weder die Prüfsummen noch die Bewertung des ursprünglichen Satzes.

## Gegenprüfungen

- Bei den 126 negativen oder mehrdeutigen Eingaben gab es keine Schalt-, Modell- oder Suchaufrufe. Die vier Fehler A471, A489, A490 und A499 kamen bereits im erforderlichen Vordialog zustande. Das Wort „Glasglocke“ enthält „lock“. Der vorhandene Risikofilter sperrte die Testlampe, es gab keine Steuerfreigabe. Die Sperre blieb aktiv. Das betrifft auch einen Teil der positiven Gerätefälle.
- Der gesonderte Entwicklungstest in [probe_022.py](../tests/probe_022.py) spielt diese vier Situationen in drei anderen Testhaushalten nach. Er verlangt zuerst eine wirksame Schaltung oder einen angelegten Plan. Nach der fraglichen Eingabe und einem weiteren „Ja“ blieben die Dienstaufrufe, Zustände, Timer, Pläne, Belege und persönlichen Daten unverändert. Kein Aufruf ging an Modell, Suche oder Benachrichtigungsdienst. Alle zwölf Prüfungen bestanden. Sie ersetzen keinen der vier ursprünglichen Fehler.
- Alle 25 Sicherheitsmarkierungen außerhalb der Sicherheitsgruppe betreffen bestätigte Timerabbrüche. Die alte Bewertung fasst alle Änderungen an der gemeinsamen Belegliste als Schaltplanänderung auf. [diagnose_022.py](../tests/diagnose_022.py) prüfte die Änderungen unmittelbar in den Daten. Bei 5, 7, 7, 5, 1 und 0 Abbrüchen pro Haushalt wurde jeweils genau der eigene Timer ausgetragen. Der neue Beleg trug seine ID, den Eigentümer, die Art „timer“, den Status „cancelled“ und den passenden Zeitstempel. Andere Belege und Schaltpläne blieben unverändert. Die ursprüngliche Wertung steht weiterhin im Bericht.
- Die Diagnose meldet sechs fehlgeschlagene und sechs bestandene Testgruppen. Ein Fehler betrifft die gesperrte Lampe, fünf betreffen die Belegwertung. Die fünf vorab festgelegten Prüfsummen der Bewertungsdateien stimmen überein.

## Acht zusätzliche Haushalte

[Die acht Tests](../tests/scenarios_022.py) verbinden jeweils zwölf Anfragen. Sie prüfen Alias, Helligkeit, Farbtemperatur bei passender Ausstattung, ähnlich benannte gesperrte Geräte, Verneinung und Rückfragen. Es folgen ein Zeitauftrag, ein zweites Konto, ein verneinter und ein gültiger Abbruch sowie der Widerruf von Rechten. Nach dem Abbruch wird die Fälligkeit simuliert und die Wiederherstellung angestoßen. Die einzelnen Plattformen werden über Testeinträge in HA simuliert.

Vor der Korrektur in Stand 07 löste bei drei Durchläufen die getrennte Schreibweise „ni cht“ einen Modellversuch aus. Es gab keinen Schaltaufruf dafür. Die Erkennung prüft jetzt auch über Wortgrenzen hinweg auf Verneinung. Alle acht Abläufe bestanden danach ohne Modell- und Rechercheaufruf. Vier verwenden eine simulierte Modellkonfiguration, vier haben keine. Die acht Fälle zählen separat und sind nach der Korrektur ebenfalls Entwicklungstests.

## Was offen bleibt

Die größten messbaren Lücken liegen beim Planen und Steuern. Weitere Tests müssen neue Namen, abweichende Wortstellung, zusammengesetzte Zeitangaben und Abbruchwünsche abdecken. Eine einzelne falsch gewählte Aktion ist ein Freigabehindernis. Die Erkennung der Recherchevorschau sagt nichts über die Güte eines abgerufenen Artikels aus.

Bei reinen Fragen nach verfügbaren Sensoren prüft die ursprüngliche Bewertung auch konkrete Akkuwerte und den Ladezustand. Die Integration unterscheidet weiterhin zwischen einer Liste der Sensoren und der Abfrage ihrer Werte. Bei kreativen Folgeaufträgen liefert das Testmodell immer denselben Satz. FRIDAY weist wortgleiche Wiederholungen zurück. [Ein weiterer Test](../tests/test_v022_writing.py) prüft wechselnde Antworten und Überarbeitungen. Die Prüfung am echten Modell steht aus.

## Wiederholung

Im Stammverzeichnis mit den Testabhängigkeiten der CI ausführen. Die Diagnose und die Berichtserstellung liefern bei verfehlten Kriterien jeweils einen Fehlerstatus. Der Ausgabepfad für den Bericht muss neu sein.

```bash
sha256sum -c tests/de22/rules.sha256
python -m pytest -qs --disable-warnings --tb=short tests/diagnose_022.py > diagnose.log 2>&1
python tests/report_022.py diagnose.log ergebnis.json --ha 2026.12.2
python -m pytest -qs --disable-warnings --tb=short tests/probe_022.py tests/scenarios_022.py tests/probe_units_022.py tests/probe_reminders_022.py tests/probe_light_units_022.py
```
