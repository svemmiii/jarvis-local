# Änderungen

## v0.2.1 · Privater Testbuild vom 12. Dezember 2026

- Die Oberfläche bündelt die Einstellungen in sechs Bereichen. Vorschau, Filter und Hinweise auf ungeklärte Geräte erleichtern die Bestandsübernahme. Persönliche Konten sehen die für sie verfügbaren Bereiche.
- Die Gerätefunktion eines Schalters kann getrennt vom Steuerrecht gepflegt werden. Eine Gruppenaktion berücksichtigt die vorhandenen Fähigkeiten und Rechte. Bei unerwartetem Zustand lässt sich ein Ein- oder Aus-Befehl einmal bewusst wiederholen.
- Companion-Zuordnungen unterscheiden fehlende Registrierungsdaten, widersprüchliche Konten, fehlende Leserechte und nicht verfügbare Sensoren. Persönliche Akkuanfragen bleiben lokal.
- Eine historische Auswahl behält Zeitraum und Auswertung. Folgefragen nach Zeitstempel, Tagesmittel und anderem Tag prüfen die Quelle erneut. Die neuen Gewohnheitsbereiche für Geräte und eigene Ankunft erfordern eine eigene Freigabe.
- Dialoge unterscheiden kreative Änderungen, persönliche Erinnerungen, Faktenvergleiche und offene Rückfragen. Die öffentliche Recherche zeigt den Suchbegriff vor der Übertragung und unterscheidet Netzwerk- und Ergebnisfehler.
- Optionale lokale OlliteRT-Wartung mit manueller Bestätigung, täglicher Planung und begrenzter Fehlerbehandlung. Auch vorhandene Stoppskripte benötigen nach dem Update eine erneute Freigabe und einen getesteten Wiederanlauf.
- [Bedienung und Migration](docs/BEDIENUNG-v0.2.1.md) und [Laborergebnisse mit offenen Punkten](docs/TESTBERICHT-v0.2.1.md).

## v0.2.0 · Vorabversion vom 11. Dezember 2026

- Die Rechtevorschau erfasst auch ältere Entitäten. Eine bestätigte Bestandsübernahme kann einer geeigneten Leuchte Steuerrechte geben. Sperren, individuelle Lesebeschränkungen, die Registry-Identität und die HA-Rechte gelten bei jeder Verwendung.
- Eigene Companion-Geräte lassen sich als Smartphone oder Tablet bestätigen. Anfragen nach Akku oder Ladezustand, die Primärauswahl und das Zustellziel beziehen sich auf das angemeldete Konto.
- FRIDAY zählt die tatsächlich steuerbaren Geräte, versteht Zeitaufträge bis zu einer Uhrzeit und prüft Helligkeit und Farbtemperatur gemeinsam. Bei Messwerten nutzt der Verlauf die Quellenbewertung der Liveabfrage. Folgefragen nach der Extremzeit verwenden den Recorder.
- Die Seitenleiste unterstützt bestätigte Leuchtengruppen und getrennte Freigaben für einen Versorgungsschalter. Für einen ausgewählten Schalter und eine Leuchte prüft FRIDAY auf Wunsch im Recorder, wie oft das Schalten und die Wiedererreichbarkeit der Leuchte zeitlich zusammenfielen.
- Persönlich aktivierte Gewohnheitsauswertungen nutzen Ereignisse aus dem Recorder. Die optionale Wikipedia-Recherche fragt vor der Übertragung nach dem konkreten öffentlichen Begriff. Der einstündige Diagnosetest und der Ergebnisexport erleichtern die Praxisabnahme.

## v0.1.4 · 11. Dezember 2026

- Nach einmaliger Zustimmung nutzen aktive HA-Konten geeignete Assist-Entitäten. HA-Rechte, persönliche Sperren, bestätigte Zwecke und die Bindung an die konkrete Geräteidentität gelten bei jeder Verwendung. Alte Installationen behalten zunächst ihre Freigaben.
- Die Seitenleiste zeigt eigene Fakten, Timer und Zeitaufträge. Die Verwaltung von Geräten und zentralen Berechtigungen ist HA-Administratoren vorbehalten.
- Lampen, Mediengeräte und Komfortlüfter melden ihre Fähigkeiten aus dem laufenden HA-Zustand. Eindeutige Zeitaufträge unterscheiden Dauer, Verzögerung und Uhrzeit. Eine unvollständige Zeitangabe löst keine sofortige Schaltung aus.
- Timer-IDs, Gerätebezüge, Raumvergleiche und der letzte Fehler stehen für Folgefragen bereit. Öffentliche Wissensdialoge und kreative Fortsetzungen greifen auf bereits ausgegebene Antworten zurück.
- Bestätigte Namen, Antwortstil, Gerätealiase und Notizen bleiben je Nutzer erhalten. Rückblicke nutzen vorhandene Recorder-Zustände und melden die Datenabdeckung.
- Der automatische Modellpfad prüft die Bereitschaft bei Bedarf. Warteschlange, Laden und Antwort teilen sich eine Frist. Die optionale Fortschrittsanzeige bleibt von der endgültigen Antwort getrennt.
- [Update und Rückweg](docs/MIGRATION.md), [Bedienung und Grenzen](docs/BEDIENUNG-v0.1.4.md), [Abnahmematrix](docs/TESTBERICHT-v0.1.4.md).

## v0.1.3 · 11. Dezember 2026

- Die lokale KI verwendet eine gemeinsame Zeitrechnung ab Eingang der Anfrage. Normale Fragen haben standardmäßig 30 Sekunden, Kaltstarts bei neuen Installationen 60 Sekunden. Eine explizite frühere Einstellung bleibt erhalten. Die Diagnose macht Statusannahmen, Fristen, Wartezeiten und Abbrüche sichtbar.
- Persönliche HA-Konten erhalten getrennte Optionen für Namen, Anrede, Lesen, Steuern, Timer, Erinnerungen, private Benachrichtigungen und Akkusensoren. Bestehende Konten erhalten keine zusätzlichen Rechte. Die Seitenleiste zeigt die wirksamen Rechte für das ausgewählte Profil.
- Schalter mit bestätigtem Zweck Beleuchtung lassen sich lokal als Lampen ansprechen. FRIDAY prüft den Istzustand, beobachtet die Rückmeldung von HA und fragt bei einem unbestätigten Folgeauftrag nach.
- Raumvergleiche unterscheiden aktuelle Raumwerte, technische Messungen, Sollwerte und abgeleitete Werte. Gleichrangige, abweichende Quellen und unsichere Differenzen werden benannt. Für Kontakte und Akkus gelten Gruppen- und Profilbezüge.
- Die Gesprächslogik trennt Rückfragen, abgeschlossene Antworten und kreative Fortsetzungen. Die Tests prüfen unter anderem den übermittelten Kontext, verzögerte HTTP-Antworten und den Neustart mit v0.1.2-Daten.
- [Updateanleitung](docs/MIGRATION.md) und [Testbericht](docs/TESTBERICHT-v0.1.3.md) mit den noch offenen Geräteprüfungen.

## v0.1.2 · 10. Dezember 2026

- Umbenennung zu FRIDAY Local mit eigener Domain, Panel, WebSocket-Namensraum, Speicher, Entitäten und Manifest. Ein Offline-Werkzeug sichert und übernimmt v0.1.0/0.1.1-Einträge samt Jobs und Profilen. Es unterstützt die bytegenaue Rücknahme vor Änderungen und eine Rückmigration des aktuellen Datenstands.
- Persönliche HA-Konten können ausdrücklich für Lesen und getrennt für manuelle Steuerung ausgewählt werden. Gerätebasierte Freigaben mit Vorschau, wirksamen Rechten und dauerhaften Einzelausschlüssen. Bei Auswahl und Lesen gelten Identität, Profil und HA-Berechtigungen.
- Schreibvarianten, kommunikative Absicht und Unsicherheit werden getrennt berücksichtigt. Ergänzt wurden Mengen- und Identitätsfragen, genauere Wohnungs- und Raumfragen, Gleichstand und Differenz sowie lokales Rechnen, Umrechnungen, Datum und Uhrzeit.
- Besserer Themenbezug bei Pronomen, Rangfolgen und Rückfragen. Passende vollständige Paare aus demselben HA-Chat werden innerhalb des Modellbudgets verwendet. Kreative Wünsche gehen bevorzugt ans lokale Modell und haben eine endliche, sprachabhängige Offline-Sammlung mit Folgefragen.
- Der Modellprompt beschreibt Identität, Sprache, Stil und Funktionsgrenzen. Antwortbudgets berücksichtigen Länge und Aufgabe. Abgeschnittene Ergebnisse und tatsächliche Tokenzahlen werden ausgewertet.
- Im Kaltstartprofil teilen sich der Modellstart und die Antwort die restliche Gesamtfrist. Die frühere 12-Sekunden-Grenze entfällt auf diesem Pfad. Optionale skriptgebundene Leerlaufabschaltung mit Prüfung laufender Inferenz, Fortschrittsmeldung bei unterstütztem Assist-Streaming und ereignisgesteuertem Betrieb.
- Erweiterte DE/EN-Diagnose und Export mit Benutzerstatus, Zeitbudget, Verlaufspaaren, Verarbeitungsphase, Umfang und Laufzeit. Größere Berechtigungslisten geben den HA-Eventloop bei der Suche regelmäßig frei.
- Die CI-Matrix deckt die stabile und vorherige Monatsversion ab. Realer lokaler HTTP-Testserver, HA-Serviceprüfungen, Migrations- und Hardware-unabhängige Kaltstartszenarien ergänzen die Regressionstests. [Messwerte und offene Abnahme](docs/TESTBERICHT-v0.1.2.md)


## v0.1.1 · 10. Dezember 2026

- Das Zahnrad unter Geräte & Dienste öffnet die Optionen. Die administrativen Freigaben und die exportierbare Anfragediagnose stehen in der Seitenleiste.
- Messwerte können durch HA-Metadaten, Einheit und Raumbezug erkannt werden. Die Auswahl unterscheidet Innenraum, Außensensor, weitere Standorte, Prognose, Sollwert und Bewertung. Raumvergleiche und Differenzen verwenden aktuelle Werte und erhalten einen begrenzten Gesprächsbezug.
- Ein kleiner lokaler Wort- und Zeichengruppenklassifikator erkennt einfache Unterhaltung. FRIDAY kann offline Auskunft zu Version, Funktionen, freigegebenen Entitäten und dem bekannten Modellstatus geben.
- Bestätigte Bezeichnungen und Raumkorrekturen lassen sich im Panel bearbeiten. Die Stilvorschau verwendet die Anrede einmal. Persönliche Timer behalten die Schreibweise ihres Namens bei.
- Die Lastprüfungen decken bis zu 10.000 indizierte Entitäten ab. Die praktische Abnahme mit Pi, Tablet und Sprachgerät ist im [Testbericht](docs/TESTBERICHT-v0.1.1.md) beschrieben.

## v0.1.0 · 9. Dezember 2026

Erste zur Veröffentlichung vorbereitete Fassung von FRIDAY Local. Die Versionsnummer gilt für das gesamte Paket einschließlich Integrationsmanifest und Diagnose. Der ursprüngliche Entwicklungsauftrag liegt unter [docs/ENTWICKLUNGSAUFTRAG.md](docs/ENTWICKLUNGSAUFTRAG.md).

- Höfliche deutsche und englische Gerätebefehle, kurze Folgeanweisungen und Begrüßungen laufen lokal. Eine optionale semantische Schaltzuordnung muss zum Auftrag und zur geprüften Geräteauswahl passen. Vor der Ausführung fragt FRIDAY nach.
- Wissensfragen können auf bis zu sechs passende, vollständige Frage-Antwort-Paare des HA-Gesprächs zurückgreifen. Berechtigungen, Kanal, Thema und Eingabebudget begrenzen den Verlauf.
- Nach einer Schaltaktion klärt FRIDAY reine Raumangaben wie „Und die Küche?“ auch ohne gesprochenes Fragezeichen. Erst eine eindeutige Antwort löst den neuen Schaltvorgang aus.
- Benannte Timer akzeptieren höfliche Aufträge, gesprochene Zahlen sowie Dezimal- und Tausendertrennzeichen der Dialogsprache. Negative und widersprüchliche Angaben werden abgelehnt. Ein gebundenes gemeinsames Sprachgerät kann eigene Timer anlegen und fortführen. Für persönliche Erinnerungen gelten eigene Freigaben.
- Raum- und Gerätesuchen geben Home Assistant bei großen Freigabelisten zwischendurch Rechenzeit. Bei zwischenzeitlich geänderten Berechtigungen oder Registryeinträgen fordert FRIDAY eine neue Anfrage an. Ein geänderter Ruhe- oder Modellstatus aktualisiert nur noch die zugehörigen HA-Entitäten. Der Lasttest erfasst auch große Freigabelisten und den Zeitpunkt, zu dem eine HA-Automation ihr Testereignis erhält.
- Timer verstehen gruppierte Ziffern mit Leerzeichen, zusammengesetzte Dauern mit Nullanteil und „Timer für 5 Minuten, bitte?“. Bei „1.00 Sekunden“ bittet FRIDAY im deutschen Dialog um einen vollständig wiederholten Auftrag.
- Fällige Termine nutzen den freigegebenen Satelliten oder das gebundene Handy. Ruhe-Timer können auf einem ausdrücklich geprüften Gerät einen leisen generischen Clip verwenden. Ungewisse Zustellversuche stehen in den Belegen.
- Companion-, FRITZ!- und Personenquellen liefern getrennte Anwesenheitsindizien. Die letzte echte Bestätigung bleibt mit ihrem ursprünglichen Zeitpunkt erhalten. Ein Berechtigungsentzug wird berücksichtigt.
- Lokale Stilvorschau, vier wirksame Regler, Du/Sie, persönliche Anrede, sichtbarer Modellstatus und optionaler Ressourcenschutz.
- Schutz bei Abbruch und Reload, zweckgebundene Steuerfreigaben, Prüfung beschädigter Speicherdateien, enger externer Wissenskatalog, Kostenschätzung und Auswertung gemeldeter Token.
- Der Baguette-Dialog, ausgeschriebene Zahlen, Bruchteile und zusammengesetzte Dauern sind über neue Regressionstests abgedeckt. Gemeinsame Raumtimer bevorzugen den Ursprungssatelliten. Verifizierte Eigentümer können einen eindeutigen Gesprächsbezug auf einem anderen persönlichen Gerät fortführen.
- Wetterabfragen unterscheiden aktuelle Bedingungen, Tages- und Stundenprognosen sowie verfügbare Tag-/Nachtabschnitte. Ortswetter lässt sich HA-Zonen zuordnen.
- Optionaler lokaler Piper-Ausgabekanal für leise normale Assist-Antworten. Ein fest gebundenes Startskript kann den lokalen Modellserver auf Eigentümeranfrage wecken. Für gemeinsame Sprachgeräte gibt es eine eigene Freigabe je Satellit. Der Start erfolgt dann über das zugeordnete Gastkonto. Unterstützte Kanäle können beim Kaltstart eine Zwischenmeldung ausgeben.
- Für den eigenen Code gilt die PolyForm Noncommercial License 1.0.0. Lizenz und erforderlicher Urheberrechtshinweis liegen auch im installierbaren Integrationsordner.
- Die Quell-ZIP, Integrationsstruktur und Sprachkataloge werden automatisch geprüft. Messwerte und offene Geräteabnahmen stehen im [Testbericht](docs/TESTBERICHT.md). Die Rechte für den eigenen Code sind in [LICENSE](LICENSE) festgehalten.
