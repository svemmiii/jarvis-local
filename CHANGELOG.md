# Änderungen

## v0.1.1 · 10. Dezember 2026

- Das Zahnrad unter Geräte & Dienste öffnet die Optionen. Die administrativen Freigaben und die exportierbare Anfragediagnose stehen in der Seitenleiste.
- Messwerte können durch HA-Metadaten, Einheit und Raumbezug erkannt werden. Die Auswahl unterscheidet Innenraum, Außensensor, weitere Standorte, Prognose, Sollwert und Bewertung. Raumvergleiche und Differenzen verwenden aktuelle Werte und erhalten einen begrenzten Gesprächsbezug.
- Ein kleiner lokaler Wort- und Zeichengruppenklassifikator erkennt einfache Unterhaltung. JARVIS kann offline Auskunft zu Version, Funktionen, freigegebenen Entitäten und dem bekannten Modellstatus geben.
- Bestätigte Bezeichnungen und Raumkorrekturen lassen sich im Panel bearbeiten. Die Stilvorschau verwendet die Anrede einmal. Persönliche Timer behalten die Schreibweise ihres Namens bei.
- Die Lastprüfungen decken bis zu 10.000 indizierte Entitäten ab. Die praktische Abnahme mit Pi, Tablet und Sprachgerät ist im [Testbericht](docs/TESTBERICHT-v0.1.1.md) beschrieben.

## v0.1.0 · 9. Dezember 2026

Erste zur Veröffentlichung vorbereitete Fassung von JARVIS Local. Die Versionsnummer gilt für das gesamte Paket einschließlich Integrationsmanifest und Diagnose. Der ursprüngliche Entwicklungsauftrag liegt unter [docs/ENTWICKLUNGSAUFTRAG.md](docs/ENTWICKLUNGSAUFTRAG.md).

- Höfliche deutsche und englische Gerätebefehle, kurze Folgeanweisungen und Begrüßungen laufen lokal. Eine optionale semantische Schaltzuordnung muss zum Auftrag und zur geprüften Geräteauswahl passen. Vor der Ausführung fragt JARVIS nach.
- Wissensfragen können auf bis zu sechs passende, vollständige Frage-Antwort-Paare des HA-Gesprächs zurückgreifen. Berechtigungen, Kanal, Thema und Eingabebudget begrenzen den Verlauf.
- Nach einer Schaltaktion klärt JARVIS reine Raumangaben wie „Und die Küche?“ auch ohne gesprochenes Fragezeichen. Erst eine eindeutige Antwort löst den neuen Schaltvorgang aus.
- Benannte Timer akzeptieren höfliche Aufträge, gesprochene Zahlen sowie Dezimal- und Tausendertrennzeichen der Dialogsprache. Negative und widersprüchliche Angaben werden abgelehnt. Ein gebundenes gemeinsames Sprachgerät kann eigene Timer anlegen und fortführen. Für persönliche Erinnerungen gelten eigene Freigaben.
- Raum- und Gerätesuchen geben Home Assistant bei großen Freigabelisten zwischendurch Rechenzeit. Bei zwischenzeitlich geänderten Berechtigungen oder Registryeinträgen fordert JARVIS eine neue Anfrage an. Ein geänderter Ruhe- oder Modellstatus aktualisiert nur noch die zugehörigen HA-Entitäten. Der Lasttest erfasst auch große Freigabelisten und den Zeitpunkt, zu dem eine HA-Automation ihr Testereignis erhält.
- Timer verstehen gruppierte Ziffern mit Leerzeichen, zusammengesetzte Dauern mit Nullanteil und „Timer für 5 Minuten, bitte?“. Bei „1.00 Sekunden“ bittet JARVIS im deutschen Dialog um einen vollständig wiederholten Auftrag.
- Fällige Termine nutzen den freigegebenen Satelliten oder das gebundene Handy. Ruhe-Timer können auf einem ausdrücklich geprüften Gerät einen leisen generischen Clip verwenden. Ungewisse Zustellversuche stehen in den Belegen.
- Companion-, FRITZ!- und Personenquellen liefern getrennte Anwesenheitsindizien. Die letzte echte Bestätigung bleibt mit ihrem ursprünglichen Zeitpunkt erhalten. Ein Berechtigungsentzug wird berücksichtigt.
- Lokale Stilvorschau, vier wirksame Regler, Du/Sie, persönliche Anrede, sichtbarer Modellstatus und optionaler Ressourcenschutz.
- Schutz bei Abbruch und Reload, zweckgebundene Steuerfreigaben, Prüfung beschädigter Speicherdateien, enger externer Wissenskatalog, Kostenschätzung und Auswertung gemeldeter Token.
- Der Baguette-Dialog, ausgeschriebene Zahlen, Bruchteile und zusammengesetzte Dauern sind über neue Regressionstests abgedeckt. Gemeinsame Raumtimer bevorzugen den Ursprungssatelliten. Verifizierte Eigentümer können einen eindeutigen Gesprächsbezug auf einem anderen persönlichen Gerät fortführen.
- Wetterabfragen unterscheiden aktuelle Bedingungen, Tages- und Stundenprognosen sowie verfügbare Tag-/Nachtabschnitte. Ortswetter lässt sich HA-Zonen zuordnen.
- Optionaler lokaler Piper-Ausgabekanal für leise normale Assist-Antworten. Ein fest gebundenes Startskript kann den lokalen Modellserver auf Eigentümeranfrage wecken. Für gemeinsame Sprachgeräte gibt es eine eigene Freigabe je Satellit. Der Start erfolgt dann über das zugeordnete Gastkonto. Unterstützte Kanäle können beim Kaltstart eine Zwischenmeldung ausgeben.
- Für den eigenen Code gilt die PolyForm Noncommercial License 1.0.0. Lizenz und erforderlicher Urheberrechtshinweis liegen auch im installierbaren Integrationsordner.
- Die Quell-ZIP, Integrationsstruktur und Sprachkataloge werden automatisch geprüft. Messwerte und offene Geräteabnahmen stehen im [Testbericht](docs/TESTBERICHT.md). Die Rechte für den eigenen Code sind in [LICENSE](LICENSE) festgehalten.
