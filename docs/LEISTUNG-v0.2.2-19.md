# Last und Reaktionszeiten in Stand 19

**4 von sechs regulären Durchläufen bestanden.** Die separate Dauerlast umfasst 424 Anfragen. Der Spitzenlasttest überschritt die Zeitvorgabe und wies Anfragen ab. Die Integration begrenzt die Zahl offener Gespräche und speichert Kennungen bereits angenommener Anfragen. Alle Grenzwerte blieben unverändert.

[Messdaten und Quellprüfsummen](PRUEFLAEUFE-v0.2.2-19.json) · [Vorheriger Stand](LEISTUNG-v0.2.2-18.md) · [Wiederholung auf dem Pi 5](Pi-Vergleich-v0.2.2.md)

## Regulärer Vergleich

Alle Angaben in Millisekunden. Die Differenz ist das 95. Perzentil mit FRIDAY abzüglich desselben Perzentils ohne FRIDAY. Die beiden letzten Messspalten zeigen diese Differenz für den regelmäßigen Takt der Ereignisschleife und für den Empfänger von Zustandsänderungen. Ein negativer Wert entsteht, wenn die Referenz in diesem Lauf langsamer war. Er belegt keine Beschleunigung durch die Integration.

| Home Assistant | Lauf | Automation ohne | Automation mit | Differenz | Takt | Empfänger | Lauf bestanden |
|---|---:|---:|---:|---:|---:|---:|---|
| 2026.11.3 | 1 | 3,237 | 80,466 | 77,228 | 66,153 | 65,722 | nein |
| 2026.11.3 | 2 | 99,522 | 32,580 | -66,942 | -51,809 | -51,682 | ja |
| 2026.11.3 | 3 | 2,221 | 286,956 | 284,735 | 292,082 | 287,030 | nein |
| 2026.12.2 | 1 | 2,165 | 22,235 | 20,070 | 11,110 | 11,086 | ja |
| 2026.12.2 | 2 | 9,816 | 5,375 | -4,441 | -9,639 | -9,712 | ja |
| 2026.12.2 | 3 | 75,334 | 5,612 | -69,723 | -62,231 | -62,181 | ja |

Bei HA 2026.11.3 überschritten zwei Läufe mit 77,228 und 284,735 ms zusätzlicher Verzögerung für Automationen die Grenze von 50 ms. Die größte Abweichung im regelmäßigen Takt der Ereignisschleife lag bei 292,082 ms. Alle drei Läufe auf 2026.12.2 blieben innerhalb der Vorgaben. In Stand 18 gab es in zwei Läufen Überschreitungen mit 246,190 und 60,568 ms bei Automationen. Diese bleiben in der vorherigen Messreihe dokumentiert. Die Streuung im Labor und die fehlende Vergleichsmessung auf dem Zielgerät erlauben keine verlässliche Ursachenzuordnung. Gemessen wurde unter Linux x86-64 mit Python 3.14.10 und synthetischen Testdiensten.


## CO₂-Abfrage bei großen Verzeichnissen

Die folgenden p95-Werte in Millisekunden stammen aus dem Test mit automatisch zugeordneten Sensoren. Bei zehn Messungen pro Größe entspricht p95 nach der festgelegten Auswertung dem längsten Einzelwert. Die Vorgabe liegt unter 250 ms.

| Home Assistant | Lauf | 1.000 Ziele | 3.000 Ziele | 8.000 Ziele | 10.000 Ziele |
|---|---:|---:|---:|---:|---:|
| 2026.11.3 | 1 | 11,76 | 23,48 | 57,82 | 92,60 |
| 2026.11.3 | 2 | 10,58 | 22,01 | 47,73 | 65,09 |
| 2026.11.3 | 3 | 7,15 | 16,70 | 47,90 | 60,68 |
| 2026.12.2 | 1 | 10,88 | 22,88 | 236,83 | 79,53 |
| 2026.12.2 | 2 | 12,04 | 22,14 | 163,83 | 77,62 |
| 2026.12.2 | 3 | 13,13 | 23,52 | 201,39 | 78,57 |

Zusätzliche Einzelversuche mit Zeitmessung und Beobachtung der Speicherbereinigung unter HA 2026.12.2 zeigen jeweils die langsamste der zehn Antworten bei 10.000 Zielen. Die letzte Spalte bezieht sich auf den vollständigen zugehörigen Test.

| Lauf | Dauer in ms | CPU-Zeit in ms | Größte Lücke in ms | Speicherbereinigung in ms | Bestanden |
|---|---:|---:|---:|---:|---|
| 1 | 50,085 | 50,077 | 5,295 | 0,000 | ja |
| 2 | 48,145 | 48,209 | 5,057 | 0,000 | ja |
| 3 | 41,098 | 41,124 | 4,860 | 0,000 | ja |

## Lokale Anfragen

Höchster p50 und p95 einer Einzelkategorie über drei Wiederholungen mit 1.000 Zielen. Die letzten drei Spalten zeigen den jeweils größten lokalen p95, während ein simulierter Anbieter kalt startet, ausgelastet oder offline ist. Das Ziel bleibt unter 250 ms. Die Werte sagen nichts über die Antwortzeit des echten Sprachmodells aus.

| Home Assistant | Diagnose | p50 | p95 | Kalt | Ausgelastet | Offline |
|---|---|---:|---:|---:|---:|---:|
| 2026.11.3 | aus | 1,109 | 1,676 | 12,089 | 1,484 | 1,969 |
| 2026.11.3 | an | 1,181 | 3,119 | 17,058 | 5,135 | 1,614 |
| 2026.12.2 | aus | 1,239 | 3,189 | 11,938 | 1,717 | 13,674 |
| 2026.12.2 | an | 1,342 | 3,754 | 17,288 | 3,161 | 3,335 |

## Dauerlast und Spitzenlast auf HA 2026.12.2

In beiden Versuchen liefen vier Phasen in der Reihenfolge Referenz, FRIDAY, FRIDAY, Referenz. Die beiden Referenzphasen und die beiden aktiven Phasen liefern jeweils 2.400 Messungen der Automation. Beide Langversuche liefen parallel zu Funktionstests auf demselben Testrechner. Der CPU-Vergleich belegte zeitweise denselben Kern wie der Spitzenversuch. Die kurzen Messreihen folgten nacheinander und überschnitten sich teilweise mit den letzten Funktionstests. Die Messwerte stammen aus dieser Testumgebung.

| Last | Anfragen | Angenommen | Abgewiesen | p95 ohne | p95 mit | Differenz | Maximum ohne | Maximum mit |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Dauerlast | 424 | 424 | 0 | 6,092 | 9,892 | 3,800 | 297,242 | 93,279 |
| Spitzenlast | 2600 | 512 | 2088 | 8,137 | 103,178 | 95,041 | 131,627 | 575,062 |

Von 2.600 Anfragen unter Spitzenlast erhielten 1519 Lichtanfragen und 569 Modellanfragen eine Überlastantwort. Beim ersten abgewiesenen Modellaufruf waren 32 Gesprächsplätze und 140 Kennungen belegt. Bei der ersten abgewiesenen Lichtanfrage waren es 32 Plätze und 512 Kennungen. Beim ersten abgewiesenen Lichtbefehl in der zweiten aktiven Phase waren bereits 512 Kennungen gespeichert. Der [Schutz gegen Wiederholung](../custom_components/friday_local/context.py) hält angenommene Kennungen 120 Sekunden vor. Ist der Speicher dafür voll, werden neue Anfragen abgewiesen. Das ist eine Grenze der Integration. Der Versuch verlangt null Ablehnungen. Die abgelehnten Anfragen bleiben bei der Bewertung der angebotenen Last Fehler.

Der reguläre Test bewertet die p95-Differenz. Einzelne Ausschläge der absoluten Laufzeit können darüber liegen. In den aktiven Spitzenphasen gab es 192 Messungen der Automation über 50 ms. Messungen zu Speicher, CPU, echten Gerätebestätigungen, Modellstart und Zustellung auf dem Pi sowie der 72-Stunden-Lauf stehen weiter aus.


### Kontrollversuch zur Spitzenlast

Der erste Spitzenversuch am korrigierten Stand ergab 95,041 ms zusätzliche Verzögerung für Automationen. Die Wiederholung auf einem eigenen Kern ohne gleichzeitig laufendes CPU-Profil ergab 2,974 ms. Hier wurden 2088 von 2.600 Anfragen abgewiesen. Die Zielvorgabe lautet null Ablehnungen. Die beiden Ergebnisse bleiben getrennt. Auch der zusätzliche Versuch lief auf dem gemeinsam genutzten Laborrechner.

## CPU-Kosten der Frage nach einem Lichtzustand

Vier Durchgänge mit Stand 18 und vier Durchgänge mit Stand 19 verwendeten denselben CPU-Kern und dieselbe [Profilprüfung](../tests/probe_profile_022.py) unter Home Assistant 2026.12.2. Die Reihenfolge war zweimal 18, 19, 19, 18. Jede aktive Phase enthält 20 Fragen nach dem Flurlicht. Pro Stand sind das 160 Anfragen. Die Zahlen sind der Median der acht Phasenmittelwerte pro Stand in Millisekunden. Sie enthalten die CPU-Zeit untergeordneter Aufrufe. Die Zeilen überlappen sich.

| Modul und Funktion | Stand 18 | Stand 19 | Rückgang |
|---|---:|---:|---:|
| `router.py` · `route` | 3,261 | 0,922 | 71,7 % |
| `intents.py` · `clean` | 0,531 | 0,204 | 61,6 % |
| `context.py` · `context_size` | 1,347 | 0,882 | 34,5 % |
| `runtime.py` · `_process` | 4,502 | 2,095 | 53,5 % |

Der Aufruf zur Textbereinigung kam früher siebenmal und jetzt zweimal pro Frage vor. Die Größe des Kontexts wird nach wie vor dreimal geprüft. Bei den ersten beiden Prüfungen können bereits gezählte einfache Werte zunächst mehrfach in die Obergrenze eingehen. Würde diese Schätzung zu einer Ablehnung führen, erfolgt eine vollständige Zählung mit Erkennung geteilter Werte. Die Abschlussprüfung arbeitet immer exakt. Die Grenze bleibt 64 KiB.

Die Profilierung selbst erzeugt Aufwand. Der Versuch mit dem alten Stand verfehlte in zwei von vier Durchläufen die Zeitvorgabe, der mit dem neuen Stand bestand viermal. Die Auswertung enthält auch die beiden fehlgeschlagenen Messungen. Parallel liefen weitere Tests. Diese CPU-Zahlen beschreiben die konkrete Frage und keine allgemeine Reaktionszeit. Die ursprüngliche Einzelverzögerung aus Stand 18 ist damit nicht abschließend erklärt.

~~~bash
python -m pytest -qs -p no:cov tests/probe_profile_022.py
~~~


## Zusätzliche Kurzläufe mit Zeitprotokoll

Die Kontrolle vergleicht zwei Phasen ohne aktive Integration. Die anderen Zeilen messen die Differenz zwischen aktivem und inaktivem Zustand. Die drei Differenzen in Millisekunden beziehen sich auf p95. Die letzte Spalte zählt einzelne verspätete Automationen in allen vier Phasen. Diese Zusatzmessungen gehen nicht in die sechs regulären Zeitreihen ein.

| HA und Lauf | Vergleich | Automation | Takt | Empfänger | Einzelaktionen über 50 ms |
|---|---|---:|---:|---:|---:|
| 2026.12.2 · 1 | Mit FRIDAY | 4,325 | 2,084 | 2,618 | 0 |
| 2026.12.2 · 1 | Kontrolle | 1,756 | 0,054 | 0,068 | 0 |
| 2026.12.2 · 2 | Mit FRIDAY | 2,571 | 0,816 | -0,265 | 0 |
| 2026.12.2 · 2 | Kontrolle | 0,387 | 0,029 | 0,037 | 0 |
| 2026.11.3 · 3 | Mit FRIDAY | 1,488 | 0,950 | 0,546 | 0 |
| 2026.11.3 · 3 | Kontrolle | 0,371 | 0,014 | 0,017 | 0 |
| 2026.11.3 · 4 | Mit FRIDAY | 4,857 | 1,000 | 0,491 | 0 |
| 2026.11.3 · 4 | Kontrolle | 0,411 | 0,051 | 0,028 | 0 |

~~~bash
FRIDAY_LATENCY_DETAIL=1 FRIDAY_LATENCY_AA=1 python -m pytest -qs -p no:cov tests/test_responsiveness.py::test_event_loop_responsiveness
~~~

## Reproduktion

Die vier Befehle starten getrennte Läufe. Der letzte Befehl für den Spitzenversuch meldet bei Überlast einen Testfehler.

~~~bash
python tools/measure_p07.py --plan regular --output /tmp/friday-regular-19
python -m pytest -qs -p no:cov tests/bench_v022.py tests/bench_stress_022.py
P07_LONG=1 P07_SUSTAINED=1 python -m pytest -qs -p no:cov tests/probe_p07_022.py
P07_LONG=1 python -m pytest -qs -p no:cov tests/probe_p07_022.py
~~~
