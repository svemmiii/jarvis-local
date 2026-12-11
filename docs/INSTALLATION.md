# Installation und Bedienung

## Neuinstallation auf HA Container

Im gemounteten Konfigurationsverzeichnis des Home-Assistant-Containers liegt die `configuration.yaml`. Der Zielpfad **im Container** ist `/config/custom_components/friday_local/manifest.json`. Auf dem Docker-Host den dazugehörigen Bind-Mount verwenden. Den Ordner der Integration aus dem entpackten Archiv kopieren und den HA-Container neu starten. Anschließend unter **Einstellungen → Geräte & Dienste** die Integration hinzufügen. Weitere Container sind für den lokalen Kern entbehrlich.

Nach Veröffentlichung eines passenden GitHub-Repositorys lässt es sich unter **Einstellungen → Marketplace** als benutzerdefiniertes Repository vom Typ **Integration** hinzufügen. Dort die tatsächliche Repository-URL einsetzen. Das ZIP enthält Quellcode, Tests und Arbeitsunterlagen. Für die manuelle HA-Installation genügt der Domainordner. Die Aufnahme in den öffentlichen Katalog und der GitHub-Release stehen aus. [Offizielle Marketplace-Anleitung](https://www.home-assistant.io/integrations/marketplace/)

## Update von v0.1.2

[Konfiguration sichern und Code ersetzen](MIGRATION.md). Der bestehende Eintrag bleibt erhalten. Unter **Konfigurieren → Lokales Sprachmodell** die normale Frist, den Kaltstartschalter und die Kaltstartfrist kontrollieren. Ein leeres Schlüsselfeld beim Bearbeiten behält den gespeicherten Schlüssel. Beim Wechsel des Servers die Zugangsdaten prüfen. Die Seitenleiste zeigt das wirksame Modell und beide Fristen.

## Persönliches Konto einrichten

1. Als Administrator **Einstellungen → Geräte & Dienste → FRIDAY Local → Konfigurieren → Profile, Sprachgeräte und Zustellung** öffnen. Unter **Persönliches Konto bearbeiten oder hinzufügen** das aktive HA-Konto auswählen und weitergehen.
2. **Profil aktiv** setzen. Optional Namen, Anrede und Sie-Form eintragen. Das Konto erhält nur ausdrücklich erteilte Rechte. Für die Steuerung sind Lesen, Steuern, die einzelne Entitätsfreigabe und die HA-Berechtigungen erforderlich. Die Stilregler gelten global.
3. **Timer** und **Erinnerungen** einzeln erlauben. Unter **Privates Handy** den Companion-Benachrichtigungsdienst des Kontos wählen. Fehlende Ziele zuerst in HA einrichten. FRIDAY weicht für andere persönliche Konten nicht auf das Handy des Eigentümers aus. Das Profil kann ausschließlich die eigenen privaten Aufträge verwalten.
4. Optional eigene Handy- und Tablet-Akkusensoren zuordnen und unabhängig davon Lesen freigeben. Änderungen speichern. In der Seitenleiste unter **Wirksame Rechte für** das Konto auswählen und gespeicherte Regeln mit den wirksamen Rechten vergleichen. Die Auswahlkästchen der Tabelle markieren Zeilen für die nächste Aktion.
5. Als Nutzer dieses Kontos im Assist-Textchat „Wie heiße ich?“ und „Was kannst du?“ prüfen. Einen kurzen benannten Timer anlegen, die Restzeit abfragen und die Zustellung am richtigen Handy prüfen. Beim Eigentümer gilt weiterhin die zentrale Freigabe mit je einem zusätzlichen Schalter für Timer und Erinnerungen. Gemeinsame Sprachgeräte haben einen eigenen eingeschränkten Zugang.

## Update von v0.1.0 oder v0.1.1

Zuerst ein vollständiges HA-Backup anlegen. Die Domain wurde geändert. Der vorhandene Einrichtungseintrag, seine Optionen, die Freigaben und aktive Timer werden mit dem Offline-Werkzeug übernommen. [Schritt für Schritt für HA Container](MIGRATION.md)

## Geräte und Quellen freigeben

Die Standardansicht beginnt mit Bereichen und darin gruppierten Geräten. Über **Geeignete Entitäten zum Lesen freigeben** werden die aktuell angezeigten Mitglieder einer Gruppe geprüft. Die Vorschau zählt geprüfte, bereits passende, geänderte und übersprungene Einträge. Helfer stehen je Bereich in einer eigenen Gruppe. Zum Ausschließen eine einzelne Entität auswählen und **Einzeln sperren, auch bei Massenfreigabe** bestätigen. Für die spätere Wiederfreigabe dieselbe Entität einzeln zum Lesen freigeben.

Gespeichert und wirksam können unterschiedliche Zahlen sein. Zusätzlich zur gespeicherten Freigabe braucht der aktuelle Zugang ein passendes Profil, aktuelle HA-Rechte und dieselbe registrierte Geräteidentität. Unter **Konfigurieren → Profile, Sprachgeräte und Zustellung** können aktive HA-Konten ausdrücklich Leserecht erhalten. Für manuelle Steuerung muss das Konto zusätzlich unter den Steuerkonten stehen und die betreffende Entität braucht eine eigene manuelle Freigabe. Geschützte persönliche Quellen bleiben dem bisherigen Eigentümerpfad vorbehalten. Die Nutzerkennung stammt aus dem HA-Kontext. Anonyme Textaufrufe übernehmen keine persönlichen Rechte.

Durch Antippen des Entitätsnamens öffnet sich die Detailansicht. Eine eigene Bezeichnung und ein korrigierter Raum lassen sich pro Entität speichern. Ein leeres Feld stellt die automatische Auswahl wieder her. Über den Filter **Zuordnung** sind unbekannte und widersprüchliche Einträge auffindbar. Für getrennte Standorte kann ein HA-Label wie `Standort: Ferienwohnung` an einem Gerät oder Bereich hängen. Unter **Diagnose** lässt sich der Puffer einschalten, aktualisieren und als JSON herunterladen.

Die Seitenleiste **FRIDAY Local** ist für HA-Administratoren sichtbar. Die Liste bietet Filter für Raum, Gerät, Integration, Domain, Geräteklasse, Label, Assist und FRIDAY-Rechte. Mehrere Einträge auswählen oder alle gefilterten Treffer übernehmen, Änderung wählen, Vorschau ansehen, bestätigen. „Alle lesen“ und der Assist-Import gelten für die bei der Bestätigung geprüfte Auswahl. Später hinzugefügte Geräte brauchen eine eigene Freigabe.

Für eine Lampe die physische Last prüfen und manuelle Steuerung ausdrücklich bestätigen. Bei einem Schalter oder Lüfter zusätzlich den tatsächlichen Verwendungszweck angeben. Ältere unklassifizierte Steuerfreigaben für Schalter und Lüfter müssen neu bestätigt werden. Persönliche Quellen wie Tracker oder Aufgabenlisten einzeln auswählen und zuerst Lesen erlauben. Danach über „Sensorrolle ändern“ die Bedeutung und die Frist in Minuten festlegen. Geräteklasse, Einheit, Name und Gerätemetadaten reichen in vielen Fällen für die automatische Auswahl. Für einen Raumvergleich braucht FRIDAY einen eindeutigen Raumbezug. Er kann aus dem HA-Bereich, dem Gerät, einer eindeutigen Namenszuordnung oder einer bestätigten Korrektur stammen. Diagnostik- und Konfigurationsentitäten bleiben von der üblichen Bedienung ausgeschlossen.

## Gemeinsames Sprachgerät

Unter **Geräte & Dienste → FRIDAY Local → Konfigurieren** das gemeinsame Assist-Gerät und ein aktives, eingeschränktes HA-Benutzerkonto ohne Administratorrechte auswählen. Die Bindung bezieht sich auf das registrierte Gerät. Nach einem Geräteaustausch das neue Gerät bewusst zuordnen. Im Freigabepanel anschließend dem Sprachgerät ausdrücklich Lesen oder manuelles Steuern der gewünschten Entitäten erlauben. Das Eigentümerprofil im Textchat und das gemeinsam genutzte Sprachgerät besitzen separate Gesprächskontexte. Ein gesprochenes „Ich bin der Eigentümer“ erteilt keine Rechte.

Unter **Einstellungen → Sprachassistenten** einen eigenen Assistenten für FRIDAY einrichten. Agent **FRIDAY Local**, Sprache Deutsch, vorhandene Wyoming-Parakeet- und Piper-Einträge auswählen. „Lokale Behandlung bevorzugen“ für diese Pipeline deaktivieren. So erreicht der erste Lichtbefehl den Agenten und der Folgebefehl kennt sein Ziel. Bereits vorhandene benutzerdefinierte HA-Satztrigger können Sätze vor dem Agenten übernehmen. Den Zwei-Satz-Test zuerst im eigenen Assist-Textchat ausführen. Die physische Voice-PE-Abnahme steht aus. [Conversation-API](https://contributors.home-assistant.io/core/entities/conversation/)

### Folgegespräche und Gerätewechsel

Unter **Konfigurieren → Sprachgeräte und Modellstart** lassen sich zusätzliche Assist-Satelliten desselben eingeschränkten Kontos binden. Jeder Satellit und jeder zugehörige Lautsprecher braucht eine eigene geprüfte Zuordnung. Für Sprachansagen die beteiligten Entitäten einzeln zum Lesen freigeben.

Nach Prüfung des nativen Hörfensters auf dem Zielgerät die Option für natürliche Folgegespräche einschalten. FRIDAY setzt dann nach einer normalen Antwort auf dem anfragenden Satelliten `continue_conversation`. „Danke“, „Stopp“ und „Das war alles“ beenden die Unterhaltung. Die Obergrenzen liegen bei zehn Dialogwechseln und 120 Sekunden. Die Anschlussfrist des Agenten beginnt bei seiner Antwort und beträgt standardmäßig zehn Sekunden, einstellbar von fünf bis zwanzig. Längere Sprachausgaben können diese Frist aufbrauchen. Die tatsächliche Mikrofonlaufzeit steuert die Firmware. Ohne geprüfte Gerätefrist sind nur ausdrückliche Rückfragen voreingestellt. Beim Wechsel in einen anderen Raum aktiviert der Nutzer das dortige Gerät selbst.

Mit **Gesprächsbezug des Eigentümers fortsetzen** kann der nächste persönliche Assist-Kanal desselben authentifizierten Eigentümers einen eindeutigen Bezug übernehmen. Das Zeitlimit liegt bei höchstens 120 Sekunden. Für Wissen genügt ein einzelnes vorheriges Frage-Antwort-Paar. Bereits beantwortete Sensorfragen, abgeschlossene Schaltaufträge und eigene Timer werden vor einer Folgeaktion erneut auf ihre Berechtigung geprüft. Bei mehreren passenden Gesprächen fragt FRIDAY nach dem gemeinten Ziel oder Thema. Ausstehende Bestätigungen erfordern den ursprünglichen Dialog.

### Normale Antworten leise wiedergeben

Unter **Sprachgeräte und Modellstart** die bereits eingerichtete lokale Wyoming-TTS-Entität von Piper wählen und den **leisen Pegel** einstellen. Anschließend in der eigenen Assist-Pipeline **FRIDAY – lokale Ruheausgabe** als Sprachausgabe auswählen. Parakeet kann weiterhin die Spracheingabe liefern. Die Stimme kommt aus der gewählten Piper-Instanz. Der Wrapper senkt die Amplitude des Sprachsignals in Ruhe, im Schlaf und bei unbekanntem Status auf den eingestellten Wert ab. Der Standard beträgt 10 Prozent. Im bestätigten Wachzustand verwendet er den normalen Pegel. Andere Pipelines und der von Hand eingestellte Gerätepegel werden separat bedient. HA berücksichtigt den Pegel beim Zwischenspeichern der Ansage. Der gewählte Pegel gilt bei der Audiobereitstellung. Ein bereits an den Lautsprecher übergebenes Audiosignal lässt sich auf diesem Weg nachträglich nicht absenken. Ein Ausfall der gewählten TTS-Quelle beendet die Ausgabe.

### Wetterorte

Unter **Konfigurieren → Wetterorte** je HA-Zone eine bereits für diesen Ort eingerichtete `weather`-Entität auswählen und ihr Leserecht geben. Eine persönliche Standortauskunft braucht zusätzlich einen ausdrücklich zugeordneten eigenen Tracker mit Leserecht und der Rolle **GPS**. Bestehende Wetteranbieter in HA behalten ihre eigene Datenanbindung. FRIDAY reicht keine Trackerkoordinaten an externe Anbieter weiter.

Ein genannter Ort bzw. „zu Hause“ hat Vorrang. Ein frischer Tracker kann eine konfigurierte HA-Zone des Eigentümers auswählen. Fehlt für den belegten Aufenthaltsort die passende Quelle, fragt FRIDAY nach einem eingerichteten Ort. Bei fehlendem oder veraltetem Standort nennt die Antwort ausdrücklich das Zuhause. Auf gemeinsamen Sprachgeräten kommt die Heimatquelle zum Einsatz. Bei mehreren lokalen Wetterentitäten die Heimatquelle ebenfalls zuordnen.

## Optionale KI

Unter **Konfigurieren → Lokales Sprachmodell** die private IP-Adresse des **eigenen** Servers mit Port und optional `/v1` sowie die genaue Modell-ID und bei Bedarf den API-Schlüssel eintragen. Im Ersteinrichtungsdialog kann FRIDAY die Modellliste abrufen. Für Server ohne Listen-Endpunkt gibt es die manuelle Modellwahl mit ausdrücklichem lokalen Generierungstest. DNS-Namen werden im lokalen Profil nicht akzeptiert. Der Start von Home Assistant und bekannte lokale Befehle lösen keine Modellanfrage aus.

Für Standby oder ausgelagerte Modelle das Kaltstartprofil aktivieren. Ein optionales Paar gebundener Start- und Stoppskripte sowie die Ruhefrist gehören unter **Sprachgeräte und Modellstart**. [Zeitbudgets, Android-Grenzen, Zwischenmeldungen und Beispielabläufe](MODELLSTART.md)

**Modellstart vom Sprachgerät freigeben.** Ordne unter **Konfigurieren → Profile, Sprachgeräte und Zustellung** dem primären Sprachgerät ein aktives Gastkonto ohne Administratorrechte zu. Öffne **Sprachgeräte und Modellstart**, binde bei Bedarf weitere Satelliten und wähle das Startskript aus. Markiere im Feld **Gebundene Sprachgeräte, die das Startskript auf Modellanfrage auslösen dürfen** nur die gewünschten Geräte und speichere. Das Gastkonto braucht in HA Steuerrechte für den jeweiligen Satelliten und das Skript. FRIDAY übergibt dem Skript keine Variablen. Ein Wechsel von Gastkonto, Geräteidentität, Skript oder Serveradresse erfordert eine neue Freigabe. Für eine geänderte Serveradresse zunächst das bisherige Startskript entfernen und speichern. Die Geräteauswahl ist anfangs leer.

Im persönlichen Assist-Dialog erhält das lokale Modell für eine passende Folgefrage bis zu sechs vorherige, vollständige Frage-Antwort-Paare aus dem HA-ChatLog. Das Eingabebudget kann den Ausschnitt verkürzen. Auf dem gebundenen gemeinsamen Sprachgerät ist der Verlauf auf geprüfte öffentliche Sachfragen und kurze passende Folgefragen begrenzt. Geräte- und Timeraufträge behalten eigene, kurzlebige Zielreferenzen. Für unscharfe Schaltbefehle vergleicht FRIDAY den lokalen KI-Vorschlag mit seiner eigenen Zielauswahl und nennt den Gerätenamen zur Bestätigung.

OpenAI ist separat und standardmäßig abgeschaltet. Für den externen Versand verwendet diese Version einen begrenzten, lokal geprüften Katalog von Sachfragen, etwa zu Photosynthese oder Mount Everest. Andere Freitexte und personenbezogene Inhalte bleiben lokal. Vor dem Versand nennt FRIDAY die Frage, das Modell und die Kostenschätzung. Erst ein frisches Ja im selben Eigentümerdialog gibt diese eine Frage frei. Unter Einbezug der vom Anbieter gemeldeten Tokenzahlen berechnet FRIDAY die geschätzten Kosten mit deinen hinterlegten Preisen. Verbindlich abgerechnet wird beim Anbieter.

## Timer, Erinnerungen und Aufgabenlisten

Im Eigentümerprofil Timer und Erinnerungen aktivieren. Als privaten Zustellweg den passenden Companion-Dienst wählen. Für die Sprachausgabe den gebundenen Satelliten einzeln zum Lesen freigeben und die Ansage im Profil aktivieren. Ein verfügbarer freigegebener Sprachweg genügt zur Timeranlage. Das Handy ist der Ersatzweg für eine bei Fälligkeit ungeeignete Sprachumgebung. Die Systemlautstärke des Handys und sein Nicht-stören-Modus bleiben Sache des Companion-Benachrichtigungskanals.

Für eine leise Timeransage den Mediaplayer desselben physischen Satelliten binden, einzeln zum Lesen freigeben und einen vor Ort geprüften Pegel auswählen. Es gibt vier digitale Peak-Pegel (5, 10, 15 und 20 %). Während der Ruhezeit kann der Satellit einen vorbereiteten kurzen Sprachclip ohne Vorankündigung wiedergeben. Die eingestellte Gerätelautstärke bleibt unter deiner Kontrolle. Namen und persönliche Erinnerungsinhalte enthält der leise Clip nicht. Bei ungeeigneter oder unbekannter Ausgabesituation nutzt FRIDAY den gebundenen Handy-Ersatzweg, sofern eingerichtet. Eine physisch gehörte Lautstärke lässt sich erst am Aufstellort beurteilen.

Für einen gemeinsam genutzten Satelliten zusätzlich gemeinsame Timer erlauben und die HA-Rechte seines Gastkontos prüfen. Wer **gemeinsame Raumtimer** aktiviert, macht die Namen neu angelegter gemeinsamer Timer auf den aktuell gebundenen Geräten zugänglich. Eine Änderung der Gruppe hebt den raumübergreifenden Zugriff auf zuvor angelegte Timer auf. Bei einer Mehrdeutigkeit nennt FRIDAY die Kandidaten mit Raum. Auch bei einer Verwaltung aus dem Bad bleibt die Küche das Ansageziel eines dort erstellten Timers. Persönliche Erinnerungen gehören dem jeweiligen authentifizierten Konto und benötigen eine eigene Berechtigung.

Für eine generische Timeransage kann wahrscheinliche Anwesenheit genügen. Bei fehlenden Ortsdaten kann ein in den letzten 30 Minuten von HA über das zugeordnete Sprachgerät empfangener Timerauftrag herangezogen werden. Abwesenheit und widersprüchliche Ortsdaten blockieren diesen Ersatz. Einem über die normale Benutzer-API mitgegebenen Gerätenamen kommt dafür kein Beweiswert zu. Bei einer eingerichteten Schlaf- oder Ruheregel und unbekanntem Status erfolgt die Zustellung über den konfigurierten privaten Ersatzweg. Für persönliche Erinnerungen verlangt die Sprachausgabe bestätigte Anwesenheit und Wachzustand.

Zeitangaben richten sich nach der Dialogsprache. „1.000 Sekunden“ auf Deutsch und „1,000 seconds“ auf Englisch ergeben jeweils 16 Minuten und 40 Sekunden. „1,5 Minuten“ auf Deutsch ergibt 90 Sekunden. „1 000 Sekunden“ ergibt ebenfalls 16 Minuten und 40 Sekunden. „1 Stunde und 0 Minuten“ ergibt genau eine Stunde. Bei „Timer für 1.00 Sekunden“ fragt FRIDAY im deutschen Dialog nach. Wiederhole dann den ganzen Auftrag, zum Beispiel „Timer für tausend Sekunden“. Ein einzelnes „Ja“ legt keinen Timer an und ändert keinen laufenden Timer. Für einen unbenannten Timer funktionieren auch „Stelle bitte einen Timer für 7 Minuten“, „Timer für 10 Sekunden, bitte“, „Timer für 5 Minuten, bitte?“ und „Kannst du einen Timer für 7 Minuten stellen?“.

- „Stelle einen Timer für mein Baguette für 7 Minuten.“
- „Wie lange braucht mein Baguette noch?“
- „Verlängere ihn um zwei Minuten.“
- „Mach den Timer aus, FRIDAY.“
- „Verlängere den Baguette-Timer um 1,5 Minuten.“
- „Erinnere mich morgen um 18:00 an Müll rausbringen.“

Zentrale FRIDAY-Timer verwenden UTC und werden nach HA-Neustarts wieder eingeplant. Bei Fälligkeit prüft FRIDAY das gebundene Ziel, Anwesenheit und Ruhe erneut. Ist bereits eine Ansage oder ein Versand mit unklarem Ausgang ausgelöst worden, dokumentiert FRIDAY den Zustand. Ein erneuter Versuch könnte die Meldung verdoppeln. „Timer Quittungen“ fragt die Belege ab. Ein erfolgreicher HA-Dienstaufruf dokumentiert die Übergabe. Für Aufgaben die eigene HA-To-do-Liste freigeben, ihr die Rolle Aufgabenliste zuordnen und das Ergänzen im Eigentümerprofil aktivieren. Dann funktioniert etwa „Setze Milch auf die Einkaufsliste“.

## Anwesenheit und Ruhe

Die Profilbewertung aktivieren und passende Lesequellen einzeln zuordnen. Einen ausdrücklich für Schlaf bestimmten Helper auf die Rolle **Schlaf-Helper**, den Handy-DND-Sensor auf **Nicht stören** setzen. DND zeigt Ruhebedarf an. Als Schlafnachweis dient der konfigurierte Schlaf-Helper. Persönliche Statusentitäten können in HA bewusst aktiviert werden. HA kann aktivierte Entitäten im Recorder erfassen.

Einen Companion-Tracker der Rolle GPS und einen FRITZ!-Tracker der Rolle Router zuordnen. Eine aktuelle echte GPS-Messzeit kann den Standort bestätigen. Bei Companion-Entitäten ohne Messzeit nutzt FRIDAY Änderungen der Position oder Zone als Geräteindiz. Ein restaurierter Standort oder ein neuer Akkustand erzeugt allein keine neue GPS-Beobachtung. Bei FRITZ! zählt die belegte Erreichbarkeit. Die zugehörige Person und ihr tatsächlich verwendeter Tracker brauchen jeweils eine eigene Lesefreigabe. Ist eine Quelle überaltert, läuft ihre Aussagekraft aus. Die letzte gesicherte Beobachtung kann weiterhin mit ihrem ursprünglichen Zeitpunkt angezeigt werden.

„Ich bin zu Hause“ und „Ich bin abwesend“ setzen eine persönliche Korrektur für vier Stunden. „Anwesenheitskorrektur löschen“ beendet sie. Ein erkanntes Handy ist ein Indiz für die Anwesenheit der Person. Ruhezeit, DND und Schlafstatus können daher unabhängig davon die Zustellung ändern.

## Ressourcenschutz und Fehlersuche

Unter den allgemeinen Optionen kann der Ressourcenschutz aktiviert werden. Aktive Anfragen stoßen bei Bedarf im Hintergrund eine Messung von RAM, CPU-Zählern und freiem Speicher am HA-Konfigurationspfad an. Lokale Gerätebefehle müssen die Messung nicht abwarten. Unter 512 MiB freiem RAM werden optionale Verlaufspaare für Gerätewechsel und ältere Diagnoseeinträge freigegeben. Die Messung wird für 30 Sekunden wiederverwendet. Bei knappen Ressourcen pausieren neue KI-Anfragen. Lichtbefehle und Fälligkeiten nutzen ihren lokalen Pfad weiter. Der Diagnoseexport nennt unter anderem Modellstatus, gemeldete Tokenzahlen, Anfragen, Warteschlange und Gründe für eine Pause. Der optionale Ablauftrace enthält begrenzte technische Angaben. Die lokalen Stilregler haben eine Vorschau mit fiktiven Beispieldaten.

## Aktualisieren, zurückrollen, entfernen

Vor einem Update ein HA-Backup erstellen. Die Integrationsdateien im Domainordner durch den gewünschten Stand ersetzen, HA neu starten und danach die vorhandenen Freigaben prüfen. Persistente Daten liegen außerhalb des Domainordners im HA-Speicher. Beim Zurückrollen auf eine inkompatible Datenversion das passende Backup wiederherstellen. Zugangsdaten können in HA-Backups enthalten sein.

Zum Entfernen den Konfigurationseintrag in **Geräte & Dienste** löschen. Dadurch werden eigene gespeicherte Freigaben, Timer, Erinnerungen, Zustellbelege und die Anwesenheitskorrektur dieses Eintrags gelöscht. Anschließend lassen sich die Programmdateien entfernen. Ein einfaches Neuladen erhält gespeicherte Daten.

## Aktivierungswort am Sprachgerät

Der Assist-Agent heißt FRIDAY. Das physische Aktivierungswort kommt aus der verwendeten Wake-Word-Engine. Für „Hey FRIDAY“ braucht das Gerät ein dafür geeignetes Modell und eine Firmware beziehungsweise Pipeline, die es auswählen kann. Auf dem Voice PE ist dieser Ablauf hardwareabhängig und offen. Ein bereits funktionierendes Aktivierungswort kann mit dem FRIDAY-Agenten weiterverwendet werden. [ESPHome Micro Wake Word](https://esphome.io/components/micro_wake_word/)
