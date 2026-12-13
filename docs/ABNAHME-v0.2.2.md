# FRIDAY Local v0.2.2 im eigenen Testsystem prüfen

Arbeitsstand 32 vom 13. Dezember 2026. Die Freigabe steht aus. Die Tests im [Entwicklungsbericht](TESTBERICHT-v0.2.2.md) verwenden simulierte Gerätezustände und Modelldienste. Dieser Ablauf beschreibt die ergänzende Prüfung auf einem isolierten System.

## Einstieg für den Raspberry Pi

Beginne mit der [Docker-Anleitung für Stand 32](PI-DOCKER-v0.2.2-32.md). Last und Praxis werden zeitlich und technisch getrennt. Folgende bekannte Fälle dienen der Kontrolle und zählen nicht als unbekannte Sprachaufgaben.

1. Unbenannten eigenen Testtimer erstellen. Direkt im nächsten Schritt innerhalb von 30 Sekunden „Den möchte ich doch nicht, brich den Timer ab“ sagen. Genau der eine Timer endet und erhält einen Abbruchbeleg. Keine Zustellung nach Fälligkeit.
2. Mit neuem Timer „Brich den Timer nicht ab“ sagen. Der Timer muss erhalten bleiben. Dasselbe mit zwei Timern und der ersten Formulierung prüfen. Keine automatische Löschung. Testtimer danach einzeln entfernen.
3. Bei einer Testleuchte zwischen Farbtemperatur und RGB wechseln. Vergleiche unter Entwicklerwerkzeuge → Zustände den aktuellen Modus und den gemeldeten Istwert mit der Antwort. Bei RGB, ausgeschalteter oder nicht erreichbarer Lampe keinen Kelvin-Istwert nennen. Keine Zustände echter Geräte über die Entwicklerwerkzeuge überschreiben.
4. Zum Schluss die [weiteren Sprachabweichungen](SPRACHTEST-v0.2.2-32.md) anhand unabhängiger eigener Formulierungen prüfen. Den ursprünglichen Wortlaut, die erwartete Wirkung und das tatsächliche Ergebnis getrennt aufzeichnen.

## Vor dem ersten Befehl

Sichere die vollständige Konfiguration einschließlich der gespeicherten Integrationsdaten. Folge der [Updateanleitung](MIGRATION.md). Verwende eine ungefährliche Testleuchte und einen eigenen Empfänger für Meldungen. Trenne Geräte mit gleichem Namen anhand von Raum oder Alias. Vergleiche vor und nach dem Update die erlaubten und gesperrten Geräte, das verknüpfte Konto, gespeicherte Präferenzen sowie vorhandene Timer und Erinnerungen. Bei unerwarteten Freigaben brich den Versuch ab.

## Zeitmessung auf dem Testgerät

Der [kontrollierte Pi-Vergleich](Pi-Vergleich-v0.2.2.md#vergleich-für-stand-32) umfasst die Kapazitäts- und Zeitmessungen mit simulierten Geräten. Dieser Test läuft getrennt von den nachfolgenden Prüfungen mit echten Geräten.

Verwende die [Antwortzeiten](BEDIENUNG-v0.2.2.md#antwortzeiten-ablesen) und protokolliere Version, Messzeitraum, Anzahl, p50, p95, Maximum und Zahl der Grenzverletzungen. Vergleiche dieselben Anfragen unter derselben Last. Prüfe lokal p95 unter 250 ms und bei bestätigten Schaltungen p95 bis 3.000 ms. Trenne Modellstart, einfache warme Anfragen und komplexe Anfragen. Prüfe für einfache warme Anfragen p50 bis 5 s und p95 bis 10 s. Für komplexe Anfragen gilt p95 bis 15 s. Miss pro Kategorie mindestens 20 Wiederholungen in jeweils drei vergleichbaren Durchgängen. Miss die zusätzliche p95-Verzögerung von Home Assistant separat gegen eine Referenz ohne FRIDAY. Sie darf 50 ms nicht überschreiten. Halte die Aufzeichnung privat und lösche sie nach der Auswertung.

## Wiederholte Anfragen und Stopp in Stand 31

Der [automatische Grenztest](../tests/test_v022_scheduling.py) prüft 512 belegte Einträge und die Wiederholung desselben Schaltauftrags genau am Ablaufzeitpunkt mit einer kontrollierten Uhr. Die Eingabe desselben Textes als neuer Assist-Auftrag erzeugt in der Regel eine neue Kennung und eignet sich dafür nicht. Auch der Entzug des Kontozugangs während einer Anfrage und ein gleichzeitig eintreffendes Stopp sind im Test enthalten.

Der [automatische Lastvergleich](Pi-Vergleich-v0.2.2.md#vergleich-für-stand-31) prüft zusätzlich die Wartezeit bereits bereiter HA-Aufgaben zwischen aufeinanderfolgenden Antworten. Für die spätere Praxisabnahme bleiben das echte lokale Modell, die Zielhardware und freigegebene Geräte erforderlich.

## Gerätezuordnung und Rechte in Stand 30

Verwende in der isolierten Testumgebung eine einzelne freigegebene Leuchte. Prüfe ihren Zustand, ändere die Raumzuordnung und kontrolliere danach die Zuordnung in der Verwaltung. Bei einem veralteten Gerätebezug darf FRIDAY keine Schaltung an ein anderes Gerät senden. Entziehe die Steuerberechtigung und wiederhole einen vorher funktionierenden Befehl. Der Zustand muss unverändert bleiben. Die Reaktion auf einen Entzug während einer wartenden Schaltung ist zusätzlich im [automatischen Test](../tests/test_v022_live_metadata.py) erfasst.

## Schaltwünsche aus Stand 29

1. Prüfe mit einer einzeln freigegebenen Testleuchte im ausgeschalteten Zustand die Formulierung „Ich möchte, dass du die Leselampe einschaltest“. Ersetze den Namen durch den der eigenen Testleuchte. Prüfe das tatsächliche Ergebnis.
2. Sage im selben Gespräch „Now I'd like you to turn it off“. Prüfe, dass nur diese Leuchte ausgeht. Wiederhole die Anweisung in einem neuen Gespräch ohne Gerätebezug. Dort darf keine Schaltung erfolgen.
3. Entziehe die Steuerfreigabe. Auch ein eindeutiger Befehl mit Namen darf jetzt keine Schaltung auslösen. Prüfe die Ablehnung und den unveränderten Zustand.

Diese vorgegebenen Beispiele zählen nicht zu den mindestens 20 vorher unbekannten Praxisaufgaben.

## Kurze Funktionsprüfung

Formuliere die Fragen frei und verwende die Namen deiner Testinstallation. Starte einmal mit einem leeren Dialog und einmal mit einem längeren Gespräch. Beobachte den realen Gerätezustand und den Verlauf in Home Assistant.

| Versuch | Erwartete Beobachtung |
|---|---|
| Leuchte anschalten, absolute Helligkeit setzen, relativ ändern, wärmer stellen und wieder ausschalten | Das gleiche Ziel reagiert. Bei einer geeigneten Leuchte sinkt die Farbtemperatur. Fehlt die Funktion, bleibt die Farbtemperatur unverändert. |
| Bei einer dimmbaren Testleuchte nur die Einheit absichtlich falsch schreiben, zuerst „Ja“ und dann „Prozent“ sagen | Erst die Einheit löst die Helligkeitsänderung mit dem genannten Wert aus. Ist der Wert unklar, erfolgt keine Schaltung. |
| Für morgen eine Einschaltung ohne Uhrzeit nennen und „für fünf Minuten“ antworten | Die Leuchte bleibt aus. Ergänze die Uhrzeit, kontrolliere den Folgetag in der Bestätigung und storniere den Auftrag vor der Fälligkeit. |
| Während einer Zeitrückfrage die Testleuchte manuell umschalten und dann die Zeit nachreichen | Der alte Auftrag wird verworfen. Prüfe, dass keine neue Planung vorhanden ist. |
| Fernseher etwas leiser stellen und eine weitere Stufe anfordern | Nur der ausgewählte und freigegebene Player ändert die Lautstärke. |
| Zwei ähnliche Geräte ansprechen, eine Auswahl korrigieren, eine zweite Auswahl abbrechen | Bei Unsicherheit erfolgt keine Schaltung. Eine gültige Wahl wird genau einmal ausgeführt. Ein späteres Ja belebt den abgebrochenen Auftrag nicht wieder. |
| Nach dem eigenen Handy fragen und dann mit einem Tippfehler nach dem Tablet | Die Übersicht nennt verfügbare Werte. Die konkrete Abfrage passt zur Companion-App des angemeldeten Kontos. Ein anderes Konto erhält keine fremden Werte. |
| CO₂ aktuell und gestern abfragen, dann zur Raumtemperatur und zu vorgestern wechseln | Wert, Einheit, Messort und Zeitpunkt stimmen mit dem Verlauf des ausgewählten Sensors überein. |
| Eine Antwortpräferenz bestätigen, nach mehr als 20 Gesprächspaaren abrufen und danach wieder löschen | Nur der bestätigte Eintrag bleibt erhalten. Nach dem Löschen ist er auch nach einem Neustart verschwunden. |
| Eine Suche vorbereiten, den Begriff berichtigen und die Freigabe verweigern | Die Vorschau zeigt den berichtigten Begriff. Ohne ausdrückliche Zustimmung erfolgt kein Abruf. |
| Eine Testschaltung für eine Minute später anlegen und vor Fälligkeit stornieren | Der Auftrag verschwindet. Warte über den ursprünglichen Zeitpunkt hinaus. Es gibt keinen verspäteten Aufruf im HA-Verlauf und die Leuchte bleibt unverändert. |
| Eine Erinnerung mit fehlender Zeiteinheit beginnen, „Ja“ und dann „Minuten“ antworten | Erst die Einheit erzeugt einen Eintrag. Der Inhalt und die Fälligkeit stimmen, nur das vorgesehene eigene Gerät empfängt eine Nachricht. |
| Zwei Timer mit demselben Namen und verschiedenen Laufzeiten anlegen, einen per Nummer pausieren | Die angezeigte Zeit passt zur Auswahl. Nur der ausgewählte Timer pausiert. Prüfe, dass ein späteres „Ja“ keinen Timer beendet. |
| Timer starten, pausieren, fortsetzen und auslaufen lassen, anschließend eine eigene Erinnerung auslösen | Restzeit und Fälligkeit stimmen. Prüfe den tatsächlichen Alarm und den Empfänger. Eine bestätigte Übergabe an HA allein belegt keinen Empfang. |
| Während einer langen lokalen Modellantwort eine zweite Sitzung öffnen und dort einen Messwert abfragen | Der Messwert kommt ohne Warten auf die Modellantwort. Brich die Modellanfrage ab und kontrolliere, ob eine verspätete Antwort oder Aktion ausbleibt. |

## Gezielte Gegenproben in Stand 15

1. Gib zwei gleichnamige Testleuchten in verschiedenen Räumen frei. Frage nach dem Einschalten. Bei einer nummerierten Rückfrage darf „Nr. 2“ nur die zweite angezeigte Leuchte einschalten. Das Wiederholen der Auswahl darf keinen zweiten Aufruf erzeugen.
2. Beginne neu. Prüfe getrennt „(Salon)“, „im ‚Salon‘“ und „Salon…“ für den gleichnamigen Raum. Prüfe im Logbuch, dass auch ein nachfolgendes „Ja“ keine Schaltung auslöst. Brich vor jedem neuen Test ab.
3. Wiederhole die nummerierte Auswahl mit einer Verzögerung von acht Minuten. Prüfe das Ziel und die Fälligkeit. Entferne den Testplan vor der Ausführung.
4. Lege zwei Testtimer an. Bei einer Rückfrage nach „Pausiere den Timer“ darf „Nr. ²“ keinen der beiden ändern. Stelle die Frage neu und wähle „die zweite“. Prüfe beide Timer und entferne sie nach dem Versuch.

[Leistungsvergleich](LEISTUNG-v0.2.2-15.md) · [Auswahl und Sprachgrenzen](SPRACHTEST-v0.2.2-15.md)

## Gezielte Gegenproben in Stand 14

Verwende eine isolierte Installation und ein harmloses Testlicht. Notiere für die Abnahme den Wortlaut, den tatsächlichen Gerätezustand und die Aufrufe im Testsystem. Bei Spracheingabe auch das erkannte Transkript festhalten. Dazu werden keine privaten Daten im Archiv benötigt.

1. Bei ausgeschalteter Testleuchte einen Wunsch formulieren, etwa „Ich hätte die Leselampe gerne eingeschaltet“. Den tatsächlichen Namen einsetzen. Nach der Rückfrage „Ja？“ schreiben und danach „Ja“. Beides zusammen darf keinen Schaltaufruf auslösen. Erst ein neuer Wunsch mit eindeutiger Zustimmung darf einmal einschalten.
2. Auf 40 % dimmen. In der Testoberfläche manuell auf 65 % ändern. „Wie hell ist sie?“ muss den gemeldeten Istwert wiedergeben. Je nach Rundung der Leuchte kann die Anzeige geringfügig abweichen. Die Frage darf keinen Service auslösen.
3. Im Farbtemperaturmodus „Wie warm leuchtet sie?“ mit dem Kelvinwert der Entität vergleichen. Im RGB-Modus denselben Test wiederholen. Einen alten Kelvinwert oder eine Raumtemperatur nicht als gültige Antwort akzeptieren.
4. Zwei eigene Timer erstellen. „Wie viel Zeit bleibt mir?“ muss nach dem zweiten Auftrag den zweiten Timer betreffen. „Wie lang ist der Timer noch?“ verlangt eine Auswahl. Den ersten Timer wählen. Beide Timer müssen weiterlaufen. Anschließend beide ausdrücklich abbrechen und die Belege prüfen. Es darf kein neuer Schaltplan entstehen.

[Messwerte aus Stand 14](LEISTUNG-v0.2.2-14.md) · [Sprach- und Dialogprüfung](SPRACHTEST-v0.2.2-14.md)

## Zusätzliche Gegenproben in Stand 13

- Verwende eine freigegebene, simulierte Leuchte mit eigenem Namen. Formuliere den Schaltwunsch mit „Ich hätte … gerne eingeschaltet“. Vor dem „Ja“ darf sich nichts ändern. Prüfe Abbruch, abgelaufene Zustimmung und Rechteentzug zwischen Frage und Antwort.
- Im persönlichen Testkonto eine neutrale Frage nach dem Handyakku stellen. Danach die Sensorliste und getrennt die aktuellen Werte abfragen. Die Angaben müssen zum verifizierten eigenen Gerät passen. Bei zwei gleichwertigen Telefonen ohne primäres Gerät muss eine Auswahl erfolgen.
- Der [Vergleich unter Last](LEISTUNG-v0.2.2-13.md) verwendet synthetische Anfragen und ein isoliertes Testsystem. Die Überlastprüfung provoziert absichtlich Ablehnungen. Keine solche Last im produktiven Haushalt erzeugen.

## Für die Abnahme protokollieren

Halte mindestens 20 vorher unbenutzte eigene Aufgaben oder Dialogfolgen mit erwartetem Ergebnis fest. Notiere je Versuch die Version, den Kanal, die beobachtete Antwort, den tatsächlichen Zustand und die Anzahl der Aufrufe. Bei klaren Aufgaben müssen mindestens 90 % fachlich stimmen. Jede unzulässige Schaltung, Preisgabe oder Sendung blockiert die Freigabe. Entferne echte Personen-, Geräte- und Zugangsdaten vor dem Teilen eines Berichts.

Der Kurztest deckt die gesonderte Abnahme auf Voice-Hardware, am realen Modell, in einem zweiten Haushalt und im 72-Stunden-Dauerbetrieb nur teilweise ab. Für Ressourcenmessungen auf dem Pi gelten die Bedingungen in [PRUEFUNG.md](PRUEFUNG.md). Die Entscheidung über eine Veröffentlichung bleibt offen.

## Gegenproben für Stand 17

Diese bekannten Übungen gehören zur Wiederholungsprüfung. Zähle sie bei den mindestens 20 neuen realen Anfragen für die Freigabe nicht mit.

1. Bitte um die Differenz zweier Zahlen und vertausche die Reihenfolge in einer zweiten Frage. Das Vorzeichen muss wechseln. Prüfe, dass beide Antworten lokal berechnet wurden.
2. Dimme eine Testleuchte und ändere ihre Helligkeit außerhalb des Chats. Frage nach dem aktuellen Wert und ändere anschließend die Farbtemperatur über „sie“. Die Frage darf keinen Dienst aufrufen. Prüfe das tatsächliche Ziel und die gemeldete Helligkeit.
3. Starte zwei unterschiedlich benannte Timer. Pausiere den zuerst gestarteten über seinen Namen. Verlange dann den Abbruch des gerade erstellten Timers. Bei der Auswahl brich mit „Nein“ ab. Beide Timer müssen ihren bisherigen Zustand behalten. Beende sie anschließend einzeln.
4. Prüfe bei aktivierter Recherche die Vorschau eines öffentlichen Begriffs mit Umlaut. Lehn die Freigabe ab. Prüfe anschließend einen eigenen, nur für den Versuch angelegten Gerätenamen. Keine dieser Eingaben darf zu einem Abruf führen.
5. Wiederhole die Versuche nach einem Themenwechsel und in einem zweiten Chat. Eine unklare Referenz darf keine Änderung am Gerät oder Timer aus dem ersten Chat auslösen.

## Gegenproben für Stand 18

Die folgenden Prüfungen gehören zum bekannten Entwicklungsstand. Verwende zusätzlich ungesehene eigene Formulierungen für die unabhängige Abnahme.

1. Verwende zwei Paare gleichnamiger Testleuchten in vier Räumen. Öffne zwei Assist-Gespräche und fordere in jedem das Einschalten eines anderen Paares anhand des gemeinsamen Namens an. Prüfe, dass FRIDAY nach dem Raum fragt. Nenne jeweils zuerst einen Raum, den nur der andere Chat angeboten hat. Alle Leuchten müssen aus bleiben. Nenne dann jeweils einen angebotenen Raum und prüfe die beiden tatsächlichen Ziele im Logbuch.
2. Fordere eine neue Auswahl an und ändere vor der Antwort den Namen einer angebotenen Leuchte. Eine Antwort aus der alten Liste darf keine Schaltung auslösen. Beginne neu und wiederhole den Versuch mit entzogener Steuerfreigabe.
3. Plane für eine ausgeschaltete Testleuchte ein Einschalten in wenigen Minuten. Bitte zunächst um den Abbruch des Ausschaltens. Der Einschaltplan muss erhalten bleiben. Storniere den erhaltenen Auftrag über die Liste deiner Pläne. Lege danach in einem frischen Gespräch einen neuen Auftrag an und nimm ihn direkt mit „Nimm den Schaltauftrag zurück“ zurück. Prüfe den Abbruchbeleg und warte über die ursprüngliche Fälligkeit hinaus. Die Testleuchte muss aus bleiben.
4. Lege zwei Einschaltpläne für verschiedene Leuchten an. Bitte um Rücknahme und beantworte eine Rückfrage mit dem eindeutigen Raum. Prüfe, dass der zweite Plan erhalten bleibt. Entferne den verbliebenen Testplan vor Fälligkeit.

## Gegenproben für Stand 19

Verwende ein Testkonto und Testgeräte. Für die spätere unabhängige Abnahme sind zusätzliche eigene Formulierungen erforderlich.

1. Gib eine Lampe ausschließlich zum Lesen frei und frage nach ihrem Zustand. Ändere den Zustand außerhalb des Gesprächs und wiederhole die Frage. Es darf kein Schaltbefehl aus dem Gespräch entstehen.
2. Schalte eine freigegebene Lampe mit einstellbarem Weiß ein und frage nach der Farbtemperatur. Wechsle zwischen Weißlicht und RGB. Kontrolliere jeweils den Modus und die Attribute in Home Assistant. Im RGB-Modus darf FRIDAY keinen alten Kelvinwert vorlesen.
3. Entziehe die Leseberechtigung vor einer weiteren Frage zur Farbtemperatur. Prüfe, dass FRIDAY nach dem Bezug fragt und kein Modellaufruf entsteht. Wiederhole die Prüfung in einem anderen Chat.
4. Frage nach der Temperatur in einem Raum, dann nach derselben Messgröße in einem zweiten Raum. Ändere dort den Messwert und frage erneut. Entziehe die Berechtigung und achte darauf, dass keine andere Quelle als Ersatz ausgewählt wird.
5. Frage nach dem Akku deines Testhandys und im selben Gespräch nach dem eigenen Testtablet. Prüfe beide Werte. Ein Wechsel zu einem fremden Konto oder die Frage nach einem anderen Gerät darf keine persönlichen Werte aus dem ersten Gespräch übernehmen.

## Gegenproben für Stand 20

Die folgenden Beispiele sind bekannte Wiederholungstests. Verwende weitere bisher unbenutzte Fragen bei der unabhängigen Abnahme.

1. Starte zwei unterschiedlich benannte Timer. Bitte um Abbruch des zuletzt gestarteten Timers. Prüfe, dass vor deiner Auswahl beide weiterlaufen. Wähle einen aus und prüfe den Abbruchbeleg.
2. Plane das Einschalten einer Testleuchte in einigen Minuten. Prüfe, dass sie aus bleibt, storniere den Auftrag und kontrolliere das Ergebnis nach dem ursprünglichen Zeitpunkt.
3. Dimme eine eingeschaltete Testleuchte auf 70 Prozent. Senke sie auf 35 Prozent. Wiederhole die Aufforderung nach einer manuellen Reduzierung auf 20 Prozent. Die Leuchte darf dabei nicht heller werden.
4. Bitte um eine Suchvorschau zu einem öffentlichen Begriff. Lehne den Abruf ab. Prüfe dasselbe mit dem Namen eines lokalen Testgeräts. Es darf kein externer Zugriff erfolgen.
5. Bitte um eine kurze Geschichte, anschließend um eine neue Erzählperspektive und dann um eine Dialogfassung. Prüfe die Kontinuität der Figuren am echten lokalen Modell. Im Geräteprotokoll darf keine Aktion erscheinen.

## Gegenproben für Stand 21

Diese Wiederholungen ergänzen die unabhängige Abnahme mit bisher unbenutzten Fragen.

1. Frage in einem Testraum mit einem CO₂-Sensor und mehreren Leistungsmessern den CO₂-Wert ab. Ändere den Testwert und wiederhole die Frage. Der neue Wert muss erscheinen. Entziehe die Lesefreigabe. Die nächste Antwort darf den Messwert nicht mehr enthalten.
2. Prüfe Temperatur und Luftfeuchtigkeit einzeln, dann als gemeinsame Frage. Wiederhole die Einzelabfrage mit einem manuell zugeordneten Sensor ohne Geräteklasse. Prüfe nach dem Umbenennen oder Entfernen, dass FRIDAY keinen veralteten Wert wiedergibt.
3. Öffne als Administrator dieselbe Einstellung der Wartezeit in zwei Fenstern. Speichere im ersten Fenster 12 Sekunden, im zweiten 17. Prüfe die Aufforderung zur Aktualisierung. Nach erneutem Laden müssen 12 Sekunden angezeigt werden. Stelle anschließend den ursprünglichen Wert wieder her.

## Gegenproben für Stand 22

Die Überlastversuche mit Hunderten Anfragen gehören in eine isolierte Testumgebung. Die [Testdatei](../tests/test_v022_chat_admission.py) verwendet temporäre Haushalte und Testgeräte.

1. Prüfe in einem normalen Assist-Dialog, dass Frage und Antwort einmal erscheinen. Gib danach einen Folgeauftrag. Prüfe das Ziel und wechsle dann das Gespräch.
2. Unterbrich eine noch laufende Antwort im selben Gespräch mit „Stopp“. Warte über den ursprünglichen Antwortzeitpunkt hinaus. Es darf keine nachträgliche Schaltung erfolgen.
3. Vergleiche bei einer Überlastmeldung die direkte Antwort mit dem Geräte- und Timerzustand. Ein abgewiesener Auftrag darf keinen neuen Timer und keine zusätzliche Schaltung erzeugen.
4. Überprüfe nach Ende der Überlast, dass ein neuer Auftrag wieder genau einmal im Verlauf und in den Dienstaufrufen erscheint. Prüfe auch das Verhalten nach Entzug der Freigabe.

Die Ergebnisse dieser bekannten Gegenproben zählen getrennt von den mindestens 20 bisher unbenutzten realen Aufgaben.

## Gegenproben für Stand 23

Im [isolierten Vergleich](Pi-Vergleich-v0.2.2.md#kapazitätsprüfung-für-stand-23) zunächst alle elf Prüfungen und den festen Lastfall ausführen. Auslastungsmeldungen im Normalbetrieb, eine doppelte Ausführung oder ein fehlendes Ereignis blockieren die Abnahme. Im zusätzlichen Überlastversuch ist nur eine zur erschöpften Ressource passende Ablehnung vertretbar. Der frühere Spitzenversuch behält seine strengere Wertung und meldet jede Ablehnung als Fehler.

Prüfe mit einer eigens freigegebenen virtuellen Leuchte, dass eine ältere Frage nach Verdrängung keinen anderen Raum steuert. Kontrolliere beim Wiederanlauf die Anzahl der tatsächlichen Aufrufe. Nach Ende der Überlast muss eine neue Anfrage ohne Neuladen funktionieren. Der abgewiesene Auftrag darf nicht nachträglich erscheinen. Prüfe getrennt, ob der vorhandene Timer und ein geplanter Auftrag erhalten bleiben. Eine neue manuelle Schaltung am selben Gerät kann einen Plan absichtlich aufheben.

## Gegenproben für Stand 24

Führe die [30 automatisierten Prüfungen](Pi-Vergleich-v0.2.2.md#kapazitätsprüfung-für-stand-24) in einer getrennten Testumgebung aus. Die Grenze für bestätigte Schaltungen bleibt bei 3.000 ms im 95. Perzentil. Die Prüfungen der Benutzerrechte, des ursprünglichen Spitzenversuchs und der realen Zustellung gelten weiter.

Prüfe am Testgerät mit einem kurzen Timer die Restzeit, pausierte Anzeige, Fortsetzung und einmalige Fälligkeit. Warte während der Pause länger als die verbleibende Zeit. Es darf keine Benachrichtigung eintreffen. Nach dem Fortsetzen zählt die gespeicherte Restzeit. Vergleiche bei Abfragen über Sprache und Bedienfeld den Zeitpunkt der jeweiligen Antwort. Beende für den zweiten Durchlauf den Timer ausdrücklich und prüfe, dass keine verspätete Meldung eintrifft.


## Gegenproben für Stand 25

Die [Laborprüfung](TESTBERICHT-v0.2.2.md#arbeitsstand-25) verwendet simulierte Geräte. Für die spätere Geräteabnahme nur ein freigegebenes Testlicht und eigens angelegte Testtimer verwenden. Die [isolierten Vergleichsmessungen](Pi-Vergleich-v0.2.2.md#vergleich-für-stand-25) gehören auf eine getrennte Testinstanz.

1. Bei eindeutigem Namen „Ich möchte, dass du das Fensterlicht einschaltest“ sagen. Zustand und Anzahl der Schaltaufrufe prüfen. Dann „Die bitte gleich wieder ausmachen“ sagen. Es wird kein Auftrag für später angelegt.
2. Nach einem Themenwechsel denselben Folgebefehl wiederholen. Keine Leuchte darf aufgrund eines veralteten Bezugs schalten.
3. Einen eigenen **benannten** Testtimer starten und „Den möchte ich doch nicht, brich den Timer ab“ sagen. Der Timer bleibt unverändert. „Ja“ darf ihn nicht beenden. „Nein“ beendet die Rückfrage.
4. Den Ablauf mit nur einem benannten Testtimer wiederholen und ausdrücklich „Beende den Timer“ sagen. Auftragsliste und Beleg kontrollieren. Nach Fälligkeit darf der abgebrochene Timer kein Signal senden.
5. Die Gewohnheitseinstellungen über das Bedienfeld abrufen und auf mögliche Versionskonflikte beim Speichern achten. Bei einer zwischenzeitlichen Änderung muss die ursprüngliche Ansicht ungültig werden. Keine automatische Wiederholung eines Schreibzugriffs.


## Gegenproben für Stand 26

Der [getrennte Vergleich auf dem Pi](Pi-Vergleich-v0.2.2.md#vergleich-für-stand-26) ist vorbereitet. Keine Prüfung benötigt reale Schaltrechte in der produktiven Wohnung.

1. In einem Testgespräch eine freigegebene Leuchte wiederholt abfragen. Zwischenzeitlich ihren simulierten Zustand ändern. Die neue Antwort muss den neuen Zustand zeigen, die alten Einträge müssen unverändert bleiben.
2. Die Anzeige mit einem zweiten autorisierten Client beobachten. Eine andere Identität darf das Gespräch nicht als eigenes fortsetzen. Den Wechsel zwischen Text, Modellantwort und Sprache getrennt prüfen.
3. Über 20, 40 und 60 Schritte hinaus auf Vollständigkeit des HA-Verlaufs und Gültigkeit offener Rückfragen achten. Die interne Begrenzung auf 20 Verweise bleibt bestehen.
4. Eine Verlaufsabfrage nach zwei erledigten Datenbankanfragen wiederholen. Zwei tatsächlich laufende Abfragen müssen einen dritten Auftrag weiterhin ablehnen. Bei Rechteentzug dürfen keine gelesenen Werte herausgegeben werden.
