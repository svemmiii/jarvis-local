# Last und Reaktionszeiten in Stand 17

**5 von sechs regulären Durchläufen bestanden.** Die zusätzliche Verzögerung von Automationen blieb in der Dauerlast unter 50 ms. Der separate Spitzenlasttest scheiterte an Ablehnungen. Die Integration begrenzt die Zahl offener Gespräche und speichert Kennungen bereits angenommener Anfragen. Alle Grenzwerte blieben unverändert.

[Messdaten und Quellprüfsummen](PRUEFLAEUFE-v0.2.2-17.json) · [Vorheriger Stand](LEISTUNG-v0.2.2-16.md) · [Wiederholung auf dem Pi 5](Pi-Vergleich-v0.2.2.md)

## Regulärer Vergleich

Alle Angaben in Millisekunden. Die Differenz ist das 95. Perzentil mit FRIDAY abzüglich desselben Perzentils ohne FRIDAY. Die beiden letzten Messspalten zeigen diese Differenz für den regelmäßigen Takt der Ereignisschleife und für den Empfänger von Zustandsänderungen. Ein negativer Wert entsteht, wenn die Referenz in diesem Lauf langsamer war. Er belegt keine Beschleunigung durch die Integration.

| Home Assistant | Lauf | Automation ohne | Automation mit | Differenz | Takt | Empfänger | Lauf bestanden |
|---|---:|---:|---:|---:|---:|---:|---|
| 2026.11.3 | 1 | 1,907 | 8,412 | 6,505 | 2,413 | 2,383 | ja |
| 2026.11.3 | 2 | 1,871 | 27,772 | 25,901 | 11,910 | 16,792 | ja |
| 2026.11.3 | 3 | 50,680 | 4,150 | -46,530 | -34,588 | -33,604 | ja |
| 2026.12.2 | 1 | 77,009 | 3,839 | -73,170 | -68,188 | -70,468 | nein |
| 2026.12.2 | 2 | 1,791 | 13,519 | 11,728 | 3,239 | 3,717 | ja |
| 2026.12.2 | 3 | 14,280 | 4,153 | -10,127 | -6,897 | -7,514 | ja |

Die größte gemessene Automationsdifferenz lag bei 25,901 ms. Der Ausreißer von 342,958 ms im vorigen Stand bleibt dokumentiert. Die Streuung im Labor und die fehlende Vergleichsmessung auf dem Zielgerät erlauben keine verlässliche Ursachenzuordnung. Gemessen wurde unter Linux x86-64 mit Python 3.14.10 und synthetischen Testdiensten.

## Abfrage eines Messwerts bei vielen freigegebenen Sensoren

Jeder reguläre Lauf umfasst außer dem Vergleich der Automationen auch eine große Freigabeliste und eine Abfrage bei automatisch zugeordneten Sensoren. Beim letzten Teiltest galt ein Ziel unter 250 ms. In jeder Größenstufe wurde zehnmal nach dem CO₂-Wert gefragt. Bei zehn Messungen ist der verwendete p95 gleich dem Maximalwert.

| Home Assistant | Lauf | 1.000 Ziele | 3.000 Ziele | 8.000 Ziele | 10.000 Ziele |
|---|---:|---:|---:|---:|---:|
| 2026.11.3 | 1 | 7,84 | 15,92 | 42,08 | 45,90 |
| 2026.11.3 | 2 | 6,95 | 13,25 | 130,99 | 48,39 |
| 2026.11.3 | 3 | 7,33 | 13,73 | 44,91 | 61,53 |
| 2026.12.2 | 1 | 6,72 | 36,48 | 42,37 | 331,99 |
| 2026.12.2 | 2 | 6,95 | 13,55 | 36,70 | 42,03 |
| 2026.12.2 | 3 | 6,62 | 23,15 | 42,81 | 43,93 |

Im ersten Lauf auf 2026.12.2 erreichte die langsamste der zehn Abfragen 331,99 ms. Das überschreitet die Vorgabe. Der Vergleich der Automationen im selben Lauf blieb unter der Grenze. Die beiden folgenden Durchgänge benötigten für die große Abfrage höchstens 42,03 und 43,93 ms. Eine Messung der Speicherbereinigung lag beim ursprünglichen Ausreißer nicht vor.

### Zusatzprüfung auf 2026.12.2

In drei eigenen Prozessen lief anschließend derselbe Test mit zusätzlicher Zeitmessung und Beobachtung der automatischen Speicherbereinigung von Python. Für die langsamste von jeweils zehn Abfragen bei 10.000 Zielen nennt die Tabelle die Laufzeit, die CPU-Zeit des ausführenden Threads, die längste Lücke zwischen zwei Schleifendurchläufen und die Dauer der beobachteten Speicherbereinigungen. Der Beobachtungscode und sämtliche Messungen stehen in den [Rohdaten](PRUEFLAEUFE-v0.2.2-17.json).

| Zusatzlauf | Laufzeit | CPU-Zeit | Längste Lücke | Bereinigung | Bestanden |
|---|---:|---:|---:|---:|---|
| 1 | 42,805 | 42,820 | 5,521 | 0,000 | ja |
| 2 | 50,574 | 50,591 | 9,489 | 0,000 | ja |
| 3 | 48,160 | 48,175 | 6,439 | 0,000 | ja |

Die Zusatzläufe ändern die Bewertung des ersten Laufs nicht. Ohne Zeitprofil dieses einzelnen Ereignisses bleibt offen, welcher Anteil der Verzögerung von FRIDAY stammt.

## Lokale Anfragen

Höchster p50 und p95 einer Einzelkategorie über drei Wiederholungen mit 1.000 Zielen. Die letzten drei Spalten zeigen den jeweils größten lokalen p95, während ein simulierter Anbieter kalt startet, ausgelastet oder offline ist. Das Ziel bleibt unter 250 ms. Die Werte sagen nichts über die Antwortzeit des echten Sprachmodells aus.

| Home Assistant | Diagnose | p50 | p95 | Kalt | Ausgelastet | Offline |
|---|---|---:|---:|---:|---:|---:|
| 2026.11.3 | aus | 1,116 | 3,451 | 8,945 | 1,345 | 1,832 |
| 2026.11.3 | an | 1,194 | 3,118 | 12,407 | 1,497 | 4,142 |
| 2026.12.2 | aus | 1,122 | 1,505 | 11,714 | 1,463 | 1,599 |
| 2026.12.2 | an | 1,178 | 1,561 | 14,633 | 1,562 | 1,763 |

## Dauerlast und Spitzenlast auf HA 2026.12.2

In beiden Versuchen liefen vier Phasen in der Reihenfolge Referenz, FRIDAY, FRIDAY, Referenz. Die beiden Referenzphasen und die beiden aktiven Phasen liefern jeweils 2.400 Messungen der Automation. Die Lastgeneratoren und die Funktionstests liefen auf getrennten CPU-Kernen desselben Testrechners. Die kurzen Standardmessungen folgten danach.

| Last | Anfragen | Angenommen | Abgewiesen | p95 ohne | p95 mit | Differenz | Maximum ohne | Maximum mit |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Dauerlast | 424 | 424 | 0 | 2,157 | 3,401 | 1,244 | 170,764 | 69,645 |
| Spitzenlast | 2600 | 512 | 2088 | 2,153 | 5,148 | 2,995 | 105,043 | 271,214 |

Von 2.600 Anfragen unter Spitzenlast erhielten 1519 Lichtanfragen und 569 Modellanfragen eine Überlastantwort. Beim ersten abgewiesenen Modellaufruf waren 32 Gesprächsplätze und 135 Kennungen belegt. Bei der ersten abgewiesenen Lichtanfrage waren es 32 Plätze und 512 Kennungen. Die zweite aktive Phase begann bereits mit 512 Kennungen. Der [Schutz gegen Wiederholung](../custom_components/friday_local/context.py) hält angenommene Kennungen 120 Sekunden vor. Ist der Speicher dafür voll, werden neue Anfragen abgewiesen. Das ist eine Grenze der Integration. Der Versuch verlangt null Ablehnungen. Die niedrige p95-Differenz unter dieser Last belegt daher keine erfolgreiche Verarbeitung der gesamten angebotenen Last.

Der reguläre Test bewertet die p95-Differenz. Einzelne Ausschläge der absoluten Laufzeit können darüber liegen. In den aktiven Spitzenphasen gab es 41 Messungen der Automation über 50 ms. Messungen zu Speicher, CPU, echten Gerätebestätigungen, Modellstart und Zustellung auf dem Pi sowie der 72-Stunden-Lauf stehen weiter aus.

## Reproduktion

Die vier Befehle starten getrennte Läufe. Der letzte Befehl für den Spitzenversuch meldet bei Überlast einen Testfehler.

~~~bash
python tools/measure_p07.py --plan regular --output /tmp/friday-regular-17
python -m pytest -qs -p no:cov tests/bench_v022.py tests/bench_stress_022.py
P07_LONG=1 P07_SUSTAINED=1 python -m pytest -qs -p no:cov tests/probe_p07_022.py
P07_LONG=1 python -m pytest -qs -p no:cov tests/probe_p07_022.py
~~~
