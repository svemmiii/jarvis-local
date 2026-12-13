# Leistung und Stabilität im Arbeitsstand 08

[Zeitreihen und Stichproben](VERGLEICH-v0.2.2-08.json) · [Testbericht](TESTBERICHT-v0.2.2.md)

## Reaktionszeit unter Last

Die zusätzliche Verzögerung darf im 95. Perzentil höchstens 50 ms betragen. **Zwei der sechs abschließenden Läufe verfehlten die Vorgabe.** Die Tabelle enthält alle sechs Messungen ohne Abdeckungsinstrumentierung. Die ersten drei Messspalten zeigen die Differenz zur jeweiligen Vergleichsphase ohne aktive Integration in Millisekunden. Negative Werte können entstehen, wenn bereits die Vergleichsphase verzögert ist. Die letzten beiden Spalten zeigen die gesamte Anfragedauer im Test mit 8.000 Freigaben, jeweils p95 in Millisekunden. Das Modell wird simuliert.

| HA und Lauf | Kontrollsignal | Zustandslistener | Automation | Licht im Flur | Wissensfrage |
|---|---:|---:|---:|---:|---:|
| 2026.12.2 · 1 | 255,239 | 250,182 | 249,747 | 4,29 | 4,274 |
| 2026.12.2 · 2 | 6,817 | 4,624 | 4,722 | 1,438 | 2,497 |
| 2026.12.2 · 3 | 2,195 | 1,77 | 3,185 | 1,213 | 2,251 |
| 2026.11.3 · 1 | -1,276 | -0,372 | 0,783 | 1,355 | 2,104 |
| 2026.11.3 · 2 | 44,92 | 44,936 | 54,143 | 1,407 | 2,306 |
| 2026.11.3 · 3 | 2,442 | 2,357 | 3,971 | 1,409 | 2,081 |

Die sechs vorangegangenen Versuche nach der Indexänderung und vor den ergänzten Diagnosefeldern bestanden. Sie stehen getrennt unter `initial`. Die Reaktionszeiten schwankten auch in früheren Vergleichen zwischen zwei Phasen ohne aktive Integration. Eine eindeutige Ursache für die verbleibenden Spitzen ließ sich nicht belegen. Die rasche Gerätesuche löst die Verzögerung der Ereignisschleife nicht zuverlässig. Die Grenze bleibt unverändert.

Ein zusätzlicher instrumentierter Versuch auf 2026.12.2 ergab +43,442 ms bei der Automation mit FRIDAY und +1,023 ms zwischen zwei Kontrollphasen ohne aktive Integration. In einer aktiven Phase verspäteten sich zwei einzelne Aktionen um mehr als 50 ms. Die aufgezeichneten Intervalle betreffen sowohl HA als auch die Testanfragen. Der Versuch ist separat unter `diagnostic_control` erfasst. Er ersetzt keine der sechs regulären Messungen.

## Gleiche lokale Aufgaben mit 1.000 Zielen

HA 2026.12.2, je drei Läufe mit 25 gewerteten Anfragen je Kategorie nach dem Aufwärmen. Angegeben ist das höchste p95 der drei Läufe in ms. Die Antwortzeit des simulierten Gerätedienstes ist enthalten. Ein echtes Funkgerät wurde nicht benutzt.

| Version | Diagnose | CO₂ | Raumvergleich | Einschalten | Einzelstatus |
|---|---|---:|---:|---:|---:|
| 0.2.1 | aus | 4,482 | 4,617 | 6,276 | 7,877 |
| 0.2.1 | an | 8,289 | 7,687 | 11,884 | 12,556 |
| 0.2.2 | aus | 1,517 | 1,757 | 1,705 | 1,387 |
| 0.2.2 | an | 1,507 | 3,016 | 1,494 | 3,214 |

## Paralleler Modellbetrieb

Ein Testdienst hält die Generierung während der lokalen Anfragen an. Im Fall „voll“ sind zusätzlich vier Anfragen in der Warteschlange und eine weitere wird zurückgewiesen. Im Offline-Fall wird der Fehler der Bereitschaftsprüfung simuliert. Jede Reihe umfasst je Modus und Kategorie 20 gewertete Aufrufe nach einem Aufwärmschritt. Die Tabelle nennt das höchste p95 in ms über drei Durchläufe mit und drei ohne Diagnose. Die Messdaten enthalten auch die Medianwerte.

| HA | Zustand | Schalten | Raumstatus | Sensor |
|---|---|---:|---:|---:|
| 2026.12.2 | Kaltstart | 1,722 | 14,412 | 4,0 |
| 2026.12.2 | voll | 2,186 | 1,738 | 2,425 |
| 2026.12.2 | offline | 1,744 | 1,848 | 1,945 |
| 2026.11.3 | Kaltstart | 2,948 | 12,781 | 4,454 |
| 2026.11.3 | voll | 2,517 | 3,758 | 4,689 |
| 2026.11.3 | offline | 3,134 | 2,269 | 3,032 |

Die Prüfung umfasste außerdem ein zweites Konto mit Leserecht, einen Rechteentzug und einen Bereichswechsel unter Last. Bei jeder Wiederholung wurden genau 63 erlaubte Testschaltungen einschließlich Aufwärmschritten ausgeführt. Es gab keinen zusätzlichen Versand und keinen kostenpflichtigen Modellaufruf.

## Speicher und Startzeit

Drei kurze Vergleichspaare unter Linux x86-64, je 2.921 synthetische Sensoren, 84 Freigaben und zwölf Abfragen mit Integration. Die 45 Sekunden Leerlauf folgen einer Wartezeit von 15 Sekunden. Die Messung lief gleichzeitig mit anderen Funktionstests. Der erste Lauf begann vor den zusätzlichen Diagnosefeldern. Die lokale Testumgebung meldete fehlende IPv4-Schnittstellen für Multicast. Die Stichproben bilden weder die tatsächliche Last auf dem Pi noch die geforderte Langzeitmessung ab.

| Paar | Einrichtung in ms | Δ RSS Leerlauf in MiB | Δ PSS Leerlauf in MiB | Δ RSS bei Abfragen in MiB | Δ CPU in Prozentpunkten |
|---|---:|---:|---:|---:|---:|
| 1 | 177,26 | 1,769 | 8,673 | 7,504 | 0,0242 |
| 2 | 182,62 | 29,131 | 17,15 | 29,233 | -0,2142 |
| 3 | 209,43 | 6,729 | 15,719 | 6,64 | 0,0178 |

Die Komponente belegt im Archiv unkomprimiert 1.588.801 Byte. In jedem Kurzversuch wurden 22.072 Byte für die Testdatenbank und null Modellaufrufe gemeldet. Die gemessene Einrichtungszeit beginnt nach dem Start der temporären HA-Instanz. Vollständige Kaltstarts, zehn Minuten Leerlauf, normale und maximale Last auf dem Zielgerät, fünf Minuten Nachbeobachtung und 72 Stunden Dauerbetrieb bleiben offen.

## Wiederholen

In einer eingerichteten [Testumgebung](PRUEFUNG.md) nacheinander ausführen. Für die Vergleichsmessung der Vorversion dieselbe Datei bench_v022.py in deren Testverzeichnis verwenden. Die Zusatzauswertung mit Zeitprotokoll ist getrennt von den regulären Messungen zu behandeln.

```bash
python -m pytest -qs -p no:cov tests/test_responsiveness.py
python -m pytest -qs -p no:cov tests/bench_v022.py
python -m pytest -qs -p no:cov tests/bench_stress_022.py
FRIDAY_LATENCY_AA=1 FRIDAY_LATENCY_DETAIL=1 python -m pytest -qs -p no:cov tests/test_responsiveness.py::test_event_loop_responsiveness
python tools/bench_idle.py --seconds 45
```
