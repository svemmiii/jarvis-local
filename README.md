# FRIDAY Local

Ein lokaler deutsch- und englischsprachiger Assist-Agent für Home Assistant. Im selben Gespräch schaltet „Und jetzt wieder aus“ genau die Geräte aus, deren Einschalten FRIDAY zuvor bestätigt hat. Dafür braucht er weder ein Sprachmodell noch einen zusätzlichen Container.

**v0.1.3 · Testversion für Home Assistant ab 2026.11.0.** [Update von v0.1.2 und Migration älterer Installationen](docs/MIGRATION.md) · [Testbericht mit offenen Hardwareprüfungen](docs/TESTBERICHT-v0.1.3.md)

**Für ein Update von v0.1.2** zuerst sichern, dann den Ordner `custom_components/friday_local` ersetzen und HA neu starten. Der vorhandene Einrichtungseintrag bleibt erhalten. Unter **Konfigurieren → Lokales Sprachmodell** die normale Frist (Vorgabe 30 s) und die bisherige Kaltstartwahl prüfen. Für ein persönliches HA-Konto unter **Profile, Sprachgeräte und Zustellung → Persönliches Konto bearbeiten oder hinzufügen** Timer und Erinnerungen einzeln freigeben und das eigene Handy auswählen. [Anleitung](docs/INSTALLATION.md)

## Neuinstallation

1. Aus diesem Repository den Ordner `custom_components/friday_local` in den gleichnamigen Unterordner der HA-Konfiguration kopieren und Home Assistant neu starten.
2. Unter **Einstellungen → Geräte & Dienste → Integration hinzufügen** nach **FRIDAY Local** suchen. Für den ersten Versuch die Einrichtung ohne Modell abschließen.
3. In der Seitenleiste **FRIDAY Local** öffnen. Eine harmlose Lampe auswählen, „Harmloses Gerät manuell steuern“ wählen, Vorschau und Bestätigung prüfen. Das berechtigt zunächst das Eigentümerkonto.
4. Eine eigene deutschsprachige Assist-Pipeline anlegen, den Agenten auswählen und **Lokale Behandlung bevorzugen** dort ausschalten. Vorhandenes STT und TTS lassen sich weiterverwenden.
5. Als HA-Eigentümer im Assist-Textchat „Schalte das Licht im Flur an“ schreiben. **Flur** durch einen tatsächlich zugewiesenen Bereich ersetzen. Direkt im selben Chat „Und jetzt wieder aus“ schreiben.

Für eine erste Probe genügt ein zum Lesen freigegebener CO₂-Sensor. Frage im Assist-Textchat „Wie hoch ist der CO₂-Wert meiner Wohnung?“. Ein eindeutiger Sensor kann auch ohne HA-Bereich antworten. Unter **FRIDAY Local → Diagnose** lässt sich der Puffer direkt einschalten und als JSON herunterladen. Für denselben Versuch am Voice PE braucht das gebundene Sprachgerät eine eigene Lesefreigabe. **[Installation, Berechtigungen und Bedienung](docs/INSTALLATION.md)**

Das Zahnrad unter **Geräte & Dienste → FRIDAY Local** öffnet Profile, Sprache, Persönlichkeit und Modellkonfiguration. Die Seitenleiste gruppiert Freigaben nach Bereich und Gerät. Sie zeigt die gespeicherte Freigabe und das für das ausgewählte Profil wirksame Recht. In der Konfiguration lassen sich weitere persönliche HA-Konten gezielt zuordnen.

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

Unter **Konfigurieren → Sprachgeräte und Modellstart** lassen sich weitere Sprachgeräte, gemeinsame Raumtimer, Folgegespräche sowie eine eigene leise Piper-Ausgabe einrichten. Dort kannst du auch auswählen, welcher gebundene Satellit bei einer Modellanfrage dein lokales Startskript auslösen darf. Ein optionales Stoppskript kann den Server nach einer Ruhefrist beenden. [Kaltstart und Tablet-Standby](docs/MODELLSTART.md) Unter **Wetterorte** ordnest du HA-Zonen ihre tatsächlichen Wetterquellen zu.

## Projektstand

- [Entwicklungsauftrag](docs/ENTWICKLUNGSAUFTRAG.md)
- [Architektur und Datenfluss](docs/ARCHITEKTUR.md)
- [Datenschutz, Berechtigungen und Grenzen](docs/SICHERHEIT.md)
- [Prüfverfahren und Pi-Messung](docs/PRUEFUNG.md)
- [Auftrag mit den 31 Punkten](docs/AUFTRAG-v0.1.2.md)
- [Entwicklungsauftrag für v0.1.3](docs/AUFTRAG-v0.1.3.md)
- [Aktueller Entwicklungs- und Testbericht](docs/TESTBERICHT-v0.1.3.md)
- [Änderungen](CHANGELOG.md)

Die Manifestlinks sind für `svemmiii/friday-local` vorbereitet. Den Inhalt des entpackten Archivs einschließlich `.github` ins Stammverzeichnis des eigenen Checkouts übernehmen. Falls im Checkout noch `custom_components/jarvis_local` liegt, diesen alten Quellordner im selben Commit als gelöscht erfassen. Beim bloßen Überkopieren blieben beide Integrationen im Repository. Vor dem eigenen Upload das Ziel prüfen. Der vorgesehene Tag ist `v0.1.3`.

## Lizenz und Mitarbeit

FRIDAY Local ist ein kostenloses Gemeinschaftsprojekt. Für den eigenen Projektcode gilt die **PolyForm Noncommercial License 1.0.0** (`PolyForm-Noncommercial-1.0.0`). Du darfst ihn privat und für andere von der Lizenz erlaubte nichtkommerzielle Zwecke verwenden, verändern und weitergeben. Bei Weitergabe gehören der Lizenztext oder dessen URL sowie erforderliche Hinweise dazu. Der Verkauf einer abgeleiteten kommerziellen Version braucht eine gesonderte Erlaubnis. Für die in der Lizenz bezeichneten gemeinnützigen und öffentlichen Organisationen gelten deren ausdrückliche Bestimmungen. Das Projekt ist *Source Available*. Separat installierte Projekte wie Home Assistant und Piper behalten ihre eigenen Lizenzen.

Der ursprüngliche Urheberrechtshinweis gehört zur Weitergabe. [Verbindlicher Required Notice](custom_components/friday_local/NOTICE)

[Verbindlicher englischer Lizenztext](LICENSE) · [PolyForm-Projekt](https://polyformproject.org/licenses/noncommercial/1.0.0) · [Open Source Definition](https://opensource.org/osd)
