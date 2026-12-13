# Laufzeiten und Ressourcen im Arbeitsstand 25

**Fünf von sechs regulären Messungen bestanden. Auch die isolierte Spitze lag über der Grenze.** In einem Lauf unter HA 2026.12.2 stieg die zusätzliche p95-Verzögerung einer Automation auf 190,470 ms. Erlaubt sind 50 ms für jede der drei Messgrößen. Im isolierten Spitzenlauf nahm FRIDAY alle 2.600 Anfragen an. Die Automationsdifferenz lag mit 51,540 ms um 1,540 ms über der Grenze. Die Zeitvorgabe bleibt offen.

[Messdaten einschließlich Fehlversuchen](PRUEFLAEUFE-v0.2.2-25.json) · [Testablauf](../tests/probe_p07_022.py) · [Vergleich auf dem Pi](Pi-Vergleich-v0.2.2.md#vergleich-für-stand-25)

## Reguläre Messungen ohne parallele Testprogramme

Jeder Vergleich verwendet den unveränderten Test in einem frischen Prozess. Die Messreihen wechseln zwischen zwei äußeren Referenzphasen und zwei inneren Phasen mit FRIDAY. Die Differenzen in Millisekunden sind p95 mit FRIDAY abzüglich p95 der Referenz. Negative Werte können durch Schwankungen der Referenz entstehen. Die lokale Testumgebung läuft unter Linux x86-64 und Python 3.14.10.

| Home Assistant | Lauf | Automation ohne | Automation mit | Differenz | Taktdifferenz | Empfängerdifferenz | Bestanden |
|---|---:|---:|---:|---:|---:|---:|---|
| 2026.11.3 | 1 | 31,910 | 6,445 | -25,464 | -19,233 | -17,035 | ja |
| 2026.11.3 | 2 | 2,424 | 5,320 | 2,896 | 2,326 | 2,099 | ja |
| 2026.11.3 | 3 | 2,425 | 6,773 | 4,348 | 0,684 | 0,714 | ja |
| 2026.12.2 | 1 | 2,693 | 193,162 | 190,470 | 201,596 | 191,638 | nein |
| 2026.12.2 | 2 | 33,195 | 4,768 | -28,427 | -15,939 | -16,468 | ja |
| 2026.12.2 | 3 | 75,205 | 4,310 | -70,896 | -77,873 | -81,891 | ja |

Der erste reguläre Versuch unter HA 2026.12.2 überschritt die Grenze beim Takt um 151,596 ms. In diesem Versuch war die Detailaufzeichnung abgeschaltet. Dem Ausreißer kann daher rückwirkend keine einzelne Ursache zugeordnet werden.

## Dauerlast und Spitzenlast

Alle langen Messungen liefen unter HA 2026.12.2 mit CPU-Zuordnung 0 und 1. Der aktuelle Code sowie Stand 24 wurden in derselben Umgebung mit demselben Testskript geprüft. Angegeben sind die drei zusätzlichen p95-Verzögerungen in ms und die Zahl der beobachteten Automationsereignisse unter FRIDAY. Die Spitze enthält 2.000 Lichtanfragen und 600 Modellfragen, verteilt auf zwei aktive Abschnitte von je 30 Sekunden. In der Dauerlast sind es 400 Lichtanfragen und 24 Modellfragen.

| Messung | Anfragen | Abgewiesen | Ereignisse | Automation | Takt | Empfänger | Bestanden |
|---|---:|---:|---:|---:|---:|---:|---|
| 24 isoliert | 2.600 | 0 | 2400 | 6,069 | 2,922 | 3,065 | ja |
| 25 Dauerlast parallel | 424 | 0 | 2400 | 6,674 | 7,216 | 7,353 | ja |
| 25 Spitzenlast parallel | 2.600 | 0 | 2400 | 100,247 | 104,042 | 103,228 | nein |
| 25 Spitzenlast mit Überschneidung | 2.600 | 0 | 2400 | 54,472 | 56,875 | 55,672 | nein |
| 25 Spitzenlast isoliert | 2.600 | 0 | 2400 | 51,540 | 52,272 | 52,202 | nein |

Der erste Spitzenversuch mit Stand 25 lief parallel zur Funktionsprüfung. Beim zweiten Versuch liefen noch kleinere Wiederholungsgruppen sowie zusätzliche Prüfungen. Die interne Kennung `isolated25` bezeichnet diesen zweiten Versuch. Er ist in der Tabelle wegen dieser Überschneidung ausdrücklich gesondert ausgewiesen. Erst `clean25` begann nach dem Ende aller anderen Testreihen. Beim Vergleich mit Stand 24 ist nur dieser letzte Versuch als isolierte Messung zu verwenden.

Im isolierten Versuch erfasste HA 12.000 Zustandsereignisse und 2.400 Automationsereignisse. Die Automationsverzögerung mit FRIDAY betrug 56,000 ms am p95 und 265,411 ms am p99. Der Höchstwert betrug 518,098 ms. In den aktiven Phasen lagen 132 Einzelereignisse über 50 ms. Diese absoluten Einzelwerte sind getrennt von der zusätzlichen p95-Verzögerung zu bewerten. Die längste gemessene Python-Speicherbereinigung in den aktiven Phasen dauerte 508,485 ms. In der ersten aktiven Phase überschnitt sich die Speicherbereinigung mit einer langsamen Automation um bis zu 507,018 ms, in der zweiten um bis zu 294,821 ms. Das ist ein Anhaltspunkt für weitere Messungen. Aus dem Vergleich von je einem isolierten Lauf pro Stand lässt sich weder der Anteil der geänderten Sprachverarbeitung noch der Anteil der Testumgebung bestimmen.

Der gesamte Testprozess einschließlich Python-Start, HA, pytest und Referenzphasen erreichte maximal 237,9 MiB residenten Speicher. Die CPU-Zeit betrug 36,00 s bei 127,22 s Laufzeit. Das entspricht im Mittel 28,29 % eines CPU-Kerns. Die Werte stammen aus der Prozessabrechnung nach dem Lauf. Für die Mehrkosten der Integration auf dem Pi fehlen die gepaarten Prozessmessungen.

## Separate Diagnose unter HA 2026.12.2

Zur Eingrenzung des Ausreißers wurden die Standardmessung und ein zusätzlicher Vergleich mit in beiden Abschnitten entladener Integration mit Detailaufzeichnung ausgeführt. Diese instrumentierten Werte ersetzen keine reguläre Messung.

| Bedingung | Automation zusätzlich in ms | Takt zusätzlich in ms | Empfänger zusätzlich in ms | Längste Speicherbereinigung in ms |
|---|---:|---:|---:|---:|
| Mit FRIDAY | 26,063 | 23,416 | 25,388 | 1,398 |
| Kontrolle ohne FRIDAY | -0,142 | -7,011 | -6,976 | 11,025 |

Der Kontrolllauf zeigt die Streuung dieser Messung. Er erklärt die Abweichung im früheren regulären Lauf nicht abschließend.

## Lokale Anfragen und Kapazitätsgrenzen

Alle 30 Kapazitätsprüfungen bestanden auf beiden HA-Versionen. Die Modellprüfung blockiert den simulierten Transport und füllt die Warteschlange tatsächlich. Die Tests prüfen unter anderem weiter mögliche lokale Abfragen, Aktionen und den Abbruch, die Ablehnung zusätzlicher Arbeit, die Freigabe der Plätze, konkurrierende Wiederholungen und den Entzug von Rechten. Auf beiden Systemen beantwortete FRIDAY in der Kapazitätsfolge 640 Leseanfragen, 96 Modellfragen und genau einen anschließenden Geräteauftrag.

Die folgende Tabelle zeigt den jeweils höchsten lokalen p95 in Millisekunden aus drei Wiederholungen je Diagnosezustand mit 1.000 Zielen. Die Leistungsgrenze liegt bei unter 250 ms. Die Versuche liefen mit Nebenlast. Sie messen lokale Antworten bei unterschiedlichen Anbieterzuständen. Die Laufzeit eines echten Modells ist weiterhin offen.

| HA-Version | Normal | Kalt | Warteschlange voll | Offline |
|---|---:|---:|---:|---:|
| 2026.11.3 | 5,878 | 20,201 | 3,609 | 2,139 |
| 2026.12.2 | 51,103 | 20,480 | 39,820 | 27,300 |

Die Speichermessung umfasst die vom Kapazitätstest erfassten Python-Datenstrukturen nach dem jeweiligen Abschnitt. Gemeinsame Objekte zählen einmal. Die CPU-Zeit ist die aufsummierte Threadzeit des Abschnitts. Unveränderte Grenzen gelten auch für die Bestätigung von Schaltungen mit höchstens 3.000 ms am p95, den Speicher, CPU, Berechtigungen und Lebenszyklus.

| HA-Version | Abschnitt | Anfragen | Sitzungen | Exakte Kennungen | Speicher in Byte | CPU in ms |
|---|---|---:|---:|---:|---:|---:|
| 2026.11.3 | Lesen | 640 | 1 | 96 | 99498 | 363,278 |
| 2026.11.3 | Wissen | 96 | 32 | 160 | 188039 | 308,978 |
| 2026.11.3 | Schalten | 1 | 32 | 161 | 188724 | 22,342 |
| 2026.12.2 | Lesen | 640 | 1 | 96 | 99498 | 304,477 |
| 2026.12.2 | Wissen | 96 | 32 | 160 | 188039 | 137,056 |
| 2026.12.2 | Schalten | 1 | 32 | 161 | 188724 | 1,741 |

Die Last- und Sprachskripte sowie die bisherigen Schwellen sind unverändert. Die Messungen auf echter Zielhardware, die dreimalige isolierte Wiederholung dort und die Langzeitbeobachtung bleiben offen.
