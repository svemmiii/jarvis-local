# FRIDAY Local · Last und Kapazitäten in Stand 30

**3 von sechs regulären Zeitläufen bestanden.** 2 von 2 Spitzenversuchen bestanden. Die aktiven Phasen umfassten 5.200 Anfragen mit 0 Ablehnungen und 4.800 Automationsereignissen. Der höchste zusätzliche p95 der Automationen betrug im regulären Vergleich 182,500 ms. Die Grenze bleibt bei 50 ms.

[Prüfergebnisse und Prüfsummen](PRUEFLAEUFE-v0.2.2-30.json) · [Testumfang](TESTBERICHT-v0.2.2.md#arbeitsstand-30) · [Vorheriger Bericht](LEISTUNG-v0.2.2-29.md) · [Prüfung auf dem Pi](Pi-Vergleich-v0.2.2.md#vergleich-für-stand-30)

## Aufbau der Vergleichsmessungen

Linux x86-64, Python 3.14.10 und dieselben regulären Tests für beide Arbeitsstände. Die Messprozesse nutzten nacheinander die logischen CPUs 0 und 1. Für Stand 29 diente eine frisch entpackte Kopie des vollständigen Archivs. Die sechs Vorversuche waren vor den Funktionstests beendet. Für Stand 30 waren die Funktionstests, Sprachreihen, Browser- und Typprüfungen vor den isolierten Zeitvergleichen abgeschlossen. Keine weiteren von uns gestarteten Testreihen liefen parallel zu diesen Vergleichen. Die Auslastung des zugrunde liegenden Hosts lässt sich hier nicht garantieren.

Jeder Vergleich enthält vier aufeinanderfolgende Abschnitte. In den beiden äußeren ist die Integration entladen, in beiden mittleren geladen. Die p95-Differenz ist der Unterschied der beiden zusammengefassten Verteilungen. Negative Werte können bei langsamer Referenz entstehen. Alle Zeitangaben in den folgenden Tabellen sind Millisekunden, sofern keine andere Einheit angegeben ist. Die Wertung übernimmt das Ergebnis der ungerundeten Prüfung.

## Spitzenlast

Der [ursprüngliche Test](../tests/probe_p07_022.py) führt in den beiden aktiven Abschnitten zu je 30 Sekunden insgesamt 2.000 Lichtfragen im gleichen Gespräch und 600 Fragen an einen lokalen Testserver mit neuen Gesprächen aus. Je Versuch sind 2.400 Automationsereignisse und 12.000 Zustandsmeldungen zu erfassen. Es sind weiterhin null Ablehnungen zulässig. Auf 2026.11.3 lief der Test mit `P07_LONG=1`, auf 2026.12.2 mit dem [Prüfwerkzeug](../tools/check_pi.py) und `--single-peak`. Diese Einzelmessungen ersetzen keine dreifache Wiederholung auf dem Zielgerät.

| HA | Abgewiesen | Automation ohne | Mit | Differenz | Takt zusätzlich | Zustand zusätzlich | Ergebnis |
|---|---:|---:|---:|---:|---:|---:|---|
| 2026.11.3 | 0 | 2,525 | 6,674 | 4,150 | 1,622 | 1,863 | bestanden |
| 2026.12.2 | 0 | 3,396 | 6,599 | 3,203 | 1,668 | 1,632 | bestanden |

Die absoluten Verzögerungen einzelner Aktionen sind auch bei bestandener p95-Prüfung sichtbar. Die beiden rechten Spalten enthalten die Zeiten für Fragen, die mit einer simulierten Leuchte bzw. einem Testserver beantwortet wurden.

| HA | Automation p99 | Maximum | Einzelwerte über 50 ms | Licht p95 | Modellpfad p95 |
|---|---:|---:|---:|---:|---:|
| 2026.11.3 | 45,607 | 225,919 | 22 | 6,426 | 116,911 |
| 2026.12.2 | 55,900 | 258,531 | 27 | 6,647 | 101,363 |

### Was einzelne verspätete Automationen zeigen

Im Spitzenversuch auf HA 2026.11.3 überschritten 11 von 2.400 Automationen ohne FRIDAY und 22 mit FRIDAY die absolute Dauer von 50 ms. Unter 2026.12.2 waren es 29 ohne und 27 mit FRIDAY. Die verbindliche Grenze von 50 ms bezieht sich auf den **zusätzlichen p95**. Einzelne lange Pausen bleiben für den Betrieb relevant.

| HA | Längster Einzelwert mit FRIDAY | Vor Auslösen des Ereignisses | Zwischen Ereignis und Aktion | Längster zusammenhängender Abschnitt der Lichtabfrage in dieser Phase | Längste Python-Speicherbereinigung in dieser Phase |
|---|---:|---:|---:|---:|---:|
| 2026.11.3 | 225,919 | 224,588 | 1,331 | 237,442 | 235,232 |
| 2026.12.2 | 258,531 | 0,494 | 258,037 | 255,374 | 253,860 |

Auf 2026.11.3 trat die Verzögerung fast vollständig vor dem Senden des Ereignisses auf. Auf 2026.12.2 war das Ereignis rechtzeitig auf dem Bus, die Ausführung der Automation wartete. In beiden Fällen fiel die jeweilige längste Aktion in die Zeit einer langen Lichtabfrage. Deren Zeit umfasst den aufrufenden Test und die beteiligten HA-Komponenten. Die Speicherbereinigung betrifft den gesamten Prozess. Die Spalten messen überlappende Intervalle und dürfen nicht addiert werden.

Bei derselben Prüfung auf 2026.12.2 dauerte eine einzelne Automation auch in einer entladenen Phase rund 315 ms. Die Messdaten trennen den Zeitpunkt einer Speicherbereinigung von deren Auslöser nicht zuverlässig. Die kurzen, fehlgeschlagenen regulären Prüfungen liefen ohne Detailaufzeichnung. Ihnen lässt sich diese Ursache daher nicht zuordnen. In HA wurden keine globalen Einstellungen zur Speicherbereinigung verändert.

## Reguläre Last mit Stand 30

Jede Zeile gehört zu einem eigenen Python-Prozess. Die Messung der Automation umfasst je 48 Aktionen mit und ohne FRIDAY. Ihr p95 ist der dritthöchste Wert. Der Takt und der Zustandsempfänger haben je 240 Messpunkte. Die letzte Spalte enthält auch die separate Prüfung mit 8.000 Freigaben und die Prüfung des Sensorindex.

| HA | Lauf | Automation ohne | Mit | Differenz | Takt zusätzlich | Zustand zusätzlich | Ergebnis der drei Tests |
|---|---:|---:|---:|---:|---:|---:|---|
| 2026.11.3 | 1 | 10,902 | 4,419 | -6,484 | -3,654 | -3,127 | bestanden |
| 2026.11.3 | 2 | 2,009 | 71,573 | 69,564 | 66,633 | 66,173 | Ereignisschleife fehlgeschlagen |
| 2026.11.3 | 3 | 2,328 | 87,236 | 84,908 | 100,575 | 95,605 | Ereignisschleife fehlgeschlagen |
| 2026.12.2 | 1 | 2,072 | 184,572 | 182,500 | 173,569 | 173,562 | Ereignisschleife fehlgeschlagen |
| 2026.12.2 | 2 | 1,838 | 13,845 | 12,007 | 6,623 | 6,647 | bestanden |
| 2026.12.2 | 3 | 5,101 | 4,181 | -0,920 | 0,375 | -0,072 | bestanden |

Auf HA 2026.11.3 verfehlten Lauf 2 und 3 die Vorgabe. Auf 2026.12.2 betraf es den ersten Lauf. Bei allen drei Ausreißern waren gleichzeitig der Takt, die Zustandsmeldungen und die Automationen um mehr als 50 ms verzögert. Das kann in dieser Zeit auch andere Automationen treffen. Die kurzen Einzelantworten auf lokale Anfragen sind daher nur ein Teil der Bewertung.

### Unveränderter Stand 29 im selben Arbeitsblock

Von den sechs erneuten Vergleichen bestanden vier. In einem Fall benötigte der Modellpfad bei 8.000 Freigaben 57,228 ms Thread-CPU-Zeit. Ein anderer scheiterte mit 340,044 ms zusätzlicher Automationsverzögerung. Die vorherigen Ergebnisse bleiben im [Bericht für Stand 29](LEISTUNG-v0.2.2-29.md) erhalten.

| HA | Lauf | Automation ohne | Mit | Differenz | Takt zusätzlich | Zustand zusätzlich | Ergebnis der drei Tests |
|---|---:|---:|---:|---:|---:|---:|---|
| 2026.11.3 | 1 | 2,299 | 4,497 | 2,198 | 1,103 | 0,778 | bestanden |
| 2026.11.3 | 2 | 3,140 | 4,372 | 1,232 | 2,729 | 2,014 | bestanden |
| 2026.11.3 | 3 | 6,800 | 3,618 | -3,182 | -2,052 | -2,910 | bestanden |
| 2026.12.2 | 1 | 22,877 | 4,645 | -18,231 | -13,308 | -13,365 | 8.000 Freigaben fehlgeschlagen |
| 2026.12.2 | 2 | 2,046 | 6,333 | 4,287 | 2,601 | 2,361 | bestanden |
| 2026.12.2 | 3 | 2,240 | 342,283 | 340,044 | 331,299 | 331,260 | Ereignisschleife fehlgeschlagen |

Im direkten Vergleich bestanden mit Stand 30 weniger reguläre Läufe. Der höchste Wert lag niedriger. Die Stichprobe belegt weder eine stabile Verbesserung der Ereignisschleife noch eine bestimmte Ursache der Schwankungen. Der getrennte Vergleich der Geräteprüfung weiter unten erfasst nur einen kleinen Teil der Arbeit.

### Große Freigabelisten und Sensorindex

Bei 8.000 Freigaben gilt eine eigene Obergrenze von 50 ms für die längste Thread-CPU-Zeit aus acht Anfragen. Die letzte Spalte zeigt das höchste lokale p95 bei 1.000, 3.000, 8.000 und 10.000 Zielen. Die Einzelwerte stehen im Prüfprotokoll.

| Stand | HA | Lauf | CPU Licht | CPU Modellpfad | Höchstes lokales Sensor-p95 |
|---|---|---:|---:|---:|---:|
| 29 | 2026.11.3 | 1 | 11,393 | 6,046 | 4,540 |
| 29 | 2026.11.3 | 2 | 5,339 | 5,987 | 3,380 |
| 29 | 2026.11.3 | 3 | 3,020 | 4,482 | 4,200 |
| 29 | 2026.12.2 | 1 | 28,978 | 57,228 | 4,100 |
| 29 | 2026.12.2 | 2 | 6,580 | 4,452 | 4,550 |
| 29 | 2026.12.2 | 3 | 4,372 | 4,677 | 8,970 |
| 30 | 2026.11.3 | 1 | 2,739 | 11,960 | 3,780 |
| 30 | 2026.11.3 | 2 | 2,774 | 3,366 | 3,490 |
| 30 | 2026.11.3 | 3 | 2,294 | 2,516 | 4,090 |
| 30 | 2026.12.2 | 1 | 8,474 | 4,508 | 5,040 |
| 30 | 2026.12.2 | 2 | 3,305 | 2,856 | 6,000 |
| 30 | 2026.12.2 | 3 | 2,494 | 3,606 | 3,260 |

### Zusatzdiagnose der Ereignisschleife

Die [Zusatzdiagnose](../tools/diagnose_p07.py) wechselt zwischen Versuchen mit FRIDAY in den mittleren Abschnitten und Kontrollversuchen, in denen FRIDAY in allen vier Abschnitten entladen bleibt. Jeder Versuch läuft in einem eigenen Prozess. Die Kontrollmessungen zeigen, wie stark die Zeiten auch innerhalb desselben HA-Prozesses streuen können. Diese Versuche zählen nicht zur regulären Abnahme.


| Stand | HA | Mittlere Phasen | Takt zusätzlich | Zustand zusätzlich | Automation zusätzlich | Über 50 ms in den mittleren Phasen | Ergebnis |
|---|---|---|---:|---:|---:|---:|---|
| 30 | 2026.11.3 | aktiv | 1,530 | 0,813 | 3,652 | 0 | bestanden |
| 30 | 2026.11.3 | entladen | -0,758 | -1,009 | -3,591 | 0 | bestanden |
| 30 | 2026.11.3 | entladen | 0,384 | 0,163 | 1,609 | 0 | bestanden |
| 30 | 2026.11.3 | aktiv | 1,317 | 0,638 | 2,726 | 0 | bestanden |
| 30 | 2026.12.2 | aktiv | 1,490 | 0,848 | 2,625 | 0 | bestanden |
| 30 | 2026.12.2 | entladen | -0,034 | -0,025 | -0,214 | 0 | bestanden |
| 30 | 2026.12.2 | entladen | -0,047 | -0,056 | -0,303 | 0 | bestanden |
| 30 | 2026.12.2 | aktiv | 1,134 | 0,834 | 3,963 | 0 | bestanden |

Von 8 Diagnoseversuchen gelangen 8. Die Differenz der Automationszeiten lag mit FRIDAY zwischen 2,625 und 3,963 ms. Die Differenz der Automationszeiten lag bei entladener Integration zwischen -3,591 und 1,609 ms. Diese Versuche enthalten zusätzliche Zeitmessungen. Sie ersetzen keinen der sechs regulären Läufe.

## Geräteprüfung im direkten Vergleich

Stand 30 liest den aktuellen Registereintrag, Geräte- und Raumzuordnungen, Aliasse, Labels und die Freigabe für Assist. Stimmen alle 17 Felder mit dem unveränderlichen Katalogeintrag überein, entfällt dessen Neukonstruktion. Das gilt auch für das Feld `exposed`, das die normale Gleichheitsprüfung nicht berücksichtigt. Alte und neue Berechtigungen müssen weiterhin bei jedem Zugriff gegen die aktuellen Angaben geprüft werden. Der Katalog hat keinen zusätzlichen Speicher für Einträge erhalten.

Der [Messcode](../tests/probe_catalog_022.py) führt je Fall erst 100 Aufrufe zum Aufwärmen und anschließend 25 Gruppen mit je 100 Aufrufen aus. Jede Zahl ist der Median der mittleren CPU-Zeit pro Aufruf in den Gruppen, anschließend der Median über die Versuche. Gemessen wird die CPU-Zeit des ausführenden Threads in **Mikrosekunden**. Negative Änderungen bedeuten weniger CPU-Zeit. Die Einzelwerte und die verstrichene Zeit stehen in der [Messdatei](PRUEFLAEUFE-v0.2.2-30.json).

- Der einfache Eintrag ist ein Schalter für den Schlafstatus ohne Labels. Das Licht hat einen Raum, einen Alias und ein Label.
- Die Rechteprüfung umfasst einen aktuellen Geräteabruf und eine Leseberechtigung. Die Zustandsmessung setzt den Schalter in Home Assistant abwechselnd auf ein und aus und prüft unmittelbar den erkannten Ruhemodus. Die vier Wege überschneiden sich und dürfen nicht addiert werden.
- Unter Stand 29 erstellte die Abfrage für jeden unveränderten Eintrag ein neues Objekt. Stand 30 lieferte in jedem Versuch 100 von 100 Mal den identischen Katalogeintrag zurück. Der Berechtigungstest deckt auch einen Entzug bei unveränderten Gerätedaten ab.

### Je drei getrennte Prozesse pro Fassung und HA-Version

Das unveränderte Archiv 29 wurde um dieselbe Messdatei ergänzt. Der zweite Durchgang kehrte die Reihenfolge der beiden Fassungen um. Die Werte hängen auch von der Hostauslastung ab.

| HA | Arbeitsschritt | Stand 29 in µs | Stand 30 in µs | Änderung |
|---|---|---:|---:|---:|
| 2026.11.3 | Einfacher Eintrag | 5,877 | 4,495 | -23,5 % |
| 2026.11.3 | Leuchte mit Label | 5,153 | 4,648 | -9,8 % |
| 2026.11.3 | Leserecht mit aktuellem Eintrag | 10,212 | 9,063 | -11,2 % |
| 2026.11.3 | Zustandswechsel einschließlich HA | 23,347 | 31,687 | 35,7 % |
| 2026.12.2 | Einfacher Eintrag | 6,186 | 5,397 | -12,7 % |
| 2026.12.2 | Leuchte mit Label | 5,217 | 5,067 | -2,9 % |
| 2026.12.2 | Leserecht mit aktuellem Eintrag | 10,125 | 11,061 | 9,2 % |
| 2026.12.2 | Zustandswechsel einschließlich HA | 31,105 | 21,689 | -30,3 % |

### Acht Messungen je Fassung im gleichen Python-Prozess

Pro HA-Version liefen 16 frische Testinstanzen nacheinander. Nur die Methode `Catalog.live` wechselte. Die beiden Fassungen kamen aus den jeweiligen Originaldateien. Die Reihenfolge 29, 30, 30, 29, 30, 29, 29, 30 wurde zweimal durchlaufen. So liegt jede Variante gleich häufig am Anfang und Ende eines Viererblocks. Die Messdatei enthält unter `interleaved` den Quelltext der Zusatzprüfung, die Reihenfolge und alle Einzelbeobachtungen. Die Referenzdatei wurde nur in eine separate Testkopie gelegt.

| HA | Arbeitsschritt | Stand 29 in µs | Stand 30 in µs | Änderung |
|---|---|---:|---:|---:|
| 2026.11.3 | Einfacher Eintrag | 6,271 | 4,537 | -27,6 % |
| 2026.11.3 | Leuchte mit Label | 5,645 | 4,375 | -22,5 % |
| 2026.11.3 | Leserecht mit aktuellem Eintrag | 11,170 | 8,647 | -22,6 % |
| 2026.11.3 | Zustandswechsel einschließlich HA | 22,959 | 21,936 | -4,5 % |
| 2026.12.2 | Einfacher Eintrag | 5,816 | 4,451 | -23,5 % |
| 2026.12.2 | Leuchte mit Label | 5,146 | 4,113 | -20,1 % |
| 2026.12.2 | Leserecht mit aktuellem Eintrag | 9,907 | 8,497 | -14,2 % |
| 2026.12.2 | Zustandswechsel einschließlich HA | 26,979 | 23,459 | -13,0 % |

Beim direkten Wechsel sinkt die CPU-Zeit für die einfache Abfrage je nach HA-Version um rund 24 bis 28 %. Das spart pro Aufruf etwa 1 bis 2 µs. Bei der vollständigen Rechteprüfung und der Zustandsverarbeitung ist das Bild gemischt. Der Wechselversuch zeigt für beide Versionen eine Ersparnis. In getrennten Prozessen war der Zustandswechsel unter 2026.11.3 dagegen um 35,7 % teurer und die Rechteprüfung unter 2026.12.2 um 9,2 % teurer. Aus diesen Mikrosekundenwerten lässt sich keine entsprechende Änderung der Millisekundenwerte einer HA-Automation ableiten.


## Lokale Anfragen und Kapazitäten

Alle lokalen Zeitprofile verwenden 1.000 Testziele. Die Tabelle zeigt das jeweils höchste p95 in den einzelnen Kategorien der drei Durchläufe mit und der drei ohne Diagnose. Je Kategorie wurden mindestens 20 Antworten erfasst. Beim simulierten Modellkaltstart meldet der Testdienst ein entladenes Modell und hält die erste Generierung offen. Gemessen werden die parallel gestellten lokalen Fragen und Schaltwünsche. Die zusätzliche HA-Startzeit wird auf dem Pi gesondert geprüft.

| HA | Umgebung | Normal | Kaltstart | Warteschlange voll | Modell offline |
|---|---|---:|---:|---:|---:|
| 2026.11.3 | Parallel zum Funktionstest | 46,852 | 27,118 | 5,810 | 6,049 |
| 2026.12.2 | Parallel zum Funktionstest | 2,440 | 20,409 | 2,156 | 2,359 |
| 2026.12.2 | Einzeln | 7,654 | 17,976 | 5,420 | 2,512 |

Die 30 Kapazitätsprüfungen bestanden auf beiden HA-Versionen. Im [zusammenhängenden Versuch](../tests/probe_capacity_022.py) beantwortete FRIDAY 640 Leseanfragen und 96 Modellanfragen in neuen Gesprächen. Anschließend gab es genau einen Aufruf zur Gerätesteuerung. Die folgenden Werte beschreiben die belegten Python-Strukturen der Gesprächsverwaltung einschließlich des Wiederholungsschutzes. Der Versuchsaufbau ermittelt die Größe einmal je Objekt und lässt HA, den Ereigniszyklus, Tasks und Code außen vor.

| HA | Umgebung | Belegte Gespräche | Verdrängte Gespräche | Exakte Einträge | Filter in Byte | Strukturen insgesamt in Byte |
|---|---|---:|---:|---:|---:|---:|
| 2026.11.3 | Parallel zum Funktionstest | 32 | 66 | 161 | 32.768 | 190.288 |
| 2026.12.2 | Parallel zum Funktionstest | 32 | 66 | 161 | 32.768 | 190.288 |
| 2026.12.2 | Einzeln | 32 | 66 | 161 | 32.768 | 190.260 |

### Modellwarteschlange und Wiederholungsschutz gleichzeitig voll

Der [Test mit HA Assist](../tests/probe_addressed_022.py) lief auf beiden HA-Versionen in Deutsch und Englisch. Ein Aufruf arbeitete am Testmodell, vier weitere warteten. Die nächste Modellfrage wurde kontrolliert abgewiesen. Vor dem Schalten enthielt der Wiederholungsschutz 509 geschützte Kennungen, die Kennung der bereits vor dem Aufruf abgewiesenen Modellfrage und zwei abgeschlossene Lesevorgänge. Die 512 Einträge entstanden durch gezieltes Auffüllen mit Testkennungen. Die Modellwarteschlange wurde durch parallele Anfragen an den echten Warteschlangencode gefüllt. Ein Testdienst hielt die Antwort zurück.

1. Drei ausdrückliche Schaltwünsche schalteten die Testleuchte ein, aus und wieder ein. Alle 509 geschützten Kennungen blieben erhalten. Die verdichtete Modellkennung wurde bei erneuter Zustellung als Duplikat erkannt.
2. Beim vierten Auftrag waren alle 512 Kennungen geschützt. FRIDAY lehnte ihn ab. Ein autorisiertes „Stopp“ beendete dennoch einen wartenden Modellauftrag. Nach Freigabe der Modellantwort erfolgte kein nachträglicher Schaltaufruf.
3. Vier abgeschlossene Modellantworten standen nun zum Verdichten bereit. Erst der nächste, neu gestellte Auftrag schaltete die Leuchte aus. Dazu war kein Neustart erforderlich.

Alle vier Versuche ergaben je genau eine Ablehnung an der Modellwarteschlange, eine Ablehnung wegen belegter Wiederholungsplätze und vier gewollte Schaltaufrufe. Die Prüfung deckt die gezielt belegten Grenzen ab. Sie belegt keine unbegrenzte Verarbeitungskapazität.

## CPU und Speicher

Die Zeiten der beiden aktiven Abschnitte beziehen sich auf insgesamt 60 Sekunden Sollzeit pro Versuch. Die Überschneidung zeigt die maximale Dauer der Speicherbereinigung innerhalb einer verspäteten Automation. Die letzte Spalte bezieht sich auf den gesamten Testprozess des Spitzenversuchs einschließlich Einrichtung und Referenz, gemessen in Prozent eines CPU-Kerns.

| HA | Bereinigungen aktiv | Längste in ms | Überschneidung in ms | CPU aktiv in s | Gesamtdauer s | CPU gesamt |
|---|---:|---:|---:|---:|---:|---:|
| 2026.11.3 | 276 | 235,232 | 218,126 | 12,975 | 125,502 | 19,16 % |
| 2026.12.2 | 290 | 253,860 | 253,860 | 12,094 | 126,514 | 19,54 % |

Unter 2026.11.3 erreichte der Prüfprozess des Spitzenlaufs 233,0 MiB maximalen residenten Speicher. Das Prüfwerkzeug meldete für 2026.12.2 über seine vier Schritte einschließlich HA höchstens 316,1 MiB. Diese Werte betreffen ganze Prüfprozesse einschließlich der Testumgebung. Die Installation umfasst 1.734.057 Byte einschließlich Oberfläche und Übersetzungen. Dafür gilt eine Grenze von 15 MB.

Die Grenzwerte für zusätzlichen Speicher liegen bei weniger als 30 MB im Leerlauf, 60 MB im Normalbetrieb und 100 MB unter Spitzenlast. Die zusätzliche Leerlauf-CPU muss über zehn Minuten unter 0,5 % eines CPU-Kerns liegen. Diese [Ressourcenabnahme auf dem Referenz-Pi](PRUEFUNG.md#ressourcenabnahme-auf-dem-referenz-pi) steht aus.

## Einordnung

Auf HA 2026.12.2 ist die gekürzte Laborprüfung fehlgeschlagen. Das Protokoll einer gekürzten Messung hat immer `series_passed=false`. Für die Pi-Abnahme bleiben drei Spitzenversuche in derselben Umgebung erforderlich. Die reguläre Zeitvorgabe wurde in 3 der sechs Versuche verfehlt. Bei der weiteren Ursachenprüfung sind der Takt und die HA-Zustandsmeldungen zusammen mit der Automation aufzuzeichnen. Für den Vergleich sind auch langsame Kontrollen mit entladener Integration zu behalten. Es wurde kein Grenzwert verändert.
