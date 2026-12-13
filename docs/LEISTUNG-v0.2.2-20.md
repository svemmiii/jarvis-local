# Last und Reaktionszeiten in Stand 20

**6 von sechs regulären Durchläufen bestanden.** Die separate Dauerlast umfasst 424 Anfragen. Der Spitzenlasttest wies Anfragen ab. Die Integration begrenzt die Zahl offener Gespräche und speichert Kennungen bereits angenommener Anfragen. Alle Grenzwerte blieben unverändert.

[Messdaten und Quellprüfsummen](PRUEFLAEUFE-v0.2.2-20.json) · [Vorheriger Stand](LEISTUNG-v0.2.2-19.md) · [Wiederholung auf dem Pi 5](Pi-Vergleich-v0.2.2.md)

## Regulärer Vergleich

Alle Angaben in Millisekunden. Die Differenz ist das 95. Perzentil mit FRIDAY abzüglich desselben Perzentils ohne FRIDAY. Die beiden letzten Messspalten zeigen diese Differenz für den regelmäßigen Takt der Ereignisschleife und für den Empfänger von Zustandsänderungen. Ein negativer Wert entsteht, wenn die Referenz in diesem Lauf langsamer war. Er belegt keine Beschleunigung durch die Integration.

| Home Assistant | Lauf | Automation ohne | Automation mit | Differenz | Takt | Empfänger | Lauf bestanden |
|---|---:|---:|---:|---:|---:|---:|---|
| 2026.11.3 | 1 | 1,994 | 5,273 | 3,280 | 1,587 | 1,490 | ja |
| 2026.11.3 | 2 | 3,931 | 11,459 | 7,528 | 2,103 | 2,633 | ja |
| 2026.11.3 | 3 | 2,412 | 5,179 | 2,766 | 0,608 | 0,692 | ja |
| 2026.12.2 | 1 | 4,976 | 14,872 | 9,896 | 5,537 | 6,708 | ja |
| 2026.12.2 | 2 | 2,006 | 4,080 | 2,074 | 0,779 | 0,400 | ja |
| 2026.12.2 | 3 | 2,185 | 3,631 | 1,446 | 0,834 | -0,018 | ja |

Die höchste gemessene p95-Differenz für Automationen beträgt 9,896 ms. Der Grenzwert liegt bei 50 ms. Der größte Unterschied für den Takt der Ereignisschleife beträgt 5,537 ms. In Stand 19 überschritten zwei Läufe die Vorgabe. Die Streuung im Labor und die fehlende Vergleichsmessung auf dem Zielgerät erlauben keine verlässliche Ursachenzuordnung. Gemessen wurde unter Linux x86-64 mit Python 3.14.10 und synthetischen Testdiensten.


## CO₂-Abfrage bei großen Verzeichnissen

Die folgenden p95-Werte in Millisekunden stammen aus dem Test mit automatisch zugeordneten Sensoren. Bei zehn Messungen pro Größe entspricht p95 nach der festgelegten Auswertung dem längsten Einzelwert. Die Vorgabe liegt unter 250 ms.

| Home Assistant | Lauf | 1.000 Ziele | 3.000 Ziele | 8.000 Ziele | 10.000 Ziele |
|---|---:|---:|---:|---:|---:|
| 2026.11.3 | 1 | 9,20 | 54,62 | 61,45 | 76,87 |
| 2026.11.3 | 2 | 7,75 | 15,79 | 67,70 | 60,23 |
| 2026.11.3 | 3 | 8,18 | 26,44 | 60,30 | 75,39 |
| 2026.12.2 | 1 | 7,12 | 27,07 | 69,31 | 65,57 |
| 2026.12.2 | 2 | 7,49 | 23,27 | 53,35 | 77,32 |
| 2026.12.2 | 3 | 9,80 | 24,10 | 71,01 | 75,76 |

Zusätzliche Einzelversuche mit Zeitmessung und Beobachtung der Speicherbereinigung unter HA 2026.12.2 zeigen jeweils die langsamste der zehn Antworten bei 10.000 Zielen. Die letzte Spalte bezieht sich auf den vollständigen zugehörigen Test.

| Lauf | Dauer in ms | CPU-Zeit in ms | Größte Lücke in ms | Speicherbereinigung in ms | Bestanden |
|---|---:|---:|---:|---:|---|
| 1 | 66,747 | 66,765 | 8,391 | 0,000 | ja |
| 2 | 602,975 | 603,049 | 41,741 | 0,000 | nein |
| 3 | 65,053 | 65,108 | 9,037 | 0,000 | ja |

Im zweiten Zusatzversuch erreichte die letzte Abfrage mit 10.000 Zielen 602,975 ms. Der aktuelle Thread verbrauchte dabei etwa 603,049 ms CPU-Zeit. Die Beobachtung erfasste in diesem Zeitfenster keine Speicherbereinigung. Aus dem Versuch allein lässt sich der Anteil von Home Assistant, der Messung und FRIDAY an der CPU-Zeit nicht bestimmen. Zwei der drei Zusatzversuche bestanden. Der Schwellenwert von 250 ms bleibt unverändert.

## Lokale Anfragen

Höchster p50 und p95 einer Einzelkategorie über drei Wiederholungen mit 1.000 Zielen. Die letzten drei Spalten zeigen den jeweils größten lokalen p95, während ein simulierter Anbieter kalt startet, ausgelastet oder offline ist. Das Ziel bleibt unter 250 ms. Die Werte sagen nichts über die Antwortzeit des echten Sprachmodells aus.

| Home Assistant | Diagnose | p50 | p95 | Kalt | Ausgelastet | Offline |
|---|---|---:|---:|---:|---:|---:|
| 2026.11.3 | aus | 1,240 | 1,756 | 12,435 | 3,677 | 1,953 |
| 2026.11.3 | an | 1,649 | 1,785 | 19,806 | 1,970 | 2,626 |
| 2026.12.2 | aus | 1,313 | 2,160 | 13,881 | 2,068 | 2,942 |
| 2026.12.2 | an | 1,483 | 4,276 | 20,018 | 1,779 | 1,958 |

## Dauerlast und Spitzenlast auf HA 2026.12.2

In beiden Versuchen liefen vier Phasen in der Reihenfolge Referenz, FRIDAY, FRIDAY, Referenz. Die beiden Referenzphasen und die beiden aktiven Phasen liefern jeweils 2.400 Messungen der Automation. Beide Langversuche liefen parallel zu Funktionstests auf demselben Testrechner. Für die Langversuche waren zwei Kerne reserviert. Die regulären Messreihen folgten nacheinander nach Abschluss der Hauptprüfungen und beider Langversuche. Die Messwerte stammen aus dieser Testumgebung.

| Last | Anfragen | Angenommen | Abgewiesen | p95 ohne | p95 mit | Differenz | Maximum ohne | Maximum mit |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Dauerlast | 424 | 424 | 0 | 5,856 | 4,943 | -0,913 | 305,327 | 121,542 |
| Spitzenlast | 2600 | 512 | 2088 | 9,196 | 187,336 | 178,140 | 312,096 | 878,475 |

Von 2.600 Anfragen unter Spitzenlast erhielten 1519 Lichtanfragen und 569 Modellanfragen eine Überlastantwort. Beim ersten abgewiesenen Modellaufruf waren 32 Gesprächsplätze und 135 Kennungen belegt. Bei der ersten abgewiesenen Lichtanfrage waren es 32 Plätze und 512 Kennungen. Beim ersten abgewiesenen Lichtbefehl in der zweiten aktiven Phase waren bereits 512 Kennungen gespeichert. Der [Schutz gegen Wiederholung](../custom_components/friday_local/context.py) hält angenommene Kennungen 120 Sekunden vor. Ist der Speicher dafür voll, werden neue Anfragen abgewiesen. Das ist eine Grenze der Integration. Der Versuch verlangt null Ablehnungen. Die gemessenen Antwortzeiten sind nur zusammen mit der Zahl der Ablehnungen aussagekräftig.

Der reguläre Test bewertet die p95-Differenz. Einzelne Ausschläge der absoluten Laufzeit können darüber liegen. In den aktiven Spitzenphasen gab es 252 Messungen der Automation über 50 ms. Messungen zu Speicher, CPU, echten Gerätebestätigungen, Modellstart und Zustellung auf dem Pi sowie der 72-Stunden-Lauf stehen weiter aus.


## Zweite Prüfung der Spitzenlast

Die erste Messung hatte eine p95-Differenz von 178,140 ms für die Testautomation. In der zweiten aktiven Phase lagen 212 von 1.200 Messungen über 50 ms. Die längste gemessene zeitliche Überschneidung mit der Python-Speicherbereinigung betrug 870,021 ms. Die Überlappung allein klärt die Ursache nicht. Der Testprozess enthält Home Assistant, die Integration und die Prüfwerkzeuge.

Die erste Modellablehnung erfolgte bei 32 belegten Gesprächsplätzen. Für neue Kennungen ist der Schutz vor Doppelausführung entscheidend. In der zweiten aktiven Phase waren bereits bei der ersten Lichtanfrage alle 512 Plätze belegt. Bei 2.600 verschiedenen Anfragen innerhalb des Schutzfensters von 120 Sekunden bleiben mindestens 2.088 ohne freien Platz. Für diese Kombination von Lastprofil und unveränderten Speichergrenzen kann der Versuch mit null Ablehnungen nicht bestehen. Eine schnellere Bearbeitung allein schafft keine freien Einträge.

Bei der Wiederholung auf denselben zwei CPU-Kernen betrug die Differenz für die Automation 3,675 ms, für den Takt 2,641 ms und für den Empfänger 2,792 ms. 2088 von 2.600 Anfragen wurden abgewiesen. Die Wiederholung behält dieselben Anforderungen. Beide Läufe sind im [Messprotokoll](PRUEFLAEUFE-v0.2.2-20.json) enthalten.

## Zusätzliche Kurzläufe mit Zeitprotokoll

Drei der vier Zusatzläufe bestanden. Beim ersten betrug die zusätzliche Verzögerung der Automation 287,653 ms und überschritt die Grenze von 50 ms. Die zugehörige Kontrolle vergleicht zwei Phasen ohne aktive Integration. Auch dabei schwankten die Messwerte stark. Die anderen Zeilen messen die Differenz zwischen aktivem und inaktivem Zustand. Die drei Differenzen in Millisekunden beziehen sich auf p95. Die letzte Spalte zählt einzelne verspätete Automationen in allen vier Phasen. Diese Zusatzmessungen gehen nicht in die sechs regulären Zeitreihen ein.

| HA und Lauf | Vergleich | Automation | Takt | Empfänger | Einzelaktionen über 50 ms |
|---|---|---:|---:|---:|---:|
| 2026.12.2 · 1 | Mit FRIDAY | 287,653 | 285,759 | 279,359 | 14 |
| 2026.12.2 · 1 | Kontrolle | -155,154 | -160,506 | -160,639 | 5 |
| 2026.12.2 · 2 | Mit FRIDAY | 32,331 | 19,282 | 23,959 | 2 |
| 2026.12.2 · 2 | Kontrolle | -23,648 | -17,520 | -17,401 | 1 |
| 2026.11.3 · 3 | Mit FRIDAY | 2,416 | 0,622 | 0,792 | 0 |
| 2026.11.3 · 3 | Kontrolle | 19,669 | 12,344 | 9,371 | 0 |
| 2026.11.3 · 4 | Mit FRIDAY | 13,641 | 6,285 | 10,087 | 0 |
| 2026.11.3 · 4 | Kontrolle | -0,749 | -0,071 | -0,143 | 0 |

~~~bash
FRIDAY_LATENCY_DETAIL=1 FRIDAY_LATENCY_AA=1 python -m pytest -qs -p no:cov tests/test_responsiveness.py::test_event_loop_responsiveness
~~~

## Reproduktion

Die vier Befehle starten getrennte Läufe. Der letzte Befehl für den Spitzenversuch meldet bei Überlast einen Testfehler.

~~~bash
python tools/measure_p07.py --plan regular --output /tmp/friday-regular-20
python -m pytest -qs -p no:cov tests/bench_v022.py tests/bench_stress_022.py
P07_LONG=1 P07_SUSTAINED=1 python -m pytest -qs -p no:cov tests/probe_p07_022.py
P07_LONG=1 python -m pytest -qs -p no:cov tests/probe_p07_022.py
~~~
