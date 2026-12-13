# FRIDAY Local · Antwortzeiten und Kapazitäten in Stand 31

**4 von sechs regulären Zeitläufen bestanden. Der höchste zusätzliche p95 der Automationen betrug 93,628 ms.** 2 von 3 Spitzenversuchen bestanden. Die aktiven Phasen umfassten 7.800 Anfragen, 0 Ablehnungen und 7.200 Automationsereignisse. Der schlechteste lokale p95 der getrennten Kurzprofile lag bei 34,353 ms. Der zusätzliche p95 von Home Assistant darf 50 ms nicht überschreiten. Für lokale Antworten gilt weiterhin ein p95 unter 250 ms.

[Prüfergebnisse und Prüfsummen](PRUEFLAEUFE-v0.2.2-31.json) · [Testumfang](TESTBERICHT-v0.2.2.md#arbeitsstand-31) · [Vergleich auf dem Pi](Pi-Vergleich-v0.2.2.md#vergleich-für-stand-31) · [Vorheriger Bericht](LEISTUNG-v0.2.2-30.md)

## Direkte Folge von 64 lokalen Anfragen

Ein aufrufendes Programm kann in einer Schleife immer gleich die nächste Frage stellen. Bei einem bereits bekannten HA-Konto und einer lokal beantworteten Frage konnte die gesamte Verarbeitung trotz der asynchronen Schnittstelle ohne Unterbrechung abschließen. Home Assistant erhielt dann erst nach der letzten Antwort Zeit für bereits fällige Aufgaben.

In Stand 31 beginnt die bereits vorhandene Identifizierungsaufgabe einer normalen Anfrage im nächsten Durchlauf der Ereignisschleife. Die Aufgabe bleibt an den Konfigurationseintrag gebunden und zählt zum bisherigen Kontingent. Es gibt keine feste Wartezeit und keine neue Warteschlange. Die Prüfung des Kontos vor dem Zugriff auf das Gespräch, das Zeitbudget seit Eingang und die gemeinsame Prüfung und Reservierung der Anfragekennung bleiben verbindlich. Stopp beginnt die Identifizierung sofort und kann früher eingegangene Vorgänge schon während dieser Phase abbrechen.

Der [Zusatzversuch](../tests/probe_fairness_022.py) stellt nach einer Aufwärmfrage 64 Lichtfragen ohne Pause. Vor jeder Anfrage wird ein kurzer Rückruf auf der HA-Ereignisschleife eingeplant. Die Spalte „Rechtzeitig“ zählt, wie oft dieser Rückruf vor der jeweiligen Antwort lief. Die Zeit dafür misst die Wartezeit anderer bereits bereiter Arbeit. Der Versuch läuft über Assist und über den direkten Aufruf von FRIDAY. Beide Wege verwenden denselben Konto- und Gerätekontext. Die Messwerte stammen je Zeile aus einem Durchgang. Alle Zeiten sind Millisekunden, sofern keine andere Einheit angegeben ist.

| HA | Weg | Stand | Rechtzeitig | Rückruf p95 | Antwort p95 | 64 Antworten gesamt | Thread-CPU |
|---|---|---:|---:|---:|---:|---:|---:|
| 2026.11.3 | Assist | 30 | 0/64 | 35,6050 | 0,7639 | 38,9726 | 38,9741 |
| 2026.11.3 | Assist | 31 | 64/64 | 0,1796 | 0,5160 | 23,8424 | 23,8436 |
| 2026.11.3 | Direkt | 30 | 0/64 | 12,7515 | 0,3840 | 13,4101 | 13,2738 |
| 2026.11.3 | Direkt | 31 | 64/64 | 0,0775 | 0,3475 | 17,3483 | 16,8383 |
| 2026.12.2 | Assist | 30 | 0/64 | 27,6353 | 0,5543 | 28,9042 | 28,8598 |
| 2026.12.2 | Assist | 31 | 64/64 | 0,2122 | 0,6076 | 34,8893 | 34,8908 |
| 2026.12.2 | Direkt | 30 | 0/64 | 17,7186 | 0,3285 | 18,3589 | 18,3597 |
| 2026.12.2 | Direkt | 31 | 64/64 | 0,0824 | 0,3768 | 18,5826 | 18,5833 |

Alle Fragen lieferten die korrekte Antwort. Stand 30 verfehlte die neue Anforderung in allen vier Fällen. Die bereits eingeplanten Rückrufe liefen erst nach dem gesamten Block. Stand 31 erfüllte sie in allen vier Fällen. Der Preis für die Unterbrechbarkeit ist in einzelnen Messungen sichtbar. Auf HA 2026.12.2 stieg beim Assist-Aufruf die Zeit für alle 64 Antworten von 28,90 auf 34,89 ms. Der direkte Vergleich belegt die veränderte Reihenfolge. Die Latenzen von Hausautomationen sind separat zu messen.

## Versuchsaufbau und Systemlast

Linux x86-64, Python 3.14.10 und zwei Versionen von Home Assistant mit Testgeräten und einem lokalen Testserver für das Modell. Die Zeitvergleiche liefen nacheinander auf den logischen CPUs 0 und 1. Für Stand 30 wurde das vollständige Ausgangsarchiv frisch entpackt. Die beiden neuen Prüfdateien kamen nur für die Gegenprobe in eine getrennte Kopie. Im Rückruftest war auf 2026.12.2 zuerst Stand 30 und auf 2026.11.3 zuerst Stand 31 an der Reihe. Die regulären Vergleiche liefen für Stand 30 vor der Entwicklungsarbeit und für Stand 31 nach den Funktionstests. Es liefen jeweils keine weiteren von uns gestarteten Testreihen neben den Zeitmessungen.

Die Belegung der Laborumgebung durch andere Prozesse war nicht steuerbar. Eine Stichprobe erfasste ab der Zusatzdiagnose alle fünf Sekunden die Zähler aller logischen CPUs aus `/proc/stat`. Die Tabelle der Spitzenversuche zeigt die über die gesamte Maschine gemittelte aktive Zeit einschließlich der Messung. Gezählt werden User, Nice, System und die beiden Interruptzeiten, geteilt durch die Summe der ersten acht Felder. Ein Intervall zählt, wenn seine Mitte in den jeweiligen Prüfprozess fällt. Das liefert einen Anhaltspunkt für geänderte Bedingungen, keinen Korrekturfaktor für die Messergebnisse. [Dokumentation der Linux-Zähler](https://docs.kernel.org/filesystems/proc.html)

## Reguläre Last

Jeder Vergleich enthält vier aufeinanderfolgende Abschnitte im selben HA-Prozess. In den beiden äußeren ist FRIDAY entladen, in beiden mittleren geladen. Der Unterschied der p95-Werte ist die zusätzliche Verzögerung. Negative Differenzen sind bei langsamer Referenz möglich. Pro Zustand werden 48 Automationen, 240 Zustandsmeldungen und 240 Taktmessungen erwartet. Die letzte Spalte enthält die gemeinsame Wertung der Ereignisschleife, des Versuchs mit 8.000 Freigaben und der Messung des Sensorindex. Der ursprüngliche Test entscheidet vor der Rundung.

### Stand 31

| HA | Lauf | Automation ohne | Mit | Differenz | Takt zusätzlich | Zustand zusätzlich | Ergebnis der drei Tests |
|---|---:|---:|---:|---:|---:|---:|---|
| 2026.11.3 | 1 | 3,803 | 2,172 | -1,631 | 0,100 | 0,053 | bestanden |
| 2026.11.3 | 2 | 152,993 | 2,402 | -150,591 | -131,617 | -136,557 | 8.000 Freigaben fehlgeschlagen |
| 2026.11.3 | 3 | 2,317 | 95,945 | 93,628 | 103,491 | 105,988 | Ereignisschleife fehlgeschlagen |
| 2026.12.2 | 1 | 18,854 | 3,282 | -15,571 | -16,594 | -16,647 | bestanden |
| 2026.12.2 | 2 | 2,332 | 2,640 | 0,309 | 0,194 | 0,289 | bestanden |
| 2026.12.2 | 3 | 2,087 | 7,251 | 5,164 | 3,123 | 2,900 | bestanden |

Auf 2026.11.3 scheiterte der zweite Lauf an einer langen Lichtabfrage bei 8.000 Freigaben. Der Test beendete diesen Teil nach der Grenzüberschreitung. Die Modellmessung dieses Laufs fehlt deshalb. Im dritten Lauf überschritten Takt, Zustandsempfänger und Automation die Vorgabe. Auf 2026.12.2 bestanden alle drei regulären Läufe.

### Frisch gemessener Stand 30

| HA | Lauf | Automation ohne | Mit | Differenz | Takt zusätzlich | Zustand zusätzlich | Ergebnis der drei Tests |
|---|---:|---:|---:|---:|---:|---:|---|
| 2026.11.3 | 1 | 43,772 | 8,978 | -34,794 | -26,856 | -26,995 | bestanden |
| 2026.11.3 | 2 | 2,140 | 32,418 | 30,278 | 20,890 | 20,851 | bestanden |
| 2026.11.3 | 3 | 31,630 | 8,830 | -22,800 | -1,175 | -3,599 | 8.000 Freigaben fehlgeschlagen |
| 2026.12.2 | 1 | 6,549 | 9,884 | 3,335 | -0,693 | -0,828 | bestanden |
| 2026.12.2 | 2 | 4,413 | 28,909 | 24,496 | 21,721 | 21,030 | bestanden |
| 2026.12.2 | 3 | 3,596 | 9,210 | 5,614 | 2,317 | 1,812 | bestanden |

Im selben Arbeitsblock bestanden bei Stand 30 fünf von sechs Versuchen. Der dritte Lauf auf HA 2026.11.3 scheiterte an 88,004 ms im Modellpfad bei 8.000 Freigaben. Im [vorigen Arbeitsblock](LEISTUNG-v0.2.2-30.md) hatte derselbe Code drei von sechs Prüfungen bestanden. Daraus ergibt sich keine verlässliche Verbesserung oder Verschlechterung der regulären Zeitwerte allein durch die geänderte Startreihenfolge.

### Große Freigabelisten und Sensorindex

Bei 8.000 Freigaben gilt eine eigene Obergrenze von 50 ms für die längste zusammenhängende Thread-CPU-Zeit aus acht Anfragen. Die letzte Spalte zeigt das höchste lokale p95 bei 1.000, 3.000, 8.000 und 10.000 Zielen. Fehlende Werte sind durch einen Strich gekennzeichnet.

| Stand | HA | Lauf | CPU Licht | CPU Modellpfad | Höchstes lokales Sensor-p95 |
|---|---|---:|---:|---:|---:|
| 30 | 2026.11.3 | 1 | 7,088 | 30,470 | 3,630 |
| 30 | 2026.11.3 | 2 | 5,560 | 5,397 | 8,350 |
| 30 | 2026.11.3 | 3 | 3,284 | 88,004 | 3,400 |
| 30 | 2026.12.2 | 1 | 6,615 | 6,995 | 10,710 |
| 30 | 2026.12.2 | 2 | 5,299 | 6,881 | 5,550 |
| 30 | 2026.12.2 | 3 | 4,976 | 7,492 | 4,620 |
| 31 | 2026.11.3 | 1 | 4,660 | 12,960 | 4,610 |
| 31 | 2026.11.3 | 2 | 311,991 | – | 7,760 |
| 31 | 2026.11.3 | 3 | 3,698 | 3,420 | 3,670 |
| 31 | 2026.12.2 | 1 | 3,557 | 3,830 | 4,130 |
| 31 | 2026.12.2 | 2 | 4,106 | 11,013 | 3,950 |
| 31 | 2026.12.2 | 3 | 4,816 | 4,226 | 6,800 |

Die [ergänzende Einzelaufzeichnung](../tests/probe_large_turns_022.py) erfasst pro Vorgang die Zielauswahl und Speicherbereinigungen ab einer Millisekunde. Die Aufwärmfrage zählt nicht zu den Zeiten. Ein Versuch mit fehlenden Daten gilt nicht als bestanden.

| Stand | HA | Durchgang | Gemessene Lichtfragen | Max. CPU Licht | Gemessene Modellfragen | Max. CPU Modell | Größte gemessene Speicherbereinigung | Ergebnis |
|---|---|---:|---:|---:|---:|---:|---:|---|
| 30 | 2026.11.3 | 1 | 8 | 6,794 | 8 | 7,054 | – | bestanden |
| 31 | 2026.11.3 | 1 | 8 | 3,312 | 8 | 2,258 | – | bestanden |
| 30 | 2026.12.2 | 1 | 8 | 6,372 | 8 | 8,020 | – | bestanden |

Die zusätzliche Aufzeichnung für Stand 31 ist im Prüfprotokoll unter `per_turn` hinterlegt.

Für die 311,991 ms aus dem regulären Test gibt es keine gleichzeitige Aufzeichnung der Speicherbereinigung. Andere Durchläufe können die Ursache dieses konkreten Ausreißers nicht nachweisen.

## Unveränderter Spitzenversuch mit 2.600 Anfragen

Der [ursprüngliche Test](../tests/probe_p07_022.py) enthält je Versuch zwei aktive Abschnitte von je 30 Sekunden, zusammen 2.000 Lichtfragen im gleichen Gespräch und 600 Fragen an einen lokalen Testserver mit neuen Gesprächen. Je Versuch sind 2.400 Automationsereignisse und 12.000 Zustandsmeldungen in den aktiven Phasen zu erfassen. Es sind weiterhin null Ablehnungen zulässig. Die gekürzten Laborläufe verwenden den [Pi-Test](../tools/check_pi.py) mit `--single-peak`. Der Zusatzlauf verwendet dasselbe Profil mit `tools/measure_p07.py --plan peak`. Er ändert keine frühere Wertung.

| HA | Abgewiesen | Automation ohne | Mit | Differenz | Takt zusätzlich | Zustand zusätzlich | System aktiv | Ergebnis |
|---|---:|---:|---:|---:|---:|---:|---:|---|
| 2026.11.3 | 0 | 180,994 | 239,130 | 58,136 | 64,361 | 63,015 | 9,0 % | verfehlt |
| 2026.12.2 | 0 | 2,975 | 2,969 | -0,007 | 0,227 | 0,238 | 2,1 % | bestanden |
| 2026.11.3 Zusatz | 0 | 3,711 | 4,436 | 0,725 | 1,378 | 1,382 | 2,9 % | bestanden |

| HA | Automation p99 | Maximum | Absolute Einzelwerte über 50 ms ohne FRIDAY | Mit FRIDAY | Licht p95 | Modellpfad p95 |
|---|---:|---:|---:|---:|---:|---:|
| 2026.11.3 | 502,180 | 756,702 | 204 | 284 | 226,291 | 1118,434 |
| 2026.12.2 | 94,719 | 295,063 | 12 | 43 | 6,750 | 139,948 |
| 2026.11.3 Zusatz | 40,454 | 295,689 | 5 | 21 | 8,853 | 106,507 |

Bei der ersten Spitze auf 2026.11.3 dauerte die Automation in der Referenz bereits 180,994 ms im p95. Die beiden entladenen Abschnitte unterschieden sich deutlich. Der erste enthielt 204 Automationen über 50 ms, der letzte keine. Auch bei aktivem FRIDAY sank die Zahl von 205 auf 79. Der zusätzliche p95 überschritt trotzdem die Grenze. Sowohl die hohe Referenz als auch der fehlgeschlagene Vergleich sind relevant.

Unter 2026.11.3 ist die Wiederholung separat ausgewiesen. Die zusätzliche Automationsverzögerung betrug dabei 0,725 ms. Beide Messungen betreffen denselben Stand und dasselbe Lastprofil. Sie ersetzen einander nicht.

## Zusätzliche Aufzeichnung der Ereignisschleife

Das [Diagnosewerkzeug](../tools/diagnose_p07.py) erfasst mit `--pairs 2 --sections` auch einzelne Codeabschnitte. In den Kontrollversuchen bleibt FRIDAY während aller vier Abschnitte entladen. „Über 50 ms“ zählt die absolut verspäteten Aktionen in beiden mittleren Abschnitten. Diese Zusatzmessungen verändern den Aufwand und zählen nicht als reguläre Abnahmeläufe.

| Stand | HA | Mittlere Abschnitte | Takt zusätzlich | Zustand zusätzlich | Automation zusätzlich | Über 50 ms | Ergebnis |
|---|---|---|---:|---:|---:|---:|---|
| 30 | 2026.11.3 | aktiv | 323,735 | 321,001 | 337,408 | 20 | fehlgeschlagen |
| 30 | 2026.11.3 | entladen | -25,782 | -29,003 | -29,762 | 0 | bestanden |
| 30 | 2026.11.3 | entladen | -0,435 | -0,493 | -1,752 | 0 | bestanden |
| 30 | 2026.11.3 | aktiv | 54,337 | 54,354 | 53,720 | 9 | fehlgeschlagen |
| 30 | 2026.12.2 | aktiv | 379,988 | 379,949 | 384,753 | 20 | fehlgeschlagen |
| 30 | 2026.12.2 | entladen | -42,614 | -43,724 | -52,511 | 0 | bestanden |
| 30 | 2026.12.2 | entladen | -7,104 | -7,645 | -3,482 | 0 | bestanden |
| 30 | 2026.12.2 | aktiv | 78,760 | 78,859 | 88,447 | 7 | fehlgeschlagen |
| 31 | 2026.11.3 | aktiv | 41,314 | 41,520 | 45,725 | 2 | bestanden |
| 31 | 2026.11.3 | entladen | 0,505 | 0,263 | 4,684 | 0 | bestanden |
| 31 | 2026.11.3 | entladen | -0,001 | 0,013 | 1,540 | 0 | bestanden |
| 31 | 2026.11.3 | aktiv | 114,149 | 114,773 | 118,238 | 10 | fehlgeschlagen |
| 31 | 2026.12.2 | aktiv | 32,044 | 32,073 | 32,571 | 0 | bestanden |
| 31 | 2026.12.2 | entladen | 0,058 | 0,024 | -0,316 | 0 | bestanden |
| 31 | 2026.12.2 | entladen | 45,245 | 50,189 | 59,099 | 3 | fehlgeschlagen |
| 31 | 2026.12.2 | aktiv | 128,146 | 128,099 | 132,127 | 12 | fehlgeschlagen |

In Stand 30 überschritten alle vier aktiven Diagnoseversuche die Grenze. In der ersten aktiven Phase auf HA 2026.12.2 verspätete sich eine Automation um 411,549 ms. 385,812 ms dieses Zeitfensters überschneiden sich mit längeren Rückrufen der Ereignisschleife. Darunter waren aufeinanderfolgende Lichtabfragen. Es wurde keine sich mit dieser Aktion überschneidende Speicherbereinigung beobachtet. Andere langsame Ereignisse können andere Ursachen haben. Die Angabe „Rückruf“ umfasst auch die HA- und Testfunktionen im selben Ablauf.

Unter Stand 31 scheiterten zwei der vier aktiven Diagnoseversuche. Bei HA 2026.11.3 verzögerte sich eine einzelne Automation um 133,285 ms, davon 12,428 ms während einer Speicherbereinigung. Im gleichen Abschnitt benötigte ein Aufruf für eine Modellfrage 72,784 ms. Die Zeit vom Einstieg in die Routenwahl bis zur nächsten Unterbrechung der Verarbeitung betrug dabei bis zu 65,460 ms. Diese Zeit enthält auch aufgerufene Funktionen. Bei HA 2026.12.2 dauerte die längste betroffene Aktion in den mittleren aktiven Abschnitten 140,650 ms. Davon überschnitten sich 1,420 ms mit einer Speicherbereinigung.

Auch die vollständig entladene zweite Kontrolle auf HA 2026.12.2 überschritt die Grenze. Der p95 der Automationen lag in der Mitte um 59,099 ms über den äußeren Abschnitten. Dieser Versuch enthält keine aktiven FRIDAY-Anfragen. Drei einzelne Automationen lagen über 50 ms. Das zeigt, dass die Umgebung den Vergleich beeinflussen kann. Die gleichzeitig beobachteten Verzögerungen mit aktiver Integration bleiben dennoch untersuchungsbedürftig.

Die Auslastung auf dem Rechner änderte sich zwischen den Messreihen erheblich. Deshalb stützt sich die Aussage über die Reihenfolge der Rückrufe auf den eigenen 64er-Versuch. Aus dem Vergleich der instrumentierten Laufzeiten allein lässt sich nicht ableiten, welchen Anteil die Änderung an den Zeitunterschieden hat.

## Lokale Anfragen und Kapazitäten

Die folgenden Messungen verwenden je 1.000 Testziele. Für jeden der vier Zustände steht hier der höchste lokale p95 aus den Einzelprüfungen mit und ohne Diagnose. Beim simulierten Kaltstart hält der Testserver die erste Modellantwort zurück. Gemessen werden die parallel gestellten lokalen Fragen und Schaltwünsche.

| HA | Normal | Kaltstart | Warteschlange voll | Modell offline |
|---|---:|---:|---:|---:|
| 2026.11.3 | 3,406 | 21,747 | 5,432 | 4,553 |
| 2026.12.2 | 13,956 | 34,353 | 3,123 | 4,221 |

Die 30 Kapazitätsprüfungen bestanden auf beiden HA-Versionen. Im [zusammenhängenden Versuch](../tests/probe_capacity_022.py) beantwortete FRIDAY 640 Leseanfragen und 96 Modellanfragen in neuen Gesprächen. Anschließend gab es genau einen Aufruf zur Gerätesteuerung. Die folgenden Werte beschreiben die belegten Python-Strukturen der Gesprächsverwaltung einschließlich des Wiederholungsschutzes. Der Versuchsaufbau ermittelt die Größe einmal je Objekt und lässt HA, den Ereigniszyklus, Tasks und Code außen vor.

| HA | Umgebung | Belegte Gespräche | Verdrängte Gespräche | Exakte Einträge | Filter in Byte | Strukturen insgesamt in Byte |
|---|---|---:|---:|---:|---:|---:|
| 2026.11.3 | Einzeln | 32 | 66 | 161 | 32.768 | 190.288 |
| 2026.12.2 | Einzeln | 32 | 66 | 161 | 32.768 | 190.288 |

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
| 2026.11.3 | 280 | 250,469 | 238,559 | 19,632 | 127,244 | 29,71 % |
| 2026.12.2 | 282 | 293,715 | 291,336 | 11,845 | 125,864 | 18,88 % |
| 2026.11.3 Zusatz | 285 | 301,964 | 290,344 | 15,486 | 125,803 | 22,11 % |

Der maximale residente Speicher erfasst jeweils den gesamten Prüfprozess einschließlich Home Assistant. Die Spalte „Laborlauf“ berücksichtigt alle vier Schritte des gekürzten Prüflaufs, also auch die regulären Messungen. Die Referenz für den zusätzlichen Speicherbedarf auf dem Pi steht aus.

| HA | Höchster RSS in MiB | Laborlauf |
|---|---:|---|
| 2026.11.3 | 311,3 | fehlgeschlagen |
| 2026.12.2 | 318,1 | bestanden |
| 2026.11.3 Zusatz | 234,3 | Nur Spitzenversuch |

Der Integrationsordner umfasst 1.735.060 Byte. Die zusätzlichen Speicherbudgets bleiben unter 30 MB im Leerlauf, 60 MB im Normalbetrieb und 100 MB unter Spitzenlast. Die zusätzliche Leerlauf-CPU über zehn Minuten muss unter 0,5 % eines CPU-Kerns liegen. Diese [Ressourcenabnahme auf dem Referenz-Pi](PRUEFUNG.md#ressourcenabnahme-auf-dem-referenz-pi) steht aus.

## Ergebnis

Die neuen Prüfungen zeigen, dass HA zwischen lokalen Antworten bereits geplante Aufgaben ausführen kann. Zugleich bleibt die 50-ms-Grenze im Labor verletzt. Bei einer verkürzten Prüfung gilt immer `series_passed=false`. Auf dem Pi sind weiterhin alle drei Spitzenmessungen im Standardlauf und die praktische Abnahme erforderlich. Die Laufzeitgrenzen, Tests und Sicherheitsanforderungen wurden nicht gelockert.
