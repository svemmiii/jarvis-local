# FRIDAY Local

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
