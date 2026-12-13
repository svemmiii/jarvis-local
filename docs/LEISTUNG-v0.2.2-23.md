# Last und Reaktionszeiten in Stand 23

**6 von 6 regulären Durchläufen bestanden.** Die separate Dauerlast umfasst 424 Anfragen. Die Ergebnisse der Belastungsprobe sind nach Nebenlast getrennt ausgewiesen. Die Integration begrenzt die Zahl offener Gespräche und speichert Kennungen bereits angenommener Anfragen. Alle Grenzwerte blieben unverändert.

[Messdaten und Quellprüfsummen](PRUEFLAEUFE-v0.2.2-23.json) · [Vorheriger Stand](LEISTUNG-v0.2.2-22.md) · [Wiederholung auf dem Pi 5](Pi-Vergleich-v0.2.2.md)

## Regulärer Vergleich

Alle Angaben in Millisekunden. Die Differenz ist das 95. Perzentil mit FRIDAY abzüglich desselben Perzentils ohne FRIDAY. Die beiden letzten Messspalten zeigen diese Differenz für den regelmäßigen Takt der Ereignisschleife und für den Empfänger von Zustandsänderungen. Ein negativer Wert entsteht, wenn die Referenz in diesem Lauf langsamer war. Er belegt keine Beschleunigung durch die Integration.

| Home Assistant | Lauf | Automation ohne | Automation mit | Differenz | Takt | Empfänger | Lauf bestanden |
|---|---:|---:|---:|---:|---:|---:|---|
| 2026.11.3 | 1 | 8,815 | 5,029 | -3,786 | -5,880 | -6,446 | ja |
| 2026.11.3 | 2 | 3,514 | 10,359 | 6,845 | 5,324 | 3,562 | ja |
| 2026.11.3 | 3 | 8,316 | 5,114 | -3,202 | 1,274 | -0,111 | ja |
| 2026.12.2 | 1 | 2,512 | 4,860 | 2,348 | 0,684 | 0,484 | ja |
| 2026.12.2 | 2 | 3,332 | 22,256 | 18,924 | 6,326 | 11,218 | ja |
| 2026.12.2 | 3 | 3,081 | 5,046 | 1,965 | 0,501 | 1,229 | ja |

Die höchste gemessene p95-Differenz für Automationen beträgt 18,924 ms. Der Grenzwert liegt bei 50 ms. Die größte Zunahme für den Takt der Ereignisschleife beträgt 6,326 ms. In Stand 22 bestanden alle sechs regulären Durchläufe. Die Streuung im Labor und die fehlende Vergleichsmessung auf dem Zielgerät erlauben keine verlässliche Ursachenzuordnung. Gemessen wurde unter Linux x86-64 mit Python 3.14.10 und synthetischen Testdiensten.

## Lokale Anfragen

Höchster p50 und p95 einer Einzelkategorie über drei Wiederholungen mit 1.000 Zielen. Die letzten drei Spalten zeigen den jeweils größten lokalen p95, während ein simulierter Anbieter kalt startet, ausgelastet oder offline ist. Das Ziel bleibt unter 250 ms. Die Werte stammen aus zusätzlichen Versuchen mit parallelen Testläufen. Sie sagen nichts über die Antwortzeit des echten Sprachmodells aus.

| Home Assistant | Diagnose | p50 | p95 | Kalt | Ausgelastet | Offline |
|---|---|---:|---:|---:|---:|---:|
| 2026.11.3 | aus | 1,789 | 2,424 | 17,548 | 1,767 | 2,161 |
| 2026.11.3 | an | 2,056 | 2,656 | 20,048 | 2,185 | 2,311 |
| 2026.12.2 | aus | 1,710 | 1,964 | 15,112 | 1,742 | 2,097 |
| 2026.12.2 | an | 1,800 | 2,447 | 21,432 | 2,682 | 2,595 |

## Spitzenlast und Dauerlast

**Im direkten Vergleich nahm Stand 22 genau 512 und Stand 23 insgesamt 2600 von 2.600 Anfragen an.** Die zusätzliche Verzögerung der Testautomation betrug in Stand 23 isoliert 4,479 ms und mit parallel laufenden Tests 113,695 ms. Der Messwert unter Parallelbelastung überschreitet das Ziel von 50 ms.

Der [ursprüngliche Versuch](../tests/probe_p07_022.py) ist bytegleich geblieben. Zwei aktive Abschnitte von je 30 Sekunden liegen zwischen zwei Vergleichsabschnitten ohne geladene Integration. Die Spitzenlast bietet 600 neue Wissensfragen an den simulierten lokalen Modellserver und 2.000 Lichtabfragen in einem fortgesetzten Gespräch an. Der Server wartet 75 ms je Modellantwort. Die Dauerlast enthält 24 Modellfragen und 400 Lichtabfragen. Ein blockierter Modellserver mit parallelen Wartenden wird separat geprüft.

Die isolierten Versuche mit Stand 22 und Stand 23 liefen nacheinander auf denselben beiden zugewiesenen Kernen ohne andere zeitgleiche Testläufe. Dazwischen fanden die bewusst getrennt ausgewiesenen Messungen mit Nebenlast statt. Dabei liefen unter anderem Funktionstests. Bei der Dauerlast lief ein Teil der zusätzlichen Kostenmessung auf einem der zwei Kerne. Die sechs regulären Messungen folgten nach Ende der übrigen Testreihen. Alle Messungen verwenden einen Linux-Rechner mit x86-64. Das reale Pi-System wurde nicht gemessen.

| Versuch | Modell beantwortet | Licht beantwortet | Abgewiesen | p95 ohne in ms | p95 mit in ms | Differenz in ms | Maximum mit in ms | Ergebnis des unveränderten Tests |
|---|---:|---:|---:|---:|---:|---:|---:|---|
| 22 Spitze isoliert | 31 | 481 | 2088 | 2,241 | 3,148 | 0,907 | 247,330 | verfehlt |
| 23 Dauerlast mit Nebenlast | 24 | 400 | 0 | 3,212 | 4,305 | 1,092 | 51,040 | bestanden |
| 23 Spitze mit Nebenlast | 600 | 2000 | 0 | 17,530 | 131,226 | 113,695 | 494,396 | verfehlt |
| 23 Spitze isoliert | 600 | 2000 | 0 | 2,611 | 7,090 | 4,479 | 264,508 | bestanden |

Alle Bedingungen erfassten jeweils 2.400 von 2.400 Automationsereignissen und 12.000 von 12.000 Zustandsereignissen. Die Einzelwerte über 50 ms unten sind absolute Verzögerungen. Für die Abnahme zählt die zusätzliche Verzögerung im 95. Perzentil gegenüber der jeweiligen Referenz. Auch die beiden weiteren p95-Differenzen dürfen jeweils höchstens 50 ms betragen.

| Versuch | Takt zusätzlich in ms | Zustandsereignis zusätzlich in ms | Automationen über 50 ms | Größte zeitgleiche Speicherbereinigung in ms | Prozess-CPU ohne in s | Prozess-CPU mit in s |
|---|---:|---:|---:|---:|---:|---:|
| 22 Spitze isoliert | 0,455 | 0,307 | 9 | 245,742 | 4,659 | 6,994 |
| 23 Dauerlast mit Nebenlast | 0,530 | 0,345 | 1 | 0,000 | 5,455 | 7,339 |
| 23 Spitze mit Nebenlast | 115,148 | 114,579 | 231 | 443,318 | 8,451 | 21,804 |
| 23 Spitze isoliert | 1,783 | 1,889 | 28 | 257,957 | 5,634 | 13,448 |

Die CPU-Zeit ist die Summe über die beiden gleichartigen Abschnitte. Sie umfasst den Prozess einschließlich Home Assistant, der Prüflogik und des Modell-Doppels. Stand 22 beantwortete viel weniger Anfragen. Daher belegt ein höherer Gesamtverbrauch allein keine Verlangsamung je erfolgreich verarbeiteter Anfrage. Der zeitliche Zusammenhang mit der Python-Speicherbereinigung beweist keine alleinige Ursache. Unter Spitzenlast mit Nebenlast lagen 231 Automationsmessungen über 50 ms. Die tatsächliche Laufzeit einer Phase kann den Sollzeitraum überschreiten. Sie steht in den Rohdaten unter `seconds`. Die vorgegebenen Ereignisse werden nachgeholt.

## Speicher je Verarbeitungsschritt

Die [identische Messung](../tests/probe_capacity_022.py) lief in der Reihenfolge 22, 23, 23, 22 auf einem festen Kern unter wechselnder Nebenlast. Sie ruft die Laufzeitlogik mit synthetischen Konten, einer Testleuchte und einer sofortigen Modellantwort auf. Nach 640 Lichtfragen folgen 96 getrennte Wissensfragen und genau ein Schaltbefehl. Die Messung zählt erreichbare Python-Objekte der Gesprächsverwaltung einschließlich der Referenzen, Sperrobjekte und Bitfelder einmal je Messpunkt. Die Prozessgröße, der native HA-Gesprächsverlauf sowie ausführbarer Code sind ausgenommen. Der Wert am Messpunkt ist kein Spitzen-RAM-Wert.

| Stand und Lauf | Verarbeitung | Beantwortet | Abgelehnt | Exakte Einträge | Gespräche | Speicher in Bytes | CPU des Threads in ms | p95 in ms |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| 22 · 1 | Licht | 512 | 128 | 512 | 1 | 195556 | 263,873 | 0,732 |
| 22 · 1 | Wissen | 0 | 96 | 512 | 1 | 195556 | 8,984 | 0,138 |
| 22 · 1 | Schalten | 0 | 1 | 512 | 1 | 195556 | 0,230 | 0,221 |
| 23 · 2 | Licht | 640 | 0 | 96 | 1 | 99586 | 268,350 | 0,561 |
| 23 · 2 | Wissen | 96 | 0 | 160 | 32 | 188127 | 143,755 | 1,461 |
| 23 · 2 | Schalten | 1 | 0 | 161 | 32 | 188812 | 8,313 | 8,299 |
| 23 · 3 | Licht | 640 | 0 | 96 | 1 | 99586 | 288,554 | 0,618 |
| 23 · 3 | Wissen | 96 | 0 | 160 | 32 | 188127 | 193,908 | 4,991 |
| 23 · 3 | Schalten | 1 | 0 | 161 | 32 | 188812 | 8,644 | 8,628 |
| 22 · 4 | Licht | 512 | 128 | 512 | 1 | 195556 | 241,561 | 0,535 |
| 22 · 4 | Wissen | 0 | 96 | 512 | 1 | 195556 | 8,859 | 0,138 |
| 22 · 4 | Schalten | 0 | 1 | 512 | 1 | 195556 | 0,196 | 0,188 |

Das p95 der Schaltung entspricht hier einer einzigen Beobachtung. Die Antwortzeit für einen abgelehnten Auftrag misst nur die Ablehnung. Der Einzelversuch ersetzt die Messreihe bestätigter Geräteaktionen nicht. Die [vollständigen Messdaten](PRUEFLAEUFE-v0.2.2-23.json) umfassen auch das unveränderte ältere Bewertungsverfahren, Modulprüfsummen und die Ergebnisse des Pi-Prüfbefehls im Labor.

## Getrennte Kapazitäten

Alle Anfragen durchlaufen die Identitätsprüfung und die jeweiligen Rechteprüfungen, bevor ein Zugriff oder eine Aktion möglich ist. Die sprachliche Vorprüfung bestimmt ausschließlich die verfügbare Aufnahmekapazität. Übersteigt die Zahl laufender Tasks die für die Anfrage verfügbare Kapazität, kann diese schon vor der Identitätsprüfung eine allgemeine Auslastungsmeldung erhalten. Sie erhält dabei keine privaten Daten und führt keine Aktion aus.

- Die [Laufzeit](../custom_components/friday_local/runtime.py) prüft vor der Anmeldung und vor der regulären Aufnahme die Taskbelegung. Ab 32 belegten Tasks können gewöhnliche Anfragen abgewiesen werden. Für als lokal erkannte Abfragen gilt 36, für direkte Befehle 40, für Abbruch und kurze Entscheidungen 44 und für Stopp 48. Dies sind Obergrenzen für die Aufnahme. Hintergrundaufgaben sind in der Belegung enthalten. Seltene Formulierungen können im allgemeinen Kontingent landen. Die aktuelle Steuerung garantiert keine gleichmäßige Verteilung zwischen allen Benutzern.
- Eine lokale Modellerzeugung und bis zu vier wartende Anfragen nutzen die vorhandene Modellwarteschlange. Die zusätzliche Prüfung blockiert den simulierten Transport. Sie prüft parallel die Ablehnung der sechsten Modellanfrage, lokales Lesen, Schalten, eine Bestätigung, den Timerabbruch und das Beenden einer wartenden Anfrage. Nach der Freigabe gelingt eine neue Modellfrage ohne Neustart. Keine abgewiesene Frage soll nachträglich ausgeführt werden.
- Die [Gesprächsverwaltung](../custom_components/friday_local/context.py) schützt aktive und wartende Verarbeitung, Rückfragen, offene Bestätigungen und laufende Sprachdialoge. Sind alle 32 Plätze belegt, kann der am längsten ungenutzte abgeschlossene Kontext entfallen. Ein fehlender Bezug darf keine andere Lampe auswählen. Nach einer Verdrängung pausiert die automatische Bezugnahme über mehrere Kanäle vorsorglich bis zum Ende des früheren Übergabefensters. Ein autorisierter Stoppbefehl benötigt keinen freien Gesprächsplatz. Ein neuer normaler Auftrag kann bei 32 tatsächlich geschützten Gesprächen weiterhin abgewiesen werden.
- Jeder reguläre Auftrag erhält vor der Ausführung atomar eine vollständige Reservierung. Maximal 512 exakte Einträge bleiben möglich. Geräteaktionen, Timer, Bestätigungen, Speicheränderungen, externe Recherchen, kostenpflichtige Aufrufe und unklare Vorgänge behalten den vollständigen Schutz für 120 Sekunden. Bei vollständig geschütztem Speicher erfolgt eine Ablehnung. Ein Stopp im bestehenden Gespräch bleibt möglich.
- Innerhalb dieser 512 Einträge können bis zu 96 abgeschlossene harmlose Antworten und 64 abgeschlossene lokale Modellantworten separat verwaltet werden. Nur ausdrücklich markierte erfolgreiche Rückgaben ohne offene Bestätigung und ohne Aufweckaktion oder eine bereits am Modellzugang zurückgewiesene Anfrage ohne Modellaufruf kommen dafür infrage. Unklare Antworten behalten vorsorglich ihre vollständige Reservierung. Die beiden Zahlen sind die gewählte Aufteilung für den Teststand.
- Ältere dieser risikoarmen Einträge hinterlassen nur eine kompakte Wiederholungsprüfung mit acht Bitpositionen in jeweils einem von drei Minutenfenstern. Die Bitfelder benötigen zusammen höchstens 98.304 Bytes Nutzdaten. Der Filter speichert weder Texte noch vollständige Kennungen. Er deckt mindestens 120 und höchstens rund 180 Sekunden ab. Eine seltene Kollision kann eine legitime Anfrage als Wiederholung ablehnen. Der Filter kann keine Aktion freigeben. Die vollständigen sicherheitsrelevanten Kennungen werden nicht in den Filter verschoben.

## Ablehnungen nachvollziehen

Im Laufzeitbericht zählt `capacity_rejections` die erkannten Gründe getrennt. Leere Kategorien erscheinen erst beim ersten Ereignis. Die Zähler gelten für den geladenen Integrationseintrag. Abfragen, die bereits außerhalb von FRIDAY enden, sind darin nicht enthalten.

| Schlüssel | Bedeutung |
|---|---|
| sessions | Alle Gesprächsplätze sind geschützt. |
| replay | Keine vollständige Reservierung mehr frei. |
| tasks | Aufnahmegrenze der angefragten Klasse erreicht. |
| conversation_queue | Warten auf denselben Gesprächskontext dauerte zu lange. |
| model_queue | Modellwarteschlange voll oder Wartefrist erreicht. |
| model_backoff | Vorübergehende Modellpause nach Fehlern. |
| research | Eine Recherche läuft bereits. |
| host_resources | Die aktive Ressourcenüberwachung meldet zu wenig freie Kapazität. |

Doppelte Anfragen haben weiterhin ihre eigene Antwort. Die Datenfelder `recent_reads`, `retired_read_bytes` und `session_evictions` ergänzen die belegten Gesprächsplätze und Kennungen. Der [Ablauf auf dem Pi](Pi-Vergleich-v0.2.2.md#kapazitätsprüfung-für-stand-23) beschreibt die Wiederholung mit einer getrennten Testinstallation.
