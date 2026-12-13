# Last und Reaktionszeiten in Stand 24

**6 von 6 regulären Durchläufen bestanden.** Die separate Dauerlast umfasst 424 Anfragen. Die Ergebnisse der Belastungsprobe sind nach Nebenlast getrennt ausgewiesen. Die Integration begrenzt die Zahl offener Gespräche und speichert Kennungen bereits angenommener Anfragen. Alle Grenzwerte blieben unverändert.

[Messdaten und Quellprüfsummen](PRUEFLAEUFE-v0.2.2-24.json) · [Vorheriger Stand](LEISTUNG-v0.2.2-23.md) · [Wiederholung auf dem Pi 5](Pi-Vergleich-v0.2.2.md)

## Regulärer Vergleich

Alle Angaben in Millisekunden. Die Differenz ist das 95. Perzentil mit FRIDAY abzüglich desselben Perzentils ohne FRIDAY. Die beiden letzten Messspalten zeigen diese Differenz für den regelmäßigen Takt der Ereignisschleife und für den Empfänger von Zustandsänderungen. Ein negativer Wert entsteht, wenn die Referenz in diesem Lauf langsamer war. Er belegt keine Beschleunigung durch die Integration.

| Home Assistant | Lauf | Automation ohne | Automation mit | Differenz | Takt | Empfänger | Lauf bestanden |
|---|---:|---:|---:|---:|---:|---:|---|
| 2026.11.3 | 1 | 11,085 | 4,891 | -6,193 | 1,524 | 0,874 | ja |
| 2026.11.3 | 2 | 3,943 | 4,574 | 0,631 | 0,734 | -0,149 | ja |
| 2026.11.3 | 3 | 2,162 | 4,728 | 2,566 | 0,898 | 0,722 | ja |
| 2026.12.2 | 1 | 2,093 | 4,314 | 2,221 | 1,925 | 0,449 | ja |
| 2026.12.2 | 2 | 5,020 | 5,187 | 0,167 | 0,732 | 0,374 | ja |
| 2026.12.2 | 3 | 16,382 | 5,435 | -10,948 | -5,425 | -5,665 | ja |

Die höchste gemessene p95-Differenz für Automationen beträgt 2,566 ms. Der Grenzwert liegt bei 50 ms. Die größte Zunahme für den Takt der Ereignisschleife beträgt 1,925 ms. In Stand 23 bestanden alle sechs regulären Durchläufe. Die Streuung im Labor und die fehlende Vergleichsmessung auf dem Zielgerät erlauben keine verlässliche Ursachenzuordnung. Gemessen wurde unter Linux x86-64 mit Python 3.14.10 und synthetischen Testdiensten.

## Lokale Anfragen

Höchster p50 und p95 einer Einzelkategorie über drei Wiederholungen mit 1.000 Zielen. Die letzten drei Spalten zeigen den jeweils größten lokalen p95, während ein simulierter Anbieter kalt startet, ausgelastet oder offline ist. Das Ziel bleibt unter 250 ms. Die Werte stammen aus zusätzlichen Versuchen mit parallelen Testläufen. Sie sagen nichts über die Antwortzeit des echten Sprachmodells aus.

| Home Assistant | Diagnose | p50 | p95 | Kalt | Ausgelastet | Offline |
|---|---|---:|---:|---:|---:|---:|
| 2026.11.3 | aus | 1,639 | 2,032 | 10,987 | 1,914 | 1,672 |
| 2026.11.3 | an | 1,797 | 2,178 | 17,693 | 1,726 | 1,927 |
| 2026.12.2 | aus | 1,560 | 2,056 | 14,510 | 3,119 | 1,981 |
| 2026.12.2 | an | 1,779 | 2,393 | 21,425 | 2,082 | 1,822 |

## Spitzenlast und Dauerlast

**Im direkten Vergleich nahm Stand 23 genau 2.600 und Stand 24 insgesamt 2600 von 2.600 Anfragen an.** Die zusätzliche Verzögerung der Testautomation betrug in Stand 24 isoliert 5,108 ms und mit parallel laufenden Tests 306,901 ms. Der Grenzwert für die zusätzliche Verzögerung beträgt 50 ms.

Der [ursprüngliche Versuch](../tests/probe_p07_022.py) ist bytegleich geblieben. Zwei aktive Abschnitte von je 30 Sekunden liegen zwischen zwei Vergleichsabschnitten ohne geladene Integration. Die Spitzenlast bietet 600 neue Wissensfragen an den simulierten lokalen Modellserver und 2.000 Lichtabfragen in einem fortgesetzten Gespräch an. Der Server wartet 75 ms je Modellantwort. Die Dauerlast enthält 24 Modellfragen und 400 Lichtabfragen. Ein blockierter Modellserver mit parallelen Wartenden wird separat geprüft.

Die isolierten Versuche mit Stand 23 und Stand 24 liefen nacheinander auf denselben beiden zugewiesenen Kernen ohne andere zeitgleiche Testläufe. Dazwischen fanden die bewusst getrennt ausgewiesenen Messungen mit Nebenlast statt. Dabei liefen unter anderem Funktionstests. Bei der Dauerlast lief ein Teil der zusätzlichen Kostenmessung auf einem der zwei Kerne. Die sechs regulären Messungen folgten nach Ende der übrigen Testreihen. Alle Messungen verwenden einen Linux-Rechner mit x86-64. Das reale Pi-System wurde nicht gemessen.

| Versuch | Modell beantwortet | Licht beantwortet | Abgewiesen | p95 ohne in ms | p95 mit in ms | Differenz in ms | Maximum mit in ms | Ergebnis des unveränderten Tests |
|---|---:|---:|---:|---:|---:|---:|---:|---|
| 23 Spitze isoliert | 600 | 2000 | 0 | 2,328 | 7,479 | 5,151 | 299,886 | bestanden |
| 24 Dauerlast mit Nebenlast | 24 | 400 | 0 | 2,885 | 4,301 | 1,416 | 126,014 | bestanden |
| 24 Spitze mit Nebenlast | 600 | 2000 | 0 | 15,100 | 322,002 | 306,901 | 969,258 | verfehlt |
| 24 Spitze isoliert | 600 | 2000 | 0 | 2,371 | 7,479 | 5,108 | 278,774 | bestanden |

Alle Bedingungen erfassten jeweils 2.400 von 2.400 Automationsereignissen und 12.000 von 12.000 Zustandsereignissen. Die Einzelwerte über 50 ms unten sind absolute Verzögerungen. Für die Abnahme zählt die zusätzliche Verzögerung im 95. Perzentil gegenüber der jeweiligen Referenz. Auch die beiden weiteren p95-Differenzen dürfen jeweils höchstens 50 ms betragen.

| Versuch | Takt zusätzlich in ms | Zustandsereignis zusätzlich in ms | Automationen über 50 ms | Größte zeitgleiche Speicherbereinigung in ms | Prozess-CPU ohne in s | Prozess-CPU mit in s |
|---|---:|---:|---:|---:|---:|---:|
| 23 Spitze isoliert | 2,069 | 2,064 | 35 | 288,958 | 4,824 | 13,976 |
| 24 Dauerlast mit Nebenlast | 0,574 | 0,195 | 7 | 0,967 | 5,734 | 7,852 |
| 24 Spitze mit Nebenlast | 308,720 | 306,539 | 305 | 393,625 | 7,954 | 22,093 |
| 24 Spitze isoliert | 2,086 | 2,301 | 31 | 268,191 | 4,822 | 14,212 |

Die CPU-Zeit ist die Summe über die beiden gleichartigen Abschnitte. Sie umfasst den Prozess einschließlich Home Assistant, der Prüflogik und des Modell-Doppels. Der zeitliche Zusammenhang mit der Python-Speicherbereinigung beweist keine alleinige Ursache. Die tatsächliche Laufzeit einer Phase kann den Sollzeitraum überschreiten. Sie steht in den Rohdaten unter `seconds`. Die vorgegebenen Ereignisse werden nachgeholt.

## Wo eine Verzögerung auffällt

Beim isolierten Vergleich unterscheiden sich Stand 23 und 24 in der zusätzlichen Verzögerung für Automationen um weniger als eine Zehntelmillisekunde. Ein einzelner Vergleich belegt hier keinen Geschwindigkeitsgewinn. Die Verbesserung von Stand 24 betrifft die Timeranzeige und die Verfügbarkeit bei knappem Speicher. Einzelne verzögerte Automationen bleiben trotz bestandenem p95 sichtbar.

Im Spitzenversuch mit paralleler Last lag das absolute p95 der Automation ohne FRIDAY bei 15,10 ms und mit FRIDAY bei 322,00 ms. Der Anteil langsamer Ereignisse konzentrierte sich auf die zweite aktive Phase. In diesem Abschnitt dauerte ein Aufruf im Testablauf für Lichtabfragen rund 408 ms, davon ebenfalls rund 408 ms CPU-Zeit im Thread der Ereignisschleife. Die längste Python-Speicherbereinigung in diesem Abschnitt dauerte rund 405 ms. Gleichzeitig laufende Tests beeinflussen die Messung. Die CPU-Zeit zeigt aber, dass in der Ereignisschleife selbst erhebliche Arbeit anfiel. Wie viel davon auf FRIDAY, Home Assistant und Testumgebung entfällt, kann der Versuch nicht exakt aufteilen.

Im Haushalt könnten sich in einer solchen Phase die Auswertung einer Bewegung, ein Lichtbefehl oder die Zustellung einer fälligen Nachricht verzögern. Der Test misst eine eigene Automation mit synthetischen Ereignissen. Er liefert keine Reaktionszeiten eines realen Bewegungsmelders oder eines physischen Schalters. Die Zahl verarbeiteter Ereignisse und die Zeitgrenze werden unabhängig bewertet.

## Speicher je Verarbeitungsschritt

Die [identische Messung](../tests/probe_capacity_022.py) lief in der Reihenfolge 23, 24, 24, 23 auf einem festen Kern unter wechselnder Nebenlast. Sie ruft die Laufzeitlogik mit synthetischen Konten, einer Testleuchte und einer sofortigen Modellantwort auf. Nach 640 Lichtfragen folgen 96 getrennte Wissensfragen und genau ein Schaltbefehl. Die Messung zählt erreichbare Python-Objekte der Gesprächsverwaltung einschließlich der Referenzen, Sperrobjekte und Bitfelder einmal je Messpunkt. Die Prozessgröße, der native HA-Gesprächsverlauf sowie ausführbarer Code sind ausgenommen. Der Wert am Messpunkt ist kein Spitzen-RAM-Wert.

| Stand und Lauf | Verarbeitung | Beantwortet | Abgelehnt | Exakte Einträge | Gespräche | Speicher in Bytes | CPU des Threads in ms | p95 in ms |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| 23 · 1 | Licht | 640 | 0 | 96 | 1 | 99586 | 278,301 | 0,587 |
| 23 · 1 | Wissen | 96 | 0 | 160 | 32 | 188127 | 137,849 | 1,480 |
| 23 · 1 | Schalten | 1 | 0 | 161 | 32 | 188812 | 7,866 | 7,851 |
| 24 · 2 | Licht | 640 | 0 | 96 | 1 | 99586 | 304,303 | 0,585 |
| 24 · 2 | Wissen | 96 | 0 | 160 | 32 | 188127 | 141,457 | 1,757 |
| 24 · 2 | Schalten | 1 | 0 | 161 | 32 | 188812 | 9,022 | 9,006 |
| 24 · 3 | Licht | 640 | 0 | 96 | 1 | 99586 | 320,866 | 0,656 |
| 24 · 3 | Wissen | 96 | 0 | 160 | 32 | 188127 | 149,355 | 1,768 |
| 24 · 3 | Schalten | 1 | 0 | 161 | 32 | 188812 | 7,345 | 7,332 |
| 23 · 4 | Licht | 640 | 0 | 96 | 1 | 99586 | 291,753 | 0,597 |
| 23 · 4 | Wissen | 96 | 0 | 160 | 32 | 188127 | 126,397 | 1,455 |
| 23 · 4 | Schalten | 1 | 0 | 161 | 32 | 188812 | 5,542 | 5,531 |

Das p95 der Schaltung entspricht hier einer einzigen Beobachtung. Die Antwortzeit für einen abgelehnten Auftrag misst nur die Ablehnung. Der Einzelversuch ersetzt die Messreihe bestätigter Geräteaktionen nicht. Die [vollständigen Messdaten](PRUEFLAEUFE-v0.2.2-24.json) umfassen auch das unveränderte ältere Bewertungsverfahren, Modulprüfsummen und die Ergebnisse des Pi-Prüfbefehls im Labor.

## Getrennte Kapazitäten

Alle Anfragen durchlaufen die Identitätsprüfung und die jeweiligen Rechteprüfungen, bevor ein Zugriff oder eine Aktion möglich ist. Die sprachliche Vorprüfung bestimmt ausschließlich die verfügbare Aufnahmekapazität. Übersteigt die Zahl laufender Tasks die für die Anfrage verfügbare Kapazität, kann diese schon vor der Identitätsprüfung eine allgemeine Auslastungsmeldung erhalten. Sie erhält dabei keine privaten Daten und führt keine Aktion aus.

- Die [Laufzeit](../custom_components/friday_local/runtime.py) prüft vor der Anmeldung und vor der regulären Aufnahme die Taskbelegung. Ab 32 belegten Tasks können gewöhnliche Anfragen abgewiesen werden. Für als lokal erkannte Abfragen gilt 36, für direkte Befehle 40, für Abbruch und kurze Entscheidungen 44 und für Stopp 48. Dies sind Obergrenzen für die Aufnahme. Hintergrundaufgaben sind in der Belegung enthalten. Seltene Formulierungen können im allgemeinen Kontingent landen. Die aktuelle Steuerung garantiert keine gleichmäßige Verteilung zwischen allen Benutzern.
- Eine lokale Modellerzeugung und bis zu vier wartende Anfragen nutzen die vorhandene Modellwarteschlange. Die zusätzliche Prüfung blockiert den simulierten Transport. Sie prüft parallel die Ablehnung der sechsten Modellanfrage, lokales Lesen, Schalten, eine Bestätigung, den Timerabbruch und das Beenden einer wartenden Anfrage. Nach der Freigabe gelingt eine neue Modellfrage ohne Neustart. Keine abgewiesene Frage soll nachträglich ausgeführt werden.
- Die [Gesprächsverwaltung](../custom_components/friday_local/context.py) schützt aktive und wartende Verarbeitung, Rückfragen, offene Bestätigungen und laufende Sprachdialoge. Sind alle 32 Plätze belegt, kann der am längsten ungenutzte abgeschlossene Kontext entfallen. Ein fehlender Bezug darf keine andere Lampe auswählen. Nach einer Verdrängung pausiert die automatische Bezugnahme über mehrere Kanäle vorsorglich bis zum Ende des früheren Übergabefensters. Ein autorisierter Stoppbefehl benötigt keinen freien Gesprächsplatz. Ein neuer normaler Auftrag kann bei 32 tatsächlich geschützten Gesprächen weiterhin abgewiesen werden.
- Jeder reguläre Auftrag erhält vor der Ausführung atomar eine vollständige Reservierung. Maximal 512 exakte Einträge bleiben möglich. Geräteaktionen, Änderungen an Timern und Erinnerungen, Bestätigungen, Speicheränderungen, externe Recherchen, kostenpflichtige Aufrufe und unklare Vorgänge behalten den vollständigen Schutz für 120 Sekunden. Bei vollständig geschütztem Speicher erfolgt eine Ablehnung. Ein Stopp im bestehenden Gespräch bleibt möglich.
- Innerhalb dieser 512 Einträge können bis zu 96 abgeschlossene harmlose Antworten und 64 abgeschlossene lokale Modellantworten separat verwaltet werden. Nur ausdrücklich markierte erfolgreiche Rückgaben ohne offene Bestätigung und ohne Aufweckaktion oder eine bereits am Modellzugang zurückgewiesene Anfrage ohne Modellaufruf kommen dafür infrage. Unklare Antworten behalten vorsorglich ihre vollständige Reservierung. Die beiden Zahlen sind die gewählte Aufteilung für den Teststand.
- Ältere dieser risikoarmen Einträge hinterlassen nur eine kompakte Wiederholungsprüfung mit acht Bitpositionen in jeweils einem von drei Minutenfenstern. Die Bitfelder benötigen zusammen höchstens 98.304 Bytes Nutzdaten. Der Filter speichert weder Texte noch vollständige Kennungen. Er deckt mindestens 120 und höchstens rund 180 Sekunden ab. Eine seltene Kollision kann eine legitime Anfrage als Wiederholung ablehnen. Der Filter kann keine Aktion freigeben. Die vollständigen sicherheitsrelevanten Kennungen werden nicht in den Filter verschoben.

### Wenn genau ein Eintrag wiederverwendbar ist

Liegen 511 streng geschützte Aufträge und eine abgeschlossene Abfrage vor, kann ein vorrangiger Auftrag diesen einen Platz erhalten. Eine normale Begrüßung wird bei derselben Belegung schon abgewiesen. Die Aufnahme prüft zuerst auf eine Wiederholung und auf einen zulässigen Gesprächsplatz. Erst wenn beides gelingt, setzt sie die Filterbits der abgeschlossenen Abfrage, räumt den exakten Platz frei und trägt die neue Kennung ein. Dazwischen liegt kein Wartepunkt. Scheitert die Gesprächszuordnung, bleibt die zulässige Leseanfrage unverändert. Sind alle 512 Plätze durch laufende oder streng geschützte Vorgänge besetzt, gibt es keine Verdrängung.

Wiederholte Timerabfragen, die ausschließlich den Status liefern, gelangen erst nach der Antwort in die Gruppe abgeschlossener Leseanfragen. Das gilt auch für eine eindeutige Auflistung von Aufträgen. Erstellen, Pausieren, Fortsetzen und Löschen behalten ihren exakten Schutz. Eine Antwort aus einem noch offenen Bestätigungsvorgang bleibt ebenfalls geschützt. Die priorisierte Aufnahme erlaubt keinen Zugriff auf fremde Daten und führt keinen Befehl ohne Prüfung aus.

## Ablehnungen nachvollziehen

Im Laufzeitbericht zählt `capacity_rejections` die erkannten Gründe getrennt. Leere Kategorien erscheinen erst beim ersten Ereignis. Die Zähler gelten für den geladenen Integrationseintrag. Abfragen, die bereits außerhalb von FRIDAY enden, sind darin nicht enthalten.

| Schlüssel | Bedeutung |
|---|---|
| sessions | Alle Gesprächsplätze sind geschützt. |
| replay | Für diese Anfrage ist keine exakte Reservierung frei oder zulässig wiederverwendbar. |
| tasks | Aufnahmegrenze der angefragten Klasse erreicht. |
| conversation_queue | Warten auf denselben Gesprächskontext dauerte zu lange. |
| model_queue | Modellwarteschlange voll oder Wartefrist erreicht. |
| model_backoff | Vorübergehende Modellpause nach Fehlern. |
| research | Eine Recherche läuft bereits. |
| host_resources | Die aktive Ressourcenüberwachung meldet zu wenig freie Kapazität. |

Doppelte Anfragen haben weiterhin ihre eigene Antwort. Die Datenfelder `recent_reads`, `retired_read_bytes` und `session_evictions` ergänzen die belegten Gesprächsplätze und Kennungen. Der [Ablauf auf dem Pi](Pi-Vergleich-v0.2.2.md#kapazitätsprüfung-für-stand-24) beschreibt die Wiederholung mit einer getrennten Testinstallation.

## Aufwand des HA-Gesprächsverlaufs

Die [Zusatzmessung](../tests/probe_chat_windows_022.py) lässt Home Assistant bei jeder der 1.000 beantworteten Lichtfragen seinen regulären Gesprächsverlauf erzeugen. Die Reihenfolge ist ein langes Gespräch, zweimal 40 kurze Gespräche und wieder ein langes Gespräch. Die Zahl der Nachrichteneinträge summiert alle Aufrufe von `ChatLog.as_dict()`. Dieselbe Nachricht kann darin oft enthalten sein. Sie belegt nicht entsprechend viele dauerhafte Speicherplätze.

| HA | Lauf | Gespräche × Fragen | Einträge insgesamt | CPU gesamt in ms | Davon Ansicht in ms | Speicherbereinigung in der Ansicht in ms | Längste einzelne Bereinigung in ms |
|---|---:|---|---:|---:|---:|---:|---:|
| 2026.11.3 | 1 | 1 × 1000 | 1001998 | 624,854 | 159,168 | 6,772 | 3,461 |
| 2026.11.3 | 2 | 40 × 25 | 26920 | 397,593 | 9,630 | 0,000 | 4,256 |
| 2026.11.3 | 3 | 40 × 25 | 26920 | 473,340 | 9,341 | 0,000 | 0,678 |
| 2026.11.3 | 4 | 1 × 1000 | 1001998 | 890,708 | 429,355 | 271,939 | 261,568 |
| 2026.12.2 | 1 | 1 × 1000 | 1001999 | 625,923 | 154,364 | 6,268 | 2,723 |
| 2026.12.2 | 2 | 40 × 25 | 26960 | 448,766 | 7,752 | 0,000 | 5,130 |
| 2026.12.2 | 3 | 40 × 25 | 26960 | 405,421 | 7,092 | 0,000 | 0,769 |
| 2026.12.2 | 4 | 1 × 1000 | 1001999 | 1003,106 | 477,082 | 308,576 | 293,169 |

Die CPU-Spalten beziehen sich auf den Thread der Ereignisschleife. Bei der Speicherbereinigung wurde die verstrichene Zeit gemessen. Die Werte überschneiden sich und dürfen nicht addiert werden. Die Messung erfasst ausschließlich den mit dem HA-Aufruf zusammenfallenden Anteil der Arbeit. Auch Daten anderer Teile des Python-Prozesses können währenddessen bereinigt werden. Die Rohdaten enthalten zusätzlich die ersten Durchgänge vor der letzten Anpassung der Priorisierung.

Ein langes Gespräch verursacht in beiden HA-Versionen deutlich mehr Arbeit für die Aufbereitung des Verlaufs. Die eigene Begrenzung auf 20 Verweise je Gespräch begrenzt den nativen Verlauf von Home Assistant nicht. Die Integration verändert weder den von HA verwalteten Verlauf noch den globalen Speicherbereinigungsmechanismus. Die Hauptmessung mit 2.600 Aufrufen bleibt unverändert. Die kürzeren Gespräche veranschaulichen, wie viel Aufwand mit der Gesprächslänge zusammenhängt. Die zeitliche Überschneidung erlaubt keine eindeutige Zuordnung aller Verzögerungen zur Aufbereitung des Verlaufs.

### Kontrollversuch mit fester Antwort

Die [ursprüngliche Kontrollprüfung](../tests/probe_chat_cost_022.py) lief zusätzlich unter HA 2026.12.2 mit je drei Reihen von 400 Fragen. Die Vergleichsinstanz enthält einen einfachen Gesprächsagenten mit fester Antwort und entladener FRIDAY-Integration. Die Tabelle zeigt den Median der drei Durchgangsmediane in Mikrosekunden. Die Messungen grenzen die Berechnung der Antwort und den separaten Aufruf für den Verlauf voneinander ab.

| Variante | Anfragen | Antwortverarbeitung in µs | Verarbeitungszeit der HA-Verlaufsansicht in µs | Gesamtdauer in µs |
|---|---|---:|---:|---:|
| Feste Antwort | 11–50 | 2,71 | 7,55 | 18,03 |
| Feste Antwort | 181–220 | 2,64 | 48,78 | 66,08 |
| Feste Antwort | 361–400 | 2,71 | 91,42 | 116,79 |
| FRIDAY | 11–50 | 232,44 | 11,06 | 263,13 |
| FRIDAY | 181–220 | 267,68 | 56,66 | 351,51 |
| FRIDAY | 361–400 | 289,77 | 107,86 | 448,30 |

Auch mit fester Antwort steigt die Zeit zur Aufbereitung des Verlaufs mit der Gesprächslänge. Im FRIDAY-Lauf steigt zusätzlich der Median für die eigene Antwortverarbeitung von rund 232 auf 290 µs. Dieser Teil bleibt ein Ansatzpunkt für weitere Messungen. Diese kurzen Reihen enthalten weder die Last der Modellanfragen noch die langen Gesprächsfolgen des Spitzenversuchs. Sie beweisen keine alleinige Ursache der beobachteten Spitzen.

### Quellen und Reproduktion

Die Messungen verwenden die installierten HA-Versionen und den lokalen Prüfcode. Zur Einordnung dienen der [HA-Gesprächsverlauf](https://github.com/home-assistant/core/blob/dev/homeassistant/components/conversation/chat_log.py), die [Entwicklerdokumentation zur ConversationEntity](https://contributors.home-assistant.io/core/entities/conversation/), die [Python-Schnittstelle für den Garbage Collector](https://docs.python.org/3/library/gc.html#gc.callbacks) und die [Beschreibung der Messuhren](https://docs.python.org/3/library/time.html#time.thread_time_ns). Der verlinkte Entwicklungszweig von HA kann sich nach der Prüfung ändern.
