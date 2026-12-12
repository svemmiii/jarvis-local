# FRIDAY Local 0.2.1 im privaten Praxistest

## Sicher starten

Erstelle vor dem Update ein vollständiges HA-Backup und sichere es außerhalb der laufenden Installation. Notiere den bisherigen Versionsstand und prüfe, ob du das Backup lesen kannst. Ersetze im HA-Konfigurationsordner nur `custom_components/friday_local` durch den gleichnamigen Ordner aus dem Archiv. Behalte den Integrationseintrag und starte HA neu. Bei einem älteren Eintrag unter der Domäne `jarvis_local` zuerst die [gesonderte Migration](MIGRATION.md) lesen.

Bei einer Neuinstallation öffnest du **Einstellungen → Geräte & Dienste → Integration hinzufügen → FRIDAY Local**. Der erste Dialog legt Anzeigename und Sprache fest. Das lokale Modell ist optional. Wenn du die automatische Gerätefreigabe auswählst, prüfe die folgenden Zahlen und bestätige bewusst. Bei einer geänderten Geräteauswahl muss die Vorschau erneut geprüft werden. Richte dann unter **Einstellungen → Sprachassistenten** FRIDAY Local als Gesprächsagent ein. Die Spracherkennung und die Sprachausgabe gehören zur Assist-Pipeline.

Die folgenden Pfade beginnen in der Seitenleiste bei **FRIDAY Local**. Mit **Konfigurieren** ist der Einstellungsdialog am Integrationseintrag unter **Einstellungen → Geräte & Dienste → FRIDAY Local** gemeint. Der [vollständige Feldvergleich](EINSTELLUNGEN-v0.2.0-bis-0.2.1.md) ordnet die früheren Optionen ihrem heutigen Einstieg zu und nennt Zugriff, Wirkung und Speicher. Nicht gespeicherte Änderungen sind im Panel gekennzeichnet. Lies bei einer Rückfrage vor dem Seitenwechsel, welche Eingaben du verwerfen würdest.

| Früher | Heute | Typische Aufgabe |
| --- | --- | --- |
| Übersicht | Übersicht | Offene Einrichtung finden, Betriebsstatus prüfen |
| Geräte, Rechte, Personen, Beziehungen | Geräte & Zugriff | Zugriff prüfen, Gerätefunktion und eigenes Handy zuordnen |
| Gedächtnis, Gewohnheiten, Stilvorschau | Persönlichkeit & Lernen | Antworten anpassen, Erinnerungen und Analyse verwalten |
| KI, öffentliche Recherche | KI & Sprache | Verbindung und Sprachgeräte finden, öffentliche Recherche erlauben |
| Aufgaben | Timer & Aufgaben | Eigene Timer, Erinnerungen und geplante Aktionen verwalten |
| Erweitert | System & Diagnose | Diagnosetest starten und auswerten |

Die beiden Bereiche **KI & Sprache** und **System & Diagnose** sind der Administration vorbehalten. Persönliche Konten erhalten unter **Geräte & Zugriff** nur die eigene Geräteansicht. Die persönlichen Daten eines anderen Kontos werden durch die Admin-Rolle nicht automatisch für Assist freigegeben.

## Geräteübernahme und Rechte

1. Öffne **Übersicht**. Ein Hinweis auf noch nicht übernommene Geräte führt direkt zur **Automatischen Gerätefreigabe**. Du erreichst sie auch unter **Geräte & Zugriff**.
2. **Automatische Gerätefreigabe** berücksichtigt geeignete Geräte aus HA. **Vorhandene Geräte übernehmen** bezieht zusätzlich den Bestand vor der Umstellung ein. **Weitere sichere Sensoren lesen** kann geeignete Messwerte außerhalb der Assist-Freigabe einbeziehen. Die beiden Ergänzungen benötigen die automatische Freigabe.
3. Wähle **Änderungen prüfen**. Vergleiche die aktuellen und die vorgesehenen Rechte. „Neu steuerbar“ zählt nur hinzugekommene Steuerrechte. Die Teilmengen können sich überschneiden. Prüfe Sperren und Ausnahmen, bevor du bestätigst. FRIDAY verändert dabei keine Assist-Einstellungen in Home Assistant.
4. Öffne **Geräte & Zugriff → Geräteliste**. Suche nach Name oder Raum und filtere nach Funktion, Freigabe oder Handlungsbedarf. Wähle für eine Sammeländerung nur gleichartige Ziele aus und prüfe deren Umfang. Nach einem Gerätetausch kann eine neue Vorschau erforderlich sein.

Ein Gerät kann mehrere Entitäten haben. Die Übersicht trennt lesbare und steuerbare Entitäten, registrierte steuerbare Geräte sowie Steuerziele ohne Gerätezuordnung. Eine Zahl aus der Geräteansicht lässt sich daher nicht direkt mit einer Entitätenzahl vergleichen. „Wie viele Sensoren kannst du lesen?“ und „Und mit Binärsensoren?“ prüfen beide Zählweisen für Messwerte.

| Einstellung | Wirkung |
| --- | --- |
| Lesen | Erlaubt Zugriff auf zulässige Zustände. Automatische Regeln können zusätzlich wirken. |
| Nur lesen | Begrenzt ein Ziel ausdrücklich auf Leserechte. |
| Gerätesteuerung erlauben | Erlaubt unterstützte Aktionen auf ausdrückliche Anweisung. HA-Rechte und Funktion müssen dazu passen. |
| Nur Gerätefunktion zuordnen | Beschreibt einen bereits lesbaren Schalter. Das Steuerrecht bleibt unverändert. |
| Sperren, Entziehen und Vererben | Eine Sperre schließt das Ziel aus. Bei aktiver Automatik hinterlegt auch Entziehen eine ausdrückliche Sperre. Ohne Automatik entfernt es die gespeicherte Freigabe. Vererben übernimmt wieder die dafür zulässige Regel. |
| Alias, Raum, Messrolle und Frische | Korrigieren die Suche oder die Verwendbarkeit von Messwerten innerhalb von FRIDAY. Die Registry von HA bleibt unverändert. |

Bestätige die Funktion nur, wenn du weißt, was ein Schalter tatsächlich versorgt. Ein Schalter mit der Funktion **Beleuchtung** kann Licht darstellen, auch wenn sein Name keinen Hinweis darauf gibt. Die Zuordnung verleiht ihm keine Dimmfunktion. Bei mehreren passenden Geräten nennt FRIDAY Auswahlmöglichkeiten, sofern die Treffer eindeutig genug sind. Antworte mit einer Nummer oder einem eindeutigen Namen. Eine unklare Auswahl bleibt höchstens zwei Minuten offen. „Abbrechen“ beendet sie.

Wenn HA das gewünschte Ein oder Aus bereits meldet, bleibt der erste Befehl ohne Schaltaufruf. Ein erneuter eindeutiger Befehl im gleichen Dialog kann innerhalb von 30 Sekunden einen weiteren Aufruf auslösen. Eine Bestätigung beschreibt den Zustand in HA. Prüfe die tatsächliche Wirkung vor Ort, falls Gerät und Anzeige voneinander abweichen.

## Handy und Tablet

Öffne **Geräte & Zugriff → Personen & Geräte** im eigenen HA-Konto. Prüfe zuerst die angemeldete Companion-App und die Zuordnung des Trackers unter **Einstellungen → Personen**. Bei unbekanntem Typ ordnest du das Gerät einmal als Telefon oder Tablet ein. Das **Primärgerät dieses Typs** dient als bevorzugte Auswahl. Das **bevorzugte Benachrichtigungsziel** bestimmt die Zustellung. Beide Einstellungen wirken unabhängig voneinander.

Fehlt die Konto-ID, kann eine eindeutige Person mit passendem Tracker die Grundlage für eine manuelle Zuordnung liefern. Bestätige nur eine eigene Registrierung. Eine Anforderung eines anderen berechtigten Kontos erfordert zusätzlich die Prüfung durch die Administration. **Zuordnung aufheben** widerruft die Verbindung. Diese Zuordnung allein erlaubt keine Benachrichtigungen. Bei konkurrierenden Konten oder doppelter Registrierung kläre zuerst den Widerspruch in HA.

„Wie voll ist mein Handy?“ fragt den Prozentwert ab. „Lädt mein Tablet?“ braucht einen Sensor für den Ladevorgang. Bei fehlendem Leserecht prüfe die Bestandsübernahme und Sperren. Bei unbekanntem Wert prüfe die letzte Aktualisierung in der Companion-App und in HA. Bei mehreren gültigen Quellen nennt FRIDAY eine Auswahl. Die älteren kontogebundenen Akkusensoren bleiben für bestehende Konfigurationen verfügbar.

## Leuchtengruppen und Versorgung

Unter **Geräte & Zugriff → Gruppen & Abhängigkeiten** legst du einen Gruppennamen und die freigegebenen Mitglieder fest. Kontrolliere die Vorschau auch dann, wenn eine vorhandene HA-Gruppe die Liste liefert. Eine geänderte Mitgliedschaft muss wieder bestätigt werden. Lege eine notwendige Versorgung getrennt an und erlaube ihre Hilfsschaltung ausdrücklich. Dabei können weitere physisch angeschlossene Leuchten aufleuchten. Die Wartezeit für wieder erreichbare Mitglieder liegt zwischen 5 und 30 Sekunden. Das Ausschalten der Gruppe lässt die Versorgung eingeschaltet. Ein manuelles Ausschalten während der Wartezeit oder ein Rechteentzug verhindert die weitere Bedienung.

## Verlauf und typische Gewohnheiten

Frage zunächst „Wie hoch war die Temperatur gestern maximal?“ und dann „Und wann war das?“. Der Zeitpunkt gehört zum abgefragten Extremwert. Bei „Wie warm war es gestern?“ verwendet FRIDAY den zeitgewichteten Mittelwert. Bei mehreren passenden Quellen wählst du einen Raum oder eine Nummer. Für eine andere Messung beginne eine neue Frage. Bei fehlendem Verlauf prüfe die Recorder-Einstellungen in HA, den Zeitraum und das Leserecht. Ein unbekannter Zustand ist keine belegte Ausschaltzeit.

Für eine Gewohnheit braucht FRIDAY eine weitere Zustimmung. Öffne **Persönlichkeit & Lernen → Gewohnheiten**.

1. Wähle **Gerätegewohnheiten analysieren** für typische Laufzeit, erste Aktivierung und Häufigkeit. Für die eigene Ankunft wähle **Persönliche Gewohnheiten analysieren**. Diese Auswertung braucht die eigene freigegebene Person oder einen zugeordneten Tracker mit verwertbaren Standortmeldungen.
2. **Für alle berechtigten Konten zulassen** legt als Administrator die Obergrenze fest. **Für mein Konto aktivieren** ist die persönliche Entscheidung. Auch als Administrator brauchst du für dich beide Freigaben. Über **Analysefreigaben prüfen** siehst du vor der Bestätigung den Umfang.
3. Trage bei Bedarf einzelne Ausnahmetage als `JJJJ-MM-TT` ein, durch Kommas getrennt. Teile bei einer Rückfrage „Werktags“ oder „Wochenende“ mit. Beispiele sind „Wie lange läuft der Lüfter normalerweise werktags?“ und „Wann komme ich normalerweise werktags nach Hause?“.
4. Eine Auswertung startet auf Anfrage. Sie schaltet keine Geräte. Ein Ergebnis wird erst nach Bestätigung als Gewohnheit abgelegt. Ein Widerruf stoppt den Zugriff. **Meine gespeicherten Gewohnheiten löschen** entfernt frühere Ergebnisse getrennt davon.

Vorhandene Zustimmungen für Ankunft, Haushaltsbeleuchtung oder Lüfterlaufzeit gelten weiter in ihrem bisherigen Umfang. **Bisherige eingeschränkte Einwilligung behalten** lässt diesen Zugriff bestehen. Deaktiviere die alte Einwilligung ebenfalls, wenn du den Zugriff vollständig widerrufen willst. Die neuen allgemeinen Bereiche werden beim Upgrade nicht automatisch eingeschaltet.

## Persönlichkeit, Antworten und Gedächtnis

Unter **Persönlichkeit & Lernen → Anrede & Erinnerungen** erlaubst du, dass FRIDAY bestätigte Erinnerungen liest oder neue anlegt. „Merk dir, dass ich kurze Antworten bevorzuge“ muss bestätigt werden. Frage danach „Was hast du dir über mich gemerkt?“. Lösche den Eintrag bei Bedarf direkt in der Liste. Durch Abschalten des Schreibens allein bleiben alte Einträge erhalten. Die Stilvorschau zeigt die Wirkung. Ändere Anrede und Antwortstil unter **Konfigurieren → Sprache und Gespräch**.

Eine neue Geschichte beginnt mit einer ausdrücklich kreativen Bitte. „Füge einen Drachen hinzu“ bearbeitet die aktive Geschichte im selben Dialog. Für frei erfundene Änderungen wird ein erreichbares lokales Sprachmodell benötigt. Ohne Modell steht eine begrenzte Sammlung zur Verfügung. Starte für eine echte Geräteaktion eine eindeutige Anweisung. Ein Modellvorschlag kann keine fehlenden Rechte ersetzen.

## KI, Sprache und öffentliche Recherche

Unter **KI & Sprache** prüfst du den zuletzt bekannten Modellstatus. Die Verbindung bearbeitest du unter **Konfigurieren → Lokales Sprachmodell**. Verwende die private Basisadresse des lokalen Servers und die dort angebotene Modell-ID. Bestehende Zugangsdaten und Laufzeitoptionen bleiben beim Update erhalten. Erweiterte Einstellungen enthalten technische Zeitgrenzen. Die automatische Zeitwahl berücksichtigt die Bereitschaft des Servers. Bei einem gerade entladenen Modell kann die erste Anfrage länger dauern. Ein ausgefallener Server kann auch auf ein Verbindungsproblem hindeuten.

Unter **Konfigurieren → Sprachgeräte und Modellstart** liegen die optionalen Sprachgeräte, Raumtimer und gebundenen Startwege. Eine gemeinsame Sprachstation bekommt nur die dafür zugelassenen Rechte. Unter **Profile, Sprachgeräte und Zustellung** prüfst du die Berechtigungen eines Kontos und die Zustellwege. **Wetterorte** ordnet Wetterquellen den passenden HA-Zonen zu. Eine zusätzliche kostenpflichtige KI bleibt optional. Die öffentliche Wikipedia-Recherche braucht dafür kein kostenpflichtiges Konto.

Aktiviere für öffentliche Nachschlagefragen **Öffentliche Wikipedia-Recherche mit Einzelbestätigung erlauben**. Beispiel „Suche bei Wikipedia nach Interferometrie“. Prüfe den wörtlich angezeigten Suchbegriff, bevor du mit „Ja“ zustimmst. Bei einem unklaren Namen fragt FRIDAY zunächst, ob eine öffentliche Person oder ein öffentliches Thema gemeint ist. Erst die Bestätigung der anschließenden Vorschau erlaubt die Übertragung. „Nein“ beendet sie. Gib keine privaten Namen oder Adressen ein. Bei einer Netzstörung ist keine erfolgreiche Recherche belegt.

### Modellwartung mit OlliteRT

Die Wartung ist beim ersten Start und nach dem Update ausgeschaltet. Andere lokale Modellserver können weiterhin für Antworten verwendet werden. Die Wartungsbefehle setzen den [geprüften OlliteRT-Vertrag](MODELLSTART.md) voraus. Für die Wartung wird das hinterlegte lokale Token verwendet.

1. Prüfe unter **Konfigurieren → Lokales Sprachmodell** die Adresse und den Modellnamen. Öffne anschließend in der Seitenleiste **FRIDAY Local → KI & Sprache → Server bestätigen und Wartung einstellen**. Bestätige als Administrator die Unterstützung der Befehle und wähle **Wartung speichern**.
2. Für einen einmaligen Test lasse **Automatische KI-Wartung** aus. Prüfe, dass niemand den Server nutzt. Wähle **Modell neu laden** und bestätige. Kontrolliere nach dem Laden den Status. „Neuladen wurde nicht bestätigt“ bedeutet, dass der neue Zustand nicht eindeutig nachweisbar war. Prüfe vor einem weiteren Versuch den Server.
3. Verwende die Automatik nur bei exklusiver Nutzung durch FRIDAY. Bestätige dies und stelle bei Bedarf die Uhrzeit ein. Standard ist 00:00 Uhr in der Zeitzone von Home Assistant. Ein entladenes Modell bleibt zunächst im Standby. **Auch ein entladenes Modell neu laden** erzwingt das tägliche Laden auch dann. Der bisherige Entladezeitpunkt des Servers bleibt dessen eigene Einstellung.
4. Eine unklare Auslastung verschiebt den Tagesversuch einmal um 15 Minuten. Unter **KI & Sprache** stehen Grund, Dauer und nächster Termin. **Wartung abbrechen** kann eine ausstehende Prüfung oder Verschiebung beenden. Ein bereits versandter Serverbefehl lässt sich dadurch nicht zurückholen. Für dauerhaftes Abschalten nimm die Serverbestätigung zurück und speichere.
5. Bei drei geeigneten technischen Fehlern innerhalb von zehn Minuten ist bei belegtem Leerlauf ein zusätzlicher Versuch möglich, höchstens einmal pro Stunde und dreimal innerhalb von 24 Stunden. Eine falsche Antwort oder ein abgebrochener Dialog löst das nicht aus. Während des Ladens bleiben lokale Funktionen verfügbar. Modellfragen warten höchstens bis zum Ende ihrer laufenden Frist.

**Vollständiges Beenden bleibt standardmäßig aus.** Das Startskript, ein optionales Stoppskript und die Wartezeit liegen weiterhin unter **Konfigurieren → Sprachgeräte und Modellstart → Erweitert**. Vorhandene Skripte bleiben erhalten. Nach dem Update braucht auch ein früher konfiguriertes Stoppskript die neue Freigabe. Ein ausgeschalteter Server kann keinen Startbefehl über die eigene API empfangen. Bestätige den Wiederanlauf erst nach einem erfolgreichen Versuch mit gesperrtem Tablet im Standby. Weitere Voraussetzungen und Grenzen stehen unter [Modellstart](MODELLSTART.md).

## Timer und geplante Aktionen

Unter **Timer & Aufgaben** siehst du deine Timer, Erinnerungen und geplanten Geräteaktionen. Du kannst einen laufenden Timer pausieren, fortsetzen und beenden. Ein Widerruf eines Zeitauftrags verhindert nur eine noch ausstehende Ausführung. Ist die Aktion bereits erfolgt, musst du den Zustand gesondert prüfen und gegebenenfalls selbst ändern. Prüfe den Abbruch mit einer unkritischen Lampe, einem ausreichend langen Vorlauf und einer Beobachtung bis nach der Sollzeit. Für die Zustellung einer Erinnerung braucht das Konto ein zugelassenes erreichbares Ziel.

## Diagnose und Rückweg

Öffne **System & Diagnose** als Administrator. **Testaufzeichnung für eine Stunde starten** begrenzt die Aufzeichnung auf 128 Anfragen und 512 KiB. Reproduziere den Fehler einmal und beende den Test. Du kannst vorhandene Einträge behalten, die Aufzeichnung löschen oder die Diagnose selbst exportieren. Der dauerhafte Diagnosepuffer ist eine eigene Einstellung. Prüfe den Export vor jeder Weitergabe. Das Panel übermittelt ihn nicht automatisch an eine andere Person.

Für einen Rückweg zur vorherigen Version sichere zuerst den aktuellen Stand. Stelle dann das zusammengehörige HA-Backup von vor dem Update einschließlich der alten Integration und der gespeicherten FRIDAY-Daten wieder her. Berücksichtige Änderungen anderer Integrationen seit dem Backup. Ein bloßer Austausch der Python-Dateien stellt alte Einstellungen nicht wieder her. Prüfe nach dem Neustart geplante Aufträge, Sperren, Gerätezuordnungen und persönliche Freigaben. Das Entfernen des Integrationseintrags kann gespeicherte Daten löschen.

## Kurzer Praxistest nach dem Update

1. **Bestand und Rechte** – Vergleiche die Gerätezahl mit der Vorschau. Prüfe ein bekanntes erlaubtes Ziel und eine vorhandene Sperre. Teste am eigenen Konto Handy, Tablet und Ladestatus.
2. **Geräte** – Verändere die Lautstärke eines eindeutig benannten Fernsehers um einen Schritt. Probiere einen unkritischen verzögerten Lichtbefehl, brich ihn vor der Fälligkeit ab und beobachte die Leuchte über den Termin hinaus. Prüfe eine echte Versorgungsgruppe nur bei bekannter Verdrahtung und vorhandener Freigabe.
3. **Verlauf** – Vergleiche gestriges CO₂-Maximum und dessen Uhrzeit, Tagesmittel der Temperatur und Einschaltdauer einer Leuchte mit dem HA-Verlauf. Prüfe bei freigegebener Analyse typische Lüfterlaufzeit, erste Flurlichtnutzung und eigene Ankunft.
4. **Gespräch und Recherche** – Beginne eine neue Geschichte und ergänze eine Figur. Prüfe einen Themenwechsel und eine kurze Danksagung. Lehne eine Wikipedia-Vorschau einmal ab und bestätige anschließend eine neue Vorschau für einen öffentlichen Begriff. Prüfe Quelle und Abrufdatum.
5. **Sprache und Modell** – Stelle bei entladenem Modell eine offene Frage und parallel in einem zweiten Dialog eine lokale Gerätefrage. Achte auf genau eine gesprochene Endantwort. Teste bei unterstütztem OlliteRT einen manuellen Reload. Die automatische Wartung ist optional. Lass die Abschaltung aus, solange der Start im gesperrten Standby nicht auf dem tatsächlichen Gerät funktioniert.

Bei Abweichungen reichen für die erste Einordnung Zeitpunkt, betroffener Bereich, erwartete und beobachtete Wirkung und der Fehlergrund aus der Diagnose. Gib keine Zugangsdaten, privaten Gesprächsverläufe oder vollständigen Standortdaten weiter.
