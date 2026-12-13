# FRIDAY Local v0.2.2 · Gesprächsplätze und Antwortzeiten in Stand 13

13. Dezember 2026 · [Versuchsdaten](PRUEFLAEUFE-v0.2.2-13.json) · [Vergleich mit Stand 12](LEISTUNG-v0.2.2-12.md) · [Prüfung auf dem Pi 5](Pi-Vergleich-v0.2.2.md)

**Eine abgewiesene Wiederholung belegt keinen weiteren Gesprächsplatz mehr.** Das lässt sich mit identischen Eingaben auf dem alten und dem neuen Stand überprüfen. Bei einer Flut eigenständiger Anfragen greift weiterhin die ursprünglich festgelegte Begrenzung. Sie ist im gesonderten Spitzenversuch sichtbar.

## Was die Integration selbst verursacht hat

Zuerst wurde das Konto ermittelt, danach eine Sitzung angelegt und gegebenenfalls ein bestehender Gesprächsbezug von einem anderen Kanal übernommen. Erst dann prüfte FRIDAY, ob die Anfrage bereits verarbeitet worden war oder die Liste der Kennungen voll war. Auch eine abgelehnte Anfrage konnte dadurch einen Platz belegen oder eine Referenz verschieben.

Jetzt erfolgt die Prüfung nach der Authentifizierung und vor der Vergabe eines neuen Platzes. Der Wechsel des Benutzers oder Kanals entwertet ausstehende Bestätigungen weiterhin. Die Kennung belegt erst nach erfolgreicher Sitzungsvergabe einen Eintrag. Bis dahin gibt es keine Warteunterbrechung der Anfrageverarbeitung. Der separate Weg für „Stopp“ bleibt auch bei voller Liste erreichbar. Die [Tests zu Konkurrenz und Ablauf](../tests/test_v022_admission.py) prüfen unter anderem 16 gleichzeitige Eingaben, einen abgewiesenen Kanalwechsel, den Ablauf der Kennungen nach 120 Sekunden sowie 32 belegte Gespräche.

### Gleicher Versuch vor und nach der Korrektur

Die [Vergleichsprobe](../tests/probe_admission_022.py) beginnt mit einer angenommenen Nachricht. Es folgen 400 Wiederholungen mit identischer Anfragekennung und jeweils neuer Gesprächs-ID. In getrennten Fällen kommen 400 neue Anfragen bei bereits vollständig belegter Duplikatliste hinzu. Der Versuch ruft die Laufzeit der Integration direkt mit einem Testkonto von Home Assistant auf. Er trifft keine Aussage darüber, wie oft eine echte Assist-Oberfläche dieses Muster erzeugt.

| Stand und HA | Eingaben je Gruppe | Abgewiesene Eingaben | Als Duplikat erkannt | Als ausgelastet erkannt | Plätze danach | Neue reguläre Anfrage |
|---|---:|---|---:|---:|---:|---|
| 12 · 2026.12.2 | 1 | Wiederholung | 32 | 368 | 32 | abgewiesen |
| 12 · 2026.12.2 | 1 | Liste voll | 0 | 400 | 32 | nicht geprüft |
| 12 · 2026.12.2 | 16 | Wiederholung | 32 | 368 | 32 | abgewiesen |
| 12 · 2026.12.2 | 16 | Liste voll | 0 | 400 | 32 | nicht geprüft |
| 13 · 2026.11.3 | 1 | Wiederholung | 400 | 0 | 1 | angenommen |
| 13 · 2026.11.3 | 1 | Liste voll | 0 | 400 | 1 | nicht geprüft |
| 13 · 2026.11.3 | 16 | Wiederholung | 400 | 0 | 1 | angenommen |
| 13 · 2026.11.3 | 16 | Liste voll | 0 | 400 | 1 | nicht geprüft |
| 13 · 2026.12.2 | 1 | Wiederholung | 400 | 0 | 1 | angenommen |
| 13 · 2026.12.2 | 1 | Liste voll | 0 | 400 | 1 | nicht geprüft |
| 13 · 2026.12.2 | 16 | Wiederholung | 400 | 0 | 1 | angenommen |
| 13 · 2026.12.2 | 16 | Liste voll | 0 | 400 | 1 | nicht geprüft |

Alle vier Vergleichsfälle scheiterten auf dem alten Stand und bestanden auf beiden neuen Installationen. Alle ursprünglich gespeicherten Kennungen blieben erhalten. Die Zahl der gleichzeitig verwalteten Gespräche ist weiterhin auf 32 begrenzt, die Duplikatliste auf 512 Einträge mit einer Schutzzeit von 120 Sekunden. Gültige Gesprächsbezüge und Bestätigungen dürfen auch unter Last nicht beliebig verdrängt werden.

## Standardmessung der zusätzlichen Verzögerung

Das [unveränderte Prüfprogramm](../tests/test_responsiveness.py) läuft ohne Abdeckungsmessung. Alle sechs Wiederholungen bestanden. Jede Zelle zeigt die Differenz der 95. Perzentile mit und ohne FRIDAY in Millisekunden. Pro Durchlauf und Zustand werden 240 Takt- und Zustandsereignisse sowie 48 Automationsereignisse ausgewertet. Für jede Spalte gilt höchstens 50 ms. Negative Differenzen kommen bei schwankender Auslastung vor und belegen keine Beschleunigung von HA.

| HA | Lauf | Ereignisschleife | Zustandsbeobachter | Automation |
|---|---:|---:|---:|---:|
| 2026.11.3 | 1 | 1,157 | 0,540 | 4,776 |
| 2026.11.3 | 2 | 1,211 | 1,462 | 2,794 |
| 2026.11.3 | 3 | 1,040 | -0,381 | -0,999 |
| 2026.12.2 | 1 | 10,141 | 11,259 | 8,509 |
| 2026.12.2 | 2 | -0,295 | -1,230 | -3,855 |
| 2026.12.2 | 3 | 0,738 | 0,654 | 2,871 |

Die größte positive Differenz lag bei 11,259 ms. Bei den Automationen allein betrug sie höchstens 8,509 ms. Der frühere Einzelbefund von 67,89 ms aus einer anderen Messreihe ist damit nicht erneut aufgetreten. Seine Ursache ist rückwirkend nicht belegt.

## Lokale Anfragen bei 1.000 Freigaben

Je Installation wurden drei Reihen mit und drei ohne aktive Diagnose durchgeführt. Die [lokale Reihe](../tests/bench_v022.py) umfasst CO₂-Abfrage, Raumvergleich, Schalten und Statusabfrage mit jeweils 25 gewerteten Schritten pro Lauf. [Bei Modelllast](../tests/bench_stress_022.py) werden Schalten, Status im Raum und CO₂ mit jeweils 20 gewerteten Schritten pro Zustand und Lauf geprüft. Das sind 600 plus 1.080 gewertete Schritte je Version. Als Ergebnis steht in jeder Zelle der höchste p95 einer zugehörigen Einzelreihe in Millisekunden. Der Grenzwert liegt unter 250 ms.

| HA | Diagnose | Lokal | Modell startet | Modellwarteschlange voll | Modell offline |
|---|---|---:|---:|---:|---:|
| 2026.11.3 | aus | 3,362 | 10,144 | 1,607 | 2,205 |
| 2026.11.3 | an | 2,146 | 12,596 | 1,918 | 2,436 |
| 2026.12.2 | aus | 1,722 | 9,181 | 2,393 | 2,943 |
| 2026.12.2 | an | 1,747 | 19,462 | 1,849 | 2,074 |

Der höchste p95 unter Modelllast betrug 19,462 ms. Die Geräteantworten, Zustände und das Modell wurden simuliert. Die echte Hardware, das Erkennen gesprochener Eingaben und eine vollständige Sprachausgabe sind in diesen Zeiten nicht enthalten.

## Zwei längere Versuche mit unterschiedlichen Lasten

Die [erweiterte Messung](../tests/probe_p07_022.py) auf HA 2026.12.2 durchläuft je vier Phasen mit jeweils rund 30 Sekunden. In der ersten und letzten Phase ist die Integration entladen, in beiden mittleren Phasen aktiv. Jede Phase erfasst 1.200 Automationsereignisse. Die Tabelle zeigt Zeiten der Automationen in Millisekunden. Diese Versuche liefen neben Funktionstests auf getrennten CPU-Kernen desselben Linux-Testrechners. Die sechs kürzeren Standardmessungen und die lokalen Zeitreihen liefen anschließend nacheinander.

| Last | p95 ohne | p95 mit | Differenz | p99 mit | Maximum mit | Abgewiesen |
|---|---:|---:|---:|---:|---:|---:|
| Dauerlast | 2,017 | 4,051 | 2,034 | 8,878 | 54,165 | 0 |
| Spitzenlast | 4,325 | 4,159 | -0,167 | 46,426 | 227,537 | 2088 |

**Dauerlast bestanden.** In den beiden aktiven Phasen wurden zusammen 24 neue Modellgespräche und 400 Abfragen im selben Lichtgespräch angenommen. Die zusätzliche Automationsverzögerung betrug 2,034 ms im p95. Einzelne absolute Verzögerungen über 50 ms gab es mit und ohne aktivierte Integration. Die Grenze bezieht sich auf die Differenz der p95-Werte.

**Spitzenlast weiterhin nicht bestanden.** Die beiden aktiven Phasen verlangten zusammen 600 neue Modellgespräche und 2.000 Lichtabfragen in ungefähr 60 Sekunden. 569 Modellanfragen und 1.519 Lichtabfragen wurden abgewiesen. Die erste Ablehnung traf das 32. neue Modellgespräch, weil schon das Lichtgespräch und 31 weitere Sitzungen bestanden. Bei der 482. Lichtabfrage waren 512 Kennungen belegt. Beide Male waren weder eine Modellanfrage noch ein wartender Modellauftrag aktiv. Die ursprüngliche Bedingung von null Ablehnungen bleibt verfehlt. Im letzten Abschnitt ohne FRIDAY lag das p95 der Automationen bei 22,268 ms. Die negative Gesamtdifferenz bei dieser Last ist deshalb kein belastbarer Vorteil.

**Testgrenzen.** Das Testsystem ist ein Linux-Rechner mit x86-64 und Python 3.14.10. Während der Einrichtung meldete HA im Spitzenversuch unter anderem fehlende Netzwerkgeräte bei Analytics und Marketplace sowie eine fehlende optionale Bildbibliothek. Die Lastmessung erreichte alle vier Phasen. Der fehlgeschlagene Prüfpunkt war die Zahl der Ablehnungen. Die Messung auf dem persönlichen Raspberry Pi bleibt offen.

## Wiederholung im isolierten Testsystem

Für die Standardmessung einen neuen Ausgabeordner angeben. Der letzte Befehl erzeugt absichtlich eine Überlast und liefert bei Ablehnungen einen Fehlerstatus.

```bash
python tools/measure_p07.py --plan regular --output ergebnis-stand13
python -m pytest -qs -p no:cov tests/bench_v022.py tests/bench_stress_022.py
python -m pytest -qs -p no:cov tests/probe_admission_022.py
P07_LONG=1 P07_SUSTAINED=1 python -m pytest -qs -p no:cov tests/probe_p07_022.py
P07_LONG=1 python -m pytest -qs -p no:cov tests/probe_p07_022.py
```
