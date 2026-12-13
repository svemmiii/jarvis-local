# FRIDAY Local · Lastmessungen in Arbeitsstand 27

**Beide Spitzenlasttests bestanden. Die kurzen Vergleichsläufe schwanken stark.** FRIDAY nahm im unveränderten Spitzenversuch je HA-Version alle 2.600 Anfragen an. Es gingen weder Automationsereignisse noch Zustandsmeldungen verloren. Bei den kurzen Wiederholungen bestanden 6 von 12 Läufen. Das Freigabekriterium für reproduzierbare Reaktionszeiten bleibt offen.

[Einzelmessungen und Prüfsummen](PRUEFLAEUFE-v0.2.2-27.json) · [Prüfbericht](TESTBERICHT-v0.2.2.md#arbeitsstand-27) · [Stand 26](LEISTUNG-v0.2.2-26.md) · [Versuchsaufbau auf dem Pi](Pi-Vergleich-v0.2.2.md#vergleich-für-stand-27)

## Unveränderter Spitzenlasttest

Linux x86-64, Python 3.14.10 und dieselbe Integration wie im ZIP von Stand 26. Beide Messreihen liefen nacheinander auf den logischen CPUs 0 und 1 ohne andere selbst gestartete Testreihen und ohne Abdeckungsmessung. Vier Abschnitte zu je 30 Sekunden, außen die Referenz mit entladener Integration, innen zwei aktive Abschnitte. Pro Fassung wurden aktiv 2.000 Lichtfragen im gleichen Gespräch und 600 Fragen an einen lokalen Testserver gestellt. Alle drei Zeitgrenzen für den Vergleich mit der Referenz bleiben bei 50 ms zusätzlich am p95. Die bisherige Forderung nach null Ablehnungen in genau diesem Szenario ist unverändert.

### Automation und Ereignisschleife

Alle Verzögerungen in Millisekunden. Die letzte Spalte zählt Automationsereignisse mit mehr als 50 ms absoluter Verzögerung von insgesamt 2.400 mit FRIDAY. Ihr Anteil beschreibt kurzfristige Hänger. Die Abnahme verwendet die Differenz der p95-Werte.

| HA | Automation ohne | Mit | Differenz | Takt zusätzlich | Empfänger zusätzlich | p99 mit | Maximum mit | Über 50 ms |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| 2026.11.3 | 2,985 | 6,633 | 3,648 | 1,674 | 1,910 | 50,302 | 273,717 | 25 |
| 2026.12.2 | 3,187 | 52,414 | 49,227 | 45,287 | 45,408 | 169,517 | 281,155 | 124 |

Unter 2026.12.2 blieben bis zur Grenze nur 0,773 ms. Es war je ein Spitzenversuch pro Version. Für eine Rangfolge der HA-Versionen oder eine Garantie auf einem Raspberry Pi reichen diese zwei Versuche nicht aus.

### Ressourcen und tatsächliche Antwortzeit

Die Licht- und Modellzeiten umfassen den Weg vom geplanten Start bis zur Antwort im Test. Der Modellserver simuliert die Übertragung und eine Wartezeit. Die Werte sagen nichts über die Laufzeit von Gemma auf dem Pi aus.

| HA | Licht p95 ms | Modell p95 ms | Bereinigungen aktiv | Längste in ms | CPU aktive Phasen in s | Gesamtdauer s | CPU eines Kerns gesamt | RSS-Spitze MiB |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| 2026.11.3 | 6,581 | 119,074 | 280 | 265,129 | 12,896 | 126,13 | 19,93 % | 234,1 |
| 2026.12.2 | 45,215 | 231,251 | 284 | 281,917 | 15,366 | 126,73 | 22,17 % | 238,0 |

Die letzten drei Spalten betreffen den kompletten Prüfprozess einschließlich Start, pytest, HA und Referenzphasen. Die Grenzen für den zusätzlichen Speicherbedarf auf dem Pi bleiben unter 30 MB im Leerlauf, 60 MB bei normaler Last und 100 MB unter Spitzenlast. Der zusätzliche CPU-Bedarf im Leerlauf muss über zehn Minuten unter 0,5 % eines Kerns liegen. Diese Differenzen erfordern gesonderte Referenzmessungen. Die installierbaren Dateien des Messstands umfassten 1.729.752 Byte. Die Schlussfassung umfasst 1.730.856 Byte.

## Reguläre Messungen

Jede Zeile enthält einen neuen Prozess mit allen drei bisherigen Reaktionstests. Je Vergleich stehen 48 Automationsereignisse und jeweils 240 Messpunkte für Takt und Zustandsempfänger zur Verfügung. Beim p95 der Automation zählt damit der dritthöchste Wert. Bereits eine einzelne längere Pause kann mehrere geplante Ereignisse verzögern.

Zuerst liefen die Versuche mit Zuweisung zu den CPUs 0 und 1. Beim ersten Prozess unter HA 2026.11.3 überschnitt sich der Start rund sechs Sekunden mit dem Ende der gesonderten 96er-Prüfung auf CPU 5. Er bleibt vollständig in der Wertung. Im zweiten Durchgang nach den beiden Spitzenlasttests konnte das Betriebssystem wie bei den regulären Prüfungen in Stand 26 die verfügbaren CPUs frei zuteilen. Die Reihenfolge der beiden HA-Versionen war umgekehrt. Alle weiteren Prüfprozesse dieser Zeitmessung liefen einzeln. Andere Einflüsse der Hostumgebung lassen sich nicht ausschließen.

| HA | CPUs | Lauf | Automation ohne | Mit | Differenz | Takt zusätzlich | Empfänger zusätzlich | Bestanden |
|---|---|---:|---:|---:|---:|---:|---:|---|
| 2026.11.3 | 0, 1 | 1 | 3,138 | 1627,374 | 1624,235 | 1622,937 | 1625,405 | nein |
| 2026.11.3 | 0, 1 | 2 | 18,613 | 345,579 | 326,966 | 337,660 | 333,687 | nein |
| 2026.11.3 | 0, 1 | 3 | 3,398 | 58,469 | 55,072 | 47,847 | 49,464 | nein |
| 2026.12.2 | 0, 1 | 1 | 5,587 | 24,560 | 18,972 | 27,153 | 26,976 | ja |
| 2026.12.2 | 0, 1 | 2 | 10,245 | 7,227 | -3,018 | -0,662 | -1,961 | ja |
| 2026.12.2 | 0, 1 | 3 | 2,330 | 201,337 | 199,007 | 209,705 | 204,646 | nein |
| 2026.12.2 | frei | 1 | 182,305 | 4,693 | -177,611 | -180,642 | -175,221 | ja |
| 2026.12.2 | frei | 2 | 2,083 | 185,655 | 183,572 | 184,635 | 179,596 | nein |
| 2026.12.2 | frei | 3 | 18,322 | 5,414 | -12,908 | -4,332 | -4,632 | ja |
| 2026.11.3 | frei | 1 | 2,723 | 70,199 | 67,476 | 125,182 | 125,177 | nein |
| 2026.11.3 | frei | 2 | 3,806 | 20,837 | 17,031 | 11,833 | 18,653 | ja |
| 2026.11.3 | frei | 3 | 2,065 | 19,401 | 17,337 | 13,417 | 9,535 | ja |

Bei freier Zuteilung lag die Referenz unter 2026.12.2 einmal bei 182,305 ms und die aktive Messung bei 4,693 ms. Im folgenden Versuch kehrte sich das Verhältnis um. Die stark negative Differenz ist daher kein Nachweis einer Beschleunigung. Die regulären Messungen liefen ohne Detailaufzeichnung. Die genaue Ursache der einzelnen Ausreißer, auch der 104,546 ms aus Stand 26, lässt sich im Nachhinein nicht bestimmen.

## Was während verspäteter Automationen geschah

Die [Zusatzprüfung](../tests/probe_p07_attribution_022.py) führt denselben kurzen HA-Test mit Beobachtung aus. Sie erfasst für jede um mehr als 50 ms verspätete Automation, ob eine Verzögerung vor dem Senden des Ereignisses oder auf dem Weg zur Aktion entstand. Sie trennt zeitliche Überschneidungen mit der Speicherbereinigung, längeren Aufrufen und verlängertem Warten der Ereignisschleife. Überschneidungen werden beim Ermitteln der verbleibenden Zeit nur einmal gezählt. Alle ursprünglichen Grenzprüfungen laufen mit.

Im Pilotversuch unter 2026.11.3 traf es sechs Automationen in der zweiten aktiven Phase. Beim ersten Ereignis lagen 184,990 ms zwischen Solltermin und Aktion. Davon überlappten 165,055 ms die Ausführung der beiden Testaufgaben für Licht- und Modellfragen. Die beiden Abschnitte dauerten 53,510 und 111,545 ms. Die längste Speicherbereinigung dieser Phase begann erst 241,608 ms nach Phasenbeginn und überschnitt sich mit keiner der sechs Verzögerungen. Die beiden Aufgaben umfassen auch HA, die Integration und die lokalen Testdienste. Der Pilot belegt keine entsprechend lange Blockade einer einzelnen FRIDAY-Funktion.

### Zusätzliche Messungen in eigenen Prozessen

Die Kontrolle lässt den Eintrag auch in beiden mittleren Phasen entladen. Es gilt dieselbe Schwelle für die Differenz. Die ersten beiden Zeilen stammen aus dem Pilotversuch vor der Ergänzung der optionalen Zeilenmessung. Die jeweils weiteren Messungen verwenden die vollständige Prüfroutine. Die Tabelle zeigt die p95-Differenz der Automation, den höchsten Zusatzwert aller drei Messgrößen und die Anzahl einzelner Zeitüberschreitungen in beiden mittleren Phasen zusammen.

| HA | Versuch | CPUs | Vergleich | Automation ms | Größtes Plus ms | Einzelwerte über 50 ms | Bestanden |
|---|---|---|---|---:|---:|---:|---|
| 2026.11.3 | Pilot | 0, 1 | Kontrolle | -9,423 | -2,112 | 0 | ja |
| 2026.11.3 | Pilot | 0, 1 | FRIDAY | 138,930 | 138,930 | 6 | nein |
| 2026.11.3 | Zeilen | frei | Kontrolle | 69,417 | 69,417 | 4 | nein |
| 2026.11.3 | Zeilen | frei | FRIDAY | 427,887 | 429,130 | 20 | nein |
| 2026.11.3 | Zeilen | 0, 1 | Kontrolle | 55,845 | 55,845 | 3 | nein |
| 2026.11.3 | Zeilen | 0, 1 | FRIDAY | 410,461 | 411,878 | 22 | nein |
| 2026.12.2 | Zeilen | frei | Kontrolle | 78,171 | 89,111 | 4 | nein |
| 2026.12.2 | Zeilen | frei | FRIDAY | 89,419 | 89,419 | 12 | nein |
| 2026.12.2 | Zeilen | 0, 1 | Kontrolle | 42,999 | 43,816 | 2 | ja |
| 2026.12.2 | Zeilen | 0, 1 | FRIDAY | 12,932 | 23,906 | 6 | ja |
| 2026.11.3 | Werkzeug mit Zeilen | frei | FRIDAY | 162,616 | 162,616 | 26 | nein |
| 2026.11.3 | Werkzeug mit Zeilen | frei | Kontrolle | -17,867 | -8,007 | 0 | ja |
| 2026.11.3 | Werkzeug ohne Zeilen | frei | FRIDAY | 1,206 | 1,206 | 0 | ja |
| 2026.11.3 | Werkzeug ohne Zeilen | frei | Kontrolle | -42,738 | -35,560 | 0 | ja |
| 2026.12.2 | Werkzeug mit Zeilen | frei | FRIDAY | 290,494 | 290,494 | 19 | nein |
| 2026.12.2 | Werkzeug mit Zeilen | frei | Kontrolle | -91,418 | -73,030 | 0 | ja |
| 2026.12.2 | Werkzeug ohne Zeilen | frei | FRIDAY | -78,804 | -78,804 | 0 | ja |
| 2026.12.2 | Werkzeug ohne Zeilen | frei | Kontrolle | 33,373 | 33,373 | 2 | ja |

Die Messung einzelner Codezeilen erzeugt eigenen Aufwand. Sie markiert auch verschachtelte Aufrufe, etwa die Prüfung der Anfrage, die Zielsuche und den umgebenden HA-Aufruf. Die markierten Zeiten dürfen nicht addiert werden. Bei mehr als 64 längeren Abschnitten pro Phase werden zusätzliche Abschnitte gezählt und nicht mehr einzeln gespeichert. Im Bericht steht dafür das Feld `dropped`. Dass Kontrollläufe ebenfalls über der Grenze liegen und sich die Werte mit der Messmethode stark ändern, verhindert eine eindeutige Zuordnung. Der Code für produktive Anfragen enthält keine dieser Messfunktionen. Der reguläre Versuch bleibt für die Bewertung maßgeblich.

## Kapazitätsgrenzen und kurze Gerätefragen

Auf beiden HA-Versionen bestanden alle 30 Kapazitätsprüfungen. Nach 640 Leseanfragen, 96 neuen Modellgesprächen und einer anschließenden Geräteaktion standen 32 Gespräche und 161 exakte Wiederholungskennungen im Speicher. 66 alte Gesprächskontexte konnten verdrängt werden. Die erfassten Strukturen einschließlich der Filter umfassten am Ende 190.288 Byte. Die Testleuchte erhielt genau einen Schaltaufruf. Auch die Prüfung mit einem aktiven Modellauftrag, vier Wartenden und einer zusätzlichen zurückgewiesenen Modellanfrage bestand. Die bisherigen Sicherheits- und Zeitgrenzen blieben bestehen.

| HA | Lokales p95 normal | Kaltstart | Volle Warteschlange | Modell offline |
|---|---:|---:|---:|---:|
| 2026.11.3 | 3,468 | 50,842 | 4,599 | 4,115 |
| 2026.12.2 | 2,332 | 26,134 | 3,833 | 6,436 |

Die Tabelle zeigt jeweils den höchsten lokalen p95-Wert der separaten Kurzprüfungen in Millisekunden. Die Entwicklungsprüfungen liefen teilweise parallel zu anderen Funktionstests. Die lokale Grenze bleibt unter 250 ms, die Bestätigung einer Schaltung im kontrollierten Versuch bei maximal 3.000 ms. Die separate Prüfung der realen Gerätelaufzeiten und des Gesamtbudgets auf dem Pi bleibt offen.

## Nachkontrolle der Korrektur für die Verwaltungsansicht

Die bisherigen Tabellen gehören zur vollständig geprüften Ausgangsfassung aus Stand 26. Danach erhielt die Verwaltungsansicht eine begrenzte Wartezeit für bereits vorgemerkte Katalogaktualisierungen. Die Vergleichsprobe und die beiden ursprünglichen Testskripte blieben unverändert. Die folgenden Einzelprüfungen verwenden die geänderte Fassung. Sie ergänzen die zuvor aufgeführten Versuche.

| HA | Takt zusätzlich | Empfänger zusätzlich | Automation zusätzlich | Reaktionstests |
|---|---:|---:|---:|---|
| 2026.11.3 | -158,109 | -150,804 | -143,335 | 3/3 bestanden |
| 2026.12.2 | 1,279 | -0,010 | 1,810 | 3/3 bestanden |

Alle Angaben in Millisekunden. Eine komplette neue Reihe mit der letzten Änderung einschließlich der beiden Spitzenversuche und ein Vergleich auf dem Pi stehen aus.
