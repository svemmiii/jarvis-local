# Einstellungen speichern

FRIDAY Local v0.2.3 · Stand 11 · 14. Dezember 2026

Öffne in der Seitenleiste **FRIDAY → Persönlichkeit & Lernen → Anrede & Erinnerungen**. Im oberen Abschnitt siehst du als Administrator die Regler und Eingabefelder. Sobald du einen Wert änderst, wird **Stil speichern** aktiv. Mit der Tastatur erreichst du den Knopf über die Tabulatortaste.

1. Stelle Humor, Antwortumfang, Förmlichkeit und Gesprächsinitiative ein. Du kannst auch Sie-Anrede, Anrede und Name ändern. Ein leeres Namensfeld bleibt leer.
2. Klappe bei Bedarf **Lokale Stilvorschau** auf. Das Beispiel verwendet eine erfundene Lampe. Dafür wird weder ein Gerät bedient noch ein Modell aufgerufen.
3. Drücke **Stil speichern**. Warte auf **Stil gespeichert.** Die sieben Angaben gelten gemeinsam als Vorgabe für die Integration. Persönliche Profilangaben können Vorrang haben. Die Häufigkeit der Anrede „Sir“ bleibt Gegenstand der Praxisprüfung.
4. Über **Gedächtniseinstellungen speichern** übernimmst du die beiden Schalter für dein eigenes Konto. Der Entwurf für den Stil bleibt dabei erhalten und umgekehrt. Ein deaktivierter Speicherknopf zeigt an, dass aktuell kein geänderter Wert in diesem Abschnitt vorliegt oder eine Übertragung läuft.

![Speicherbereiche in der schmalen Testansicht mit fiktivem Profil](abbildungen/v023/stil-mobil.png)

## Weitere Einstellungsbereiche

| Bereich | So übernimmst du die Änderung |
|---|---|
| Anrede & Erinnerungen | Für einen bearbeitbaren Eintrag **Speichern** wählen und den Text noch einmal prüfen. |
| Gewohnheiten | **Analysefreigaben prüfen und speichern** öffnen, den Umfang für dein Konto und gegebenenfalls für weitere Konten prüfen, dann **Bestätigen und speichern**. |
| Geräte & Zugriff | Auswahl treffen, **Änderungen prüfen und speichern** wählen, betroffene Geräte und Rechte kontrollieren und die beabsichtigte Änderung bestätigen. Bei einer erforderlichen Zusatzbestätigung bleibt der Abschluss bis zur Zustimmung gesperrt. |
| Automatische Gerätefreigabe | Ausnahmen einstellen, **Änderungen prüfen und speichern** wählen und nach der Auswirkungsprüfung bestätigen. |
| Personen & Geräte | **Gerätezuordnung speichern** für das jeweilige Gerät. Die Eigentumsprüfung bleibt ein eigener Schritt. |
| Gerätedetails | Eigene Bezeichnung und Raum mit **Zuordnung speichern** übernehmen. Die automatische Zuordnung allein erlaubt keine manuelle Änderung. |
| Gruppen & Abhängigkeiten | **Änderungen prüfen und speichern** öffnet die Prüfung. Erst nach Bestätigung wird der Vorschlag angewendet. Unter den weiteren Optionen hat **Wartezeit speichern** einen eigenen Geltungsbereich. |
| KI & Sprache | Die Recherchefreigabe vor dem Speichern prüfen und bestätigen. Die Wartung separat über **Wartung speichern** mit den erforderlichen Zustimmungen übernehmen. |

Statusanzeigen, Tabellenfilter und Protokollansichten enthalten keine dauerhaft zu speichernden Formularwerte. Einzelaktionen wie Pausieren und Abbrechen behalten ihre eigene Beschriftung. Die Dialoge unter **Einstellungen → Geräte & Dienste → FRIDAY Local → Konfigurieren** werden weiterhin von Home Assistant dargestellt. Dort schließt du die Eingabe mit dem von HA angezeigten Abschlussknopf ab.

## Wenn etwas schiefgeht

- Bei nicht bestätigter Übertragung erscheinen die Eingaben weiterhin als Entwurf. Prüfe die Verbindung und den gespeicherten Stand, bevor du es erneut versuchst. FRIDAY wiederholt keinen Auftrag automatisch.
- Hat sich die Ansicht zwischenzeitlich geändert, notiere deine gewünschten Werte und aktualisiere sie. Die vorherige Eingabe wird bei bestätigtem Verwerfen nicht wiederhergestellt.
- Im Stil- und Gedächtnisbereich bleibt der jeweils andere Entwurf erhalten. Bei anderen Formularen, die die gesamte Seite neu aufbauen, warnt FRIDAY vor dem Verwerfen weiterer Änderungen. Beim Wechsel der Oberfläche oder einem Neustart können ungespeicherte Eingaben verloren gehen.
- Wenn du als Administrator nur die alte Vorschau siehst, prüfe die installierte Fassung und lade die Browserseite vollständig neu. Alte Arbeitsstände tragen ebenfalls die Manifestversion 0.2.3.

## Getrennte Testinstallation und Wiederherstellung

Sichere vor dem Update die vollständige Testinstallation einschließlich Konfiguration, Integrationscode, Konten, Registry, privater Speicher und bei Bedarf Recorder. Bewahre Sicherung, Wiederherstellungsschlüssel und bisherige ZIP getrennt auf. Prüfe laufende Timer und geplante Aufgaben.

Bei HA Container kannst du mit `docker inspect home-assistant --format '{{range .Mounts}}{{println .Source .Destination}}{{end}}'` den zum Pfad `/config` gehörenden Hostordner prüfen. Verwende den tatsächlichen Namen deines Testcontainers. Stoppe den Testcontainer vor dem Austausch. Ersetze ausschließlich den Integrationsordner `/config/custom_components/friday_local` vollständig durch den gleichnamigen Ordner der Quell-ZIP. Die Datei `manifest.json` muss direkt darin liegen. Der vorhandene Konfigurationseintrag bleibt erhalten. Starte HA und prüfe Einstellungen, Rechte, Profile, Erinnerungen und Timer. Keine Testlast auf dem genutzten Heimserver.

Für den Rückweg den neuen Stand zusätzlich sichern. HA anhalten, die vollständige zusammengehörige alte Sicherung einschließlich Integrationscode und Daten wiederherstellen und HA starten. Kontrolliere Freigaben, laufende Aufträge und Zustellziele, bevor du Geräte erneut verbindest. Änderungen seit der Sicherung müssen getrennt beurteilt werden.

Für Home Assistant Green gilt der [eigene Laborablauf mit Rücksicherung](GREEN-v0.2.3-11.md). Die Green-App ist kein Installationspaket für die normale FRIDAY-Integration.
