# FRIDAY Local 0.2.2 · Last und Antwortzeiten in Stand 12

13. Dezember 2026 · [Messdaten und Testfunktionen](PRUEFLAEUFE-v0.2.2-12.json) · [Prüfung auf dem Pi 5](Pi-Vergleich-v0.2.2.md) · [Sprachprüfung](SPRACHTEST-v0.2.2-12.md)

**Die frühere Spitze von 67,89 ms lässt sich keiner einzelnen Funktion zuordnen.** Der damalige Kurztest auf HA 2026.11.3 maß für Automationen p95 von 1,708 ms ohne und 69,598 ms mit FRIDAY. In einem anderen Versuch auf 2026.12.2 dauerte ein Schritt der Modellaufgabe 60,605 ms, davon 60,207 ms CPU-Zeit im selben Thread. Für diesen Schritt fehlen rückwirkend die einzelnen Funktionszeiten. Die neuen Versuche zeigen sowohl Kosten im FRIDAY-Code als auch deutliche Spitzen ohne aktiven Eintrag. Keines der vorgegebenen Limits wurde erhöht.

### Was sich messbar verändert hat

Die nachfolgenden Werte stammen aus getrennten Wiederholungen auf demselben Linux-Testrechner mit Python 3.14.10 und HA 2026.12.2. In [Einzelmessungen](../tests/probe_costs_022.py) wurden Laufzeit und Thread-CPU getrennt erfasst. Angegeben ist der Median der drei Durchlaufmediane. Für die letzte Zeile ist es der Median der größten Unterbrechungen in neun vollständigen Neuaufbauten. Alle Zeiten sind Millisekunden.

| Vorgang | Stand 11 | Stand 12 |
|---|---:|---:|
| Klassifikation der Gesprächsabsicht | 0,1349 | 0,0261 |
| Unveränderte Personenzuordnung, 1.000 Freigaben | 0,1463 | 0,0404 |
| Erneute Bindung der Anwesenheitsquellen | 0,1035 | 0,0427 |
| Unbeteiligtes Licht | 0,0050 | 0,0049 |
| Live-Metadaten mit aktueller Identität | 0,0061 | 0,0056 |
| Serielle Darstellung eines Diagnoseeintrags | 0,0085 | 0,0084 |
| Nachträgliches Summieren von 64 Größen im Vergleichstest | 0,0006 | 0,0006 |
| Zeitübersicht für 64 Einträge | 0,0555 | 0,0570 |
| Gesamter Diagnosebericht | 0,0899 | 0,0653 |
| Synchrone Referenzberechnung für 8.000 Einträge | 18,4565 | 18,6275 |
| Gezielte Änderung eines Eintrags | 0,0605 | 0,0556 |
| Größte Unterbrechung je Neuaufbau mit 8.000 Einträgen | 27,3503 | 6,9530 |

Der [Klassifikationstest](../tests/probe_social_022.py) umfasst dreimal 8.000 Aufrufe je Stand. Die Merkmale der festen Trainingsbeispiele sind nach Wortbestandteilen indiziert. Bei identischen Ergebnissen sank der Median der Bearbeitung von 134,9 auf 26,1 Mikrosekunden. Dafür wuchs die geschätzte Größe der Trainingsdaten samt Index von 116.781 auf 270.025 Byte. Das ist eine Zählung der beteiligten Python-Objekte, keine Messung des gesamten Prozessspeichers. Die [Regressionsprüfung](../tests/test_v022_load.py) vergleicht auch die Klassifikationswerte mit der früheren Formel.

Bei Personenänderungen werden nur die relevanten, aus den gespeicherten Rollen abgeleiteten Quellen gebunden. Bei unveränderter gültiger Tracker-Zuordnung bleibt der Listener erhalten. Der aktuelle Zustand, die Zuordnung zum Konto und die Freigabe werden erneut geprüft. Mehrfach referenzierte Tracker mit gleicher Rolle und Gültigkeitsdauer werden innerhalb einer Auswertung einmal berechnet. Unabhängige Quellen werden weiter geprüft, weil auch ohne neues Ereignis Fristen ablaufen oder Rechte entfallen können. Eine über Ereignisse hinweg gespeicherte Anwesenheitsentscheidung könnte Ankunftsmeldungen verfälschen.

Der Fingerabdruck wird nur bei identischen aktuellen Eingaben wiederverwendet. Der Speicher umfasst höchstens 64 Einträge je Instanz und wird bei Registeränderung und Entladen geleert. Bei einem vollständigen Neuaufbau werden Freigaben in Abschnitten von 64 Einträgen vorbereitet. Die Anwendung verwirft veraltete Entwürfe. Der bestehende synchrone Referenzaufruf im Vergleichstest misst die Rechenarbeit weiterhin am Stück. Der Gewinn liegt in den Unterbrechungsmöglichkeiten des tatsächlichen Neuaufbaus. Das kann die gesamte Laufzeit verlängern. Die größte einzelne gemessene Lücke lag früher bei 277,280 und jetzt bei 242,679 ms. Der Versuch ordnet diesen beiden Einzelwerten keine Ursache zu.

Die Zeitübersicht läuft beim Abruf des Berichts. Sie löste während der geprüften Anfragen keine Hintergrundauswertung aus. Die Größenangaben werden jetzt mit dem zugehörigen Diagnoseeintrag entfernt, auch bei knappem RAM. Das bisherige Summieren kostete bei 64 Einträgen weniger als eine Mikrosekunde im Median. Die JSON-Kodierung bleibt zur Kontrolle der unveränderten Speichergrenze erhalten.

### Was in einer Modellfrage Zeit kostet

Der [Funktionsvergleich](../tests/probe_profile_022.py) misst mit cProfile und der CPU-Zeit des Threads nur die aktiven Verarbeitungsschritte. Die reine HTTP-Wartezeit wird dabei nicht als CPU-Arbeit gezählt. Pro Spalte wurden zwölf Modellfragen in den beiden aktiven Phasen ausgewertet. Jede Zelle enthält Aufrufzahl und kumulierte CPU-Zeit einschließlich der Unteraufrufe in Millisekunden. Fortsetzungen nach einer Wartezeit können eigene Aufrufe zählen. Zeilen überlappen sich und dürfen nicht addiert werden.

| Funktion | 11 aus | 12 aus | 11 an | 12 an |
|---|---:|---:|---:|---:|
| async_converse | 24 / 89,753 | 24 / 67,410 | 24 / 94,893 | 24 / 78,850 |
| identify | 12 / 0,367 | 12 / 0,338 | 12 / 0,362 | 12 / 0,364 |
| start_turn | 12 / 1,159 | 12 / 0,972 | 12 / 1,320 | 12 / 1,033 |
| route | 25 / 84,782 | 25 / 62,866 | 25 / 90,046 | 25 / 72,213 |
| social | 12 / 26,770 | 12 / 5,340 | 12 / 25,678 | 12 / 5,753 |
| prompt | 12 / 0,945 | 12 / 1,006 | 12 / 0,891 | 12 / 0,967 |
| decode_answer | 12 / 0,620 | 12 / 0,485 | 12 / 0,496 | 12 / 0,684 |

Die Messung der Klassifikation fiel mit dem Profiler deutlich höher aus als im separaten, uninstrumentierten Test. In Stand 11 erzeugte die Summierung viele kurze Python-Aufrufe. Die ersten beiden Profiler-Versuche verfehlten die Vollständigkeitsprüfung, weil sie den nach dem HTTP-Abruf fortgesetzten Auftrag nicht erfassten. Die obige Tabelle verwendet den korrigierten Lauf mit Zuordnung zur ursprünglichen Aufgabe. Beide Fehlversuche sind unter `profiling` erhalten. Dort stehen außerdem die Eigenzeiten je Funktion und die Anzahlen der Aufrufe.

### Längere Vergleichsmessungen

Vier Phasen in der Reihenfolge A, B, B, A. In A ist die Integration entladen, in B ist sie aktiv, außer in den A/A-Kontrollen. Die Testautomation und der Zustandslistener bleiben durchgehend aktiv. Pro 30-Sekunden-Zeitfenster wurden 6.000 Zustandsereignisse und 1.200 Automationen geplant. Je Spalte ergeben sich 2.400 Automationen. Die ersten Läufe endeten unmittelbar nach dem letzten Tick bei etwa 29,996 s. Danach wartet das Messskript ausdrücklich bis zum Ende der vollen 30 s. Die Läufe 2 bis 4, der separate Server, die zugehörige A/A-Kontrolle und die Spitzenlast enthalten die volle Wartezeit.

Die Dauerlast umfasst zwölf neue Modellgespräche und 200 Lichtabfragen pro Phase. Die Anfragerate des kurzen Tests wird separat in der Spitzenlast geprüft. Der Modellserver antwortet nach 75 ms mit einem festen synthetischen Text. Die Zahlen in beiden Messspalten sind p50 / p95 / p99 / Maximum für die Automation in Millisekunden. Die letzte Spalte zeigt die Differenz der p95-Werte. Die Grenze beträgt 50 ms.

| Konfiguration | Referenz A | Bedingung B | Differenz |
|---|---:|---:|---:|
| A/A hohe Rate, 11 | 1,209 / 1,913 / 3,119 / 26,473 | 1,259 / 2,092 / 3,827 / 223,459 | 0,179 |
| Dauerlast, 11 | 1,135 / 1,712 / 3,001 / 14,225 | 1,252 / 3,718 / 5,245 / 152,605 | 2,007 |
| Dauerlast, 12 · 1 | 1,158 / 1,756 / 3,199 / 193,107 | 1,289 / 3,786 / 5,607 / 22,718 | 2,030 |
| Dauerlast, 12 · 2 | 1,190 / 2,342 / 7,454 / 49,714 | 1,338 / 4,203 / 7,426 / 28,095 | 1,860 |
| Dauerlast, 12 · 3 | 1,196 / 2,564 / 15,101 / 44,193 | 1,371 / 4,552 / 8,805 / 46,666 | 1,988 |
| Dauerlast, 12 · 4 | 1,133 / 1,775 / 4,256 / 222,720 | 1,225 / 4,131 / 15,907 / 76,940 | 2,355 |
| Diagnose an, 12 | 1,170 / 1,767 / 2,680 / 35,510 | 1,328 / 4,100 / 8,727 / 111,048 | 2,333 |
| Modellserver getrennt, 12 | 1,169 / 2,051 / 7,908 / 50,560 | 1,369 / 8,273 / 42,721 / 134,770 | 6,222 |
| A/A Dauerlast, 12 | 1,139 / 2,145 / 13,646 / 45,393 | 1,160 / 3,135 / 19,311 / 80,986 | 0,991 |
| Überlast, 12 · fehlgeschlagen | 1,212 / 2,277 / 5,113 / 28,594 | 1,355 / 4,285 / 80,586 / 371,981 | 2,008 |

Die nachfolgende Tabelle zeigt die Summe der Thread-CPU-Zeiten beider Phasen je Bedingung, die längste einzelne Speicherbereinigung und die größte Einzellatenz vor und nach Auslösen der Automation in B. Alle Angaben sind Millisekunden. Prozess-CPU, Verteilung der Speicherpausen, verzögerte Scheduler-Termine, Aufrufe ab 8 ms und die Einzelwerte aller Phasen stehen im Messprotokoll. Die Maxima müssen nicht dasselbe Ereignis betreffen.

| Konfiguration | Thread A | Thread B | Speicherbereinigung B | Vor Auslösung B | Nach Auslösung B |
|---|---:|---:|---:|---:|---:|
| A/A hohe Rate, 11 | 3582,3 | 4072,5 | 221,564 | 199,071 | 222,513 |
| Dauerlast, 11 | 2904,5 | 4573,5 | 1,229 | 139,591 | 151,616 |
| Dauerlast, 12 · 1 | 3274,9 | 4757,4 | 3,060 | 7,388 | 21,802 |
| Dauerlast, 12 · 2 | 3564,8 | 4990,7 | 5,130 | 22,897 | 16,446 |
| Dauerlast, 12 · 3 | 3783,0 | 5129,3 | 1,625 | 23,596 | 23,308 |
| Dauerlast, 12 · 4 | 3222,4 | 5145,3 | 5,938 | 71,336 | 31,189 |
| Diagnose an, 12 | 3109,0 | 5325,4 | 2,275 | 97,136 | 72,364 |
| Modellserver getrennt, 12 | 3709,0 | 7377,7 | 15,069 | 115,954 | 59,950 |
| A/A Dauerlast, 12 | 3742,6 | 4712,2 | 13,086 | 57,862 | 79,994 |
| Überlast, 12 · fehlgeschlagen | 3573,9 | 9197,3 | 379,927 | 370,884 | 8,570 |

Schon bei entladener Integration überschnitt sich eine einzelne Verzögerung von 223,459 ms mit 221,564 ms Speicherbereinigung. Andere Spitzen traten ohne vergleichbar lange Bereinigung auf. Beispielsweise wurden bei Dauerlast in Stand 11 ein Schritt der Lichtabfrage mit 84,976 ms und ein HA-Aufruf mit 66,718 ms erfasst. Mit getrenntem Modellserver traten weiterhin Spitzen auf. Damit ist der Server im selben Prozess keine notwendige Voraussetzung für das beobachtete Verhalten. Ein stabiler Vorteil durch einen zusätzlichen Serverprozess ist hier nicht belegt.

Die Linux-Testumgebung ist geteilt. Teile der Funktions- und Zusatzmessungen liefen parallel mit zugewiesenen CPU-Kernen. Sie teilen weiterhin Arbeitsspeicher, Host und Betriebssystem. Das zusätzliche Messen verändert selbst die Laufzeit. Der [sequenzielle Pi-Test](Pi-Vergleich-v0.2.2.md) ist für eine unabhängige Wiederholung ohne weitere veränderliche Last vorgesehen.

### Wo die Spitzenlast scheitert

Der erste verlängerte Versuch mit Stand 11 stoppte mit der Meldung „ausgelastet“. Im vollständigen Versuch mit Stand 12 wurden diese Meldungen gezählt und der Test am Ende als fehlgeschlagen ausgewiesen. Die hohe Rate von zehn neuen Modellgesprächen und gut 33 Lichtabfragen je Sekunde blieb bestehen. Die beiden aktiven Phasen boten zusammen 2.600 Anfragen an. Davon wurden 512 angenommen und 2.088 abgewiesen.

In der ersten aktiven Phase war beim 32. neuen Modellgespräch der Platz für 32 Sitzungen einschließlich des Lichtgesprächs belegt. Bei der 482. Lichtabfrage waren 512 Kennungen für die Duplikatprüfung gespeichert. Bei beiden ersten Ablehnungen waren keine Modellanfragen aktiv oder in der Warteschlange. Die zweite aktive Phase lag vollständig innerhalb der 120 Sekunden Aufbewahrung. Es gab keine Freigabe durch künstliches Leeren der Speicher. Da die abgewiesenen Anfragen keinen Modellaufruf auslösen, ist die p95-Differenz dieser Reihe kein belastbarer Leistungsnachweis.

Ein Verwerfen noch gültiger Sitzungen kann Gesprächsbezüge verlieren. Ein vorzeitiges Löschen von Anfragekennungen kann die Wiederholung erkannter Aktionen ermöglichen. Die Schutzmechanismen bleiben erhalten. Für die nächste Messung ist ein eigener Test mit realistischen länger geführten Gesprächen und gleichzeitiger Sprachverarbeitung auf dem Zielgerät sinnvoll. Ein globales Abschalten der Speicherbereinigung oder eine pauschale Erhöhung der Grenzwerte ist nicht vorgesehen.

### Unveränderte Kurzprüfung

Der [ursprüngliche Test](../tests/test_responsiveness.py) und seine Messhilfe sind bytegleich mit Stand 11. Die sechs Prüfungen liefen ohne CPU-Profil und ohne Coverage. Die Vergleichsphasen enthalten jeweils zusammen 48 Automationen. Die Tabelle trennt deren p95 ohne und mit geladenem Eintrag von den p95-Differenzen des Kontrollsignals und des Zustandslisteners. Alle Zeiten sind Millisekunden.

| HA und Lauf | Automation ohne | Automation mit | Differenz | Kontrollsignal zusätzlich | Zustandslistener zusätzlich |
|---|---:|---:|---:|---:|---:|
| 2026.11.3 · 1 | 2,216 | 4,896 | 2,680 | 0,691 | 1,038 |
| 2026.11.3 · 2 | 1,797 | 4,846 | 3,049 | 1,333 | 0,410 |
| 2026.11.3 · 3 | 1,874 | 7,865 | 5,991 | 1,459 | 1,820 |
| 2026.12.2 · 1 | 1,798 | 5,198 | 3,400 | 1,237 | 0,158 |
| 2026.12.2 · 2 | 1,877 | 4,746 | 2,869 | 2,576 | 1,672 |
| 2026.12.2 · 3 | 1,960 | 10,207 | 8,247 | 3,906 | 4,135 |

Alle sechs Kurzprüfungen erfüllten die bestehende Vorgabe. Ein einziger erfolgreicher Messblock beseitigt die zuvor dokumentierten Schwankungen nicht. Die zusätzlichen neun Kurzläufe mit Phasenmessung enthalten jeweils drei Vergleiche ohne Diagnose, mit Diagnose und mit zwei inaktiven Bedingungen. Auch hier liegen die Differenzen unter 50 ms. Die stark negative Differenz eines Laufs ohne Diagnose entstand durch eine langsame Referenzphase.

### Lokale Verarbeitung bei 1.000 Einträgen

Die gleichen vier Befehle wurden je Kombination aus Diagnose und Durchgang 25-mal nach dem Aufwärmen geprüft. Die Werte zeigen p50 / p95 in Millisekunden für den lokalen Gesprächsaufruf. Für die Steuerung quittiert ein simulierter Dienst sofort.

| Diagnose und Durchgang | CO₂ | Raumvergleich | Licht einschalten | Lichtstatus |
|---|---:|---:|---:|---:|
| aus · 1 | 1,420 / 1,662 | 1,678 / 1,740 | 1,407 / 1,698 | 1,274 / 1,387 |
| aus · 2 | 1,285 / 1,670 | 1,753 / 2,122 | 1,379 / 1,736 | 1,128 / 1,558 |
| aus · 3 | 1,260 / 1,754 | 1,625 / 2,094 | 1,375 / 1,762 | 1,214 / 1,658 |
| an · 1 | 1,174 / 1,719 | 1,415 / 1,871 | 1,182 / 1,315 | 1,094 / 1,352 |
| an · 2 | 1,313 / 1,823 | 1,808 / 2,185 | 1,245 / 1,804 | 1,201 / 1,639 |
| an · 3 | 1,181 / 1,740 | 1,414 / 2,552 | 1,136 / 1,989 | 1,051 / 1,648 |

Die zusätzlichen Ergebnisse zu den einzelnen Prozessen, Speicherpausen, Funktionen und Kosten stehen in den [Messprotokollen](PRUEFLAEUFE-v0.2.2-12.json). Die Laborergebnisse bestätigen keine Echtzeitgarantie. Für eine Veröffentlichung fehlen unter anderem reale Messungen auf dem Pi, mit Modell und Sprachhardware, der Dauerbetrieb über 72 Stunden und eine unabhängige Sprachabnahme. Zur Methodik siehe [Home Assistant zur Ereignisschleife](https://developers.home-assistant.io/docs/asyncio_blocking_operations/), [HA Profiler](https://www.home-assistant.io/integrations/profiler/) und [Python zur Zeitmessung](https://docs.python.org/3.14/library/time.html#time.thread_time).
