# FRIDAY Local v0.2.2 · Antwortzeiten in Stand 15

**Alle sechs regulären Messungen bestanden.** In den sechs Durchgängen betrug die größte zusätzliche Verzögerung für die Automationen 23,951 ms. Die Grenze bleibt bei 50 ms. Bei der Frage „Ist die Bogenlampe an?“ sank die typische CPU-Zeit im Test mit 1.000 Freigaben unter HA 2026.12.2 ohne Diagnose von 1,285 auf 0,762 ms. Das sind 40,7 % weniger. Beide Messreihen betreffen unterschiedliche Größen.

[Messdaten](PRUEFLAEUFE-v0.2.2-15.json) · [Vorheriger Stand](LEISTUNG-v0.2.2-14.md) · [Test auf dem Pi 5](Pi-Vergleich-v0.2.2.md)

## Aufwand pro Anfrage

Die [Vergleichsmessung](../tests/probe_turn_cost_022.py) führt für jeden Stand, jede HA-Version und jeden Diagnosemodus drei Durchgänge aus. Je Durchgang werden vier Aufwärmrunden und 60 gewertete Runden mit fünf Anfragen im selben Chat ausgeführt. Die Testleuchte wird vor jedem Schaltbefehl zurückgesetzt. Die Bearbeitung schließt den HA-Gesprächsweg und im Schaltfall einen simulierten Dienstaufruf ein. Die Prüfung umfasst auch den Rechteentzug nach der Messung.

Die Tabelle zeigt den Median der drei CPU-Mediane des Ereignisschleifen-Threads in Millisekunden. Jede Zelle enthält **Stand 14 → Stand 15**. Die Wandzeiten und die p95-Werte stehen in den [Messdaten](PRUEFLAEUFE-v0.2.2-15.json) unter `before` und `after`. Die Tests liefen pro Version erst mit dem alten, dann mit dem neuen Code auf demselben Prozessorkern. Das ist ein Laborvergleich mit fester Reihenfolge. Die Werte lassen sich nicht direkt auf einen Pi übertragen.

| HA | Diagnose | Leuchte | CO₂ | Licht im Raum | Raumtemperatur | Einschalten |
|---|---|---:|---:|---:|---:|---:|
| 2026.11.3 | aus | 1,197 → 0,752 | 1,198 → 0,962 | 1,202 → 0,878 | 1,327 → 1,040 | 1,173 → 1,070 |
| 2026.11.3 | an | 1,337 → 0,861 | 1,393 → 1,064 | 1,331 → 0,989 | 1,514 → 1,123 | 1,408 → 1,214 |
| 2026.12.2 | aus | 1,285 → 0,762 | 1,285 → 0,965 | 1,241 → 0,917 | 1,438 → 1,049 | 1,279 → 1,098 |
| 2026.12.2 | an | 1,378 → 0,842 | 1,380 → 1,034 | 1,375 → 0,934 | 1,520 → 1,086 | 1,372 → 1,192 |

### Was FRIDAY einspart

- Bei einer aktuellen Frage ohne Rückbezug auf die Historie entfallen die Suche nach historischen Quellen und die dafür nötige Raumauflösung. Für die Funktionswörter von Geräten sind Wortlisten und Endungen einmalig vorbereitet.
- Die Schreibprüfung berechnet die genaue Ähnlichkeit nur, wenn die obere Schranke den unveränderten Mindestwert von 0,87 erreicht. Der [Vergleichstest](../tests/test_v022_read_cost.py) prüft Varianten des gesamten Fachwortschatzes gegen die vollständige Berechnung.
- Die Größenprüfung für die letzten 20 Gesprächspaare liest die drei Felder eines regulären Eintrags direkt. Andere Datenklassen behalten die allgemeine Prüfung. Gleich mehrfach referenzierte Daten und Zyklen werden weiterhin nur einmal gezählt. Bei Überschreitung der 64 KiB wird die Änderung zurückgenommen. Die normalisierte Eingabe sowie die für die Duplikatprüfung benötigten Bytes werden innerhalb der Anfrage wiederverwendet.

Eine Größenprüfung unter HA 2026.12.2 benötigte im Median 61,42 µs mit Stand 14 und 27,00 µs mit Stand 15. Die Messung verwendet 15 Blöcke mit je 100 Prüfungen pro Durchgang und vergleicht die Mediane aller sechs Durchgänge je Stand. Die gemessene Größe des gefüllten Fensters lag bei 5609 Byte. Das ist der intern gezählte Gesprächskontext. Der gesamte Arbeitsspeicher von Home Assistant ist darin nicht enthalten.

## Lange Chats

Der [Kontrollversuch](../tests/probe_chat_cost_022.py) verwendet denselben HA-Gesprächsweg mit jeweils 400 Eingaben und identischem Antworttext. In der Kontrolle ist FRIDAY entladen. Ein einfacher Antwortdienst gibt dort den vorab ermittelten Text zurück. Die zweite Reihe läuft mit FRIDAY und 20 Einträgen im eigenen Gesprächsfenster. Je Zelle ist der Median der drei CPU-Mediane in Mikrosekunden angegeben. Die Messung des HA-Verlaufs und die eigentliche Antwortfunktion sind getrennt erfasst.

| HA | Dienst | HA-Verlauf bei Eingabe 11–50 | HA-Verlauf bei 361–400 | Antwortfunktion bei 11–50 | Antwortfunktion bei 361–400 |
|---|---|---:|---:|---:|---:|
| 2026.11.3 | Festantwort | 7,84 | 91,25 | 2,75 | 2,80 |
| 2026.11.3 | FRIDAY 15 | 13,32 | 110,22 | 558,37 | 560,44 |
| 2026.12.2 | Festantwort | 7,51 | 90,84 | 2,71 | 2,86 |
| 2026.12.2 | FRIDAY 15 | 12,29 | 110,16 | 564,75 | 569,20 |

Auch ohne geladene Integration steigt der Aufwand für die Aufbereitung des HA-Verlaufs. In diesem Versuch reicht der typische Anstieg zur Erklärung der früheren Überschreitung von 79,820 ms nicht aus. FRIDAY verändert weder den von HA verwalteten Verlauf noch die Prozessvorgaben für die Speicherbereinigung.

## Sechs reguläre Messungen

Das [unveränderte Prüfprogramm](../tests/test_responsiveness.py) vergleicht in jedem Lauf zwei Zeitfenster mit aktivem FRIDAY mit zwei Zeitfenstern bei entladener Integration. Je Zustand werden 240 Takt- und Zustandsereignisse und 48 Automationsereignisse erfasst. Angegeben ist die Differenz der 95. Perzentile in Millisekunden. Die 50-ms-Grenze gilt für jede mit Δ markierte Spalte und jeden Lauf. Für die Automation sind die beiden ursprünglichen Messwerte zusätzlich aufgeführt. Negative Differenzen sind bei schwankender Auslastung möglich.

| HA | Lauf | Takt Δ | Zustand Δ | Automation ohne | Automation mit | Automation Δ | Ergebnis |
|---|---:|---:|---:|---:|---:|---:|---|
| 2026.11.3 | 1 | 2,128 | 1,876 | 3,406 | 5,615 | 2,209 | bestanden |
| 2026.11.3 | 2 | 0,743 | 0,960 | 1,784 | 3,474 | 1,691 | bestanden |
| 2026.11.3 | 3 | 9,804 | 5,918 | 1,828 | 16,917 | 15,090 | bestanden |
| 2026.12.2 | 1 | -18,651 | -18,568 | 41,316 | 4,633 | -36,683 | bestanden |
| 2026.12.2 | 2 | -5,629 | -8,269 | 9,989 | 4,320 | -5,669 | bestanden |
| 2026.12.2 | 3 | 15,326 | 12,934 | 2,237 | 26,188 | 23,951 | bestanden |

Die erste Messung auf 2026.12.2 startete mit 41,316 ms im Kontrollfall. Dadurch ist die Differenz trotz der üblichen Arbeit von FRIDAY deutlich negativ. Im dritten Versuch lag der Kontrollwert bei 2,237 ms. Alle sechs Messwerte bleiben im Bericht. Aus diesem Vergleich lässt sich keine generelle Beschleunigung der HA-Automationen ableiten.

## Lokale Antwortdauer

Höchster p95 je Gruppe in Millisekunden. Je Installation und Diagnosemodus wurden drei Durchgänge der [lokalen Abfragen](../tests/bench_v022.py) und drei der [Abfragen bei Modelllast](../tests/bench_stress_022.py) ausgewertet. Das Ziel liegt unter 250 ms. Die Laborwerte enthalten keine Spracherkennung und keine gemessenen Antwortzeiten echter Geräte.

| HA | Diagnose | Lokal | Modell startet | Modellwarteschlange voll | Modell offline |
|---|---|---:|---:|---:|---:|
| 2026.11.3 | aus | 1,271 | 9,728 | 1,373 | 1,517 |
| 2026.11.3 | an | 1,590 | 13,102 | 1,630 | 1,676 |
| 2026.12.2 | aus | 1,476 | 9,570 | 1,443 | 1,765 |
| 2026.12.2 | an | 1,418 | 12,214 | 1,526 | 3,376 |

## Dauerlast und Überlast

Je Lastprofil wurden vier Phasen mit jeweils rund 30 Sekunden gemessen. In den beiden mittleren Phasen war FRIDAY aktiv. Die [erweiterte Messung](../tests/probe_p07_022.py) auf HA 2026.12.2 erfasst 1.200 Automationsereignisse pro Phase. Die Werte sind Zeiten in Millisekunden. Für die zusätzliche Verzögerung gilt die Differenz der 95. Perzentile. Das Maximum steht gesondert in der Tabelle.

| Last | p95 ohne | p95 mit | Differenz | p99 mit | Maximum mit | Abgewiesen |
|---|---:|---:|---:|---:|---:|---:|
| Dauerlast | 1,872 | 3,893 | 2,021 | 18,121 | 83,383 | 0 |
| Spitzenlast | 2,127 | 4,811 | 2,684 | 98,878 | 293,214 | 2088 |

**Die Dauerlast bestand.** Alle 24 neuen Modellgespräche und 400 Abfragen im selben Lichtgespräch wurden angenommen. Das p95 der Automationsverzögerung lag bei 1,872 ms ohne und 3,893 ms mit FRIDAY. In beiden Zuständen gab es einzelne Starts nach mehr als 50 ms.

**Der Überlasttest scheitert an der Kapazität.** 600 neue Modellgespräche und 2.000 Lichtanfragen treffen in zwei aktiven Phasen von zusammen 60 Sekunden ein. Bei der 32. Modellanfrage sind 32 Gesprächsplätze belegt, einschließlich des Lichtgesprächs. Bei der 482. Lichtanfrage sind 512 unterschiedliche Anfragekennungen innerhalb des 120-Sekunden-Schutzzeitraums registriert. FRIDAY meldete 569 Modellanfragen und 1.519 Lichtanfragen als ausgelastet. Die Modellwarteschlange war bei den jeweils ersten Ablehnungen leer. Es wurde kein Schutz verkürzt und keine Anfrage von der Duplikatprüfung ausgenommen.

Die 2,684 ms zusätzliche Verzögerung im Überlasttest sagen wenig über die Leistung bei vollständiger Bearbeitung aus, weil nur 512 Anfragen angenommen wurden. Während der Spitzenlast überschnitten sich einzelne verspätete Automationen mit der Speicherbereinigung um bis zu 285,407 ms. Das zeigt eine zeitliche Überschneidung. Wie viel davon die Integration verursacht hat, lässt sich daraus nicht ableiten.

## Wie sich einzelne Pausen einordnen lassen

Der [zusätzliche Profilversuch](../tests/probe_callbacks_022.py) führt die Dauerlast mit Funktionsmessung für einzelne Aufrufe aus. Er protokolliert Vorgänge ab 10 ms mit den sechs zeitaufwendigsten Funktionen. Diese Ausgabegrenze wirkt ausschließlich auf die Aufzeichnung der Funktionsnamen. Die regulären Tests verwenden unverändert sämtliche Ereignisse. Das Profilieren verursacht selbst Aufwand. Seine Ergebnisse werden getrennt ausgewiesen.

Im letzten Kontrollfenster bei entladenem FRIDAY dauerte ein HA-Aufruf rund 210 ms. Davon überschnitten sich 209,381 ms mit der Speicherbereinigung. Das Profil weist die Zeit der gerade laufenden Funktion zu. Daraus folgt keine entsprechende Eigenlaufzeit dieser Funktion. Die Reihenfolge mit zwei vorherigen aktiven Phasen schließt Nachwirkungen vorheriger Arbeit nicht aus. Auch die einzelne Überschreitung aus Stand 14 lässt sich ohne damalige Detailmessung nicht sicher zuordnen.

## Lokal nachprüfen

Die regulären Messungen liefen nacheinander. Die längeren Belastungsversuche liefen zusätzlich zu Funktionsprüfungen auf getrennten Prozessorkernen. Die folgenden Befehle setzen eine eingerichtete Testumgebung voraus. Für einen direkten Vergleich die beiden neuen Kostentests mit identischem Inhalt auch auf dem unveränderten Stand 14 ausführen. Die letzte Zeile ist der gesonderte Überlasttest mit dem oben beschriebenen Fehler.

```bash
python tools/measure_p07.py --plan regular --output ../messung-15
python -m pytest -qs -p no:cov tests/bench_v022.py tests/bench_stress_022.py
python -m pytest -qs -p no:cov tests/probe_turn_cost_022.py tests/probe_chat_cost_022.py
P07_LONG=1 P07_SUSTAINED=1 python -m pytest -qs -p no:cov tests/probe_p07_022.py
P07_LONG=1 P07_SUSTAINED=1 python -m pytest -qs -p no:cov tests/probe_callbacks_022.py
P07_LONG=1 python -m pytest -qs -p no:cov tests/probe_p07_022.py
```
