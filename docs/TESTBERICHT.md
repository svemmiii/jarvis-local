# Testbericht für FRIDAY Local v0.1.0

[Aktuelle Prüfung und offene Praxisabnahme für v0.2.1](TESTBERICHT-v0.2.1.md) · [Prüfung der Version 0.2.0](TESTBERICHT-v0.2.0.md)

Historischer Prüfstand der Vorgängerversion. [Entwicklungs- und Testbericht v0.1.2](TESTBERICHT-v0.1.2.md)

**9. Dezember 2026.** Die Tests prüfen die vier neuen Timerfälle und messen, wie viel Zeit FRIDAY anderen Automationen lässt. Die drei HA-Core-Versionen liefen unter Python 3.14.10 auf Linux x86-64. Das Paket ist für einen kontrollierten Praxistest vorbereitet.

## Ergebnis

| HA Core | Funktionstests bestanden | Automationslast unter Grenzwert | Kontrollen ohne FRIDAY unter Grenzwert | Lastfälle mit 8.000 Freigaben bestanden |
| --- | ---: | ---: | ---: | ---: |
| 2026.11.0 | 448 | 4/4 | 2/2 | 2/2 |
| 2026.12.1 | 448 | 4/4 | 2/2 | 2/2 |
| 2026.12.0b7 | 448 | 4/4 | 2/2 | 2/2 |

Je Core umfasst der Standardlauf 450 verschiedene Testfälle. Hinzu kommen Wiederholungen und die optionale Kontrollmessung. Die Funktionstests laufen in echten HA-Instanzen. Geräte, Modellantworten, Benachrichtigungen und Piper-Signale haben kontrollierte Gegenstellen. Die drei Funktionsläufe meldeten jeweils 121 Warnungen, darunter Deprecation- und aiohttp-AppKey-Hinweise. Die Eventloop-Tests liefen separat ohne Coverage.

Auf Core 2026.11.0 beträgt die kombinierte Zeilen- und Zweigabdeckung **95,07 %**. Erfasst wurden 4.028 von 4.178 Anweisungen und 1.568 von 1.708 Verzweigungen. Rechteprüfung, administrative Freigaben und Config Flow erreichten jeweils 100 % einschließlich Zweigen. Ruff, Mypy für das Datenmodell und die JavaScript-Syntaxprüfung bestanden. Chromium 158 prüfte die Freigabeoberfläche mit 1.000 Beispielentitäten, Änderungen an Rechten und Stil, Deutsch und Englisch sowie einer 390 Pixel breiten Ansicht. Der Browsertest verwendet kontrollierte WebSocket-Antworten. Weitere Tests nutzen den HA-WebSocket.

Der offizielle Hassfest-Validator für 2026.12.1 beendete 25 Prüfer mit null ungültigen Integrationen. Die lokalen Marketplace-Parser akzeptierten `hacs.json` und das Integrationsmanifest. Das Archiv enthält 102 Repositorydateien. Der installierbare Domainordner umfasst **842.555 Byte** mit 33 Python-Modulen und acht Timerclips. Das Manifest enthält keine zusätzlichen Python-Paketanforderungen. Der Entwicklungsauftrag, beide Lizenzkopien und der erforderliche Hinweis stimmen bytegenau mit dem vorherigen Archiv überein.

## Sprach- und Berechtigungsprüfung

| Prüffall | Ergebnis |
| --- | --- |
| Neue Timerfälle aus Prüfung Nr. 4 | „1 000 Sekunden“ ergab 1.000 Sekunden. „1 Stunde und 0 Minuten“ ergab 3.600 Sekunden. „Timer für 5 Minuten, bitte?“ legte einen unbenannten 300-Sekunden-Timer an. Bei „1.00 Sekunden“ im deutschen Dialog bat FRIDAY um einen vollständig wiederholten Auftrag. „Ja“ legte nichts an. Die eindeutige neue Anweisung legte den gewünschten Timer an. Bei einer mehrdeutigen Verlängerung und einer Erinnerung blieb der gespeicherte Bestand unverändert. |
| Deutsche und englische Zeitangaben | „1.000 Sekunden“ (DE) und „1,000 seconds“ (EN) ergaben jeweils 1.000 Sekunden. Die andersherum geschriebenen Dezimalzahlen ergaben in der jeweiligen Sprache eine Sekunde. „1,5 Minuten“ (DE) ergab 90 Sekunden. Die HA-Tests verglichen die gespeicherten Fälligkeiten nach Anlage, Verlängern und Kürzen sowie bei Erinnerungen. |
| Höfliche Timeraufträge | „Stelle bitte einen Timer für 7 Minuten“, „Timer für 10 Sekunden, bitte“ und „Kannst du einen Timer für 7 Minuten stellen?“ ergaben 420, 10 und 420 Sekunden. Alle drei heißen „Timer“. Negative Zeiten, indirekte Fragen und alternative Dauern wurden abgelehnt. „Bitte“ als ausdrücklich gewählter Timername blieb erhalten. |
| Folgefrage nach dem Schalten | Nach „Schalte das Licht im Wohnzimmer aus“ blieb das Küchenlicht bei „Und die Küche?“ und bei der punktlosen Variante an. Die Tests protokollierten HA-Dienstaufrufe und Gerätezustände. „Nur den Zustand“ las eine zwischenzeitliche Zustandsänderung. Erst der ausdrückliche Schaltauftrag löste einen Aufruf für die Küche aus. „Ja“, abgelaufene Rückfragen und entzogene Rechte erteilten keine Steuerfreigabe. |
| Kaltstart mit gemeinsamem Sprachgerät | Auswahl und Speicherung im HA-Optionsdialog, Skriptaufruf mit der Identität des Gastkontos und genau einer Skript-Entität. Geprüft wurden auch die leere Geräteauswahl, ein zweiter Satellit, von einem Benutzer mitgegebene Gerätedaten, fehlende HA-Rechte, geändertes Gastkonto, anderes Skript, andere Modelladresse und Geräteersatz. Bei unklarer Rückmeldung des Skripts blieb der erneute Start während der Abkühlzeit gesperrt. Die Gegenstelle für das Modell war simuliert. |

## Timer und natürliche Sprache

Die Kurzform „Baguette-Timer“ und der vollständige Auftrag haben eigene Tests. Die öffentliche Conversation-API von HA erhielt folgenden zusammenhängenden Dialog mit zwei laufenden Timern.

| Tatsächliche Eingabe | Beobachtetes Ergebnis |
| --- | --- |
| „Stelle einen Timer für mein Baguette für 7 Minuten“ | FRIDAY speicherte den Timer „baguette“. Die Fälligkeit lag 420 Sekunden nach der Anlage. |
| „Stelle einen Reis-Timer für zwanzig Minuten.“ | Ein zweiter benannter Timer wurde angelegt. |
| „Wie lange braucht mein Baguette noch?“ | FRIDAY nannte „baguette“ und unmittelbar nach Anlage 420 Sekunden Restzeit. |
| „Verlängere ihn um zwei Minuten.“ | Die Fälligkeit desselben Baguette-Timers verschob sich um 120 Sekunden. |
| „Mach den Timer aus, FRIDAY.“ | Der Baguette-Timer wurde beendet. Der Reis-Timer war anschließend weiter aktiv. |

Weitere einzelne Parsertests ergeben für „eine halbe Stunde“ 1.800 Sekunden, „anderthalb Stunden“ 5.400, „zwei Stunden und dreißig Minuten“ 9.000, „1,5 Minuten“ 90 und „twenty-one minutes and forty seconds“ 1.300. Geprüfte Ablehnungen umfassen „−5 Minuten“, „minus fünf Minuten“, „drei Minuten oder vier Stunden“, 367 Tage und einen angehängten zweiten Auftrag. Der Baguette-Dialog hat keine Modellanfrage ausgelöst.

## Sprache, Zustellung und Kontext

| Bereich | Was der Test ausführt |
| --- | --- |
| Folgegespräch | Eine freigegebene CO₂-Abfrage am gebundenen Satelliten liefert den Sensorwert und setzt bei aktivierter Option `continue_conversation`. Ein rechtzeitiges „Und in ppm?“ liest den Wert erneut. Nach Ablauf der Agentenfrist wird das alte Ziel verworfen. Zehn Dialogwechsel, 120 Sekunden und „Das war alles“ begrenzen die Fortsetzung. |
| Zwei Räume | Zwei verschiedene Geräte- und Registry-Identitäten in HA. Ein neuer gemeinsamer Timer aus der Küche lässt sich bei Gruppenfreigabe im Bad abfragen und per Raumbezeichnung beenden. Ohne Gruppenfreigabe entfällt der Zugriff. Der Versandtest sieht den ursprünglichen Küchensatelliten als Ziel. |
| Eigentümer auf zwei Geräten | Ein eindeutiger Sensorbezug oder ein allgemeines Wissenspaar folgt dem authentifizierten Eigentümer auf einen zweiten persönlichen Kanal. Ein Gast erhält das Paar nicht. Konkurrenz mehrerer Dialoge und Entzug des Leserechts wurden geprüft. |
| Zustellentscheidung | Wahrscheinliche Anwesenheit mit Wachstatus oder eine frische, HA-seitig gebundene lokale Interaktion kann die generische Timeransage erlauben. Tests mit Abwesenheit, Widerspruch, Schlaf, veraltetem Hinweis, belegtem Ausgang und unklarem Versand prüfen Ersatzweg bzw. Beleg. Persönliche Erinnerungen erfordern für die Ansage bestätigte Anwesenheit, Wachzustand und eigene Freigabe. |
| Leise normale Antworten | Im echten HA-Optionsdialog wurde eine Wyoming-TTS-Entität als Quelle ausgewählt. Die registrierte FRIDAY-TTS-Entität verarbeitet den Text „Im Flur sind es 21 Grad.“ mit einem simulierten Piper-Signal. Bei 10 % wurden die PCM-Werte −16.000 und 24.000 zu −1.600 und 2.400. Wach-, Ruhe- und unbekannter Zustand, getrennte Cache-Schlüssel, zwei gestreamte Sprachblöcke und Quellenentzug wurden geprüft. Das ist eine digitale Pegelmessung. |
| Modellstart | Beim simulierten Ausfall erhielt genau das gebundene HA-Skript einen Startauftrag im Eigentümerkontext. Die Rückkehr des Servers verursachte eine einzige Generierung. Eine verzögerte Statusmeldung und die Endantwort erschienen einmal im nativen HA-Chatstream. Die Statusmeldung gelangte nicht als Wissensinhalt in den nächsten Modellprompt. Abkühlzeit, Geräteersatz und die Bindung an die konfigurierte Modelladresse wurden geprüft. |

Die zentrale FRIDAY-Timerverwaltung führt pro Timer einen persistenten Countdown. Native Firmware-Timer bleiben separat. Die neue Raumgruppe gibt ausschließlich eigens für diese Gruppe angelegte Timer frei. Ein Satellit bestätigt Geräteherkunft und Gastprofil. Für den privaten Kanalwechsel ist die tatsächliche Identität des Eigentümers erforderlich.

## Wetter

| Tatsächliche Eingabe oder Bedingung | Beobachtetes Ergebnis |
| --- | --- |
| „Wie ist das Wetter?“ | 17 °C aus dem aktuellen Zustand der einzigen freigegebenen Heimatquelle. Kein Forecast-Aufruf. |
| „Wie wird heute das Wetter?“ | Tagesprognose für das lokale Datum mit 12 °C Höchstwert. |
| „Wie wird das Wetter morgen?“ | Tagesprognose für den Folgetag mit 3 °C Tiefstwert. |
| „Regnet es heute Abend?“ | Stundenwerte von 18 bis 24 Uhr in der HA-Zeitzone, einschließlich Regen und bis zu 85 % Niederschlagswahrscheinlichkeit. Die 28 °C vom Vormittag und die 95 % nach Mitternacht flossen nicht ein. |
| „Wie ist das Wetter an meinem aktuellen Standort?“ | Ein frischer, freigegebener GPS-Tracker in der eingerichteten Zone Bonn wählte deren Wetterquelle mit 3 °C. Bei veraltetem Standortbericht nannte die Antwort ausdrücklich das Zuhause mit 11 °C. |
| Frische unbekannte Zone, dann „Bonn“ | FRIDAY fragte nach dem Ort. Der Ortsname im selben Dialog genügte zur Auswahl der eingerichteten Quelle. Ein explizites „zu Hause“ hatte Vorrang vor dem Tracker. Nach Entzug des Leserechts wurde der Ortswert nicht mehr ausgegeben. |

Ein eigener Test verwendet eine Quelle mit ausschließlich Tag-/Nachtabschnitten. Daraus kann FRIDAY eine Nachtprognose lesen. Für die engere Frage nach dem Abend meldet es die fehlende passende Prognose.

## Ressourcen und Laufzeit

Bei aktivierter Ressourcenprüfung stößt ein lokaler Auftrag bei Bedarf eine Hintergrundmessung an. Der Test mit 200 MiB verfügbarer RAM-Reserve hielt den lokalen Auftrag funktionsfähig, reduzierte den optionalen Diagnosepuffer und pausierte neue Modellarbeit.

### Lokale Antworten bei 1.000 Freigaben

Auf Core 2026.12.1 wurden pro Vorgang 25 HA-Textdialoge nach dem Aufwärmen gemessen. Die CO₂-Frage lieferte den Testwert **891 ppm**. Ihre p95-Antwortzeit betrug **1,644 ms**. Der Raumtemperaturvergleich lag bei 1,292 ms, das Schalten mit Testgeräterückmeldung bei 1,634 ms und die Lichtzustandsabfrage bei 4,700 ms. Alle vier Fälle kamen ohne Modellanfrage aus. Die Zeit vom Ende der gesprochenen Frage bis zum ersten hörbaren Wort mit Voice PE, Parakeet und Piper ist am Gerät zu messen.

### Frühere Überschreitung auf Core 2026.11.0

Im vorigen Paket stieg der p95 einer anderen HA-Automation einmal von 2,131 auf 57,994 ms. Die **55,863 ms zusätzliche Verzögerung** überstiegen den vereinbarten Grenzwert von 50 ms. Dem damaligen Lauf fehlt eine Aufzeichnung der einzelnen Aufrufe. Fünf Wiederholungen mit dem vorigen Programm und dessen damaligem Test ergaben zusätzlich 0,021 bis 1,254 ms. Sechs zeitlich aufgeschlüsselte Vergleiche mit demselben Programm ergaben 0,189 bis 5,000 ms. Ihre Kontrollmessungen mit durchgehend entladenem FRIDAY reichten von −0,492 bis 3,049 ms.

In einem dieser Diagnoseläufe kam ein einzelnes Testereignis 46,232 ms nach seinem Solltermin. Die Automation reagierte weitere 3,915 ms später. Zwei überlappende Aufrufe für Licht- und Modellanfragen liefen 26,441 und 10,714 ms im Eventloop. Während dieser Verzögerung wurde keine Garbage Collection gemessen. Die Ursache des historischen p95 von 55,863 ms bleibt offen.

### Reproduzierbare Blockade bei 8.000 Freigaben

Der große Vergleich verwendet 7.999 Schalter und eine eingeschaltete Leselampe im Flur. Alle 8.000 Ziele haben eine Lesefreigabe. Bei „Ist das Licht im Flur an?“ belegte das vorige Paket auf Core 2026.11.0 den Eventloop in acht Durchgängen durchgehend **99,371 bis 110,946 ms**. Bei einer Wissensfrage mit sofortiger Modell-Testantwort waren es **65,055 bis 74,161 ms**. Beide Anfragen liefen über die öffentliche Conversation-API von HA.

Die Suche prüft Namen, Räume und mögliche Quellen in Gruppen von 64 Einträgen und gibt dazwischen den Eventloop frei. Raumbegriffe werden innerhalb der Anfrage wiederverwendet. Drei Tests ändern während der Suche einen Registryeintrag, entziehen die Freigabe oder simulieren eine noch laufende Rechteänderung. In allen drei Fällen blieb der Lampendienst unberührt. Für Ortszeiten verwendet die Integration die von HA geladene Zeitzone. Ein Test wechselt sie zwischen Berlin und Los Angeles und prüft die örtliche Fälligkeit.

Die Tabelle zeigt für die gelieferte Fassung je Anfrage die **längste Unterbrechung in acht Durchgängen nach dem Aufwärmen**. Der erste Wert ist die verstrichene Zeit, der zweite die CPU-Zeit des Eventloop-Threads. Der Test prüft die fachlich richtige Antwort, die Anzahl der Modellaufrufe und das 50-ms-Limit für den p95 der CPU-Unterbrechungen. Die Gesamtdauer der Anfrage wird separat ausgegeben.

| HA Core | Licht im Flur, Zeit / Thread-CPU in ms | Wissensfrage, Zeit / Thread-CPU in ms |
| --- | ---: | ---: |
| 2026.11.0 | 17,159 / 16,902 | 8,561 / 8,564 |
| 2026.12.1 | 9,339 / 9,340 | 10,575 / 10,577 |
| 2026.12.0b7 | 9,867 / 9,869 | 12,941 / 12,943 |

### Zusätzlicher Befund bei Statusänderungen

In einer Zwischenfassung mit optimierter Suche, aber noch gemeinsamer Benachrichtigung aller FRIDAY-Entitäten, lag ein instrumentierter Vergleich auf 2026.12.1 bei **99,137 ms zusätzlicher Automationsverzögerung**. Ein Aufruf des Test-Ereigniserzeugers lief 150,642 ms am Stück. Das am stärksten verspätete Ereignis wurde 146,696 ms nach seinem Solltermin ausgelöst. Die HA-Automation reagierte darauf nach weiteren 0,863 ms. Eine Garbage Collection überlappte diese fünf verspäteten Aktionen nicht.

Acht weitere Messpaare auf diesem Core zeichneten die beteiligten Funktionen auf. Sie enthielten eine erneute Automationsüberschreitung von **68,992 ms**. Ein synchroner Aufruf zur erneuten Berechtigungsprüfung derselben Profilquelle dauerte 59,975 ms. Weitere Zeit entfiel auf HA-Zustandsmeldungen für fachlich unveränderte Entitäten. Auch in einer Phase mit entladenem FRIDAY wurde ein einzelner langer HA-Callback gemessen (68,990 ms). Die gemessenen Aufrufe zeigen, wo in diesen Läufen Zeit verging. Die Einzelzeiten lassen sich nicht auf den früheren unaufgezeichneten Lauf übertragen.

Die gelieferte Fassung verwendet innerhalb desselben synchronen Zustandsereignisses die eben geprüfte Quelle erneut. Bei jeder neuen Beobachtung erfolgt eine frische Rechteprüfung. Ein geänderter Ruhe- oder Modellstatus aktualisiert die betroffenen HA-Entitäten. Freigabeänderungen und geänderte Registryeinträge aktualisieren die Steuerfähigkeit des Assist-Agenten. Ein Vergleich mit 120 identischen Ruhewechseln auf Core 2026.12.1 ergab folgende Aufrufzahlen.

| Bei 120 Wechseln | Vorheriges ZIP | Gelieferte Fassung |
| --- | ---: | ---: |
| Frische Prüfung der beobachteten Quelle | 240 | 120 |
| Erneute Zustandsmeldung des unveränderten Assist-Agenten | 120 | 0 |
| Fachlich korrekte Ruhewechsel | 120 | 120 |

### Automationsmessung der gelieferten Fassung

Pro Vergleich lief dieselbe HA-Instanz ohne, mit, mit und ohne FRIDAY. Je Modus wurden 240 periodische Zeitsignale, 240 Zustandsereignisse und 48 Aktionen einer echten HA-Automation erfasst. Parallel liefen pro Phase zwanzig Lichtabfragen und sechs verzögerte Modellantworten. Auf jedem Core waren zwei normale und zwei instrumentierte Vergleiche vorgesehen. Eine Negativkontrolle pro instrumentiertem Vergleich verwendete vier durchgehend entladene Phasen.

| HA Core | Normal 1 | Normal 2 | Callbackmessung | Detailmessung | Kontrolle 1 | Kontrolle 2 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 2026.11.0 | 9,343 | −4,254 | −2,870 | 1,515 | 6,413 | −0,467 |
| 2026.12.1 | 1,790 | 1,118 | −0,904 | 0,405 | 0,044 | −7,767 |
| 2026.12.0b7 | −8,125 | −2,647 | 0,849 | 0,641 | −0,131 | −0,716 |

Alle Tabellenwerte sind zusätzliche p95-Millisekunden für die Automationsaktion. Bei negativen Werten war der Baseline-p95 höher. Der größte zusätzliche p95 in den zwölf FRIDAY-Vergleichen betrug für Automationsaktionen **9,343 ms**, für Zeitsignale 10,146 ms und für Zustandslistener 9,807 ms. Alle drei Messgrößen lagen in jedem der zwölf Vergleiche unter 50 ms. Alle erwarteten Ereignisse wurden gezählt.

In den instrumentierten Phasen dieser Abschlussserie dauerte auch keine einzelne gemessene Automationsaktion vom Solltermin bis zum Dienstaufruf länger als 50 ms. Für die Freigabe auf dem Referenz-Pi fehlen die Messungen unter der tatsächlichen Last der Wohnung.

## Reloads und Ausfälle im HA-Test

Auf jeder Core-Version lädt ein Test dieselbe Integration zehnmal neu und prüft nach jedem Reload, dass die alte Laufzeitumgebung geschlossen ist und ihre Tasks und Listener freigegeben sind. Weitere Tests decken unterbrochenen Plattformabbau, Abbruch während der Autorisierung, einen ausgefallenen Modellserver mit Wiederkehr und unbestätigte Zustellung ab. Für die mehrtägige Beobachtung auf dem Zielgerät enthält das Prüfprotokoll den 72-Stunden-Messbefehl.

## Offene Praxisabnahme

- **Home Assistant Voice PE, Parakeet und Piper.** Reale Aufnahme, wiederholte Wake Words, Ende des Mikrofonfensters, Unterbrechung einer laufenden Ausgabe, tatsächlicher Schallpegel und Raumwechsel mit zwei physischen Satelliten. Die Stimmen- und Modellauswahl sowie der Start einer vollständig beendeten OlliteRT-App müssen auf dem konkreten Tablet funktionieren.
- **Raspberry Pi mit 8 GB.** Zusatz-RAM unter 30/60/100 MB bei Leerlauf, Normal- und Spitzenlast, Idle-CPU unter 0,5 % eines Kerns, weniger als eine Sekunde zusätzliche HA-Startzeit sowie ein 72-Stunden-Vergleich mit Neustart und Ausfall. Am Zielgerät liegen keine Messreihen vor.
- **GitHub.** Tatsächlicher Workflow-Lauf, Secret-Scan der Repositoryhistorie, Dependency Review im Pull Request und Prüfung des öffentlich erreichbaren Repositorys durch den Katalog erfolgen nach dem Upload. Die Lizenzentscheidung für den eigenen Code ist abgeschlossen. Es gilt PolyForm Noncommercial 1.0.0.

Die Software ist für einen kontrollierten Praxistest vorbereitet. Verfahren und Messbefehle für die noch offenen Punkte stehen im [Prüfprotokoll](PRUEFUNG.md).
