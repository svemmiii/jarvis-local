# FRIDAY Local

## v0.2.2 · Arbeitsstand 32 vom 13. Dezember 2026

[GitHub-Prüfung vom 13. Dezember 2026](docs/CI-FIX-v0.2.2-32.md) · Die Korrektur betrifft die Erkennung einer wiederkehrenden Dateiprüfsumme und ihre Berücksichtigung beim Packen. Der Code der Integration ist identisch mit Stand 32.

**Testversion für eine getrennte Installation.** Die vollständige Hauptsuite besteht auf beiden stabilen HA-Versionen mit je 1.892 Tests. Darin sind alle 1.841 früheren Testkennungen enthalten. B0202 ist korrigiert. Bei den sechs Kelvinfragen bleibt eine unbestätigte Zahl gesperrt. Die ursprüngliche Wertung erreicht 992/998 einschließlich 66/66 englischer Einzelanfragen.

**Einstieg** · [Raspberry Pi und Docker, Sicherung und Wiederherstellung](docs/PI-DOCKER-v0.2.2-32.md) · [Prüfbericht](docs/TESTBERICHT-v0.2.2.md#arbeitsstand-32) · [Sprachfälle](docs/SPRACHTEST-v0.2.2-32.md) · [Zeitmessungen](docs/LEISTUNG-v0.2.2-32.md) · [Offene Abnahme](docs/FREIGABE-v0.2.2-32.md)

Diese ZIP enthält das vollständige Projekt. Für die spätere Praxisinstallation wird nur der Ordner `custom_components/friday_local` in die Testkonfiguration kopiert. Lasttests ausschließlich auf einem separaten Testsystem durchführen. Die Pi-Messung, echte Geräte, das reale Modell, unbekannte Anfragen und die gemeinsame Auswertung stehen noch aus. Keine öffentliche oder produktive Freigabe.

**Seit Stand 31** gibt FRIDAY bei aufeinanderfolgenden Anfragen schon vor der Kontoprüfung die Ereignisschleife für andere HA-Aufgaben frei. Autorisiertes Stopp kann weiterhin sofort eingreifen. Auch bei einer Wiederholung genau am Ende der 120 Sekunden bleibt der ursprüngliche Schaltauftrag geschützt. Es sind keine neuen Einstellungen nötig. [Testergebnisse](docs/TESTBERICHT-v0.2.2.md#arbeitsstand-31) · [Vergleich auf dem Pi](docs/Pi-Vergleich-v0.2.2.md#vergleich-für-stand-31)

**Seit Stand 30** benötigt die Prüfung der Gerätedaten weniger CPU-Zeit. FRIDAY liest bei der aktuellen Prüfung weiterhin die Zuordnung aus Home Assistant und prüft die Berechtigungen. Sind alle Angaben unverändert, verwendet FRIDAY die bereits vorhandene Gerätebeschreibung erneut. Es gibt keine zusätzlichen Einstellungen oder Datenmigrationen. [Ergebnisse](docs/TESTBERICHT-v0.2.2.md#arbeitsstand-30) · [Prüfung auf dem Pi](docs/Pi-Vergleich-v0.2.2.md#vergleich-für-stand-30)

**Seit Stand 29** versteht FRIDAY direkte englische Schaltwünsche für eine eindeutig benannte Leuchte und passende Folgeanweisungen. Auch bei voller Modellwarteschlange kann FRIDAY für einen deutschen oder englischen Schaltwunsch einen erledigten Leseeintrag kompakt speichern. Alle laufenden und geschützten Einträge bleiben erhalten. [Prüfergebnisse](docs/TESTBERICHT-v0.2.2.md#arbeitsstand-29) · [Prüfung auf dem Pi](docs/Pi-Vergleich-v0.2.2.md#vergleich-für-stand-29)

**Seit Stand 28** führt das Prüfwerkzeug für den Pi die Kapazitäts-, Geschwindigkeits- und Lasttests nacheinander aus. Der Ergebnisbericht trennt verzögerte Automationen von langen Geräteabfragen. [Prüfergebnisse](docs/TESTBERICHT-v0.2.2.md#arbeitsstand-28)

**Seit Stand 27** wartet die persönliche Verwaltungsansicht beim Öffnen kurz auf eine bereits eingeplante Katalogaktualisierung. Das verhindert unnötige Konflikte kurz nach dem Start. Eine veraltete Ansicht kann weiterhin keine neueren Einstellungen überschreiben. Die [neue Lastdiagnose](docs/Pi-Vergleich-v0.2.2.md#vergleich-für-stand-27) ist nur in der Testumgebung aktiv. [Prüfergebnisse](docs/TESTBERICHT-v0.2.2.md#arbeitsstand-27)

**Seit Stand 26** sind eine sparsamere Aufbereitung langer Gesprächsverläufe und eine Korrektur bei Verlaufsabfragen. FRIDAY gibt abgeschlossene Datenbankabfragen bei Platzmangel sofort frei. Laufende Abfragen bleiben geschützt. [Prüfergebnisse und Einschränkungen](docs/TESTBERICHT-v0.2.2.md#arbeitsstand-26)

**Seit Stand 25** sind direkte Schaltwünsche wie „Ich möchte, dass du das Fensterlicht ausschaltest“ und der Folgebefehl „Die bitte gleich wieder ausmachen“. Bei einer Verneinung mit widersprüchlichem Timerabbruch bleibt der Timer erhalten. FRIDAY nennt bei eindeutigem Bezug den Timer und fragt nach. [Änderungen und Prüfergebnisse](docs/TESTBERICHT-v0.2.2.md#arbeitsstand-25)

**Seit Stand 24** sind die einheitliche Anzeige der Timerrestzeit und die erweiterten Prüfungen bei Überlast. Eine angebrochene Sekunde bleibt sichtbar, bis sie verstrichen ist. Das Pausieren erhält die exakte Restzeit. Wenn alle 512 Einträge belegt sind, kann für einen Schaltauftrag oder eine Bestätigung noch Platz aus einer abgeschlossenen Leseanfrage gewonnen werden. [30 Prüfungen auf dem Pi](docs/Pi-Vergleich-v0.2.2.md#kapazitätsprüfung-für-stand-24) · [Prüfergebnisse](docs/TESTBERICHT-v0.2.2.md#arbeitsstand-24) · [Freigabestand](docs/FREIGABE-v0.2.2-24.md)

**Seit Stand 23** kann bei 32 belegten Gesprächsplätzen der älteste abgeschlossene Kontext entfallen. Aktive Gespräche, offene Rückfragen und wartende Aufgaben bleiben geschützt. [Gespräche und Überlast](docs/BEDIENUNG-v0.2.2.md#bei-überlast)

**Seit Stand 21** ist eine schnellere Vorauswahl für Fragen nach CO₂, Luftfeuchtigkeit und Temperatur. FRIDAY prüft die Freigabe und den aktuellen Wert weiterhin bei jeder Frage. Wenn zwei Ansichten gleichzeitig geöffnet sind, schützt FRIDAY die neuere Einstellung der Wartezeit vor dem Überschreiben. [Hinweise zur Bedienung](docs/BEDIENUNG-v0.2.2.md#gleichzeitige-änderungen) · [Zeitvergleich](docs/LEISTUNG-v0.2.2-21.md#direkter-vergleich-mit-stand-20)

**Seit Stand 20** sind weitere Formulierungen für Timer, verzögertes Ein- und Ausschalten und das Überarbeiten von Geschichten. FRIDAY versteht zusätzliche Suchwünsche und fragt vor dem Abruf nach deiner Freigabe. Bei „Senke sie auf 31 Prozent“ prüft FRIDAY kurz vor dem Senden, ob die Leuchte noch eingeschaltet und hell genug ist. [Beispiele](docs/BEDIENUNG-v0.2.2.md#timer-und-folgeaufträge) · [Offene Sprachfälle](docs/FEHLER-v0.2.2-24.md)

**Seit Stand 19** sind kürzere Abläufe für eindeutige Fragen nach dem Zustand einer Leuchte. Beim Raumwechsel kann FRIDAY dieselbe Messgröße neu abfragen. Auch Rückfragen nach dem Ladestatus oder nach den aktuellen Werten des eigenen Handys werden besser erkannt. Die Freigaben werden erneut geprüft. Bei fehlendem Gerätebezug klärt FRIDAY Rückfragen zur Helligkeit und Farbtemperatur lokal. [Beispiele](docs/BEDIENUNG-v0.2.2.md#messwerte-im-gespräch-abfragen) · [Offene Sprachfälle](docs/FEHLER-v0.2.2-24.md)

**Seit Stand 18** sind weitere Lichtbefehle mit Raumangabe sowie Rückfragen zur Auswahl gleichnamiger Leuchten. Eine veraltete Auswahl darf nach einer Änderung des Geräteverzeichnisses keine Schaltung auslösen. Einen noch offenen Schaltauftrag kannst du im selben Gespräch mit „Nimm den Schaltauftrag zurück“ stornieren. [Beispiele und Grenzen](docs/BEDIENUNG-v0.2.2.md#leuchten-auswählen-und-pläne-zurücknehmen)

**Seit Stand 17** gibt es weitere Formulierungen für lokale Berechnungen, Lichtabfragen und Timer. Bei „Schlag im Netz unter Sägefisch nach“ zeigt FRIDAY den Begriff zur Bestätigung an. Für diese Funktion muss die Wikipedia-Suche in den Einstellungen aktiviert sein.

**Seit Stand 16.** Themenwechsel beenden den persönlichen Gerätebezug. Nach einer Geräteauswahl versteht FRIDAY auch „Nummer zwei“. Der neue Sprachversuch zeigt erhebliche Lücken bei freier Formulierung.

**Seit Stand 15.** Bei zwei gleichnamigen Leuchten kannst du auf eine nummerierte Rückfrage mit „Nr. 2“ oder „die zweite“ antworten. FRIDAY prüft die ursprüngliche Schreibweise vor dem Schalten. Für aktuelle Messwerte entfällt ein Teil der Arbeit für historische Abfragen. Die Grenzen für Speicher, Anfragen und Reaktionszeiten bleiben gleich.

FRIDAY verwirft mehrdeutige Zustimmungen. Ein fragendes „Ja？“ oder ein zitiertes „okay ‚Ja‘“ gibt keine Aktion frei. Nach dem Dimmen kannst du im selben Gespräch „Wie hell ist sie?“ fragen. Die Antwort verwendet den aktuellen Zustand der Leuchte. Auch die Farbtemperatur, die Lautstärke und die Restzeit eines Timers lassen sich abfragen. [Beispiele und Grenzen](docs/BEDIENUNG-v0.2.2.md#rückfragen-zu-aktuellen-werten)

FRIDAY prüft Duplikate vor der Vergabe von Gesprächsplätzen. Neutral formulierte Fragen nach dem Handyakku können im persönlichen Assist-Chat beantwortet werden. Bei einem bloßen Zustandswunsch wie „Ich hätte das Fensterlicht gerne eingeschaltet“ fragt FRIDAY weiterhin nach.

Die [aktuellen Lastmessungen](docs/LEISTUNG-v0.2.2-26.md) zeigen, wie schnell die übrigen Automationen unter Last reagieren und wann die Kapazitätsgrenzen greifen. Ein [Vergleich für den Pi 5](docs/Pi-Vergleich-v0.2.2.md) ist vorbereitet.

Unter **System & Diagnose** siehst du nach einer freiwilligen Testaufzeichnung, wie lange lokale Antworten, bestätigte Schaltungen und Modellantworten gedauert haben. Die [Anleitung](docs/BEDIENUNG-v0.2.2.md#antwortzeiten-ablesen) erklärt die Werte und Grenzen.

Fehlt bei einer einfachen Erinnerung die Zeiteinheit, kannst du sie im selben Gespräch ergänzen. Sind mehrere Timer gemeint, zeigt FRIDAY eine nummerierte Liste mit Zeitangaben. Wenn sich ein Eintrag während der Rückfrage ändert, musst du ihn erneut auswählen.

Bei einem eindeutigen Lichtbefehl mit falsch geschriebener Einheit kann FRIDAY jetzt gezielt nach „Prozent“ oder „Kelvin“ fragen. Bei fehlenden Zeitangaben bleibt die Auswahl an das ursprüngliche Gerät gebunden. Die [Dialogbeispiele](docs/BEDIENUNG-v0.2.2.md#eine-rückfrage-beantworten) erklären, wann der vollständige Auftrag erneut nötig ist.

## Vorversionen

Ein lokaler Assist-Agent für Home Assistant. FRIDAY liest freigegebene Messwerte, vergleicht Räume, bedient eindeutig zugeordnete Geräte und führt persönliche Timer. Deutsch und Englisch sind enthalten. Die lokale Steuerung und der HA-Recorder funktionieren auch ohne Sprachmodell.

**v0.2.1 · Privater Testbuild für Home Assistant ab 2026.11.0.** Die Abnahme auf dem Referenzgerät und einer unabhängigen Installation steht noch aus. [Bedienung und Rückweg](docs/BEDIENUNG-v0.2.1.md) · [Testbericht](docs/TESTBERICHT-v0.2.1.md) · [Einstellungen im Vergleich](docs/EINSTELLUNGEN-v0.2.0-bis-0.2.1.md)

## Update von v0.2.0

1. Sichere Home Assistant einschließlich der Konfiguration und des Speichers. Ersetze den Ordner `custom_components/friday_local` vollständig und starte HA neu. Behalte den vorhandenen Integrationseintrag.
2. Öffne **FRIDAY Local → Übersicht**. Bei einer offenen Übernahme führt der Hinweis zu **Geräte & Zugriff → Automatische Gerätefreigabe**. Prüfe „Vorhandene Geräte übernehmen“ und die Vorschau. Die Bestätigung erweitert den Zugriff nur im angezeigten Umfang. Individuelle Sperren bleiben wirksam.
3. Prüfe unter **Personen & Geräte** deine Companion-Geräte und in Assist einen bekannten Messwert sowie eine bestehende Sperre. Für die neuen Auswertungen ist unter **Persönlichkeit & Lernen → Gewohnheiten** eine ausdrückliche Zustimmung erforderlich.

## Neuinstallation

Den Ordner `custom_components/friday_local` in das Konfigurationsverzeichnis kopieren, HA neu starten und unter **Einstellungen → Geräte & Dienste → Integration hinzufügen** **FRIDAY Local** wählen. Die automatische Gerätefreigabe lässt sich bei der Einrichtung anhand einer Vorschau prüfen und bestätigen. Aktive persönliche HA-Konten werden anschließend direkt erkannt. Sonderregeln, gemeinsame Sprachgeräte und das lokale Sprachmodell sind optional.

In **Einstellungen → Sprachassistenten** FRIDAY Local als Gesprächsagent auswählen. STT, TTS und Wake Word bleiben in der HA-Pipeline. Das Zahnrad am Integrationseintrag öffnet den nativen Konfigurationsdialog. Über die Seitenleiste verwaltest du Geräte, Sicherheit und deine eigenen Zeitaufträge und Gedächtniseinträge. [Installationsanleitung](docs/INSTALLATION.md)

## Beispiele

| Eingabe | Verhalten bei passender Freigabe |
| --- | --- |
| „Wie hoch ist das CO₂ im Wohnzimmer?“ | Liest die Innenraumkonzentration in ppm. „Und in ppm?“ liest denselben Sensor neu. |
| „Welcher Raum ist am wärmsten?“ | Vergleicht plausible Raumtemperaturen. Gleichstand und erkannte Datenlücken werden benannt. |
| „Ist das Licht im Flur an?“ | Liest den Zustand. Ein gleichnamiges Ziel in einem anderen Raum kann über eine Rückfrage aufgelöst werden. |
| „Schalte das Licht im Wohnzimmer aus.“ → „Und die Küche?“ | FRIDAY fragt, ob du den Zustand wissen oder dort ebenfalls ausschalten möchtest. „Nur den Zustand“ liest das Küchenlicht, „Auch ausschalten“ schaltet es. |
| „Stelle das Flurlicht auf 35 Prozent.“ | Prüft Steuerrecht und Dimmbarkeit und wartet auf die Rückmeldung von HA. |
| „Regnet es heute Abend?“ | Liest die Stundenprognose für 18 bis 24 Uhr aus der freigegebenen Wetterquelle. Die Antwort nennt Ort, Quelle und verfügbare Niederschlags- und Temperaturwerte. |
| „Stelle einen Timer für mein Baguette für 7 Minuten.“ | „Wie lange braucht mein Baguette noch?“ nennt die Restzeit. „Verlängere ihn um 1,5 Minuten“ addiert 90 Sekunden. „Mach den Timer aus, FRIDAY“ beendet den zugeordneten Timer. |
| „Erinnere mich morgen um 18:00 an Müll rausbringen.“ | Speichert den Termin. Unklare Ortszeiten beim Wechsel der Sommerzeit führen zu einer Rückmeldung. |
| „Was meldet der Messfühler neben dem Sofa?“ | Kann das lokale Modell mit einer kleinen Auswahl erlaubter Quellen zum Zuordnen der Frage nutzen. Anschließend wird der Wert frisch aus HA gelesen. |
| „Wie hoch ist der Mount Everest?“ → „Und in welchem Land liegt er?“ | Das lokale Modell erhält vollständige, zum Thema passende Gesprächspaare des bestätigten Profils. |
| „Bring die Lampe beim Sofa zum Leuchten.“ | Das lokale Modell kann unter freigegebenen Geräten eines vorschlagen. FRIDAY nennt das Gerät und wartet auf ein ausdrückliches Ja. |
| „Was sind 25 mal 4?“ / „Wie viel sind 1.500 Watt in Kilowatt?“ | Berechnet 100 bzw. 1,5 kW lokal. |
| „Erzähl mir eine Geschichte.“ → „Noch eine.“ | Nutzt das konfigurierte lokale Modell. Bei fehlender Verbindung steht eine kleine lokale Sammlung bereit. |
| „Hey FRIDAY“ | Begrüßt im Textchat oder nach aktivierter Spracheingabe. Das physische Aktivierungswort wird separat am Sprachgerät eingerichtet. |

Das Eigentümerprofil kann einen Schlaf-Helper, einen DND-Sensor, GPS- oder Routerquellen zuordnen. Eine wochenalte Standortmeldung genügt FRIDAY nicht für „anwesend“. Ohne belastbare Beobachtungszeit bleibt die Bewertung unklar.

Unter **Konfigurieren → Sprachgeräte und Modellstart** lassen sich weitere Sprachgeräte, gemeinsame Raumtimer, Folgegespräche sowie eine eigene leise Piper-Ausgabe einrichten. Dort kannst du auch auswählen, welcher gebundene Satellit bei einer Modellanfrage dein lokales Startskript auslösen darf. Unter **KI & Sprache** können Administratoren die standardmäßig ausgeschaltete OlliteRT-Wartung einrichten. Auch für bestehende Stoppskripte ist nach dem Update eine ausdrückliche Freigabe mit geprüftem Wiederanlauf erforderlich. [Kaltstart und Tablet-Standby](docs/MODELLSTART.md) Unter **Wetterorte** ordnest du HA-Zonen ihre tatsächlichen Wetterquellen zu.

## Projektstand

- [Entwicklungsauftrag](docs/ENTWICKLUNGSAUFTRAG.md)
- [Architektur und Datenfluss](docs/ARCHITEKTUR.md)
- [Datenschutz, Berechtigungen und Grenzen](docs/SICHERHEIT.md)
- [Prüfverfahren und Pi-Messung](docs/PRUEFUNG.md)
- [Auftrag mit den 31 Punkten](docs/AUFTRAG-v0.1.2.md)
- [Entwicklungsauftrag für v0.1.3](docs/AUFTRAG-v0.1.3.md)
- [Entwicklungsauftrag für v0.2.0](docs/AUFTRAG-v0.2.0.md)
- [Entwicklungsauftrag für v0.2.1](docs/AUFTRAG-v0.2.1.md)
- [Aktueller Entwicklungs- und Testbericht](docs/TESTBERICHT-v0.2.1.md)
- [Änderungen](CHANGELOG.md)

Die Manifestlinks sind für `svemmiii/friday-local` vorbereitet. Den Inhalt des entpackten Archivs einschließlich `.github` ins Stammverzeichnis des eigenen Checkouts übernehmen. Falls im Checkout noch `custom_components/jarvis_local` liegt, diesen alten Quellordner im selben Commit als gelöscht erfassen. Beim bloßen Überkopieren blieben beide Integrationen im Repository. Vor dem eigenen Upload das Ziel prüfen. Der Stand ist für private Tests vorgesehen. Es wurde kein Tag erstellt.

## Lizenz und Mitarbeit

FRIDAY Local ist ein kostenloses Gemeinschaftsprojekt. Für den eigenen Projektcode gilt die **PolyForm Noncommercial License 1.0.0** (`PolyForm-Noncommercial-1.0.0`). Du darfst ihn privat und für andere von der Lizenz erlaubte nichtkommerzielle Zwecke verwenden, verändern und weitergeben. Bei Weitergabe gehören der Lizenztext oder dessen URL sowie erforderliche Hinweise dazu. Der Verkauf einer abgeleiteten kommerziellen Version braucht eine gesonderte Erlaubnis. Für die in der Lizenz bezeichneten gemeinnützigen und öffentlichen Organisationen gelten deren ausdrückliche Bestimmungen. Das Projekt ist *Source Available*. Separat installierte Projekte wie Home Assistant und Piper behalten ihre eigenen Lizenzen.

Der ursprüngliche Urheberrechtshinweis gehört zur Weitergabe. [Verbindlicher Required Notice](custom_components/friday_local/NOTICE)

[Verbindlicher englischer Lizenztext](LICENSE) · [PolyForm-Projekt](https://polyformproject.org/licenses/noncommercial/1.0.0) · [Open Source Definition](https://opensource.org/osd)
