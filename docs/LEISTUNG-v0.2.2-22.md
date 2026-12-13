# Last und Reaktionszeiten in Stand 22

**6 von 6 regulären Durchläufen bestanden.** Die separate Dauerlast umfasst 424 Anfragen. Der Spitzenlasttest wies Anfragen ab. Die Integration begrenzt die Zahl offener Gespräche und speichert Kennungen bereits angenommener Anfragen. Alle Grenzwerte blieben unverändert.

[Messdaten und Quellprüfsummen](PRUEFLAEUFE-v0.2.2-22.json) · [Vorheriger Stand](LEISTUNG-v0.2.2-21.md) · [Wiederholung auf dem Pi 5](Pi-Vergleich-v0.2.2.md)

## Regulärer Vergleich

Alle Angaben in Millisekunden. Die Differenz ist das 95. Perzentil mit FRIDAY abzüglich desselben Perzentils ohne FRIDAY. Die beiden letzten Messspalten zeigen diese Differenz für den regelmäßigen Takt der Ereignisschleife und für den Empfänger von Zustandsänderungen. Ein negativer Wert entsteht, wenn die Referenz in diesem Lauf langsamer war. Er belegt keine Beschleunigung durch die Integration.

| Home Assistant | Lauf | Automation ohne | Automation mit | Differenz | Takt | Empfänger | Lauf bestanden |
|---|---:|---:|---:|---:|---:|---:|---|
| 2026.11.3 | 1 | 2,463 | 6,828 | 4,366 | 4,844 | 3,116 | ja |
| 2026.11.3 | 2 | 2,820 | 20,353 | 17,532 | 8,961 | 4,360 | ja |
| 2026.11.3 | 3 | 2,386 | 18,034 | 15,648 | 11,022 | 10,768 | ja |
| 2026.12.2 | 1 | 2,051 | 19,844 | 17,792 | 20,738 | 19,905 | ja |
| 2026.12.2 | 2 | 13,846 | 4,440 | -9,406 | -2,688 | -3,032 | ja |
| 2026.12.2 | 3 | 1,929 | 5,855 | 3,926 | 0,260 | 2,018 | ja |

Die höchste gemessene p95-Differenz für Automationen beträgt 17,792 ms. Der Grenzwert liegt bei 50 ms. Die größte Zunahme für den Takt der Ereignisschleife beträgt 20,738 ms. In Stand 21 bestanden fünf der sechs regulären Durchläufe. Die Streuung im Labor und die fehlende Vergleichsmessung auf dem Zielgerät erlauben keine verlässliche Ursachenzuordnung. Gemessen wurde unter Linux x86-64 mit Python 3.14.10 und synthetischen Testdiensten.


## CO₂-Abfrage bei großen Verzeichnissen

Die folgenden p95-Werte in Millisekunden stammen aus dem Test mit automatisch zugeordneten Sensoren. Bei zehn Messungen pro Größe entspricht p95 nach der festgelegten Auswertung dem längsten Einzelwert. Die Vorgabe liegt unter 250 ms.

| Home Assistant | Lauf | 1.000 Ziele | 3.000 Ziele | 8.000 Ziele | 10.000 Ziele |
|---|---:|---:|---:|---:|---:|
| 2026.11.3 | 1 | 3,01 | 2,50 | 2,51 | 2,40 |
| 2026.11.3 | 2 | 3,28 | 1,83 | 1,92 | 1,85 |
| 2026.11.3 | 3 | 3,02 | 1,89 | 2,21 | 1,92 |
| 2026.12.2 | 1 | 4,31 | 3,04 | 1,87 | 2,39 |
| 2026.12.2 | 2 | 3,32 | 1,77 | 1,91 | 1,92 |
| 2026.12.2 | 3 | 3,26 | 1,80 | 2,66 | 1,88 |

Zusätzliche Einzelversuche mit Zeitmessung und Beobachtung der Speicherbereinigung unter HA 2026.12.2 zeigen jeweils die langsamste der zehn Antworten bei 10.000 Zielen. Die letzte Spalte bezieht sich auf den vollständigen zugehörigen Test.

| Lauf | Dauer in ms | CPU-Zeit in ms | Größte Lücke in ms | Speicherbereinigung in ms | Bestanden |
|---|---:|---:|---:|---:|---|
| 1 | 1,999 | 2,054 | 2,038 | 0,000 | ja |
| 2 | 2,273 | 2,250 | 2,311 | 0,000 | ja |
| 3 | 5,892 | 5,932 | 5,919 | 0,000 | ja |

## Lokale Anfragen

Höchster p50 und p95 einer Einzelkategorie über drei Wiederholungen mit 1.000 Zielen. Die letzten drei Spalten zeigen den jeweils größten lokalen p95, während ein simulierter Anbieter kalt startet, ausgelastet oder offline ist. Das Ziel bleibt unter 250 ms. Die Werte sagen nichts über die Antwortzeit des echten Sprachmodells aus.

| Home Assistant | Diagnose | p50 | p95 | Kalt | Ausgelastet | Offline |
|---|---|---:|---:|---:|---:|---:|
| 2026.11.3 | aus | 1,345 | 2,391 | 15,928 | 2,191 | 3,140 |
| 2026.11.3 | an | 1,619 | 11,644 | 16,312 | 2,922 | 3,539 |
| 2026.12.2 | aus | 1,407 | 3,268 | 21,334 | 3,229 | 1,740 |
| 2026.12.2 | an | 1,359 | 1,826 | 15,757 | 2,262 | 2,372 |

## Dauerlast und Spitzenlast auf HA 2026.12.2

In beiden Versuchen liefen vier Phasen in der Reihenfolge Referenz, FRIDAY, FRIDAY, Referenz. Die beiden Referenzphasen und die beiden aktiven Phasen liefern jeweils 2.400 Messungen der Automation. Die Langversuche überschnitten sich teilweise mit den Funktionstests auf demselben Testrechner. Sie waren auf zwei Kerne beschränkt. Die regulären Messreihen liefen anschließend nacheinander ohne parallelen Hauptlauf. Zu Beginn lief auf einem anderen Kern noch der Vergleich der direkten Textaufrufe. Die Messwerte stammen aus dieser Testumgebung.

| Last | Anfragen | Angenommen | Abgewiesen | p95 ohne | p95 mit | Differenz | Maximum ohne | Maximum mit |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Dauerlast | 424 | 424 | 0 | 3,770 | 4,692 | 0,922 | 277,218 | 125,748 |
| Spitzenlast | 2600 | 512 | 2088 | 29,797 | 126,100 | 96,303 | 263,545 | 825,428 |

Von 2.600 Anfragen unter Spitzenlast erhielten 1519 Lichtanfragen und 569 Modellanfragen eine Überlastantwort. Beim ersten abgewiesenen Modellaufruf waren 32 Gesprächsplätze und 135 Kennungen belegt. Bei der ersten abgewiesenen Lichtanfrage waren es 32 Plätze und 512 Kennungen. Beim ersten abgewiesenen Lichtbefehl in der zweiten aktiven Phase waren bereits 512 Kennungen gespeichert. Der [Schutz gegen Wiederholung](../custom_components/friday_local/context.py) hält angenommene Kennungen 120 Sekunden vor. Ist der Speicher dafür voll, werden neue Anfragen abgewiesen. Das ist eine Grenze der Integration. Der Versuch verlangt null Ablehnungen. Die gemessenen Antwortzeiten sind nur zusammen mit der Zahl der Ablehnungen aussagekräftig.

Der reguläre Test bewertet die p95-Differenz. Einzelne Ausschläge der absoluten Laufzeit können darüber liegen. In den aktiven Spitzenphasen gab es 222 Messungen der Automation über 50 ms. Messungen zu Speicher, CPU, echten Gerätebestätigungen, Modellstart und Zustellung auf dem Pi sowie der 72-Stunden-Lauf stehen weiter aus.


## Kapazitätsgrenze und Antwortzeit

Der Versuch erzeugt 600 neue Anfragen an das simulierte Modell und 2.000 Lichtabfragen in einem fortlaufenden Gespräch. Zusammen bilden sie zwei aktive Abschnitte von je 30 Sekunden. In der Zwischenzeit läuft keine Kennung aus dem 120-Sekunden-Fenster ab. Für 2.600 verschiedene Anfragen stehen 512 Plätze zur Verfügung. Selbst eine sofortige Antwort auf jede angenommene Anfrage würde die übrigen 2.088 Plätze nicht schaffen.

Bei der ersten Ablehnung einer neuen Modellanfrage sind alle 32 Gesprächsplätze belegt. Bei der ersten abgewiesenen Lichtabfrage sind alle 512 Plätze im Wiederholungsschutz belegt. Dieser Speicher wird auch für bereits beantwortete Anfragen benötigt. Der zusätzliche Spitzenversuch erwartet null Ablehnungen. Diese Bedingung stammt aus dem [Versuchsaufbau](../tests/probe_p07_022.py). P07 misst unter anderem den zusätzlichen Zeitverzug und den Verlust von Testereignissen. Die folgenden Werte trennen diese Anforderung von der Reaktionszeit der übrigen HA-Automationen.

| Versuch | Angenommen | Abgewiesen | p95 ohne in ms | p95 mit in ms | Differenz in ms | Einzelwerte über 50 ms mit FRIDAY | Längste zeitgleiche Speicherbereinigung in ms |
|---|---:|---:|---:|---:|---:|---:|---:|
| Stand 21 | 512 | 2088 | 9,242 | 107,679 | 98,437 | 192 | 725,103 |
| Vorprüfung 22 | 512 | 2088 | 3,604 | 3,368 | -0,236 | 7 | 55,060 |
| Stand 22 mit parallelen Tests | 512 | 2088 | 29,797 | 126,100 | 96,303 | 222 | 312,149 |
| Stand 22 ohne weitere Testläufe | 512 | 2088 | 2,378 | 3,226 | 0,848 | 9 | 241,509 |

Der [vorige Lauf](LEISTUNG-v0.2.2-21.md) und die Vorprüfung liefen unter abweichender Nebenlast. Die Vorprüfung fand vor der abschließenden Korrektur des Zeitbudgets statt. Die Messungen schwanken von Lauf zu Lauf. Python verwaltet den Speicher für Home Assistant, die Integration und die Prüfumgebung gemeinsam. Die Überlappung einer Speicherbereinigung mit einer Verzögerung belegt für sich genommen keine Ursache. Der folgende Vergleich misst deshalb zusätzlich, welche Arbeit genau im Gesprächsverlauf anfällt.

## Direkte Textanfragen bei Überlast

Ein zugelassener Textaufruf öffnet das Gespräch und fragt den Zustand einer Leuchte ab. Danach füllt der Test den Wiederholungsschutz bis zur unveränderten Grenze. In einer Reihe treffen weitere Anfragen mit jeweils neuer Kennung ein. In der zweiten wird die erste Anfrage mit identischer Kennung wiederholt. Beide Reihen erwarten genau 400 Ablehnungen mit jeweils passender Rückmeldung. Für die Zählung wird der reguläre Aufruf von `ChatLog.as_dict` beobachtet und unverändert ausgeführt.

| Home Assistant | Fall | Fassung | Aufbereitungen des Verlaufs | Verarbeitete Nachrichten insgesamt | CPU-Zeit für 400 in ms | p95 je Ablehnung in ms |
|---|---|---|---:|---:|---:|---:|
| 2026.11.3 | Überlast | 21 | 400 | 161600 | 85,726 | 0,3163 |
| 2026.11.3 | Überlast | 22 | 0 | 0 | 43,402 | 0,1829 |
| 2026.11.3 | Wiederholung | 21 | 400 | 161600 | 82,877 | 0,3508 |
| 2026.11.3 | Wiederholung | 22 | 0 | 0 | 55,465 | 0,3278 |
| 2026.12.2 | Überlast | 21 | 400 | 161600 | 116,493 | 0,4231 |
| 2026.12.2 | Überlast | 22 | 0 | 0 | 62,597 | 0,2215 |
| 2026.12.2 | Wiederholung | 21 | 400 | 161600 | 115,704 | 0,4135 |
| 2026.12.2 | Wiederholung | 22 | 0 | 0 | 59,792 | 0,2465 |

Je Plattform lief der [identische Test](../tests/probe_chat_admission_022.py) zuerst auf Stand 21, zweimal auf Stand 22 und erneut auf Stand 21. Jeder Aufruf prüft drei Serien je Fall. Die Zeiten sind die Mediane aus sechs Serien je Fassung und Fall. Die CPU-Zeit betrifft den gesamten Testthread. Die Messung lief auf demselben zugewiesenen Kern, während auf anderen Kernen weitere Prüfungen liefen. Die unveränderte Anzahl der Ablehnungen wurde in jeder Reihe kontrolliert. Alle Messungen einschließlich der Vorversuche stehen unter `chat_admission` im [Protokoll](PRUEFLAEUFE-v0.2.2-22.json).

Bisher wuchs der Verlauf bei jeder Ablehnung um zwei Nachrichten. Für 400 Ablehnungen wurden damit insgesamt 161.600 Nachrichten erneut für die Ausgabe aufbereitet. Das ist die Summe über alle Aufrufe. Auf Stand 22 erhält der direkte Aufrufer die Ablehnung, ohne dass FRIDAY ein weiteres Nachrichtenpaar anlegt. Die bestehenden Inhalte bleiben erhalten. Bei einem bereits geöffneten HA-Dialog, Gerätekennung oder Satellit bleibt die reguläre Verarbeitung aktiv.

Der [HA-Gesprächsagent](../custom_components/friday_local/conversation.py) nutzt die Verfügbarkeit des aktuellen HA-Gesprächskontexts nur zur Erkennung eigenständiger Textanfragen. Fehlt der Kontextmarker in einer anderen HA-Version, verwendet FRIDAY den regulären Gesprächsweg. Das ist ein Kompatibilitätspunkt für künftige Versionen. Das [Laufzeitmodul](../custom_components/friday_local/runtime.py) prüft Konto, Kanal und Anfrage vor jeder Überlastantwort. Falls während der Prüfung Platz frei wird, beginnt die normale Verarbeitung mit dem ursprünglichen Eingangszeitpunkt. Der Wiederholungsschutz selbst liegt in [Dialogs](../custom_components/friday_local/context.py).

~~~bash
python -m pytest -qs -p no:cov tests/test_v022_chat_admission.py tests/test_v022_admission.py
python -m pytest -qs -p no:cov tests/probe_chat_admission_022.py
~~~

## Zusätzliche Kurzläufe mit Zeitprotokoll

4 von 4 Zusatzläufen bestanden. Die Kontrolle vergleicht zwei Reihen ohne aktive Integration. Die anderen Zeilen vergleichen die aktive mit der inaktiven Integration. Die drei Differenzen in Millisekunden beziehen sich auf p95. Die letzte Spalte zählt einzelne verspätete Automationen in allen vier Phasen. Diese Zusatzmessungen gehen nicht in die sechs regulären Zeitreihen ein.

| HA und Lauf | Vergleich | Automation | Takt | Empfänger | Einzelaktionen über 50 ms |
|---|---|---:|---:|---:|---:|
| 2026.12.2 · 1 | Mit FRIDAY | 10,204 | 2,744 | 6,426 | 1 |
| 2026.12.2 · 1 | Kontrolle | -10,549 | -8,340 | -8,347 | 0 |
| 2026.12.2 · 2 | Mit FRIDAY | 2,258 | 1,796 | 1,187 | 0 |
| 2026.12.2 · 2 | Kontrolle | 0,339 | 0,023 | 0,096 | 0 |
| 2026.11.3 · 3 | Mit FRIDAY | -5,343 | 0,223 | -0,436 | 0 |
| 2026.11.3 · 3 | Kontrolle | 0,682 | -0,001 | 0,078 | 0 |
| 2026.11.3 · 4 | Mit FRIDAY | -12,291 | -9,133 | -9,904 | 0 |
| 2026.11.3 · 4 | Kontrolle | 0,320 | 0,086 | 0,046 | 0 |

~~~bash
FRIDAY_LATENCY_DETAIL=1 FRIDAY_LATENCY_AA=1 python -m pytest -qs -p no:cov tests/test_responsiveness.py::test_event_loop_responsiveness
~~~

## Reproduktion

Die vier Befehle starten getrennte Läufe. Der letzte Befehl für den Spitzenversuch meldet bei Überlast einen Testfehler.

~~~bash
python tools/measure_p07.py --plan regular --output /tmp/friday-regular-22
python -m pytest -qs -p no:cov tests/bench_v022.py tests/bench_stress_022.py
P07_LONG=1 P07_SUSTAINED=1 python -m pytest -qs -p no:cov tests/probe_p07_022.py
P07_LONG=1 python -m pytest -qs -p no:cov tests/probe_p07_022.py
~~~
