# Last und Speicher im Arbeitsstand 26

**Die isolierte Spitze mit 2.600 Anfragen bestand.** FRIDAY nahm alle Anfragen an. Home Assistant erfasste 2.400 von 2.400 Automationsereignissen und 12.000 von 12.000 Zustandsereignissen. Bei regulärer Last bestanden 5 von 6 Durchläufen. Alle Grenzwerte und bisherigen Prüfskripte blieben unverändert.

Der auffälligste Unterschied bei langen Gesprächen war die Zahl der Python-Speicherbereinigungen. In den aktiven Abschnitten der isolierten Lastprobe sank sie von 1.168 auf 281. Das p99 der Automationsverzögerung mit FRIDAY sank von 161,715 auf 58,654 ms. Beim p95 stieg die absolute Verzögerung von 9,102 auf 10,287 ms. Die Ergebnisse reichen für einen Laborvergleich. Der reproduzierbare Nachweis auf dem Raspberry Pi steht aus.

[Messdaten und Quellprüfsummen](PRUEFLAEUFE-v0.2.2-26.json) · [Testumfang](TESTBERICHT-v0.2.2.md#arbeitsstand-26) · [Stand 25](LEISTUNG-v0.2.2-25.md) · [Vergleich auf dem Pi](Pi-Vergleich-v0.2.2.md#vergleich-für-stand-26)

## Spitzenlast und Dauerlast

Die Langversuche liefen mit HA 2026.12.2, Python 3.14.10 und Linux x86-64 auf den logischen CPUs 0 und 1. Eine isolierte Messung läuft ohne andere von uns gestartete Testreihen. Auf zwei äußere Referenzphasen und zwei innere aktive Phasen entfallen je 30 Sekunden. In der Spitze erhält FRIDAY 2.000 Lichtanfragen in einem fortgesetzten Gespräch und 600 neue Fragen an einen lokalen Testanbieter. Die Dauerlast umfasst 400 Lichtanfragen und 24 Modellfragen.

Alle Zeitwerte sind in Millisekunden. Die Grenze von 50 ms bezieht sich auf die Differenz der p95-Werte mit und ohne FRIDAY. Sie gilt für alle drei Messgrößen. Für den bisherigen Spitzenversuch gilt zusätzlich die unveränderte Forderung nach null Ablehnungen.

| Messung | Abgewiesen | p95 Automation ohne | p95 mit | Differenz | Takt zusätzlich | Empfänger zusätzlich | Bestanden |
|---|---:|---:|---:|---:|---:|---:|---|
| 25 isoliert | 0 | 3,397 | 9,102 | 5,705 | 2,854 | 3,280 | ja |
| 26 Spitze parallel | 0 | 21,131 | 60,718 | 39,587 | 41,026 | 40,201 | ja |
| 26 Dauerlast parallel | 0 | 13,629 | 11,534 | -2,095 | -1,564 | -2,091 | ja |
| 26 Spitze isoliert | 0 | 23,100 | 10,287 | -12,814 | -11,128 | -12,170 | ja |

Im isolierten Lauf mit Stand 26 lag die Referenz bei 23,100 ms und damit deutlich höher als beim neuen Vergleichslauf mit Stand 25. Die negative Differenz ist kein Beleg dafür, dass FRIDAY Home Assistant beschleunigt. Im [früheren Versuch mit Stand 25](LEISTUNG-v0.2.2-25.md) lag die zusätzliche Automationsverzögerung bei 51,540 ms, in der Wiederholung hier bei 5,705 ms. Aus einzelnen Läufen lässt sich keine stabile Latenzgarantie ableiten.

Die beiden Parallelmessungen stammen aus Zwischenständen während der Funktionsprüfungen. In der parallelen Spitze betrug die absolute Verzögerung mit FRIDAY am p95 rund 60,7 ms. Die Differenz zur ebenfalls belasteten Referenz lag bei 39,587 ms. Die isolierte Schlussmessung und die regulären Läufe verwendeten den endgültigen Integrationscode einschließlich der Recorder-Korrektur.

### Einzelspitzen und Speicherbereinigung

Die Tabelle erfasst nur die aktiven Abschnitte. Sie zeigt die absoluten Verzögerungen mit FRIDAY und zusätzlich die Zahl der Einzelereignisse über 50 ms. Speicherbereinigungen können Daten aus dem gesamten Prozess betreffen. Die Zeitwerte überschneiden sich und dürfen nicht addiert werden.

| Messung | p99 Automation | Maximum | Über 50 ms | Bereinigungen | Summe in ms | Längste in ms | Prozess-CPU in s |
|---|---:|---:|---:|---:|---:|---:|---:|
| 25 isoliert | 161,715 | 472,445 | 53 | 1168 | 1515,275 | 468,905 | 15,146 |
| 26 Spitze parallel | 251,859 | 566,245 | 137 | 286 | 1123,057 | 552,067 | 13,527 |
| 26 Dauerlast parallel | 55,436 | 183,863 | 34 | 70 | 101,233 | 11,643 | 7,737 |
| 26 Spitze isoliert | 58,654 | 325,068 | 30 | 281 | 591,665 | 323,824 | 14,313 |

Der gesamte isolierte Prüfprozess erreichte maximal 237,1 MiB residenten Speicher. Über 128,55 Sekunden einschließlich Start, Referenzphasen, Home Assistant und pytest waren es 24,36 % eines CPU-Kerns. Die Werte stammen aus der Prozessabrechnung nach dem Lauf. Für die RAM- und CPU-Budgets der Integration braucht es zusätzlich gepaarte Messungen auf dem Pi. Der installierbare Ordner enthält 1.729.752 Byte einschließlich Oberfläche und Übersetzungen.

## Reguläre Messungen

Die drei Versuche je HA-Version liefen nacheinander ohne Abdeckungsmessung und ohne parallel gestartete Prüfreihen. Jeder Lauf startet einen frischen Python-Prozess.

| HA-Version | Lauf | p95 Automation ohne | p95 mit | Differenz | Takt zusätzlich | Empfänger zusätzlich | Bestanden |
|---|---:|---:|---:|---:|---:|---:|---|
| 2026.11.3 | 1 | 1,976 | 47,541 | 45,565 | 45,503 | 44,236 | ja |
| 2026.11.3 | 2 | 2,595 | 107,142 | 104,546 | 95,909 | 96,266 | nein |
| 2026.11.3 | 3 | 26,733 | 4,698 | -22,035 | -20,082 | -20,424 | ja |
| 2026.12.2 | 1 | 2,237 | 4,660 | 2,422 | 0,864 | 0,373 | ja |
| 2026.12.2 | 2 | 2,305 | 4,821 | 2,516 | 2,644 | 2,422 | ja |
| 2026.12.2 | 3 | 2,591 | 26,710 | 24,119 | 20,532 | 19,975 | ja |

Der größte zusätzliche Automationswert lag bei 104,546 ms. Die größte Zunahme über alle drei Messgrößen betrug 104,546 ms.

Im zweiten regulären Lauf auf HA 2026.11.3 überschritt die zusätzliche Automationsverzögerung den Grenzwert um 54,546 ms. Die beiden anderen Messgrößen lagen ebenfalls über der Grenze. Alle drei Durchläufe unter HA 2026.12.2 bestanden. Im anschließenden instrumentierten Vergleich unter HA 2026.11.3 betrug die Differenz der Automation mit FRIDAY 6,681 ms, bei in beiden Abschnitten entladener Integration −15,704 ms. Der Ausreißer trat dort nicht erneut auf. Seine Ursache ist offen. Die ursprüngliche Wertung bleibt unverändert.

## Wo der Aufwand entsteht

Die [Zusatzprüfung](../tests/probe_gc_chat_022.py) führt in einem separaten Prozess 2.000 gleiche Fragen zu einer simulierten Leuchte aus. Die Standardprüfung mit 2.600 Anfragen bleibt davon unabhängig. Der feste Agent läuft bei entladener FRIDAY-Integration und verwendet wie FRIDAY die native Verlaufsansicht. Die direkte Kontrollmessung durchläuft FRIDAY ohne die Anzeige. Jede native Reihe behält am Ende 4.001 Beiträge einschließlich Systembeitrag. Insgesamt werden über vier Millionen Einträge für die Verlaufsansichten verarbeitet.

Die Messung verwendet die Thread-CPU-Zeit. Die letzte Spalte zählt die Bereinigungen, die während der Aufbereitung der Ansicht begannen. Das bestimmt den Zeitpunkt und den Codepfad. Es lässt sich daraus nicht ableiten, wem alle bereinigten Objekte gehörten. Die Standardeinstellungen der Speicherbereinigung wurden beibehalten.

| Variante | CPU gesamt in ms | Davon Antwort in ms | Davon Ansicht in ms | Bereinigungen bei der Anzeige |
|---|---:|---:|---:|---:|
| Feste Antwort, FRIDAY entladen | 1690,820 | 15,355 | 1447,046 | 977 |
| Stand 25, HA-Verlauf | 2248,306 | 817,360 | 1185,630 | 1001 |
| Stand 25, direkter Aufruf | 761,132 | 719,509 | 0,000 | 0 |
| Zwischenstand mit erster Anzeigefassung | 1230,992 | 693,391 | 390,320 | 26 |
| Stand 26, HA-Verlauf | 1854,179 | 1034,852 | 572,210 | 19 |
| Stand 26, direkter Aufruf | 432,667 | 403,635 | 0,000 | 0 |
| Stand 26, HA 2026.11.3 | 1595,556 | 804,934 | 574,785 | 23 |

Bei einer normalen Textantwort sind Rolle, Agentenkennung, Zeitpunkt und Text fest. Stand 26 verwendet diese Felder in einer schreibgeschützten Darstellung für genau diesen HA-Beitrag. Jeder neue Auftrag erhält weiterhin eine eigene Antwort nach den vorgesehenen Prüfungen. Alte Ansichten ändern sich auch nach einem Zustandswechsel nicht. Ein Empfänger, der die Anzeigefelder bearbeiten möchte, muss eine eigene Kopie erstellen. Die Integration speichert keine zweite Gesprächsliste. Sie verändert weder den Lebenszyklus des HA-Verlaufs noch die prozessweiten Regeln zur Speicherbereinigung. Home Assistant verarbeitet bei einem langen Gespräch weiterhin eine wachsende Liste von Beiträgen.

Die direkte JSON-Darstellung enthält jetzt alle Dataclass-Felder einschließlich der Rolle. Für die eigentliche öffentliche HA-Ansicht wird die Feldmenge mit dem ursprünglichen Antworttyp verglichen. Private Markierungen werden dort nicht ausgegeben. Die vorhandenen Auftrags-, Berechtigungs- und Wiederholungsprüfungen sind davon unabhängig.

In der zusätzlichen [Messreihe mit 1.000 Zielen](../tests/probe_turn_cost_022.py) sank der Median der drei jeweiligen CPU-Mediane für eine Zustandsfrage ohne Diagnose von 962,04 auf 606,50 µs und mit Diagnose von 891,42 auf 858,82 µs. Die beiden Fassungen liefen nacheinander. Die Schwankung der Testumgebung begrenzt die Aussagekraft. Die getrennte Uhrmessung enthält auch die Arbeit von HA.

## Zusätzlicher Speicher der Darstellung

Die [Speicherprobe](../tests/probe_reply_memory_022.py) zählt Python-Zuweisungen für 2.000 unterschiedliche Antwortobjekte. Die Texte werden vor Messbeginn vorbereitet. Anschließend wird eine gemeinsame Ansicht genau dieser Antworten erstellt. Zum Vergleich werden die Varianten in umgekehrter Reihenfolge wiederholt. Die Probe erfasst weder die komplette HA-Instanz noch die Liste der Nutzertexte.

| HA-Version | Reihenfolge | Antworten vorher in Byte | Antworten neu in Byte | Zusätzliche Ansicht vorher | Zusätzliche Ansicht neu |
|---|---|---:|---:|---:|---:|
| 2026.11.3 | Bisherige zuerst | 352128 | 720128 | 381984 | 16128 |
| 2026.11.3 | Neu zuerst | 352128 | 720128 | 370488 | 16128 |
| 2026.12.2 | Bisherige zuerst | 352128 | 720128 | 381984 | 16128 |
| 2026.12.2 | Neu zuerst | 352192 | 720592 | 374616 | 16296 |

Pro gespeicherter Antwort bleiben dadurch rund 184 Byte zusätzlich belegt. Bei 2.000 Antworten sind das rund 359 KiB. Die Ausgaben selbst werden nicht als neue Zeichenketten kopiert. Beim erneuten Anzeigen muss Home Assistant wesentlich weniger kurzlebige Objekte anlegen. Die Kosten einer vollständigen Ansicht einschließlich der Antwortobjekte liegen in beiden Varianten nahe beieinander. Diese Messung gilt für einfache Antworten. Modellmarkierungen und aktive Streams behalten ihr bisheriges Format.

## Lokale Anfragen und Kontingente

Je Diagnosezustand wurden drei Wiederholungen mit 1.000 Zielen geprüft. Angegeben ist jeweils der höchste lokale p95 in Millisekunden. Die Grenzwerte bleiben bei unter 250 ms für die lokale Verarbeitung und höchstens 3.000 ms für die bestätigte Schaltung. Die Zusatzmessungen fanden während der Entwicklung unter Nebenlast statt. Die Anbieter sind simuliert.

| HA-Version | Normal | Kalt | Modellwarteschlange voll | Offline |
|---|---:|---:|---:|---:|
| 2026.11.3 | 3,049 | 22,134 | 2,748 | 3,768 |
| 2026.12.2 | 14,469 | 39,134 | 3,017 | 4,964 |

Beide HA-Versionen bestanden je 30 Kapazitätsprüfungen. Alle 640 Leseanfragen, 96 Modellanfragen und der anschließende einzelne Schaltauftrag gelangen. Der Test blockiert auch den Modelltransport, um wartende Anfragen tatsächlich zu erzeugen. Das Gesprächsfenster bleibt bei 20 Paarverweisen, der Sitzungsspeicher bei 32 Gesprächen und der exakte Wiederholungsschutz bei maximal 512 Kennungen. Diese Grenzen betreffen die eigene Verwaltung der Integration.

| HA-Version | Abschnitt | Anfragen | Sitzungen | Exakte Kennungen | Strukturgröße in Byte | Thread-CPU in ms |
|---|---|---:|---:|---:|---:|---:|
| 2026.11.3 | Lesen | 640 | 1 | 96 | 99574 | 470,508 |
| 2026.11.3 | Wissen | 96 | 32 | 160 | 189603 | 206,377 |
| 2026.11.3 | Schalten | 1 | 32 | 161 | 190288 | 1,864 |
| 2026.12.2 | Lesen | 640 | 1 | 96 | 99574 | 340,513 |
| 2026.12.2 | Wissen | 96 | 32 | 160 | 189603 | 164,490 |
| 2026.12.2 | Schalten | 1 | 32 | 161 | 190288 | 2,127 |

## Reproduktion

Die [Anleitung für den Vergleich auf dem Pi](Pi-Vergleich-v0.2.2.md#vergleich-für-stand-26) beschreibt die isolierten Hauptläufe. Für den Vergleich mit Stand 25 wird nur die neue Diagnose-Datei `probe_gc_chat_022.py` zusätzlich ins Testverzeichnis der unveränderten Vorversion kopiert. Jeder Einzellauf verwendet einen neuen Prozess im jeweiligen Projektverzeichnis.

~~~bash
python -m pytest -qs -p no:cov 'tests/probe_gc_chat_022.py::test_history_attribution[fixed]'
python -m pytest -qs -p no:cov 'tests/probe_gc_chat_022.py::test_history_attribution[friday]'
python -m pytest -qs -p no:cov 'tests/probe_gc_chat_022.py::test_history_attribution[direct]'
python -m pytest -qs -p no:cov tests/probe_reply_memory_022.py
python -m pytest -qs -p no:cov tests/test_v022_public_reply.py tests/test_v022_recorder_capacity.py
~~~

Die offiziellen Beschreibungen zu [ConversationEntity](https://contributors.home-assistant.io/core/entities/conversation/), [Python-Speicherbereinigung](https://docs.python.org/3.14/library/gc.html#gc.callbacks) und [verzögert ausgeführten Abschlussfunktionen](https://docs.python.org/3.14/library/asyncio-future.html#asyncio.Future.add_done_callback) ergänzen die Messungen. Maßgeblich für die Kompatibilitätsprüfung sind die installierten HA-Versionen. Es wurde kein HA-Core-Code geändert.
