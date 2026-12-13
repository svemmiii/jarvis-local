# Last und Reaktionszeiten in Stand 21

**5 von sechs regulären Durchläufen bestanden.** Die separate Dauerlast umfasst 424 Anfragen. Der Spitzenlasttest wies Anfragen ab. Die Integration begrenzt die Zahl offener Gespräche und speichert Kennungen bereits angenommener Anfragen. Alle Grenzwerte blieben unverändert.

[Messdaten und Quellprüfsummen](PRUEFLAEUFE-v0.2.2-21.json) · [Vorheriger Stand](LEISTUNG-v0.2.2-20.md) · [Wiederholung auf dem Pi 5](Pi-Vergleich-v0.2.2.md)

## Regulärer Vergleich

Alle Angaben in Millisekunden. Die Differenz ist das 95. Perzentil mit FRIDAY abzüglich desselben Perzentils ohne FRIDAY. Die beiden letzten Messspalten zeigen diese Differenz für den regelmäßigen Takt der Ereignisschleife und für den Empfänger von Zustandsänderungen. Ein negativer Wert entsteht, wenn die Referenz in diesem Lauf langsamer war. Er belegt keine Beschleunigung durch die Integration.

| Home Assistant | Lauf | Automation ohne | Automation mit | Differenz | Takt | Empfänger | Lauf bestanden |
|---|---:|---:|---:|---:|---:|---:|---|
| 2026.11.3 | 1 | 5,191 | 21,774 | 16,583 | 5,978 | 5,961 | ja |
| 2026.11.3 | 2 | 7,157 | 4,748 | -2,410 | -0,069 | -0,835 | ja |
| 2026.11.3 | 3 | 2,175 | 70,325 | 68,150 | 49,406 | 54,383 | nein |
| 2026.12.2 | 1 | 3,150 | 10,891 | 7,741 | 5,615 | 5,772 | ja |
| 2026.12.2 | 2 | 2,582 | 19,397 | 16,815 | 8,434 | 10,927 | ja |
| 2026.12.2 | 3 | 3,065 | 10,465 | 7,400 | 17,124 | 12,883 | ja |

Die höchste gemessene p95-Differenz für Automationen beträgt 68,150 ms. Der Grenzwert liegt bei 50 ms. Die größte Zunahme für den Takt der Ereignisschleife beträgt 49,406 ms. In Stand 20 bestanden alle sechs regulären Durchläufe. Die Streuung im Labor und die fehlende Vergleichsmessung auf dem Zielgerät erlauben keine verlässliche Ursachenzuordnung. Gemessen wurde unter Linux x86-64 mit Python 3.14.10 und synthetischen Testdiensten.


## CO₂-Abfrage bei großen Verzeichnissen

Die folgenden p95-Werte in Millisekunden stammen aus dem Test mit automatisch zugeordneten Sensoren. Bei zehn Messungen pro Größe entspricht p95 nach der festgelegten Auswertung dem längsten Einzelwert. Die Vorgabe liegt unter 250 ms.

| Home Assistant | Lauf | 1.000 Ziele | 3.000 Ziele | 8.000 Ziele | 10.000 Ziele |
|---|---:|---:|---:|---:|---:|
| 2026.11.3 | 1 | 3,94 | 2,23 | 2,04 | 1,93 |
| 2026.11.3 | 2 | 4,68 | 2,12 | 2,73 | 2,38 |
| 2026.11.3 | 3 | 3,24 | 2,59 | 1,99 | 2,28 |
| 2026.12.2 | 1 | 4,09 | 2,63 | 2,20 | 7,42 |
| 2026.12.2 | 2 | 3,68 | 2,52 | 5,19 | 2,12 |
| 2026.12.2 | 3 | 4,58 | 3,28 | 2,40 | 3,38 |

Zusätzliche Einzelversuche mit Zeitmessung und Beobachtung der Speicherbereinigung unter HA 2026.12.2 zeigen jeweils die langsamste der zehn Antworten bei 10.000 Zielen. Die letzte Spalte bezieht sich auf den vollständigen zugehörigen Test.

| Lauf | Dauer in ms | CPU-Zeit in ms | Größte Lücke in ms | Speicherbereinigung in ms | Bestanden |
|---|---:|---:|---:|---:|---|
| 1 | 2,056 | 2,105 | 2,091 | 0,000 | ja |
| 2 | 3,873 | 3,926 | 3,910 | 0,000 | ja |
| 3 | 2,674 | 2,742 | 2,724 | 0,000 | ja |

## Direkter Vergleich mit Stand 20

Die Frage „Wie ist der CO₂-Wert in der Wohnung?“ lief mit einem freigegebenen CO₂-Sensor und zahlreichen Leistungsmessern auf HA 2026.12.2. Der Test fordert 803 ppm und keinen Modellaufruf. Für jede Größe gab es zehn Anfragen je Lauf. Die folgende Tabelle zeigt die drei Durchgänge je Fassung bei 10.000 Einträgen. Die Reihenfolge wechselte zwischen den Fassungen. Die Zeit für den Aufbau des Verzeichnisses ist separat ausgewiesen.

| Fassung | Lauf | Aufbau in ms | p95 Antwort in ms | Alle Größen bestanden |
|---|---:|---:|---:|---|
| Stand 20 | 1 | 343,94 | 59,95 | ja |
| Neue Vorauswahl | 1 | 1046,97 | 3,31 | ja |
| Neue Vorauswahl | 2 | 354,19 | 2,21 | ja |
| Stand 20 | 2 | 331,49 | 59,21 | ja |
| Stand 20 | 3 | 294,36 | 488,29 | nein |
| Neue Vorauswahl | 3 | 281,69 | 2,05 | ja |

Der Median der drei p95-Werte sank von **59,95 auf 2,21 ms**. Der Median des vollständigen Verzeichnisaufbaus stieg von 331,49 auf 354,19 ms. Beim Aufbau mit Vorauswahl gab es einen Ausschlag bis 1046,97 ms. Der zusätzliche Index benötigt Arbeit beim Aufbau. Er wird bei Änderungen aktualisiert und bei einer normalen Abfrage wiederverwendet. Messwerte und Rechte werden nicht im Index gespeichert. Die wenigen Wiederholungen und die wechselnde Last auf dem Testrechner erlauben keine allgemeine Hochrechnung auf den Pi.

Die Vergleichsserie lief vor der abschließenden Korrektur für rein manuelle Freigaben bei eingeschalteter Diagnose. Der Vergleich nutzt ausschließlich automatische Freigaben. Die regulären Messungen, die separaten Einzelversuche und die folgende abschließende Funktionszählung nutzen den ausgelieferten Stand.

### Welche Arbeit entfällt

Das Python-Profil erfasst in einem getrennten Lauf die vierte Abfrage jeder Größe. Bei 10.000 Einträgen ergaben sich folgende Aufrufzahlen. Die Live-Prüfung blieb erhalten.

| Funktion | Stand 20 | Stand 21 |
|---|---:|---:|
| Berechtigung prüfen (`permitted`) | 10003 | 4 |
| Wirksame Freigabe ermitteln (`effective`) | 20004 | 6 |
| Identität und Metadaten erneut lesen (`live`) | 3 | 3 |

Im alten Stand überschritt die mit cProfile instrumentierte Abfrage mit 271,31 ms die Vorgabe. Profilierung hat eigene Laufzeitkosten. Die Zeitvergleiche oben laufen ohne cProfile. Der [Messdatensatz](PRUEFLAEUFE-v0.2.2-21.json) enthält auch die Vorversuche und den Code der Zusatzmessungen unter `metric_index`.

Bei ausschließlich manuellen Freigaben und aktivierter Diagnose behält FRIDAY den bisherigen Suchweg für vollständige Berechtigungszahlen bei. Automatisch abgeleitete Sensoren können auch bei eingeschalteter Diagnose nach Messart vorausgewählt werden. Die [Tests](../tests/test_v022_metric_index.py) prüfen die angefragte Messgröße, Änderungen und Entzug der Freigaben. Der [Profiltest](../tests/test_v013_measurements.py) kontrolliert zwei Konten mit 411 Lesefreigaben.

## Lokale Anfragen

Höchster p50 und p95 einer Einzelkategorie über drei Wiederholungen mit 1.000 Zielen. Die letzten drei Spalten zeigen den jeweils größten lokalen p95, während ein simulierter Anbieter kalt startet, ausgelastet oder offline ist. Das Ziel bleibt unter 250 ms. Die Werte sagen nichts über die Antwortzeit des echten Sprachmodells aus.

| Home Assistant | Diagnose | p50 | p95 | Kalt | Ausgelastet | Offline |
|---|---|---:|---:|---:|---:|---:|
| 2026.11.3 | aus | 1,618 | 2,864 | 25,229 | 1,893 | 2,153 |
| 2026.11.3 | an | 1,735 | 5,605 | 19,952 | 2,678 | 2,479 |
| 2026.12.2 | aus | 1,539 | 33,720 | 15,466 | 1,714 | 1,954 |
| 2026.12.2 | an | 1,774 | 2,317 | 19,330 | 2,197 | 1,882 |

## Dauerlast und Spitzenlast auf HA 2026.12.2

In beiden Versuchen liefen vier Phasen in der Reihenfolge Referenz, FRIDAY, FRIDAY, Referenz. Die beiden Referenzphasen und die beiden aktiven Phasen liefern jeweils 2.400 Messungen der Automation. Die Langversuche überschnitten sich teilweise mit den Funktionstests auf demselben Testrechner. Sie waren auf zwei Kerne beschränkt. Die regulären Messreihen liefen nacheinander und überschnitten sich mit den erneuten Hauptprüfungen und der Dauerlast. Die Messwerte stammen aus dieser Testumgebung.

| Last | Anfragen | Angenommen | Abgewiesen | p95 ohne | p95 mit | Differenz | Maximum ohne | Maximum mit |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Dauerlast | 424 | 424 | 0 | 3,315 | 5,143 | 1,828 | 84,966 | 93,718 |
| Spitzenlast | 2600 | 512 | 2088 | 9,242 | 107,679 | 98,437 | 216,296 | 729,975 |

Von 2.600 Anfragen unter Spitzenlast erhielten 1519 Lichtanfragen und 569 Modellanfragen eine Überlastantwort. Beim ersten abgewiesenen Modellaufruf waren 32 Gesprächsplätze und 138 Kennungen belegt. Bei der ersten abgewiesenen Lichtanfrage waren es 32 Plätze und 512 Kennungen. Beim ersten abgewiesenen Lichtbefehl in der zweiten aktiven Phase waren bereits 512 Kennungen gespeichert. Der [Schutz gegen Wiederholung](../custom_components/friday_local/context.py) hält angenommene Kennungen 120 Sekunden vor. Ist der Speicher dafür voll, werden neue Anfragen abgewiesen. Das ist eine Grenze der Integration. Der Versuch verlangt null Ablehnungen. Die gemessenen Antwortzeiten sind nur zusammen mit der Zahl der Ablehnungen aussagekräftig.

Der reguläre Test bewertet die p95-Differenz. Einzelne Ausschläge der absoluten Laufzeit können darüber liegen. In den aktiven Spitzenphasen gab es 192 Messungen der Automation über 50 ms. Messungen zu Speicher, CPU, echten Gerätebestätigungen, Modellstart und Zustellung auf dem Pi sowie der 72-Stunden-Lauf stehen weiter aus.


## Kapazitätsgrenze und Einzelspitzen

Der Versuch bietet innerhalb des Schutzfensters 2.600 verschiedene Anfragen an. 32 Gespräche dürfen gleichzeitig offen sein. Der Schutz gegen eine doppelte Ausführung kann 512 Anfragen für jeweils 120 Sekunden aufnehmen. Somit finden selbst bei kurzer Bearbeitungszeit mindestens 2.088 weitere Kennungen keinen Platz. Die Anforderung an den Test sind null Ablehnungen. Ein Verkürzen des Schutzfensters oder ein Verdrängen noch gültiger Kennungen würde den Schutz verändern. Alle Grenzen bleiben erhalten.

Die beiden ersten Lastprüfungen liefen vor der Korrektur des Diagnosezählers. Sie sind im [Protokoll](PRUEFLAEUFE-v0.2.2-21.json) unter `first_long` enthalten. In diesem Durchgang betrug die Differenz der Automation bei Dauerlast 1,371 ms und bei der Spitze 134,045 ms mit 2088 Ablehnungen. Die obige Tabelle verwendet die erneuten Durchgänge nach der Korrektur. Alle vier Langversuche liefen mit ausgeschalteter Gesprächsdiagnose.

Die längste erfasste Überschneidung zwischen einer verzögerten Automation und einer Speicherbereinigung in den abschließenden aktiven Spitzenphasen betrug 725,103 ms. In demselben Prozess laufen HA, FRIDAY und die Testumgebung. Die zeitliche Überlappung allein belegt keine Ursache.

## Wiederholung nach den Funktionstests

In der dritten regulären Messung auf Home Assistant 2026.11.3 stieg die Reaktionszeit der Automation im 95. Perzentil von 2,175 auf 70,325 ms. Die Differenz von 68,150 ms lag über der Vorgabe von 50 ms. Gleichzeitig liefen die Funktionstests und die längere Dauerlast. Deshalb lief der gesamte Vergleich für diese Version nach Abschluss der Funktionstests erneut auf zwei zugewiesenen Kernen. Der separate Spitzenversuch belegte zwei andere Kerne. 2 von 3 Wiederholungen bestanden. Das ursprüngliche Ergebnis bleibt in der Wertung. Eine einzelne Ursache für die Überschreitung ist damit nicht belegt.

| Lauf | Automation ohne in ms | Automation mit in ms | Differenz in ms | Bestanden |
|---|---:|---:|---:|---|
| 1 | 45,872 | 5,886 | -39,986 | ja |
| 2 | 2,111 | 341,875 | 339,764 | nein |
| 3 | 2,106 | 19,004 | 16,898 | ja |

## Zusätzliche Kurzläufe mit Zeitprotokoll

4 von 4 Zusatzläufen bestanden. Die Kontrolle vergleicht zwei Reihen ohne aktive Integration. Die anderen Zeilen vergleichen die aktive mit der inaktiven Integration. Die drei Differenzen in Millisekunden beziehen sich auf p95. Die letzte Spalte zählt einzelne verspätete Automationen in allen vier Phasen. Diese Zusatzmessungen gehen nicht in die sechs regulären Zeitreihen ein.

| HA und Lauf | Vergleich | Automation | Takt | Empfänger | Einzelaktionen über 50 ms |
|---|---|---:|---:|---:|---:|
| 2026.12.2 · 1 | Mit FRIDAY | -2,543 | 1,900 | 0,375 | 0 |
| 2026.12.2 · 1 | Kontrolle | 3,085 | -0,080 | -0,005 | 1 |
| 2026.12.2 · 2 | Mit FRIDAY | 6,295 | 5,389 | 5,051 | 0 |
| 2026.12.2 · 2 | Kontrolle | -0,590 | -0,022 | -0,034 | 0 |
| 2026.11.3 · 3 | Mit FRIDAY | 4,372 | 2,781 | 3,305 | 0 |
| 2026.11.3 · 3 | Kontrolle | -17,991 | -9,296 | -9,997 | 0 |
| 2026.11.3 · 4 | Mit FRIDAY | 41,707 | 39,770 | 39,896 | 2 |
| 2026.11.3 · 4 | Kontrolle | 32,409 | 23,618 | 23,593 | 0 |

~~~bash
FRIDAY_LATENCY_DETAIL=1 FRIDAY_LATENCY_AA=1 python -m pytest -qs -p no:cov tests/test_responsiveness.py::test_event_loop_responsiveness
~~~

## Reproduktion

Die vier Befehle starten getrennte Läufe. Der letzte Befehl für den Spitzenversuch meldet bei Überlast einen Testfehler.

~~~bash
python tools/measure_p07.py --plan regular --output /tmp/friday-regular-21
python -m pytest -qs -p no:cov tests/bench_v022.py tests/bench_stress_022.py
P07_LONG=1 P07_SUSTAINED=1 python -m pytest -qs -p no:cov tests/probe_p07_022.py
P07_LONG=1 python -m pytest -qs -p no:cov tests/probe_p07_022.py
~~~
