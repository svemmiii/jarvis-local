# FRIDAY Local v0.2.2 · Antwortzeiten in Stand 14

**Fünf der sechs regulären Messungen bestanden.** Unter Home Assistant 2026.12.2 überschritt eine Messung bei den Automationen mit 79,820 ms die Grenze von 50 ms. Der Kontrollversuch kann die Ursache dieses einzelnen Ereignisses nicht nachträglich bestimmen. Die Grenzwerte und das ursprüngliche Prüfprogramm sind unverändert.

[Messdaten](PRUEFLAEUFE-v0.2.2-14.json) · [Vorheriger Stand](LEISTUNG-v0.2.2-13.md) · [Test auf dem Pi 5](Pi-Vergleich-v0.2.2.md)

## Sechs reguläre Messungen

Das [Prüfprogramm](../tests/test_responsiveness.py) vergleicht pro Zeile zwei Zeitfenster mit aktivem FRIDAY mit zwei Zeitfenstern ohne geladene Integration. Die Zahlen sind Differenzen der jeweiligen 95. Perzentile in Millisekunden. Je Zustand werden 240 Takt- und Zustandsereignisse und 48 Automationsereignisse erfasst. Eine negative Differenz ist bei schwankender Auslastung möglich. Für jede Spalte gilt höchstens 50 ms. Es wird kein Mittelwert über die Läufe zur Freigabe verwendet.

| HA | Lauf | Ereignisschleife | Zustandsbeobachter | Automation | Ergebnis |
|---|---:|---:|---:|---:|---|
| 2026.11.3 | 1 | -7,680 | -11,617 | -19,641 | bestanden |
| 2026.11.3 | 2 | 3,586 | 3,501 | 7,229 | bestanden |
| 2026.11.3 | 3 | 1,049 | 1,524 | 4,166 | bestanden |
| 2026.12.2 | 1 | 61,200 | 66,166 | 79,820 | verfehlt |
| 2026.12.2 | 2 | 1,629 | 0,695 | 3,763 | bestanden |
| 2026.12.2 | 3 | 1,825 | 0,811 | 3,352 | bestanden |

Im ersten Lauf unter 2026.12.2 betrug der p95 der Automation 2,228 ms ohne und 82,048 ms mit FRIDAY. In diesem Lauf gibt es keine Einzelaufzeichnung der Ereignisschleife. Deshalb bleibt offen, wie viel der Verzögerung auf FRIDAY selbst entfällt. Beim Einrichten der Laborumgebung wurden unter anderem Fehler bei der Netzwerkermittlung protokolliert. Der fehlgeschlagene Test hat die Zeitgrenze überschritten. Ein Zusammenhang mit den Netzwerkfehlern ist nicht belegt.

## Zusätzliche Messungen zur Ursachenprüfung

Auf HA 2026.12.2 folgten drei Messungen mit Zeitaufzeichnung und anschließend drei Vergleichspaare auf dem Vorgänger und dem aktuellen Stand. Die Reihenfolge der Paare wechselte. Zu jeder Messung gehört eine Kontrolle mit entladener Integration in allen vier Zeitfenstern. Aufgezeichnet wurden Verzögerungen vor und nach dem Auslösen der Automation, längere Rückrufe, Wartezeiten der Ereignisschleife und Speicherbereinigung. Die zusätzlichen Messungen bleiben getrennt von den regulären Ergebnissen.

| Lauf | Stand | Takt | Zustand | Automation | Automation bei der Kontrolle ohne FRIDAY | Größte Differenz aller drei Kontrollwerte |
|---|---:|---:|---:|---:|---:|---:|
| 1 | 14 | 1,045 | 0,270 | 2,261 | -2,544 | -0,237 |
| 2 | 14 | 0,594 | 1,156 | 2,244 | -0,222 | -0,022 |
| 3 | 14 | 0,997 | -0,001 | 1,567 | 0,986 | 0,986 |
| 4 | 13 | 2,295 | 2,182 | 6,107 | 0,692 | 0,692 |
| 5 | 14 | -0,692 | -1,423 | -0,623 | 0,403 | 0,403 |
| 6 | 14 | 1,417 | 0,024 | 2,575 | -0,845 | -0,065 |
| 7 | 13 | 1,596 | 1,522 | 3,755 | -2,062 | -0,005 |
| 8 | 13 | 1,296 | -0,003 | 1,711 | 0,257 | 0,257 |
| 9 | 14 | 2,001 | 1,525 | 4,340 | -0,028 | 0,002 |

Innerhalb der 50-ms-Grenze blieben 6 von 6 Messungen mit Stand 14, 3 von 3 mit Stand 13 und 9 von 9 Kontrollen. Die höchste Differenz mit Stand 14 betrug in dieser Zusatzreihe 4,340 ms. Die ursprüngliche Überschreitung bleibt im Ergebnis. Die kleine Stichprobe erlaubt keine sichere Zuordnung zum Programm oder zur Testumgebung.

## Lokale Anfragen bei 1.000 Freigaben

Höchster p95 je Gruppe in Millisekunden. Je Installation und Diagnosemodus wurden drei Durchgänge der [lokalen Abfragen](../tests/bench_v022.py) und drei der [Abfragen bei Modelllast](../tests/bench_stress_022.py) ausgewertet. Das Ziel liegt unter 250 ms. Die Laborwerte enthalten keine Spracherkennung und keine gemessenen Antwortzeiten echter Geräte.

| HA | Diagnose | Lokal | Modell startet | Modellwarteschlange voll | Modell offline |
|---|---|---:|---:|---:|---:|
| 2026.11.3 | aus | 1,570 | 11,882 | 3,263 | 2,273 |
| 2026.11.3 | an | 3,309 | 12,614 | 2,529 | 4,013 |
| 2026.12.2 | aus | 2,003 | 10,555 | 1,883 | 3,530 |
| 2026.12.2 | an | 2,286 | 14,510 | 1,769 | 1,931 |

## Dauerlast und Überlast

Je Lastprofil wurden vier Phasen mit jeweils rund 30 Sekunden gemessen. In den beiden mittleren Phasen war FRIDAY aktiv. Die [erweiterte Messung](../tests/probe_p07_022.py) auf HA 2026.12.2 erfasst 1.200 Automationsereignisse pro Phase. Die Werte sind Zeiten in Millisekunden. Für die zusätzliche Verzögerung gilt die Differenz der 95. Perzentile. Das Maximum steht gesondert in der Tabelle.

| Last | p95 ohne | p95 mit | Differenz | p99 mit | Maximum mit | Abgewiesen |
|---|---:|---:|---:|---:|---:|---:|
| Dauerlast | 2,410 | 4,769 | 2,359 | 23,364 | 104,028 | 0 |
| Spitzenlast | 2,265 | 4,457 | 2,191 | 56,831 | 228,089 | 2088 |

**Dauerlast bestanden.** Von 24 neuen Modellgesprächen und 400 Abfragen im selben Lichtgespräch wurde keine Anfrage abgewiesen. Auch bei entladener Integration traten einzelne absolute Verzögerungen von mehr als 50 ms auf.

**Spitzenlast verfehlt.** Von 600 Modellgesprächen und 2.000 Lichtabfragen in den beiden aktiven Phasen wurden 569 Modellanfragen und 1.519 Lichtabfragen abgewiesen. Die erste abgewiesene Modellanfrage traf auf 32 belegte Gespräche. Bei der ersten abgewiesenen Lichtabfrage war die Liste der 512 Anfragekennungen gefüllt. Beide Grenzen und die Schutzfrist von 120 Sekunden bleiben bestehen. Die übliche Verzögerung allein sagt unter diesen Bedingungen wenig aus, weil nur ein Teil der Aufträge verarbeitet wurde.

Während der Überlast überschnitten sich einzelne verspätete Automationen mit der Python-Speicherbereinigung für bis zu 221,627 ms. Das ist eine Beobachtung in einem anderen Versuch. Daraus lässt sich weder der Auslöser des 79,820-ms-Werts ableiten noch der Speicheranteil von FRIDAY isolieren. Der Prüfstand ändert keine globalen Einstellungen der Speicherbereinigung.

## Wiederholung im isolierten Testsystem

Für die regulären Messungen einen neuen Ausgabeordner angeben. Die letzte Zeile erzeugt absichtlich eine Überlast und meldet jede Abweisung als Fehler.

```bash
python tools/measure_p07.py --plan regular --output ergebnis-stand14
FRIDAY_LATENCY_DETAIL=1 FRIDAY_LATENCY_AA=1 python -m pytest -qs -p no:cov tests/test_responsiveness.py::test_event_loop_responsiveness
python -m pytest -qs -p no:cov tests/bench_v022.py tests/bench_stress_022.py
P07_LONG=1 P07_SUSTAINED=1 python -m pytest -qs -p no:cov tests/probe_p07_022.py
P07_LONG=1 python -m pytest -qs -p no:cov tests/probe_p07_022.py
```
