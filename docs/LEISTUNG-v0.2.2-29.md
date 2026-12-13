# FRIDAY Local · Last und Kapazitäten in Stand 29

**2 von 2 Spitzenversuchen und 5 von 6 kompletten regulären Läufen bestanden.** Die Spitzenversuche umfassten 5.200 Anfragen, davon 0 abgewiesen, und 4.800 erfasste Automationsereignisse. Im regulären Vergleich fiel die Abweichung auf HA 2026.11.3 mit 218,099 ms zusätzlicher Automationsverzögerung auf. Die Grenze bleibt bei 50 ms.

[Prüfergebnisse und Prüfsummen](PRUEFLAEUFE-v0.2.2-29.json) · [Testumfang](TESTBERICHT-v0.2.2.md#arbeitsstand-29) · [Vorheriger Bericht](LEISTUNG-v0.2.2-28.md) · [Prüfung auf dem Pi](Pi-Vergleich-v0.2.2.md#vergleich-für-stand-29)

## Aufbau der Vergleichsmessungen

Linux x86-64, Python 3.14.10 und dieselben Testskripte für beide Arbeitsstände. Die Messprozesse nutzten nacheinander die logischen CPUs 0 und 1. Für den Vergleich mit Stand 28 diente eine frisch entpackte Kopie des vollständigen Archivs. Die sechs Vorversuche und die zugehörigen Diagnosepaare waren vor den Funktionstests beendet. Für Stand 29 waren Funktionsprüfung, beide Sprachreihen, Browser- und Typprüfungen vor den Zeitvergleichen abgeschlossen. Keine weiteren von uns gestarteten Testreihen liefen parallel zu den isolierten Vergleichen. Die Auslastung des zugrunde liegenden Hosts lässt sich hier nicht garantieren.

Jeder Vergleich enthält vier aufeinanderfolgende Abschnitte. In den beiden äußeren ist die Integration entladen, in beiden mittleren geladen. Die p95-Differenz ist der Unterschied der beiden zusammengefassten Verteilungen. Negative Werte können bei langsamer Referenz entstehen. Alle Zeitangaben in den folgenden Tabellen sind Millisekunden, sofern keine andere Einheit angegeben ist. Die Wertung übernimmt das Ergebnis der ungerundeten Prüfung.

## Spitzenlast

Der [ursprüngliche Test](../tests/probe_p07_022.py) führt in den beiden aktiven Abschnitten zu je 30 Sekunden insgesamt 2.000 Lichtfragen im gleichen Gespräch und 600 Fragen an einen lokalen Testserver mit neuen Gesprächen aus. Je Versuch sind 2.400 Automationsereignisse und 12.000 Zustandsmeldungen zu erfassen. Es sind weiterhin null Ablehnungen zulässig. Auf 2026.11.3 lief der Test mit `P07_LONG=1`, auf 2026.12.2 mit dem [Prüfwerkzeug](../tools/check_pi.py) und `--single-peak`. Diese Einzelmessungen ersetzen keine dreifache Wiederholung auf dem Zielgerät.

| HA | Abgewiesen | Automation ohne | Mit | Differenz | Takt zusätzlich | Zustand zusätzlich | Ergebnis |
|---|---:|---:|---:|---:|---:|---:|---|
| 2026.11.3 | 0 | 3,221 | 7,236 | 4,015 | 2,073 | 2,160 | bestanden |
| 2026.12.2 | 0 | 7,976 | 25,203 | 17,227 | 17,207 | 16,507 | bestanden |

Die absoluten Verzögerungen einzelner Aktionen sind auch bei bestandener p95-Prüfung sichtbar. Die beiden rechten Spalten enthalten die Zeiten für Fragen, die mit einer simulierten Leuchte bzw. einem Testserver beantwortet wurden.

| HA | Automation p99 | Maximum | Einzelwerte über 50 ms | Licht p95 | Modellpfad p95 |
|---|---:|---:|---:|---:|---:|
| 2026.11.3 | 116,666 | 247,596 | 43 | 6,889 | 177,992 |
| 2026.12.2 | 205,309 | 417,202 | 81 | 20,692 | 222,608 |

Bei 2026.11.3 dauerte die längste Automation im aktiven Abschnitt 247,596 ms. Davon überschnitten sich 237,609 ms mit einer Python-Speicherbereinigung. Auf 2026.12.2 betrug die höchste beobachtete Verzögerung 417,202 ms. Insgesamt lagen dort 81 von 2.400 Einzelwerten über 50 ms. Der Test erfasst den ganzen Prozess einschließlich Home Assistant und Testumgebung. Die Zuordnung der bereinigten Objekte zu einzelnen Integrationen ist damit nicht möglich. Die regulären Messungen haben keine solche Instrumentierung. Aus dem Spitzenversuch lässt sich die Ursache eines regulären Ausreißers nicht ableiten.

## Reguläre Last mit Stand 29

Jede Zeile gehört zu einem eigenen Python-Prozess. Die Messung der Automation umfasst je 48 Aktionen mit und ohne FRIDAY. Ihr p95 ist der dritthöchste Wert. Der Takt und der Zustandsempfänger haben je 240 Messpunkte. Die letzte Spalte enthält auch die separate Prüfung mit 8.000 Freigaben und die Prüfung des Sensorindex.

| HA | Lauf | Automation ohne | Mit | Differenz | Takt zusätzlich | Zustand zusätzlich | Ergebnis der drei Tests |
|---|---:|---:|---:|---:|---:|---:|---|
| 2026.11.3 | 1 | 85,748 | 4,575 | -81,173 | -68,972 | -68,504 | bestanden |
| 2026.11.3 | 2 | 13,332 | 3,669 | -9,663 | -1,519 | -3,268 | bestanden |
| 2026.11.3 | 3 | 1,954 | 220,053 | 218,099 | 204,265 | 204,246 | Ereignisschleife fehlgeschlagen |
| 2026.12.2 | 1 | 2,908 | 4,223 | 1,315 | 2,109 | 0,926 | bestanden |
| 2026.12.2 | 2 | 2,535 | 4,744 | 2,209 | 0,993 | 0,666 | bestanden |
| 2026.12.2 | 3 | 2,068 | 12,321 | 10,253 | 2,882 | 2,008 | bestanden |

Auf HA 2026.11.3 war im ersten Lauf schon die Referenz mit 85,748 ms langsam. Im dritten Lauf lag die Referenz bei 1,954 ms und das aktive System bei 220,053 ms. Auch der Takt und die Verarbeitung der Zustandsmeldungen lagen im dritten Lauf um mehr als 200 ms höher. Die Phasen mit der Verzögerung wechselten. Die Ursache bleibt offen.

### Frische Vergleichsmessungen des unveränderten Standes 28

Diese Tabelle enthält die erneuten Messungen aus diesem Arbeitsblock. Die im früheren Bericht dokumentierten Messungen bleiben separat erhalten. Drei der sechs erneuten Durchläufe scheiterten an der Ereignisschleife.

| HA | Lauf | Automation ohne | Mit | Differenz | Takt zusätzlich | Zustand zusätzlich | Ergebnis der drei Tests |
|---|---:|---:|---:|---:|---:|---:|---|
| 2026.11.3 | 1 | 1,943 | 4,194 | 2,251 | 0,331 | 0,077 | bestanden |
| 2026.11.3 | 2 | 2,190 | 113,084 | 110,894 | 102,348 | 97,319 | Ereignisschleife fehlgeschlagen |
| 2026.11.3 | 3 | 2,583 | 187,339 | 184,756 | 195,487 | 195,562 | Ereignisschleife fehlgeschlagen |
| 2026.12.2 | 1 | 59,564 | 4,741 | -54,823 | -46,171 | -46,206 | bestanden |
| 2026.12.2 | 2 | 2,632 | 139,337 | 136,705 | 132,696 | 127,630 | Ereignisschleife fehlgeschlagen |
| 2026.12.2 | 3 | 2,267 | 4,708 | 2,441 | 1,777 | 1,098 | bestanden |

Beide Reihen zeigen eine erhebliche Streuung. Die Änderungen an der Erkennung englischer Schaltwünsche und ihrer Priorisierung erklären keine allgemeine Beschleunigung der in diesem Test gestellten Fragen. Es gab keine Änderung an Speicherbereinigung, Zeitgrenzen, Abtastung oder Ablehnungsregeln der Messung.

### Große Freigabelisten und Sensorindex

Bei 8.000 Freigaben gilt eine eigene Obergrenze von 50 ms für die längste Thread-CPU-Zeit aus acht Anfragen. Die letzte Spalte zeigt das höchste lokale p95 bei 1.000, 3.000, 8.000 und 10.000 Zielen. Die Einzelwerte stehen im Prüfprotokoll.

| Stand | HA | Lauf | CPU Licht | CPU Modellpfad | Höchstes lokales Sensor-p95 |
|---|---|---:|---:|---:|---:|
| 28 | 2026.11.3 | 1 | 2,717 | 2,926 | 3,460 |
| 28 | 2026.11.3 | 2 | 2,255 | 2,888 | 3,150 |
| 28 | 2026.11.3 | 3 | 2,249 | 3,803 | 3,760 |
| 28 | 2026.12.2 | 1 | 2,651 | 5,000 | 3,980 |
| 28 | 2026.12.2 | 2 | 2,575 | 3,268 | 4,550 |
| 28 | 2026.12.2 | 3 | 7,899 | 6,713 | 3,400 |
| 29 | 2026.11.3 | 1 | 3,723 | 6,112 | 6,550 |
| 29 | 2026.11.3 | 2 | 2,700 | 3,310 | 3,570 |
| 29 | 2026.11.3 | 3 | 5,150 | 5,445 | 6,530 |
| 29 | 2026.12.2 | 1 | 3,853 | 4,687 | 4,400 |
| 29 | 2026.12.2 | 2 | 2,610 | 4,994 | 4,820 |
| 29 | 2026.12.2 | 3 | 4,002 | 6,400 | 4,820 |

### Zusatzdiagnose der Ereignisschleife

[Diagnosewerkzeug](../tools/diagnose_p07.py) in eigenen Prozessen. Die Kontrolle entlädt FRIDAY in allen vier Abschnitten. Für Stand 28 wurden einzelne Codeabschnitte mit erfasst. Bei Stand 29 bleibt diese Zusatzoption aus. Die Messverfahren verursachen unterschiedlichen eigenen Aufwand. Einzelne verspätete Automationen können auch bei bestandener p95-Prüfung auftreten. Unabhängig vom Ergebnis ändern diese Messungen keine der ursprünglichen Wertungen.

| Stand | HA | Mittlere Phasen | Takt zusätzlich | Zustand zusätzlich | Automation zusätzlich | Über 50 ms in den mittleren Phasen | Ergebnis |
|---|---|---|---:|---:|---:|---:|---|
| 28 | 2026.11.3 | aktiv | 41,296 | 41,214 | 46,140 | 2 | bestanden |
| 28 | 2026.11.3 | entladen | -0,085 | -0,068 | -0,225 | 0 | bestanden |
| 28 | 2026.12.2 | aktiv | 41,210 | 40,990 | 46,892 | 2 | bestanden |
| 28 | 2026.12.2 | entladen | 0,047 | 0,050 | -0,481 | 0 | bestanden |
| 29 | 2026.11.3 | aktiv | 100,358 | 95,255 | 103,461 | 5 | fehlgeschlagen |
| 29 | 2026.11.3 | entladen | 11,624 | 11,886 | 15,397 | 0 | bestanden |
| 29 | 2026.12.2 | aktiv | 1,700 | 0,914 | 3,484 | 0 | bestanden |
| 29 | 2026.12.2 | entladen | 0,113 | -0,032 | 0,614 | 0 | bestanden |

Auf HA 2026.11.3 verfehlte auch die instrumentierte Wiederholung mit einer Differenz von 103,461 ms das Ziel. Ihre entladene Kontrolle lag bei 15,397 ms. In der zweiten aktiven Phase waren fünf Automationen um mehr als 50 ms verspätet. Die erste davon erreichte 147,425 ms. Davon überschnitten sich 120,231 ms mit aufgezeichneten Aufrufen der Ereignisschleife und 0 ms mit der Speicherbereinigung. Es blieben 27,194 ms ohne Zuordnung.

Die Aufzeichnung zeigt zwei Abschnitte der Lichtabfrage von 38,388 und 51,876 ms sowie die Verarbeitung von Zustandsänderungen. Innerhalb eines Zustandswechsels dauerte die Prüfung der Leseberechtigung durch FRIDAY 28,330 ms. Darin enthalten waren 20,885 ms für den aktuellen Katalogeintrag. Diese Zeiten sind verschachtelt. Sie werden nicht addiert. Beide Lichtabfragen umfassen auch HA und den Testaufbau. Damit ist eine Mitwirkung der Integration an diesem einzelnen Ausreißer messbar. Die Aufzeichnung erklärt weder die gesamte Verzögerung noch die Ursache des getrennten regulären Laufs.

Für den Vergleich auf dem Pi sind bei einer Wiederholung insbesondere die aktuellen Geräte- und Freigabeprüfungen in [Presence.readable](../custom_components/friday_local/presence.py) und [Catalog.live](../custom_components/friday_local/catalog.py) relevant. Beide prüfen die aktuelle Zuordnung auch vor einer verzögert verarbeiteten Registry-Meldung. Sie bleiben aktiv, damit ein zwischenzeitlicher Rechteentzug wirksam ist. Auf HA 2026.12.2 blieben beide Zusatzmessungen im Rahmen.

## Lokale Anfragen und Kapazitäten

Alle lokalen Zeitprofile verwenden 1.000 Testziele. Die Tabelle zeigt das jeweils höchste p95 in den einzelnen Kategorien der drei Durchläufe mit und der drei ohne Diagnose. Je Kategorie wurden mindestens 20 Antworten erfasst. Beim simulierten Modellkaltstart meldet der Testdienst ein entladenes Modell und hält die erste Generierung offen. Gemessen werden die parallel gestellten lokalen Fragen und Schaltwünsche. Die zusätzliche HA-Startzeit wird auf dem Pi gesondert geprüft.

| HA | Umgebung | Normal | Kaltstart | Warteschlange voll | Modell offline |
|---|---|---:|---:|---:|---:|
| 2026.11.3 | Parallel zum Funktionstest | 6,856 | 21,644 | 72,141 | 23,704 |
| 2026.12.2 | Parallel zum Funktionstest | 3,938 | 21,208 | 2,697 | 4,354 |
| 2026.12.2 | Einzeln | 3,201 | 21,877 | 12,500 | 2,888 |

Die 30 Kapazitätsprüfungen bestanden auf beiden HA-Versionen. Im [zusammenhängenden Versuch](../tests/probe_capacity_022.py) beantwortete FRIDAY 640 Leseanfragen und 96 Modellanfragen in neuen Gesprächen. Anschließend gab es genau einen Aufruf zur Gerätesteuerung. Die folgenden Werte beschreiben die belegten Python-Strukturen der Gesprächsverwaltung einschließlich des Wiederholungsschutzes. Der Versuchsaufbau ermittelt die Größe einmal je Objekt und lässt HA, den Ereigniszyklus, Tasks und Code außen vor.

| HA | Umgebung | Belegte Gespräche | Verdrängte Gespräche | Exakte Einträge | Filter in Byte | Strukturen insgesamt in Byte |
|---|---|---:|---:|---:|---:|---:|
| 2026.11.3 | Parallel zum Funktionstest | 32 | 66 | 161 | 32.768 | 190.288 |
| 2026.12.2 | Parallel zum Funktionstest | 32 | 66 | 161 | 32.768 | 190.288 |
| 2026.12.2 | Einzeln | 32 | 66 | 161 | 32.768 | 190.288 |

### Modellwarteschlange und Wiederholungsschutz gleichzeitig voll

Der [neue Test mit HA Assist](../tests/probe_addressed_022.py) lief auf beiden HA-Versionen in Deutsch und Englisch. Ein Aufruf arbeitete am Testmodell, vier weitere warteten. Die nächste Modellfrage wurde kontrolliert abgewiesen. Vor dem Schalten enthielt der Wiederholungsschutz 509 geschützte Kennungen, die Kennung der bereits vor dem Aufruf abgewiesenen Modellfrage und zwei abgeschlossene Lesevorgänge. Die 512 Einträge entstanden durch gezieltes Auffüllen mit Testkennungen. Die Modellwarteschlange wurde durch parallele Anfragen an den echten Warteschlangencode gefüllt. Ein Testdienst hielt die Antwort zurück.

1. Drei ausdrückliche Schaltwünsche schalteten die Testleuchte ein, aus und wieder ein. Alle 509 geschützten Kennungen blieben erhalten. Die verdichtete Modellkennung wurde bei erneuter Zustellung als Duplikat erkannt.
2. Beim vierten Auftrag waren alle 512 Kennungen geschützt. FRIDAY lehnte ihn ab. Ein autorisiertes „Stopp“ beendete dennoch einen wartenden Modellauftrag. Nach Freigabe der Modellantwort erfolgte kein nachträglicher Schaltaufruf.
3. Vier abgeschlossene Modellantworten standen nun zum Verdichten bereit. Erst der nächste, neu gestellte Auftrag schaltete die Leuchte aus. Dazu war kein Neustart erforderlich.

Alle vier Versuche ergaben je genau eine Ablehnung an der Modellwarteschlange, eine Ablehnung wegen belegter Wiederholungsplätze und vier gewollte Schaltaufrufe. Die Prüfung deckt die gezielt belegten Grenzen ab. Sie belegt keine unbegrenzte Verarbeitungskapazität.

## CPU und Speicher

Die Zeiten der beiden aktiven Abschnitte beziehen sich auf insgesamt 60 Sekunden Sollzeit pro Versuch. Die Überschneidung zeigt die maximale Dauer der Speicherbereinigung innerhalb einer verspäteten Automation. Die letzte Spalte bezieht sich auf den gesamten Testprozess des Spitzenversuchs einschließlich Einrichtung und Referenz, gemessen in Prozent eines CPU-Kerns.

| HA | Bereinigungen aktiv | Längste in ms | Überschneidung in ms | CPU aktiv in s | Gesamtdauer s | CPU gesamt |
|---|---:|---:|---:|---:|---:|---:|
| 2026.11.3 | 277 | 254,850 | 237,609 | 13,369 | 127,065 | 20,85 % |
| 2026.12.2 | 290 | 299,909 | 299,909 | 17,255 | 127,231 | 25,21 % |

Unter 2026.11.3 erreichte der Prüfprozess des Spitzenlaufs 233,4 MiB maximalen residenten Speicher. Das Prüfwerkzeug meldete für 2026.12.2 über seine vier Schritte einschließlich HA höchstens 315,9 MiB. Diese Werte betreffen ganze Prüfprozesse einschließlich der Testumgebung. Die Installation umfasst 1.733.190 Byte einschließlich Oberfläche und Übersetzungen. Dafür gilt eine Grenze von 15 MB.

### Gesonderte kurze Leerlaufmessung

Für den [Zusatzversuch](../tools/bench_idle.py) auf HA 2026.12.2 entstanden zwei frische Testinstanzen mit je 2.921 Entitäten. Die zweite erhielt FRIDAY mit 84 Freigaben und zwölf lokalen CO₂-Abfragen. Beide warteten vor der Messung 15 Sekunden. Die CPU-Messdauer betrug jeweils 30 Sekunden. Dieser einzelne Labordurchlauf dient der Einordnung. Die Speicherwerte stehen in MiB, die CPU-Angaben in Prozent eines Kerns und deren Differenz in Prozentpunkten.

| Größe | Ohne FRIDAY | Mit FRIDAY | Differenz |
|---|---:|---:|---:|
| CPU im Leerlauf | 0,0051 | 0,0103 | 0,0052 |
| RSS im Leerlauf | 226,100 | 234,279 | 8,179 |
| PSS im Leerlauf | 212,593 | 221,312 | 8,719 |
| RSS in der Abfragephase | 222,359 | 230,352 | 7,993 |
| Höchste RSS-Stichprobe | 226,277 | 234,281 | 8,004 |
| Modellaufrufe | 0 | 0 | 0 |

Die Einrichtung der Integration dauerte in diesem Versuch 290,18 ms. Der zuvor gestartete HA-Prozess zählt in dieser Zeitmessung nicht mit. Die Datenbank der Testintegration meldete 22.072 Byte. Beim Hochfahren der isolierten Testumgebung meldeten HA Analytics und Marketplace fehlende Netzwerkschnittstellen (Betriebssystemfehler 19). Dieser Laboraufbau ist nur eingeschränkt mit einem vollständigen HA-Start vergleichbar. Die höchste RSS-Stichprobe bezieht sich auf die zwölf lokalen Anfragen und den Leerlauf. Der Spitzenversuch mit 2.600 Anfragen erfolgt in einem anderen Prozess.

Die zusätzlichen Speicherbudgets bleiben unter 30 MB im Leerlauf, 60 MB im Normalbetrieb und 100 MB unter Spitzenlast. Die zusätzliche Leerlauf-CPU muss über zehn Minuten unter 0,5 % eines CPU-Kerns liegen. Diese [Ressourcenabnahme auf dem Referenz-Pi](PRUEFUNG.md#ressourcenabnahme-auf-dem-referenz-pi) steht aus.

## Einordnung

Auf HA 2026.12.2 ist die gekürzte Laborprüfung bestanden. Das Protokoll einer gekürzten Messung hat immer `series_passed=false`. Die vollständige Pi-Reihe bleibt erforderlich. Über beide Versionen bestanden 5 von sechs regulären Zeitläufen. Der fehlgeschlagene Durchlauf auf HA 2026.11.3 bleibt in der Wertung. Die [Aufzeichnung](PRUEFLAEUFE-v0.2.2-29.json) enthält auch die Gegenproben und die fehlgeschlagenen Testentwürfe. Grenzwerte und bisherige Tests wurden beibehalten.
