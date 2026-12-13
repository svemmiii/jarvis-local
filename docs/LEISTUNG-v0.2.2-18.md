# Last und Reaktionszeiten in Stand 18

**4 von sechs regulären Durchläufen bestanden.** Die zusätzliche Verzögerung von Automationen blieb in der Dauerlast unter 50 ms. Der separate Spitzenlasttest scheiterte an Ablehnungen. Die Integration begrenzt die Zahl offener Gespräche und speichert Kennungen bereits angenommener Anfragen. Alle Grenzwerte blieben unverändert.

[Messdaten und Quellprüfsummen](PRUEFLAEUFE-v0.2.2-18.json) · [Vorheriger Stand](LEISTUNG-v0.2.2-17.md) · [Wiederholung auf dem Pi 5](Pi-Vergleich-v0.2.2.md)

## Regulärer Vergleich

Alle Angaben in Millisekunden. Die Differenz ist das 95. Perzentil mit FRIDAY abzüglich desselben Perzentils ohne FRIDAY. Die beiden letzten Messspalten zeigen diese Differenz für den regelmäßigen Takt der Ereignisschleife und für den Empfänger von Zustandsänderungen. Ein negativer Wert entsteht, wenn die Referenz in diesem Lauf langsamer war. Er belegt keine Beschleunigung durch die Integration.

| Home Assistant | Lauf | Automation ohne | Automation mit | Differenz | Takt | Empfänger | Lauf bestanden |
|---|---:|---:|---:|---:|---:|---:|---|
| 2026.11.3 | 1 | 1,856 | 5,278 | 3,422 | 1,735 | 1,696 | ja |
| 2026.11.3 | 2 | 17,005 | 4,763 | -12,242 | -2,834 | -1,574 | ja |
| 2026.11.3 | 3 | 2,059 | 5,451 | 3,393 | 1,770 | 1,124 | ja |
| 2026.12.2 | 1 | 1,955 | 248,145 | 246,190 | 246,684 | 251,715 | nein |
| 2026.12.2 | 2 | 180,455 | 5,637 | -174,818 | -188,459 | -188,163 | ja |
| 2026.12.2 | 3 | 2,667 | 63,235 | 60,568 | 60,685 | 57,535 | nein |

Die größte gemessene Automationsdifferenz lag bei 246,190 ms. Die frühere Überschreitung von 342,958 ms in Stand 16 bleibt dokumentiert. Die Streuung im Labor und die fehlende Vergleichsmessung auf dem Zielgerät erlauben keine verlässliche Ursachenzuordnung. Gemessen wurde unter Linux x86-64 mit Python 3.14.10 und synthetischen Testdiensten.


### Einordnung der Ausreißer

Auf HA 2026.12.2 liefen die Automationen im ersten kurzen Vergleich mit FRIDAY bei 248,145 ms statt 1,955 ms ohne FRIDAY. In Durchgang drei waren es 63,235 ms statt 2,667 ms. Beide Läufe liegen über den erlaubten zusätzlichen 50 ms. Gleichzeitig waren auch Takt und Empfang von Zustandsänderungen verspätet. Im zweiten Durchgang lagen dagegen bereits ohne FRIDAY 180,455 ms vor, mit FRIDAY 5,637 ms. Damit treten große Verzögerungen auf diesem Prüfstand auch in der Referenz auf. Der Versuch misst die gesamte Ereignisschleife. Die Messdaten der beiden fehlgeschlagenen Zeitreihen enthalten keine Aufzeichnung einzelner Funktionsaufrufe. Damit lässt sich weder ein bestimmter Teil von FRIDAY noch eine Ursache außerhalb der Integration als Auslöser bestätigen. Beide Fehler bleiben in der Wertung.


Für die Zusatzprüfung unter HA 2026.12.2 wurden in derselben Testfunktion längere Aufrufe und die automatische Speicherbereinigung mitprotokolliert. Der Kontrollversuch wiederholt dieselbe Last ohne FRIDAY auf beiden Seiten des Vergleichs. Eine neue Messung kann einen bereits vergangenen Ausreißer nicht nachträglich erklären. Die Zusatzprüfung zählt separat.

| Zusatzlauf | Vergleich | Differenz Automation | Differenz Takt | Differenz Empfänger | Einzelaktionen über 50 ms in den vier Phasen |
|---|---|---:|---:|---:|---:|
| 1 | Mit FRIDAY | 75,189 | 61,418 | 66,406 | 4 |
| 1 | Kontrolle | 0,364 | 0,049 | 0,018 | 0 |
| 2 | Mit FRIDAY | 3,489 | 1,253 | 1,240 | 0 |
| 2 | Kontrolle | -0,332 | 0,037 | 0,095 | 0 |

In der zweiten aktiven Phase des ersten Zusatzlaufs waren vier Automationen mehr als 50 ms verspätet. Während dieser Verzögerungen belegte eine Lichtabfrage im Gesprächspfad 60,787 ms, davon 58,401 ms CPU-Zeit des Threads. Zusätzlich fiel ein Abschnitt der Modellabfrage mit 14,886 ms in diesen Zeitraum. Eine automatische Speicherbereinigung überlappte keine der vier verspäteten Aktionen. Diese Beobachtung spricht dafür, den Rechenaufwand der lokalen Lichtabfrage bis in die einzelnen Funktionen zu untersuchen. Der gemessene Abschnitt umfasst die Testanfrage, den Weg durch Home Assistant und die Integration. Er grenzt den Fehler noch nicht auf eine bestimmte Funktion ein.

Alle Differenzen sind in Millisekunden angegeben. Zum Wiederholen den folgenden Befehl für jeden Zusatzlauf in einem neuen Prozess ausführen.

~~~bash
FRIDAY_LATENCY_DETAIL=1 FRIDAY_LATENCY_AA=1 python -m pytest -qs -p no:cov tests/test_responsiveness.py::test_event_loop_responsiveness
~~~

## Sensorabfrage bei großen Geräteverzeichnissen

Die drei regulären Tests eines Durchgangs prüfen die zusätzliche Verzögerung von Automationen, Zugriffe auf eine große Freigabeliste und Anfragen mit automatisch zugeordneten Sensoren. Beim letzten Teiltest galt ein Ziel unter 250 ms. Die Tabelle zeigt das 95. Perzentil der CO₂-Frage in Millisekunden. Bei zehn Messungen pro Größe ist das nach der vorgegebenen Berechnung der größte Einzelwert.

| Home Assistant | Lauf | 1.000 Ziele | 3.000 Ziele | 8.000 Ziele | 10.000 Ziele |
|---|---:|---:|---:|---:|---:|
| 2026.11.3 | 1 | 10,10 | 21,14 | 64,78 | 65,02 |
| 2026.11.3 | 2 | 9,11 | 19,85 | 44,34 | 70,31 |
| 2026.11.3 | 3 | 6,67 | 16,42 | 46,14 | 68,25 |
| 2026.12.2 | 1 | 12,40 | 14,22 | 72,11 | 55,50 |
| 2026.12.2 | 2 | 8,40 | 13,92 | 66,32 | 52,58 |
| 2026.12.2 | 3 | 7,39 | 17,12 | 77,33 | 60,83 |

In Stand 17 gab es bei 10.000 Zielen einen Ausreißer von 331,99 ms. Der größte Wert der sechs regulären Durchläufe dieses Stands über alle Größen beträgt 77,33 ms. Die vorherige Überschreitung bleibt im [Messbericht des vorigen Stands](LEISTUNG-v0.2.2-17.md) erhalten. Die Ursache ist weiterhin ungeklärt.

### Zusatzprüfung auf 2026.12.2

In separaten Prozessen lief anschließend derselbe Test mit zusätzlicher Zeitmessung und Beobachtung der automatischen Speicherbereinigung von Python. Für die langsamste von jeweils zehn Abfragen bei 10.000 Zielen nennt die Tabelle die Laufzeit, die CPU-Zeit des ausführenden Threads, die längste Lücke zwischen zwei Schleifendurchläufen und die Dauer der beobachteten Speicherbereinigungen. Der Beobachtungscode und sämtliche Messungen stehen in den [Rohdaten](PRUEFLAEUFE-v0.2.2-18.json).

| Zusatzlauf | Laufzeit | CPU-Zeit | Längste Lücke | Bereinigung | Bestanden |
|---|---:|---:|---:|---:|---|
| 1 | 53,009 | 52,839 | 5,550 | 0,000 | ja |
| 2 | 52,192 | 52,057 | 5,430 | 0,000 | ja |
| 3 | 61,085 | 61,105 | 9,542 | 0,000 | ja |

Die Zusatzläufe ändern die Bewertung der regulären Messungen nicht. Die fehlenden realen Laufzeitdaten bleiben offen.

## Lokale Anfragen

Höchster p50 und p95 einer Einzelkategorie über drei Wiederholungen mit 1.000 Zielen. Die letzten drei Spalten zeigen den jeweils größten lokalen p95, während ein simulierter Anbieter kalt startet, ausgelastet oder offline ist. Das Ziel bleibt unter 250 ms. Die Werte sagen nichts über die Antwortzeit des echten Sprachmodells aus.

| Home Assistant | Diagnose | p50 | p95 | Kalt | Ausgelastet | Offline |
|---|---|---:|---:|---:|---:|---:|
| 2026.11.3 | aus | 1,177 | 2,035 | 9,215 | 1,976 | 1,859 |
| 2026.11.3 | an | 1,243 | 1,628 | 13,558 | 3,269 | 3,349 |
| 2026.12.2 | aus | 1,411 | 3,129 | 12,969 | 3,077 | 2,348 |
| 2026.12.2 | an | 1,456 | 3,645 | 13,342 | 2,551 | 2,558 |

## Dauerlast und Spitzenlast auf HA 2026.12.2

In beiden Versuchen liefen vier Phasen in der Reihenfolge Referenz, FRIDAY, FRIDAY, Referenz. Die beiden Referenzphasen und die beiden aktiven Phasen liefern jeweils 2.400 Messungen der Automation. Die Lastgeneratoren und die Funktionstests liefen auf getrennten CPU-Kernen desselben Testrechners. Die kurzen Standardmessungen folgten danach.

| Last | Anfragen | Angenommen | Abgewiesen | p95 ohne | p95 mit | Differenz | Maximum ohne | Maximum mit |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Dauerlast | 424 | 424 | 0 | 2,665 | 4,342 | 1,677 | 241,472 | 208,425 |
| Spitzenlast | 2600 | 512 | 2088 | 2,531 | 4,978 | 2,447 | 105,698 | 264,362 |

Von 2.600 Anfragen unter Spitzenlast erhielten 1519 Lichtanfragen und 569 Modellanfragen eine Überlastantwort. Beim ersten abgewiesenen Modellaufruf waren 32 Gesprächsplätze und 135 Kennungen belegt. Bei der ersten abgewiesenen Lichtanfrage waren es 32 Plätze und 512 Kennungen. Beim ersten abgewiesenen Lichtbefehl in der zweiten aktiven Phase waren bereits 512 Kennungen gespeichert. Der [Schutz gegen Wiederholung](../custom_components/friday_local/context.py) hält angenommene Kennungen 120 Sekunden vor. Ist der Speicher dafür voll, werden neue Anfragen abgewiesen. Das ist eine Grenze der Integration. Der Versuch verlangt null Ablehnungen. Die niedrige p95-Differenz unter dieser Last belegt daher keine erfolgreiche Verarbeitung der gesamten angebotenen Last.

Der reguläre Test bewertet die p95-Differenz. Einzelne Ausschläge der absoluten Laufzeit können darüber liegen. In den aktiven Spitzenphasen gab es 33 Messungen der Automation über 50 ms. Messungen zu Speicher, CPU, echten Gerätebestätigungen, Modellstart und Zustellung auf dem Pi sowie der 72-Stunden-Lauf stehen weiter aus.

## Reproduktion

Die vier Befehle starten getrennte Läufe. Der letzte Befehl für den Spitzenversuch meldet bei Überlast einen Testfehler.

~~~bash
python tools/measure_p07.py --plan regular --output /tmp/friday-regular-18
python -m pytest -qs -p no:cov tests/bench_v022.py tests/bench_stress_022.py
P07_LONG=1 P07_SUSTAINED=1 python -m pytest -qs -p no:cov tests/probe_p07_022.py
P07_LONG=1 python -m pytest -qs -p no:cov tests/probe_p07_022.py
~~~
