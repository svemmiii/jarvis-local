# FRIDAY Local · Last und Kapazitäten in Stand 28

**4 von 4 Spitzenversuchen und 4 von 6 kompletten regulären Läufen bestanden.** In den Spitzenversuchen wurden 10.400 von 10.400 Anfragen angenommen und 9.600 Automationsereignisse erfasst. Bei den kurzen Läufen blieb die zusätzliche HA-Verzögerung 5 von 6 Mal im erlaubten Bereich. Eine weitere Prüfung misst die längste ununterbrochene CPU-Zeit einer Abfrage bei 8.000 Freigaben. Beide Grenzen liegen bei 50 ms.

[Prüfergebnisse und Prüfsummen](PRUEFLAEUFE-v0.2.2-28.json) · [Testumfang](TESTBERICHT-v0.2.2.md#arbeitsstand-28) · [Stand 27](LEISTUNG-v0.2.2-27.md) · [Prüfung auf dem Pi](Pi-Vergleich-v0.2.2.md#vergleich-für-stand-28)

## Aufbau der Vergleichsmessungen

Linux x86-64, Python 3.14.10 und dieselbe Integration wie im Archiv 27. Die gesamte Funktionsprüfung, beide Sprachreihen, der Browserlauf und die Typprüfungen waren vor den Zeitvergleichen beendet. Die Messprozesse nutzten nacheinander die logischen CPUs 0 und 1. Es liefen keine weiteren von uns gestarteten Testreihen parallel. Schwankungen der Hostumgebung sind möglich. Auf HA 2026.11.3 liefen die drei regulären Versuche und ein Spitzenversuch einzeln. Auf 2026.12.2 startete das neue Prüfwerkzeug die Messungen nacheinander einschließlich der Wiederholungen.

Jeder Versuch misst vier aufeinanderfolgende Abschnitte. In den beiden äußeren ist der Integrationseintrag nach der Vorbereitung entladen. In den beiden mittleren ist er geladen. Die p95-Differenz berechnet sich aus beiden aktiven Abschnitten zusammen gegenüber beiden Referenzabschnitten. Negative Werte können bei einer langsameren Referenz entstehen. Alle aufgelisteten Verzögerungen stehen in Millisekunden. Grenzentscheidungen aus den ursprünglichen Tests bleiben auch bei gerundeten Anzeigewerten erhalten.

## Spitzenlast

Die [bisherige Prüfung](../tests/probe_p07_022.py) führt in den beiden aktiven Abschnitten zu je 30 Sekunden insgesamt 2.000 Lichtfragen im gleichen Gespräch und 600 Fragen an einen lokalen Testserver mit neuen Gesprächen aus. Je Versuch sind 2.400 Automationsereignisse und 12.000 Zustandsmeldungen zu erfassen. Für diesen Vergleich sind weiterhin null Ablehnungen vorgeschrieben. Der separate Versuch mit gefüllter Modellwarteschlange prüft zusätzlich die kontrollierte Ablehnung bei tatsächlicher Sättigung.

| HA und Lauf | Abgewiesen | Automation ohne | Mit | Differenz | Takt zusätzlich | Empfänger zusätzlich | Ergebnis |
|---|---:|---:|---:|---:|---:|---:|---|
| 2026.11.3 · 1 | 0 | 37,295 | 57,780 | 20,485 | 20,896 | 20,488 | bestanden |
| 2026.12.2 · 1 | 0 | 3,599 | 6,388 | 2,788 | 1,200 | 1,328 | bestanden |
| 2026.12.2 · 2 | 0 | 2,406 | 6,387 | 3,981 | 1,640 | 1,766 | bestanden |
| 2026.12.2 · 3 | 0 | 3,473 | 7,954 | 4,481 | 2,589 | 2,439 | bestanden |

Ein einzelnes spätes Ereignis zählt für die absolute Verzögerung, auch wenn der relative p95-Wert die Anforderung erfüllt. Die nächste Tabelle zeigt die absoluten Werte mit FRIDAY. Die beiden rechten Spalten enthalten die Zeit vom vorgesehenen Start der Anfrage bis zur Antwort. Der Modellpfad verwendet einen kontrollierten lokalen HTTP-Dienst.

| HA und Lauf | Automation p99 | Maximum | Einzelwerte über 50 ms | Licht p95 | Modellpfad p95 |
|---|---:|---:|---:|---:|---:|
| 2026.11.3 · 1 | 211,633 | 400,257 | 128 | 38,907 | 335,437 |
| 2026.12.2 · 1 | 32,251 | 385,513 | 22 | 6,125 | 94,536 |
| 2026.12.2 · 2 | 32,493 | 248,396 | 19 | 6,417 | 88,996 |
| 2026.12.2 · 3 | 99,907 | 250,110 | 49 | 8,380 | 129,744 |

## Kurze Vergleichsläufe

Jede Zeile gehört zu einem eigenen Python-Prozess. Die Messung der Automation umfasst je 48 Aktionen mit und ohne FRIDAY. Ihr p95 ist der dritthöchste Wert. Der Takt und der Zustandsempfänger haben je 240 Messpunkte pro Zustand.

| HA | Lauf | Automation ohne | Mit | Differenz | Takt zusätzlich | Empfänger zusätzlich | Ergebnis der drei Tests |
|---|---:|---:|---:|---:|---:|---:|---|
| 2026.11.3 | 1 | 2,413 | 34,457 | 32,044 | 23,634 | 25,787 | bestanden |
| 2026.11.3 | 2 | 4,783 | 5,981 | 1,198 | -1,617 | -2,176 | bestanden |
| 2026.11.3 | 3 | 1,946 | 7,080 | 5,134 | 2,303 | 2,638 | 8.000 Freigaben fehlgeschlagen |
| 2026.12.2 | 1 | 20,421 | 7,873 | -12,547 | -6,717 | -6,658 | bestanden |
| 2026.12.2 | 2 | 2,321 | 4,643 | 2,321 | 1,144 | 0,175 | bestanden |
| 2026.12.2 | 3 | 2,600 | 60,265 | 57,665 | 53,856 | 48,969 | Ereignisschleife fehlgeschlagen |

Bei HA 2026.12.2 lag im dritten Durchlauf die Automationsdifferenz mit 57,665 ms um 7,665 ms zu hoch. Auch der Takt lag mit 53,856 ms über der Grenze. Die regulären Tests liefen ohne Detailinstrumentierung. Die genaue Ursache ist offen.

### Abfragen bei großen Freigabelisten

Bei HA 2026.11.3 lag im dritten Durchlauf die zusätzliche Verzögerung der Automation bei 5,134 ms. Die Geräteprüfung im selben Prozess erreichte aber 60,475 ms Thread-CPU-Zeit gegenüber höchstens 50 ms. Sie brach vor der Modellfrage ab. Der Strich kennzeichnet die fehlende Beobachtung. Den ersten Durchlauf jeder Anfrageart schließt das bestehende Testskript zum Aufwärmen aus. Aus acht weiteren Messwerten entspricht das p95 dem Höchstwert.

| HA | Lauf | CPU Licht | CPU Modellpfad | Höchstes lokales Sensor-p95 bei 1.000 bis 10.000 Zielen |
|---|---:|---:|---:|---:|
| 2026.11.3 | 1 | 9,040 | 7,456 | 6,790 |
| 2026.11.3 | 2 | 5,407 | 8,151 | 3,830 |
| 2026.11.3 | 3 | 60,475 | – | 4,980 |
| 2026.12.2 | 1 | 12,527 | 9,303 | 3,280 |
| 2026.12.2 | 2 | 5,069 | 8,124 | 3,990 |
| 2026.12.2 | 3 | 5,631 | 2,865 | 3,220 |

### Gesonderte Wiederholung mit Aufzeichnung

Die [Zusatzprüfung](../tests/probe_large_turns_022.py) führt denselben Test mit unveränderten Zusicherungen aus und zeichnet pro Anfrage den Weg der Vorauswahl auf. Die Kandidatenzahl stammt aus der Auswahl der tatsächlich geprüften Ziele. Eine leere Auswahl ist bei einer eindeutigen Wissensfrage möglich. Die CPU-Zeit für die Auswahl umfasst auch andere Arbeit dieses Threads innerhalb der gemessenen Zeitspanne. Die Speicherbereinigung betrifft den gesamten Prozess. Die Messung kann selbst Zeit kosten und ersetzt keinen vorherigen Lauf.

| HA | Test | Gemessene Anfragen | Auswahl | Höchste Zahl an Kandidaten | Auswahl CPU max. | Thread-CPU max. | Längste beobachtete Bereinigung ab 1 ms |
|---|---|---:|---|---:|---:|---:|---:|
| 2026.11.3 | Licht | 8 | area | 1 | 0,114 | 5,110 | – |
| 2026.11.3 | Modellpfad | 8 | general | 0 | 0,251 | 4,128 | – |
| 2026.12.2 | Licht | 8 | area | 1 | 0,087 | 4,023 | – |
| 2026.12.2 | Modellpfad | 8 | general | 0 | 0,190 | 6,059 | – |

Die Zusatzprüfung auf 2026.11.3 hat bestanden. Die Zusatzprüfung auf 2026.12.2 hat bestanden. Diese späteren Messungen liefern keinen rückwirkenden Beleg für die Ursache des ersten Ausreißers.

## Lokale Anfragen bei Modelllast

Alle Fälle verwenden 1.000 Testziele. Die Tabelle zeigt das jeweils höchste p95 in den einzelnen Kategorien der drei Durchläufe mit und der drei ohne Diagnose. Je Kategorie wurden mindestens 20 Antworten erfasst. Im vollen Modellpfad arbeiten die Tests mit einem aktiven Transport und vier tatsächlich wartenden Modellaufträgen. Die Schaltung wird über den HA-Dienstbus an eine simulierte Leuchte gesendet und lokal bestätigt. Die Prüfungen verlangen unter 250 ms lokaler Bearbeitungszeit. Für die spätere Geräteprüfung einschließlich Bestätigung gelten höchstens 3.000 ms.

| HA | Umgebung | Normal | Kaltstart | Warteschlange voll | Modell offline |
|---|---|---:|---:|---:|---:|
| 2026.11.3 | Parallel zum Funktionstest | 51,364 | 21,626 | 49,655 | 129,713 |
| 2026.12.2 | Parallel zum Funktionstest | 23,429 | 41,436 | 62,339 | 31,352 |
| 2026.12.2 | Einzeln | 30,033 | 16,037 | 2,132 | 3,698 |

Die 30 Kapazitätsprüfungen bestanden auf beiden HA-Versionen. Im zusammenhängenden Versuch beantwortete FRIDAY 640 Leseanfragen und 96 Modellanfragen in neuen Gesprächen. Anschließend gab es genau einen Aufruf zur Gerätesteuerung. Die gemessenen Strukturen umfassten am Ende 190.288 Byte einschließlich Filter, 32 Gesprächskontexte und 161 exakte Wiederholungskennungen. 66 alte Gesprächskontexte waren verdrängt worden. Die getrennten Prüfungen bei Überlast untersuchen unter anderem die Erholung nach Entlastung, Bestätigung und Abbruch, gleichzeitige Wiederholungen, geschützte Sitzungen und einen Rechteentzug.

## Ressourcen

Die Zahl der Speicherbereinigungen und die Prozess-CPU der aktiven Abschnitte beziehen sich auf insgesamt 60 Sekunden Sollzeit pro Versuch. Die Überschneidung zeigt die höchste Dauer der Speicherbereinigung innerhalb eines einzelnen verspäteten Automationsereignisses. Sie beschreibt eine zeitliche Überlappung und belegt keine alleinige Ursache. Die beiden rechten Spalten umfassen den gesamten Prüfprozess einschließlich Start, Referenzphasen und pytest. Bei HA 2026.12.2 kommt das Messprogramm hinzu. Die CPU-Prozentangabe bezieht sich auf einen Kern.

| HA und Lauf | Bereinigungen aktiv | Längste in ms | Überschneidung in ms | CPU aktiv in s | Gesamtdauer s | CPU gesamt |
|---|---:|---:|---:|---:|---:|---:|
| 2026.11.3 · 1 | 278 | 228,048 | 215,933 | 16,592 | 125,90 | 25,98 % |
| 2026.12.2 · 1 | 290 | 283,509 | 280,473 | 12,045 | 126,17 | 19,70 % |
| 2026.12.2 · 2 | 288 | 249,088 | 240,920 | 12,614 | 125,93 | 18,72 % |
| 2026.12.2 · 3 | 287 | 240,517 | 233,093 | 13,256 | 126,65 | 20,64 % |

Unter 2026.11.3 erreichte der Prüfprozess des Spitzenlaufs 234,0 MiB maximalen residenten Speicher. Das Prüfwerkzeug meldete für 2026.12.2 über die gesamte Serie einschließlich der übrigen Prüfschritte einen höchsten Prozesswert von 315,5 MiB. Die Zeiträume unterscheiden sich. Diese absoluten Werte dürfen weder als Speicherbedarf von FRIDAY noch als Versionsvergleich gewertet werden. Das [Ressourcenverfahren](https://docs.python.org/3.14/library/resource.html) erfasst hier die abgerechneten Kindprozesse.

Die Installation umfasst 1.730.856 Byte einschließlich Oberfläche und Übersetzungen. Die zusätzlichen Speicherbudgets bleiben unter 30 MB im Leerlauf, 60 MB im Normalbetrieb und 100 MB unter Spitzenlast. Die zusätzliche Leerlauf-CPU über zehn Minuten muss unter 0,5 % eines Kerns liegen. Dazu fehlen die [Vergleichsmessungen auf dem Pi](PRUEFUNG.md#ressourcenabnahme-auf-dem-referenz-pi). Die Angaben sind Laborergebnisse mit simulierten Geräten und Modellantworten.

## Einordnung

Das Prüfwerkzeug meldete für die gesamte Serie auf 2026.12.2 einen Fehlerstatus. Der dritte reguläre Durchlauf bleibt auch nach erfolgreichen Spitzenmessungen fehlgeschlagen. Es gab keine Änderung an Grenzwerten, bestehendem Testcode oder dem installierbaren Teil. Die beiden Fehler im regulären Vergleich erfordern getrennte Beobachtung. Eine stabile Einhaltung der Zeitgrenzen auf dem Pi kann aus diesem Laborlauf nicht abgeleitet werden.
