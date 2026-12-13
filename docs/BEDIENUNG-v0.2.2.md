# FRIDAY Local 0.2.2 im Entwicklungstest

Arbeitsstand 32 vom 13. Dezember 2026. Die Freigabe für den produktiven Einsatz steht aus. Der folgende Ablauf gilt für ein isoliertes Testsystem. [Update und Rückweg](MIGRATION.md) und [Testergebnisse](TESTBERICHT-v0.2.2.md) gehören zu dieser Fassung.

## Persönliche Geräte

Frage „Welche Sensoren hat mein Handy?“ und anschließend „Und die Messwerte?“. Die erste Antwort listet freigegebene Sensoren auf. Erst die zweite fragt aktuelle Werte ab. Nenne nach einem Themenwechsel das Gerät erneut. Bei einer nummerierten Rückfrage kannst du „Nr. 2 bitte“ oder „Nummer zwei“ sagen.

## Befehle und Rückfragen

Nenne Gerät und Einheit eindeutig, etwa „Stelle die Leselampe auf 40 Prozent“. Bei unklarer Einheit, einem Zitat oder einer möglichen Verneinung kann FRIDAY die Ausführung ablehnen. Prüfe bei einem verzögerten Auftrag den Eintrag in der Übersicht. „Storniere den Schaltauftrag“ bezieht sich bei eindeutiger Zuordnung auf deinen eigenen Auftrag. Bei einem Wechsel von „mein Handy“ zu einem fremden Namen reicht der vorherige Gesprächskontext für eine Auskunft nicht aus.

### Eine Leuchte direkt ansprechen

Für dein eigenes, berechtigtes Konto kannst du zum Beispiel „Ich möchte, dass du das Fensterlicht einschaltest“ oder „I need you to turn on the reading lamp“ sagen. Verwende den vollständigen Namen einer einzelnen, freigegebenen Leuchte. Bei identischen Namen oder einer zweiten erkannten Leuchte bleibt die Schaltung auf diesem Weg aus.

„Now I'd like you to turn it off“ kann sich auf die zuletzt im selben Gespräch eindeutig gesteuerte Leuchte beziehen. Nach einem Themenwechsel oder bei fehlendem Bezug nenne den Namen erneut. Eine Anfrage bei ausgeschöpfter Kapazität führt FRIDAY nachträglich nur dann aus, wenn du einen neuen Auftrag erteilst.

### Eine Rückfrage beantworten

Verwende bei einer nummerierten Auswahl normale Ziffern oder das gesprochene Zahlwort. Antworten wie „Nr. ²“, „(Salon)“ und „Salon…“ können abgewiesen werden. Für eine ausdrückliche Frage nach einem Namen nenne das Gerät. Wenn du nichts ausführen möchtest, sage „Abbrechen“.

Antworte im selben Gespräch und mit demselben Konto. Für die folgenden Rückfragen hast du höchstens 30 Sekunden. Ein erneutes Nachfragen verlängert die Zeit nicht. Mit „Abbrechen“ verwirfst du die offene Anweisung.

| Eingabe | Deine Antwort auf die Rückfrage | Was FRIDAY prüft |
|---|---|---|
| „Ich hätte die Leselampe gerne eingeschaltet“ | „Ja“ oder „Nein“ | Nur bei eindeutigem Anzeigenamen. Erst nach „Ja“ prüft FRIDAY Ziel und Steuerrecht erneut und darf einschalten. |
| „Stelle die Leselampe auf 47 Prozetn“ | „Prozent“ oder „47 %“ | Nur bei eindeutiger Zuordnung und erlaubter Helligkeitssteuerung setzt FRIDAY 47 %. Ein bloßes „Ja“ genügt nicht. |
| „Die Leselampe auf 3100 Kelbin stellen“ | „Kelvin“ | FRIDAY prüft den zulässigen Farbtemperaturbereich und die aktuelle Freigabe. |
| „Timer für 15“ | „Minuten“ | Wenn Timer erlaubt sind, startet ein Timer für 15 Minuten. Der Bestätigung entnimmst du, ob eine Zustellung eingerichtet ist. |
| „Erinnere mich in neun an die rote Mappe“ | „Minuten“ oder „neun Minuten“ | Die neun Minuten laufen ab deiner Antwort. Die Bestätigung nennt die Fälligkeit und den vorgesehenen Zustellweg. |
| „Schalte das Fensterlicht ein“ bei zwei nummerierten Treffern | „Nr. 2“, „die zweite“ oder ein eindeutiger Raum wie „Salon“ | Achte auf die Reihenfolge der aktuellen Liste. Sobald FRIDAY ein Ziel eindeutig erkennt, kann es direkt schalten. Bei „in acht Minuten“ legt es einen Plan für das gewählte Ziel an. |
| „Pausiere den Timer“ bei mehreren laufenden Timern | „Nummer 2“ oder ein eindeutiger Name | FRIDAY prüft die Liste erneut. Gleiche Namen unterscheidest du anhand von Zeit und Nummer. |
| „Schalte die Leselampe morgen ein“ | „Um 10 Uhr“ oder „10:00“ | Die Uhrzeit gilt für morgen. Eine Dauer wie „für fünf Minuten“ führt hier zu keiner sofortigen Einschaltung. |
| Zwei freigegebene Leuchten heißen gleich | „Nummer 2“ oder der eindeutige Raum | Die Auswahl gilt für die angezeigte Liste. Fehlt zusätzlich die Zeit, fragt FRIDAY danach. |

Achte bei einer allgemeinen Zeitrückfrage auf „in“ und „für“. „In fünf Minuten“ plant ein späteres Einschalten. „Für fünf Minuten“ bedeutet bei einer passenden Einschaltanweisung, dass das Gerät sofort angeht und nach fünf Minuten wieder ausgeht. Wenn du ausdrücklich „morgen“ gesagt hast, nenne eine Uhrzeit.

Nenne den ganzen Auftrag erneut, wenn du den Wert, das Ziel oder die Aktion ändern möchtest. Auch bei mehreren Zeitspannen, unklaren Vorzeichen oder einer weiteren Zeitangabe im Erinnerungstext kann das erforderlich sein. Zwischenzeitliche Änderungen am Gerät, an den Rechten oder in der Geräteübersicht können die Rückfrage ungültig machen. Eine neue Geräteauswahl auf Verdacht findet dann nicht statt.

### Leuchten auswählen und Pläne zurücknehmen

Verwende einen eindeutigen Namen deiner freigegebenen Leuchte. Die Beispiele verwenden „Fensterlicht“ im Salon und im Garten.

| Situation | Beispiel | Erwartetes Verhalten |
|---|---|---|
| Das Fensterlicht gibt es nur einmal. | „Dimme im Salon das Fensterlicht auf 58 Prozent.“ | Bei passendem Raum und passender Freigabe stellt FRIDAY die Helligkeit ein. |
| Zwei Fensterlichter wurden zur Auswahl angeboten. | „Ich meine die im Salon.“ | Nur das angebotene Licht im Salon kommt infrage. Die Antwort muss zum laufenden Gespräch gehören. |
| Eine Leuchte wurde während der Auswahl umbenannt. | „Nimm die im Salon.“ | Die alte Auswahlliste kann ungültig sein. Nenne Ziel und Aktion neu. Das gilt auch nach weiteren Änderungen am Geräteverzeichnis. |
| Du hast eine Leuchte gerade gesteuert. | „Ändere ihre Farbtemperatur auf 3606 Kelvin.“ | Das Gerät muss einstellbares Weißlicht unterstützen und den genannten Wert zulassen. |
| Du möchtest erst später einschalten. | „Schalte das Fensterlicht in genau 13 Minuten an.“ | FRIDAY nennt die Fälligkeit. Prüfe das Ziel und die Zeit. |
| Der gerade angelegte Schaltplan soll entfallen. | „Nimm den Schaltauftrag zurück.“ | Prüfe die Stornobestätigung. Ein Abbruch allein sendet keinen Ein- oder Ausschaltbefehl. |

Bei mehreren offenen eigenen Plänen kann eine nummerierte Rückfrage folgen. Kontrolliere Gerät, Schaltrichtung und Fälligkeit. „Nein“ verwirft die Auswahl. Eine Rücknahme nach erfolgter Schaltung setzt das Gerät nicht automatisch auf den vorherigen Zustand zurück. Timer, Erinnerungen und geplante Geräteschaltungen sind getrennte Aufträge.

### Timer und Folgeaufträge

Die Anzeige zählt ganze Sekunden herunter. Bei 59,3 Sekunden Restzeit hörst du noch „1 Minute und 0 Sekunden“. Nach weiteren 0,3 Sekunden sind es 59 Sekunden. Pausierst du bei 59,3 Sekunden, bleibt diese genaue Restzeit für das Fortsetzen gespeichert. Das Anzeigen der Restzeit ändert den Endzeitpunkt nicht.

Die Beispiele verwenden eine freigegebene Testleuchte. Für Timer muss die Funktion aktiviert sein.

| Eingabe | Erwartetes Verhalten |
|---|---|
| „Ich möchte, dass du das Fensterlicht ausschaltest.“ | Bei genau einer freigegebenen Leuchte mit diesem Namen schaltet FRIDAY sie aus. |
| „Die bitte gleich wieder ausmachen.“ | Unmittelbar nach dem bestätigten Einschalten einer einzelnen Leuchte schaltet FRIDAY diese wieder aus. Dabei entsteht kein Zeitplan. |
| „Den möchte ich doch nicht, brich den Timer ab.“ | Direkt im nächsten Schritt innerhalb von 30 Sekunden beendet FRIDAY den gerade angelegten eigenen unbenannten Timer, sofern er eindeutig, aktiv und unverändert ist. Bei einem benannten Timer fragt FRIDAY nach. „Beende den Timer“ bestätigt innerhalb von 30 Sekunden den Abbruch. „Nein“ behält ihn. Ein einfaches „Ja“ löscht nichts. „Brich den Timer nicht ab“ lässt ihn bestehen. |
| „Starte einen 13-Minuten-Timer.“ | FRIDAY legt den Timer mit der genannten Dauer an. |
| „Mach eine kurze Pause bei dem Timer.“ | Bei einem offenen Timer wird dieser angehalten. Bei mehreren passenden Timern fragt FRIDAY nach. |
| „Entferne meinen zuletzt gestarteten Timer.“ | Ist der Timer im Gespräch bekannt, prüft FRIDAY den Auftrag. Bei mehreren offenen Timern ist eine Auswahl nötig. |
| „Lass das Fensterlicht in sieben Minuten angehen.“ | Das Gerät bleibt zunächst unverändert. Prüfe den Zeitpunkt in der Bestätigung. |
| „Senke sie auf 31 Prozent Helligkeit.“ | Nach einer einzelnen bestätigten Lichtsteuerung gilt 31 Prozent als Zielwert. Ist die Leuchte aus, fehlt der Helligkeitswert oder wäre eine Erhöhung nötig, unterbleibt der Aufruf. |
| „Ich hätte gern eine Wikipedia-Suche nach Sägefisch.“ | Prüfe den Begriff in der Vorschau. „Nein“ verwirft die Anfrage. Ein späteres „Ja“ startet diese Suche nicht mehr. |
| „Mach aus der Geschichte einen Dialog.“ | Mit einer Geschichte im Gespräch und einem verfügbaren lokalen Modell erhält das Modell die letzte Fassung und deinen Änderungswunsch. |

Vermeide gemischte Abbruchwünsche. Wenn du einen Timer beenden möchtest, sage zum Beispiel „Brich diesen Timer ab“. Prüfe bei einer Auswahl Name und verbleibende Zeit.

### Bei vielen Gesprächen

FRIDAY hält bis zu 32 Gespräche bereit. Sind alle Plätze belegt, kann der älteste ungenutzte, abgeschlossene Gesprächskontext entfallen. Nenne bei einer Rückfrage das Gerät oder den Raum erneut. Ein bereits gespeicherter Timer, eine Erinnerung und eine Schaltplanung bestehen unabhängig vom Gespräch weiter. Taucht eine alte Bestätigung später wieder auf, prüfe zuerst, zu welchem Gespräch und Gerät sie gehört.

Bei hoher Auslastung haben Abbruchbefehle Vorrang. „Stopp“ beendet die aktuelle Verarbeitung im zugehörigen Gespräch. Für einen gespeicherten Timer verwende einen konkreten Timerabbruch. Die Diagnose enthält die Zähler `capacity_rejections`, `session_evictions`, `recent_reads` und `retired_read_bytes`. [Messwerte und Einordnung](LEISTUNG-v0.2.2-24.md)

### Bei Überlast

Wenn alle 512 Plätze belegt sind, kann FRIDAY für eine Schaltung, eine Bestätigung oder einen Timerabbruch einen Eintrag einer erledigten Abfrage kompakt speichern. Sind alle Plätze durch laufende, unklare oder geschützte Aufträge belegt, lehnt FRIDAY den neuen Auftrag sofort ab. Er wird später nicht selbsttätig ausgeführt.

Wenn FRIDAY „Ich bin gerade ausgelastet“ meldet, wurde diese Anfrage wegen fehlender Kapazität abgewiesen. Prüfe bei einem Schaltauftrag zunächst den aktuellen Gerätezustand. Wiederhole die Anfrage bei Bedarf erst, wenn wieder Kapazität frei ist. „Diese Anfrage wurde bereits angenommen“ weist auf eine mögliche doppelte Übermittlung hin. In seltenen Fällen kann eine neue Anfrage bei der kompakten Prüfung denselben Treffer erzeugen. Prüfe das Ergebnis des ursprünglichen Auftrags. Die Meldung allein bestätigt keine erfolgreiche Schaltung.

Bei vollem Speicher für den Wiederholungsschutz erhalten direkte Textaufrufe ohne offenen Assist-Dialog die Antwort direkt. In diesem Fall erscheint für die Ablehnung kein weiteres Nachrichtenpaar im Verlauf. Bereits vorhandene Nachrichten bleiben erhalten. Ein bereits geöffneter Assist-Chat, Sprachgeräte und regulär bearbeitete Anfragen verwenden weiterhin den üblichen Verlauf. Ein „Stopp“ bleibt auch bei vollem Wiederholungsschutz möglich und gilt für das zugehörige Gespräch.

### Gleichzeitige Änderungen

Wenn du die Wartezeit in zwei Browserfenstern bearbeitest, gilt die zuerst gespeicherte Änderung. Eine ältere Ansicht meldet beim Speichern „Zwischenzeitlich hat sich etwas geändert. Bitte aktualisieren.“ Lade die Ansicht neu, prüfe die aktuelle Einstellung und speichere nur, wenn du sie weiterhin ändern möchtest. Die Wartezeit bleibt auf 5 bis 30 Sekunden begrenzt. Dasselbe Vorgehen gilt für eine veraltete Auswahl der Gewohnheitskategorien.

### Messwerte in großen Installationen

Bei „Wie ist der CO₂-Wert in der Wohnung?“ berücksichtigt FRIDAY zuerst die passende Messgröße. Ein Stromzähler mit eindeutiger Geräteklasse muss dafür nicht mehr einzeln geprüft werden. Unbekannte Sensortypen bleiben in der Auswahl, damit eine passende manuelle Zuordnung berücksichtigt werden kann. Freigaben und Messwerte prüft FRIDAY beim Aufruf. Bei unklarer Zuordnung kann weiterhin eine Rückfrage nötig sein.

### Messwerte im Gespräch abfragen

Ein Gespräch kann den Bezug zu einem Gerät oder einer Messgröße herstellen. FRIDAY liest den Wert für jede Antwort neu. Die folgenden Beispiele verwenden Testnamen.

| Ziel | So kannst du fragen | Was du prüfen kannst |
|---|---|---|
| Zustand einer Lampe | „Ist das Fensterlicht an?“ oder „Welchen Schaltzustand hat das Fensterlicht?“ | Die Lampe bleibt unverändert. Eine Lesefreigabe reicht aus. |
| Helligkeit nach dem Einschalten | „Schalte Fensterlicht ein.“ Danach „Mit welcher Helligkeit strahlt sie gerade?“ | Ändere zwischendurch die Helligkeit am Gerät. Maßgeblich ist der von HA gemeldete Wert. |
| Farbtemperatur | „Wie viel Kelvin hat sie momentan?“ | Eine Zahl setzt einen gültigen Messwert und den aktiven Farbmodus `color_temp` voraus. Bei RGB oder fehlender Modusangabe kann die letzte Kelvinzahl veraltet sein. |
| Messung in einem anderen Raum | „Temperatur im Atelier.“ Danach „Denselben Wert für das Turmzimmer vorlesen.“ | Im zweiten Schritt muss FRIDAY einen freigegebenen Sensor im Turmzimmer verwenden. |
| Zweites persönliches Gerät | „Wie viel Akku hat mein Handy?“ Danach „Wie sieht das bei meinem Tablet aus?“ | Die zweite Antwort muss vom eigenen Tablet stammen. Die persönliche Zuordnung erfolgt über die Companion-App. |
| Ladezustand | „Was weißt du über mein Handy?“ Danach „Läuft dort der Ladevorgang?“ | Der Ladestatus setzt einen eigenen, verfügbaren Sensor für diese Angabe voraus. Ein Akkustand in Prozent allein genügt dafür nicht. |

Bei einem anderen Gespräch, nach einem Themenwechsel oder bei geänderten Berechtigungen kann eine neue Zielangabe nötig werden. Wenn der Bezug fehlt, nenne Gerät oder Raum und die gewünschte Messgröße erneut.

### Rückfragen zu aktuellen Werten

Bleibe beim selben Konto, Gespräch und derselben Sprache. Das zuvor angesprochene Gerät muss eindeutig sein. FRIDAY prüft die Freigabe vor jeder Auskunft.

| Situation | Beispiel für den nächsten Satz | Was die Antwort bedeutet |
|---|---|---|
| Du hast eine Leuchte gedimmt. | „Wie hell ist sie?“ oder „Welche Helligkeit hat die Leuchte im Moment?“ | FRIDAY rechnet die von Home Assistant gemeldete Helligkeit in Prozent um. Eine Änderung am Wandschalter kann den letzten Sollwert bereits ersetzt haben. |
| Die Leuchte arbeitet im Weißlichtmodus mit einstellbarer Farbtemperatur. | „Wie warm leuchtet sie?“ | Die Antwort nennt Kelvin. Bei aktivem Farbmodus RGB oder fehlender gültiger Kelvin-Angabe bleibt der Wert offen. |
| Du hast die Lautstärke geändert. | „Wie laut ist er gerade?“ | Der Wert in Prozent bezeichnet die Einstellung des Players. Die tatsächliche Lautstärke im Zimmer wird nicht gemessen. |
| Du hast einen Timer gestellt oder pausiert. | „Wie viel Zeit bleibt mir?“ | FRIDAY nennt die Restzeit und den Status des zuletzt besprochenen Timers. |
| Mehrere deiner Timer passen. | „Wie lang ist der Timer noch?“ | Wähle einen Eintrag über die angezeigte Nummer. Eine reine Restzeitfrage ändert weder Laufzeit noch Status. |

Ein Gerät kann ausgeschaltet, nicht erreichbar oder im falschen Betriebsmodus sein. Dann ist der vorher angeforderte Wert kein verlässlicher Istwert. Eine Frage schaltet das Gerät auch in diesem Fall nicht ein.

### Timer und Erinnerungen

„Stelle mir einen Timer mit 17 Minuten Laufzeit“ und „Setze einen Countdown für 17 Minuten“ starten einen Timer. Direkt danach kannst du „Diesen Timer auf Pause stellen“ sagen. Bei „Setze meinen Timer wieder fort“ oder „Brich nun meinen Timer ab“ fragt FRIDAY nach, wenn mehrere eigene Timer infrage kommen. Die Auswahl verändert erst nach der eindeutigen Antwort den betreffenden Timer. Achte auf den Namen und die Restzeit.

Für die kurze Ergänzung einer Erinnerung verwende eine ganze Zahl und grenze die Nachricht mit „an“ ab. „Ja“ ersetzt keine Einheit. Ein geändertes Zustellziel erfordert einen neuen Auftrag. Solange die Antwort aussteht, bleibt die Nachricht im Gespräch und es gibt keinen gespeicherten Auftrag. Ein Neuladen der Integration verwirft die Rückfrage.

Würde eine Verkürzung die gesamte Restzeit aufbrauchen, bleibt der Timer zunächst erhalten. Prüfe den genannten Timer. Mit „Beende den Timer“ beendest du ihn ausdrücklich. „Nein“ verwirft die Rückfrage. Wird einer der angezeigten Timer zwischenzeitlich geändert, frage die Liste erneut ab.

Die Bestätigung nach dem Speichern beschreibt den vorgesehenen Versand. Den tatsächlichen Zustellstatus prüfst du unter **Timer & Aufgaben**. Auch eine erfolgreiche Übergabe an den Dienst von Home Assistant belegt noch keinen Empfang auf dem Gerät.

### Rechnen ohne Sprachmodell

„Ziehe von 3 bitte 19 ab“ ergibt −16. „Subtrahiere 3 von 19“ ergibt 16. FRIDAY beachtet die Reihenfolge der Zahlen. Für „Nenne mir die Summe aus 13,5 und 11,5“ rechnet FRIDAY mit dem deutschen Dezimalkomma. Zahlen, Einheiten und Rechenzeichen werden bei der Erkennung dieser Sätze nicht stillschweigend korrigiert.

## Geräte und persönliche Daten

1. Öffne in der Seitenleiste **FRIDAY Local → Geräte & Zugriff → Personen & Geräte**. Prüfe, ob Handy und Tablet tatsächlich zu deinem HA-Konto gehören. Sind mehrere Geräte erfasst, wähle das passende primäre Telefon und das bevorzugte Benachrichtigungsziel. Namensgleichheit genügt für eine Kontozuordnung nicht.
2. Prüfe **Konfigurieren → Profile, Sprachgeräte und Zustellung**. Eine Freigabe zum Anlegen von Timern oder Erinnerungen und ein verfügbarer Zustellweg sind zwei getrennte Voraussetzungen. Unter **Timer & Aufgaben** werden beide einzeln angezeigt.
3. Frage im eigenen Assist-Dialog „Wie voll ist mein Handy?“ und dann „Und mein Tablet?“. Bei mehreren gleichwertigen Quellen wähle den passenden Eintrag. Fehlt ein einzelner Sensor, prüfe die Companion-App, den Aktivierungsstatus der Entität und ihre Lesefreigabe. Zusätzliche Sensoren benötigen eigene Rechte.

Im persönlichen Assist-Textchat kannst du bei aktiven Alltagsregeln auch fragen „Wie ist der Akkustand am Handy?“. FRIDAY nutzt dafür nur deine bestätigte Companion-Zuordnung und erlaubte Sensoren. Bei einer Geräteauswahl antworte mit dem Namen oder der angebotenen Nummer. An einem gemeinsam verwendeten Sprachgerät gilt diese Kurzform nicht.

Mit „Welche Sensoren hat mein Telefon?“ erhältst du die Liste der freigegebenen Sensorarten. „Zeige alle aktuellen Werte von meinem Handy“ fordert die Werte dazu an.

**Leuchten mit besonderen Namen.** Prüfe vor einer Freigabe, ob die Entität tatsächlich eine harmlose Leuchte ist. Wenn allein die Endung „-glocke“ oder „-glocken“ im Namen oder in der ID den Namensfilter ausgelöst hat, kannst du die Leuchte ausdrücklich auswählen und die Freigabe in der Vorschau prüfen. Eine pauschale Lesefreigabe oder die automatische Übernahme genügt dafür nicht. Zusätzliche Risikobegriffe, geschützte Geräte und gesperrte Ziele bleiben geschützt.

## Fragen, Korrekturen und Bestätigung

Antworte auf eine gewünschte Bestätigung kurz und eindeutig, etwa mit „Ja“ oder „Ja, bitte!“. Bei einem fragenden „Ja?“, „Ja？“, einer zitierten Antwort oder „Ja…“ verwirft FRIDAY die offene Zustimmung. Ein späteres „Ja“ führt den vorherigen Auftrag nicht mehr aus. Stelle den Auftrag bei Bedarf neu. Bei Spracheingabe ist der von der Spracherkennung übermittelte Text entscheidend.

- „Welche Vorlieben habe ich dir genannt?“ bezieht sich auf gespeicherte persönliche Angaben. Zum Speichern kannst du „Merk dir, dass ich kurze Antworten bevorzuge“ sagen und den angezeigten Inhalt bestätigen. Prüfe oder lösche Einträge unter **Persönlichkeit & Lernen**.
- Antworte auf eine nummerierte Rückfrage mit der gewünschten Nummer. Ein neues Thema, der Entzug eines Rechts oder eine abgelaufene Bestätigung kann den Bezug beenden. Sage bei einem neuen Auftrag das Ziel ausdrücklich.
- Bei einer ähnlich geschriebenen Lampe kann FRIDAY eine Bestätigung verlangen. Prüfe das konkrete Ziel, bevor du zustimmst. „Mach das doch nicht“ kann einen noch offenen Einschaltplan stornieren. Nach erfolgter Schaltung ist eine neue, ausdrückliche Anweisung nötig.
- Für eine öffentliche Wikipedia-Suche muss die Recherche aktiviert sein. Prüfe vor jedem Versand den vorgeschlagenen Begriff. Bei einer Korrektur oder einer Auswahl aus mehreren Treffern prüfst du den neuen Suchbegriff erneut. „Nein“ bricht ab. Die Abfrage teilt dem externen Dienst den bestätigten Suchbegriff mit.

### Recherche vor dem Versand prüfen

Mit „Schlag bitte im Netz unter Sägefisch nach“ bereitest du bei aktivierter Recherche eine Wikipedia-Anfrage vor. Lies den vorgeschlagenen Begriff und sage bei einer Abweichung „Nein“. Bei einem unbekannten mehrteiligen Namen kann FRIDAY zunächst nachfragen, ob er öffentlich ist. Die anschließende Freigabe des Suchbegriffs ist ein eigener Schritt. Ein fragendes „Ja?“ erteilt keine Freigabe.

## Verlauf und Gewohnheiten

Unter **Persönlichkeit & Lernen → Gewohnheiten** steuerst du die Auswertung für dein Konto. Für Ankunftszeiten braucht FRIDAY eine passende HA-Person und einen verknüpften, lesbaren Tracker mit datierten Positionsmessungen. Ein neu gemeldeter WLAN-Status allein belegt keine Ankunft.

„Wie lange läuft der Lüfter normalerweise werktags?“ fragt nach den erfassten Zeiträumen. Mit „Details“, „Quelle?“ und „Wie oft am Tag?“ kannst du nachhaken. Der ausgewiesene Betriebsstatus und die Zeit, in der lediglich das Relais eingeschaltet war, können voneinander abweichen. Ein unvollständig erfasster Tag wird bei weniger als 95 % Zeitabdeckung ausgelassen. Bei starken Schwankungen kann FRIDAY eine Statistik liefern, ohne eine Gewohnheit vorzuschlagen.

## Zustellstatus richtig lesen

Unter **Timer & Aufgaben** kannst du Timer pausieren, fortsetzen und beenden. Bei einem stummen lokalen Timer ist kein Alarm zugesichert. Prüfe zusätzlich die Benachrichtigungsberechtigung auf dem Mobilgerät.

| Anzeige | Bedeutung |
|---|---|
| An HA übergeben | Der Dienstaufruf wurde angenommen. Empfang, Ton und Anzeige auf dem Gerät sind nicht nachgewiesen. |
| Zustellung unklar | Der Versand kann bereits erfolgt sein. FRIDAY wiederholt ihn wegen möglicher Doppelmeldungen nicht automatisch. |
| Nicht zugestellt | Prüfe den angezeigten Grund, die aktuelle Zuordnung und die Berechtigung. |
| Privates Gerät nach ausgefallener Sprachausgabe | Eine berechtigte private Zustellung hat die nicht verfügbare Sprachausgabe ersetzt. |

Bei einer neuen Companion-Registrierung mit demselben Namen kann ein älteres Ziel ungültig werden. Prüfe dann das neue Gerät und lege die weiterhin benötigten Aufträge bewusst erneut an. Vorhandene Aufträge aus 0.2.1 enthalten keinen früheren Registrierungsabdruck. Für sie lässt sich ein zurückliegender Wechsel nicht sicher rekonstruieren.

## Modellwartung

1. Öffne **KI & Sprache → Server bestätigen und Wartung einstellen**. Prüfe die Adresse, das Modell und die Unterstützung der Wartungsbefehle. Bestätige **Nur FRIDAY verwendet diesen Server** nur bei tatsächlicher Alleinnutzung. Auf gemeinsam genutzten Servern bleibt die Wartung aus.
2. Speichere die Einstellungen. Für **Modell neu laden** darf die Automatik ausgeschaltet bleiben. Eine frühere alleinige Bestätigung des Anbieters erlaubt in dieser Version keinen manuellen Neustart des Modells. Der gespeicherte API-Schlüssel bleibt erhalten.
3. Prüfe nach dem Befehl den letzten Status. Bei laufenden Anfragen, unbekannter Auslastung oder einem nicht bestätigten Wechsel ist kein erfolgreicher Reload belegt. Ein entladenes Modell kann weiterhin über den laufenden Server erreichbar sein. Vollständiges Stoppen setzt einen gesondert nachgewiesenen Wiederanlauf voraus. Dieser Nachweis für ein gesperrtes Android-Gerät steht aus.

## Diagnose

Unter **System & Diagnose** lässt sich eine zeitlich begrenzte Testaufzeichnung starten, herunterladen und löschen. Eine erzeugte Antwort ist kein Beleg, dass eine gewünschte Aktion erfolgreich war. Der Export führt dafür getrennte Felder.

| Feld oder Wert | Bedeutung |
|---|---|
| `technical_status = reply_generated` | FRIDAY hat eine Antwort erzeugt. |
| `semantic_status = unverified` | Die fachliche Richtigkeit ist nicht unabhängig belegt. Das gilt auch für viele normale Wissensantworten und Messwerte. |
| `clarification` | Es wurde eine Rückfrage gestellt. `slot_bound` zeigt, ob eine konkrete Auswahl gespeichert wurde. |
| `persisted` | Ein Auftrag wurde dauerhaft gespeichert. Die spätere Zustellung oder Schaltung ist ein eigener Vorgang. |
| `state_confirmed` | Der erwartete Zustand wurde in HA beobachtet. |
| `partial`, `unconfirmed`, `failed` | Nur ein Teil der Ziele wurde bestätigt, eine Bestätigung fehlt oder die Ausführung ist fehlgeschlagen. |

Prüfe vor dem Weitergeben auch anonymisierte Exporte. Sende keine Zugangsdaten oder privaten Mitschriften. Die [ausführliche Anleitung der Vorversion](BEDIENUNG-v0.2.1.md) erläutert die unveränderten Menüs. Für Wartung, Zustellung und den Versionswechsel gelten die Angaben dieser Fassung.


### Antwortzeiten ablesen

Öffne als Administrator **System & Diagnose** und wähle unter **Diagnose** die Schaltfläche **Testaufzeichnung für eine Stunde starten**. Stelle deine Testfragen und drücke **Aktualisieren**. Unter **Antwortzeiten der Aufzeichnung** siehst du die Werte aus den noch gespeicherten Anfragen. Zum Beenden kannst du die Aufzeichnung behalten oder löschen. Ohne passende Messwerte bleibt die betreffende Gruppe leer.

| Gruppe | Gemessene Zeit | Ziel |
|---|---|---|
| Lokal | Lokale Bearbeitung einschließlich Ablehnungen, ohne ausgewiesene externe Wartezeiten, Speicherung oder Versand | p95 unter 250 ms. Genau 250 ms verfehlen das Ziel. |
| Schalten | Gesamtdauer eines lokal verarbeiteten Ein- oder Ausschaltbefehls mit genau einer bestätigten Schaltung | p95 höchstens 3.000 ms. Genau 3.000 ms sind zulässig. |
| Modell | Gesamtdauer einer tatsächlich gelieferten Modellantwort | Kalte und warme Anfragen sowie unterschiedliche Schwierigkeitsgrade können gemischt sein. Die Anzeige bewertet diese Gruppe deshalb nicht pauschal. |

p50 ist der Median. Für p95 sortiert FRIDAY die Messwerte und nimmt den Wert am aufgerundeten Rang 0,95 × Anzahl. Unter 20 Messungen entspricht p95 dem höchsten Wert. Die Anzahl der einzelnen Grenzverletzungen hilft, Ausreißer einzuordnen. Eine schnelle Ablehnung ist kein Beleg für eine richtige Antwort. Prüfe fehlgeschlagene oder unbestätigte Schaltungen separat im Protokoll.

Die Übersicht steht als `timing_summary` im Diagnosebericht. Für die zusätzliche Verzögerung in Home Assistant gilt eine eigene Grenze von 50 ms. Hierfür sind vergleichbare Lastmessungen mit und ohne FRIDAY nötig. Aus den aufgezeichneten Gesprächszeiten allein lässt sich diese Differenz nicht ermitteln.

### Zeiten in einer Diagnose einordnen

Bei einer langsamen Antwort kannst du für einen kurzen Versuch die erweiterte Diagnose einschalten. Eine typische Messung beantwortet drei Fragen.

1. Wie viel Zeit benötigt die Suche? `target_index` nennt den verwendeten Suchbereich. `area` bedeutet Eingrenzung anhand der Raumangabe. `general` bedeutet, dass die Wissensfrage ohne Gerätekandidaten auskam. `all` kann bei komplexen Anfragen und während einer Aktualisierung sinnvoll sein.
2. Worauf wartet FRIDAY? Bei Modellanfragen zeigen `model_queue_ms`, `readiness_ms` und `api_ms` die Wartezeit auf einen freien Platz, die Prüfung der Bereitschaft und die Zeit für die eigentliche Modellanfrage. Bei Schaltbefehlen zeigen `service_ms` und `confirmation_ms` die Dauer des Aufrufs und der anschließenden Prüfung des Gerätezustands. Eine schnelle Übergabe belegt keine erfolgte Schaltung.
3. Was lässt sich zusammenzählen? `duration_ms` misst die Bearbeitung in FRIDAY. In `route_ms` stecken auch die während der Bearbeitung aufgerufenen Dienste. Die Unterzeiten sind darin bereits enthalten. Ein fehlender Eintrag bedeutet, dass die betreffende Phase nicht separat erfasst wurde.

Schalte die Diagnose nach dem Test wieder aus. Für die Abnahme siehe [Prüfplan](ABNAHME-v0.2.2.md).
