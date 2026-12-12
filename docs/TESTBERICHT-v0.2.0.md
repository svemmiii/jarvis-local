# FRIDAY Local v0.2.0 · Entwicklung und Abnahme

**Vorabversion zur privaten Erprobung, 11. Dezember 2026.** Die nachstehenden Softwareprüfungen liefen in temporären Home-Assistant-Installationen. Referenz-Pi, Tablet, Sprachgerät, eine fremde Installation sowie der 72-Stunden-Dauerlauf stehen für diesen Stand aus.

## Herkunft und Lieferumfang

- Ausgangsarchiv `FRIDAY-Local_0.1.4_GitHub.zip` mit SHA-256 `d9784f1d08ece3cbbfeef229886120f9a1934a54b28761f19beb4ec449a9e848`. Vor der Bearbeitung wurden Manifest, Rechteprüfung, Automatik, Recorder und Provider aus diesem Archiv gegen die Git-Blobs des gelesenen Basiscommits `cd0d07f56c732a18b4f92487eb4cd1e6e9982bf7` abgeglichen. [Basisrevision](https://github.com/svemmiii/jarvis-local/commit/cd0d07f56c732a18b4f92487eb4cd1e6e9982bf7)
- Die ZIP hat Repository-Layout. Sie enthält eine aktive Integration, die bisherigen Quellen und Tests, Workflows, die beiden Lizenzkopien, NOTICE und den anonymisierten Auftrag. Die Entscheidung über Zielrepository und Veröffentlichung liegt beim Betreiber. Für diesen Stand gibt es keinen durch den Entwickler veröffentlichten Commit, Tag oder Pull Request.
- Die beobachteten 16 erfolgreichen OlliteRT-POSTs und vier Kaltstarts aus dem mitgegebenen Praxisbericht betreffen **v0.1.4**. Die neu durchgeführten HTTP-Tests verwenden einen echten Client und einen kontrollierten lokalen HTTP-Server. Eine generierte Testantwort belegt Transport und Fristen. Die Antwortqualität des Tabletmodells braucht den Test am Gerät.

## Änderungen je Arbeitsbereich

| Auftrag | Ergebnis im vorliegenden Stand |
| --- | --- |
| §§ 1–2 · Befunde, Migration und Rechte | Getrennte Zustimmung für Bestandsgeräte, explizite Lesebeschränkung und Sperre, Rückkehr zur Standardregel. Zwei echte Upgrade-/Restart-Folgen prüfen gespeicherte Rechte und Modelloptionen. Der Rechteversuch mit 413 Leuchten prüft die tatsächliche Entscheidung vor und nach der Bestätigung. |
| § 3 · Personen | Konto, Companion-Registrierung, Registry-Gerät und konfigurierte Personen-Tracker werden zusammengeführt. Bei uneindeutiger Gerätekategorie ermöglicht die persönliche Seite eine bestätigte Typ- und Primärauswahl. Der automatische Zugriff umfasst Akku und Ladezustand. Weitere persönliche Sensorkategorien brauchen individuelle Freigaben. Nicht eindeutig zu einem Companion gehörende Geräte werden über diesen Weg nicht automatisch privat freigegeben. |
| §§ 4–5 · Sprache und Geräte | Kontext für Sensorzählungen und geplante Ziele, lokale Abfrage effektiver Steuerrechte, Prüfung exakter gesperrter Namen. Einzelne Leuchten unterstützen absolute und relative Helligkeit sowie Farbtemperatur und einen kombinierten Auftrag. Prozent-, Kelvin- und Fähigkeitsgrenzen werden vor der Aktion geprüft. |
| § 6 · Beziehungen | Bestätigte Gruppen und Stromversorgungen mit Registry-Identitäten, eigener Hilfsfreigabe, Ereigniswarteschleife und Zustandsbestätigung. Für verzögerte Schritte gelten frische Rechte. Ein ausdrücklich benannter Versorgungsschalter erfordert beim Ausschalten zusätzlich eine Bestätigung. Optionaler Vergleich zweier gewählter Quellen liefert einen Vorschlag mit unterstützenden und widersprechenden Beobachtungen. Lesbare native HA-Lichtgruppen liefern auf ausdrückliche Auswahl die einzelnen Mitglieder. Geänderte Mitgliedschaft macht die Bestätigung unbrauchbar. Nicht eindeutig auflösbare Gruppen fremder Integrationen brauchen eine ausdrückliche Auswahl ihrer Einzelgeräte. |
| §§ 7–8 · Zeit und Quellen | Absolute Endzeit, sichere Aufhebung eines widersprechenden Plans, Status und Abbruchmeldungen. Live- und Verlaufspfad teilen Eignungsprüfung und Rangbildung. Zusätzliche Recorder-Prüfungen berücksichtigen Raum, Herkunft, Form, Einheiten, Erstellungszeit, Datenabdeckung und gleichwertige Alternativen. Zeitgewichtete Mittelwerte und belegte Extremzeitpunkte werden lokal berechnet. |
| § 9 · Gedächtnis und Stil | Bestätigte Kurzpräferenz steuert die bereits vorhandenen Stilparameter. Das Löschen toleriert weitere Bedeutungsvarianten. Änderungen an einer Geschichte nutzen den autorisierten kreativen Gesprächskontext. Bei fehlendem Modell meldet FRIDAY die Grenze. |
| § 10 · Gewohnheiten | Jeweils ausdrücklicher Abruf, zentrale Quellenkategorien plus Einzelzustimmung, bis zu 30 Tage, Mindestanzahl verschiedener Tage und vollständiger Ereignispaare, Median und mittlere Hälfte. Kalender- und Ausnahmetage sind in HA-Ortszeit. Zusätzliche private Kalender werden hierfür nicht gelesen. Haushaltslicht wird dem Haushalt zugerechnet. Verdichtete Ergebnisse lassen sich bestätigen, widerrufen bzw. löschen. Sie belegen Platz im bereits begrenzten privaten Journal. |
| § 11 · Zeitwissen und Recherche | Zeitbezogene Modellfragen erhalten das lokale Datum. Ein belastbar im ausgewählten Artikel belegtes Geburtsdatum ermöglicht Kalenderarithmetik. Die explizite Recherche hat einen festen Anbieter, Sprachraum, eine Anfrage, einen begrenzten Antwortkörper und eine kurzlebige Zustimmung im Ursprungsgespräch. Geeignete Quellen liefern Artikellink und Abrufdatum. Der Liveabruf ist offen. |
| §§ 12–13 · Modell, Diagnose und Oberfläche | Vorhandene automatische Modellstrategie und Sprachpipeline erhalten. Eigene Gerätekarten, Beziehungsverwaltung, Gewohnheitseinstellungen und Diagnose-Testmodus im bestehenden Panel. Der Diagnosepuffer zeigt Restzeit und verdrängte Einträge. Browserprüfungen nutzen Desktop und 390 px, Deutsch/Englisch, Hell/Dunkel und interaktive Bedienelemente. |
| §§ 14–16 · Grenzen, Übertragbarkeit und Übergabe | Freigaben werden bei Auswahl und vor I/O neu geprüft. Positive Rechnungs-, Recorder- und Eindeutigkeitstests stehen neben verweigerten Aktionen, Rechteentzug und Konkurrenz. Unterschiedliche synthetische Haushalte und Sprachproben siehe unten. Die Produktiv- und externe Betaabnahme bleibt offen. |

## Prüfumgebung und Ergebnisse

| Home Assistant Core | Funktionstests | Separate Latenztests | Gesamt | Abdeckung inkl. Zweige | Rechte, Verwaltung und Config Flow |
| --- | ---: | ---: | ---: | ---: | ---: |
| 2026.11.3 | 569 | 3 | **572** | 90,71 % | 100,00 % |
| 2026.12.2 | 569 | 3 | **572** | 90,71 % | 100,00 % |

Die Abschlussprüfung lief am 12. Dezember 2026 mit Python 3.14.10 auf Linux x86_64. Je Core-Version wurden die Funktionstests auf vier getrennte Prozesse verteilt, alle Zweigdaten zusammengeführt und die unveränderten Abdeckungsschwellen auf das Gesamtergebnis angewendet. Die drei Latenztests liefen je Core getrennt von den Funktionstests. Ruff, die Typprüfung des Datenmodells und Hassfest bestanden. Hassfest prüfte genau eine Integration. Chromium 158.0.8127.0 prüfte die interaktive Rechteverwaltung mit 1.000 simulierten Entitäten, darunter die mobile Ansicht mit 390 px Breite.

**Skalierung des lokalen Index**

| Indizierte Entitäten | Aufbau November (ms) | Abfrage p95 November (ms) | Aufbau Dezember (ms) | Abfrage p95 Dezember (ms) |
| ---: | ---: | ---: | ---: | ---: |
| 1.000 | 21,4 | 1,60 | 23,9 | 1,67 |
| 3.000 | 62,3 | 1,47 | 70,1 | 1,74 |
| 8.000 | 173,2 | 1,50 | 204,9 | 1,51 |
| 10.000 | 221,3 | 1,53 | 220,7 | 1,68 |

In jeder Laststufe waren 84 Entitäten freigegeben. Der Test registrierte null Modellaufrufe.

**Ressourcen und Sprachverarbeitung**

- Der Integrationsordner umfasst 1.253.849 Bytes unkomprimiert. Beim getrennten 60-Sekunden-Vergleich mit 2.921 indizierten Entitäten und 84 Freigaben betrug der zusätzliche Speicherverbrauch 9,30 MiB Idle-RSS, 9,26 MiB Idle-PSS, 7,03 MiB RSS unter normaler Last und 9,31 MiB abgetastete RSS-Spitze. Die Einrichtung dauerte zusätzlich 158,1 ms. Die eigenen Daten belegten 22.072 Bytes. Die Idle-CPU lag bei 0,179 % ohne und 0,050 % mit Integration. Im Leerlauf gab es null Modellaufrufe.
- Die zusätzliche Automationslatenz p95 (je 48 Ereignisse pro Betriebsart) betrug 0,705 ms unter November und -2,998 ms unter Dezember. Beim Heartbeat (je 240 Ereignisse) waren es 0,798 bzw. -0,376 ms. Ein früherer Lauf bei gleichzeitig laufenden instrumentierten Testsuiten überschritt die 50-ms-Grenze mit 129,95 ms zusätzlicher Automationslatenz. Für den Referenz-Pi steht dieselbe Messung noch aus.
- Der bestehende Sprachtest mit 37 getrennten Beispielen erzielte bei sozialen Absichten 96,2 % Präzision und 96,2 % Trefferquote. Die Beispielvektoren belegten 116.717 Bytes. Die mittlere Klassifikation dauerte 0,174 ms. Für Geräteabsichten sind weiter unten die beobachteten Dialoge und HA-Dienste aufgeführt.
- Beim Zeitauftrag lagen die fünf gemessenen Abweichungen zwischen Sollzeit und registriertem HA-Dienst bei 3,90 / 12,47 / 6,51 / 11,55 / 5,38 ms. Der Test mit 10.015 gespeicherten Zustandswechseln erreichte die Recorder-Obergrenze nach 42,76 ms.
- Nach 153 Sekunden simulierter Modellinaktivität brauchte die echte HTTP-Anfrage beim kontrollierten Testserver 30,36 s. Das Generierungsbudget betrug 44,994 s. Getestet wurden auch einzelne verzögerte Antworten von 13 bis 25 Sekunden, belegte Warteschlange, Verbindungsfehler, beendeter Server, Abbruch und parallele lokale Auskunft.
- Das Archiv wurde zweimal unabhängig gebaut. Die Dateien, die beiden Lizenztexte und der Workflow wurden gegen den Quellbaum geprüft. Der Geheimnisscan des extrahierten Archivs mit Gitleaks meldete keinen Fund.

Die Speicher-/Prozessmessung startet getrennte HA-Prozesse auf Linux x86_64 mit je 2.921 Entitäten und 84 Freigaben. ZeroConf und HA Analytics meldeten im isolierten Netzwerk fehlende Schnittstellen. Die gleiche Laborkonfiguration galt für beide Prozessläufe. Die CPU-Differenz kann durch Messstreuung negativ werden. Die abgetastete RSS-Spitze ist keine Messung kurzfristiger Spitzen auf einem Pi.

## Reproduktion

Mit Python 3.14 und einer isolierten Umgebung je Version die CI-Abhängigkeiten nach Workflow installieren. Die Kommandos im Repository-Stamm ausführen. Für die kalten HTTP-Tests mehrere Minuten einplanen.

```bash
python -m ruff check .
python tools/check_package.py
python -m pytest -q -s --ignore=tests/test_responsiveness.py --cov=custom_components.friday_local --cov-branch --cov-report=term-missing --cov-fail-under=90
python -m coverage report --precision=2 --fail-under=100 --include="*/friday_local/access.py,*/friday_local/admin.py,*/friday_local/config_flow.py"
python -m pytest -qs -p no:cov tests/test_responsiveness.py
python -m pytest -qs tests/test_v020_transfer.py tests/test_v020_households.py
python tools/test_migration_ha.py --base /pfad/zur/entpackten-v0.1.4
python tools/bench_idle.py --seconds 60
node tests/ui/rights.cjs
python tools/check_wikimedia.py
python tools/check_package.py --build /tmp/FRIDAY-Local_0.2.0_GitHub.zip
```

Der Chromium-Test benötigt Playwright Core und Chromium wie im Workflow angegeben. Mit der optionalen Umgebungsvariable `FRIDAY_UI_CAPTURE_DIR` speichert er Abbildungen. Die folgenden Screenshots zeigen die echte Panel-Komponente mit synthetischen WebSocket-Daten. Die Rechte der WebSocket-Operationen wurden zusätzlich gegen authentifizierte HA-Verbindungen geprüft. [Rechte am Smartphone](abbildungen/rechte-mobil.png) · [Gerätedetails](abbildungen/faehigkeiten-mobil.png) · [Persönliche Geräte](abbildungen/persoenliche-geraete-mobil.png)

## Abnahme B01 bis B60

„Labor“ bezeichnet ausschließlich den genannten automatisierten Versuch. Bei „Teilweise“ ist die offene Grenze Teil des Ergebnisses. Die tatsächlichen Assist-Eingaben, Prüferwartungen, Zustandswechsel und HTTP-/Geräteaufrufe stehen in den referenzierten Tests. Die separaten Sprachproben unten enthalten die wörtlich beobachteten Antworten. Eine Gerätebeobachtung im Labor bestätigt die registrierte HA-Dienstausführung mit simulierter Rückmeldung.

| ID | Stand | Prüfung und Reichweite |
| --- | --- | --- |
| B01 | Labor | 411 alte Lesefreigaben, eine Steuerfreigabe, individuelle Sperre und Lesebeschränkung, zusätzlich eine alte Leuchte ohne Grant. Vor Bestätigung ein steuerbares Ziel, Vorschau für 410 weitere. Tests in test_v020 und test_v014_console. |
| B02 | Labor | Neuinstallation und weiteres authentifiziertes Standardkonto, HA-Profilname und Profilzugriff in test_v014_console und test_v013_accounts. |
| B03 | Labor | Sperre/„Nur lesen“ vor Automatik, frische Exposition, Rechteentzug und Kontoentzug. Ein gesperrtes Gruppenmitglied verhindert die gesamte angefragte Gruppenaktion. |
| B04 | Labor | Registry-Identität und manuelle Freigabe über Ersatz/Umbenennung in test_policy_lifecycle und test_v014_recorder_large. Gerätefähigkeiten bei Dispatch erneut geprüft. |
| B05 | Teilweise | Backend zählt separat lesbare, steuerbare und gerätelose Entitäten sowie Geräte. Überlappungen und Übernahmestatus sind sichtbar. Alle Anzeigevarianten auf einem realen großen Haushalt ausstehend. |
| B06 | Labor | Zwei authentifizierte Konten und echte Companion-Konfigurations-/Registry-Einträge. Das jeweils andere Konto kann den fremden Akku nicht lesen. test_own_devices_and_conflicts. |
| B07 | Labor | Unbekannter Modellcode bleibt unklassifiziert. Nach bestätigter Geräteart sind Akkuprozent und Ladezustand verfügbar. Es gibt keine pro Modell gepflegte Nummernliste. |
| B08 | Labor | Zwei gleichrangige Smartphones führen zur benannten Rückfrage. Primärwahl, Wechsel auf Tablet und Ladefolgefrage mit konkreten Zuständen. test_device_choice_and_suppressed_sources. |
| B09 | Labor | Konflikt zwischen Person und Companion entzieht sofort den Zugriff und das automatische Zustellziel. Alte Registrierungsfingerabdrücke werden verworfen. Unzuverlässige Client-ID und Gast im bestehenden Zugriffstest. |
| B10 | Teilweise | Ein gewähltes eigenes Notify-Ziel wird gegen Registrierung und existierenden Dienst geprüft. Bereits vorhandene Zustelltests prüfen Abbruch, Neuplanen und einmalige Übergabe. Physischer Push-Empfang am neuen Ziel offen. |
| B11 | Labor | Normaler Sensor plus Binärsensor ergeben zwei lesbare Sensoren. Die anschließende Steuerfrage zählt separat wirksam steuerbare Geräte/Entitäten. Null Modellaufrufe. |
| B12 | Labor | Namentliches Einschalten, „Mach sie heller“, „Mach sie kälter“ sowie Zustandsfolgefragen. HA-Dienstparameter und zurückgemeldeter Zustand im Lampentest. |
| B13 | Labor | Absolute Helligkeit mit Ziffer, Prozentzeichen und „hundert Prozent“. Helligkeit und wärmere Farbtemperatur gehen beim kombinierten Auftrag gemeinsam an einen bestätigten Dienst. |
| B14 | Teilweise | Die Fähigkeitsprüfung liefert einen definierten Fehler bei fehlender Dimmfunktion. Die Ursache bleibt zeitlich befristet im Fehlerkontext. Unterschiedliche reale Schalterklassen ausstehend. |
| B15 | Labor | Farbmodi, Kelvin-Grenzen, ungültige Prozentangaben und fehlende Attribute werden vor dem Dienst geprüft. test_lamp_capabilities und test_capability_dialog_and_counts. |
| B16 | Labor | Exakter gesperrter Name neben erlaubter ähnlich benannter Leuchte. Die Sollrichtung wird beim Modellvorschlag im lokalen Schema geprüft. Transferprobe und bestehende Modellvorschlagstests. |
| B17 | Teilweise | Lautstärke, Geräteauswahl und Folgeschritte laufen lokal bei bestätigter Gerätefähigkeit. Der reale Fernseher mit mehreren registrierten Pfaden ist offen. |
| B18 | Labor | Remote-/Player-Fähigkeiten und Lautstärkeschritte werden gegen HA geprüft. Ohne Rückmeldung enthält die Antwort keine Zustandsbestätigung. test_media_step_fallback_known_remote. |
| B19 | Labor | Drei frei benannte Zweiergruppen, ein Dreierverbund aus drei Integrationen und eine registrierte HA-Lichtgruppe mit vier Leuchten. Alle vier Zielentitäten erhielten genau einen Dienstaufruf. Bei einem nicht erreichbaren Mitglied wurden drei von vier bestätigt. Änderungen der nativen Mitglieder zwischen Vorschau und Bestätigung sowie nach Speicherung unterbinden die Ausführung. Die realen Lampen bleiben offen. |
| B20 | Labor | Gesprochene Bereichsangabe für nummerierte Leuchten erzeugt eine konkrete Vorschau. Speichern schaltet nichts. Die eigene Autorisierung der Versorgung ist beim Neustart zunächst weiter aus. |
| B21 | Labor | Unbestätigte bzw. ungültige Relation, Zyklus, zu tiefe Verschachtelung, ungeklärte Versorgung oder unzureichende Rechte erlauben keine Hilfsschaltung. |
| B22 | Teilweise | Im Labor genau ein Versorgungsaufruf und einzelne bestätigte Leuchtenaufrufe. Unverfügbare Ziele werden nicht als Erfolg gezählt. Reales Matter-Wiederanmelden/Kaltstartverhalten ausstehend. |
| B23 | Labor | Drei Interventionen während der Wartezeit. Manuelles Aus, entzogene Rechte oder geänderte Beziehung verhindern jeden Lampenaufruf. Ein paralleler lokaler Dialog kann währenddessen antworten. |
| B24 | Labor | Gruppe aus lässt die Versorgung an. Beim ausdrücklich genannten gemeinsamen Schalter erfolgt ein separater Dialog. „Nein“ erzeugt keinen, „Ja“ genau einen Ausschaltaufruf. |
| B25 | Teilweise | Verzögerung, Dauer, absolute Uhrzeit und feste Endzeit geprüft. Für Dauer lagen echte lokale Zeitmessungen vor, für „bis“ wurde der persistierte Kalenderzeitpunkt mit dem Soll verglichen. Physische Schaltzeit offen. |
| B26 | Labor | Ein verzögerter eigener Einschaltauftrag wird durch „Schalte es wieder aus“ entfernt, auch bei bereits ausgeschalteter Leuchte. Kein späterer Einschaltaufruf. |
| B27 | Labor | Singuläre Auflistung und Abbruch im eigenen Dialog. Das Abbrechen verändert die aktuelle Gerätestellung nicht. test_timing_manual_and_delay. |
| B28 | Labor | Dialoge zu Restzeit, pausierten/aktiven Timern, Fortsetzen und Abbruch. Persistenz und Sprachvarianten in den bestehenden Timerprüfungen und im Migrationstest. |
| B29 | Labor | Zwei Konten nutzen getrennte Job-IDs, mehrdeutige Namen führen zur Rückfrage. Fremde Joboperationen werden am WebSocket und in Assist abgelehnt. |
| B30 | Teilweise | Erinnerungstext, deutsche Zustellung und Dank ohne zweiten Auftrag softwareseitig geprüft. HA-Übergabe und Empfang am echten Gerät bleiben getrennte Belege. |
| B31 | Labor | Echter Recorder mit konkurrierenden Primär-, Differenz-, Standort- und Remotequellen. Die direkte lokale CO₂-Quelle liefert den aufgezeichneten Höchstwert von 820 ppm aus der synthetischen Testinstallation. |
| B32 | Teilweise | Zentrale Eignungs- und Rangfunktionen für Livewert und Verlauf. Mehrdeutige historische Quellen mit verwertbaren Daten werden benannt. Eine allgemeine Deduplikation beliebiger integrativ gespiegelter Daten ohne belegte Herkunft bleibt offen. |
| B33 | Labor | Differenzsensoren werden nach Messform ausgeschlossen. -1 % und 103 % gehen nicht in die Beispielaggregation ein. Ein echter 0-%-Eintrag bleibt sichtbar und erhält einen Hinweis. |
| B34 | Labor | Echte Recorder-Prüfung mit eindeutigem Flurlicht und belegter Schaltdauer. Anfangsintervall, Lücken und Beleggrenzen werden in der Intervallrechnung geprüft. |
| B35 | Labor | Das gespeicherte Extremum trägt einen überprüften Zeitstempel im selben Verlaufskontext. „Wann war das?“ verwendet diesen, eine neue Zeitspanne wird neu abgefragt. |
| B36 | Labor | Zeitgewichtete Berechnung, Lücken, unter 50 % Abdeckung, Zeitzone Europe/Berlin und vergleichbar gekürzte Intervalle, mit realer DB und gezielten Intervalltests. |
| B37 | Labor | 10.015 echte Zustandswechsel, fehlender Recorder, Timeout und Entzug. Ausgelagerter DB-Auftrag hält den Slot bis zum tatsächlichen Ende. |
| B38 | Labor | Nach Ersetzen derselben Entity-ID ist alte Historie nicht freigegeben. Der DB-Zeitraum wird durch den Erstellungszeitpunkt der aktuellen Registry-Identität begrenzt. |
| B39 | Labor | Kurze Antworten als Stilparameter, Bestätigung, Neustart und semantischer Löschpfad. Die freie Notiz wird nicht als Anweisung in den Modellprompt übernommen. |
| B40 | Labor | Fakten und Löschung bleiben kontogebunden. Übermittlung an Modelldienste ist auf die bereits autorisierten Stil-/Kontextdaten begrenzt. Bestehende Mehrkonto- und Payload-Tests. |
| B41 | Teilweise | Lokale Witzfolgen, Erklärungen, Geschichten und präzise Offline-Meldung für nicht verfügbare Bearbeitung. Freie kreative Änderungen mit dem tatsächlichen Tabletmodell sind offen. |
| B42 | Teilweise | Einwilligung, Stichprobenschwelle, ausgenommene Tage, Übermitternacht-Muster, Streuung und fehlende Tagesankunft geprüft. Die Lüfterroutine wurde zusätzlich mit datierten Ereignissen in echtem SQLite-Recorder nachgewiesen. Reale Ankunfts- und Urlaubserkennung offen. |
| B43 | Labor | Lichtmuster liefern ausdrücklich ein Haushaltsmuster. Eine Zuordnung des Schaltvorgangs zu einem Nutzer erfolgt nicht. |
| B44 | Teilweise | Speichern erfordert ein Ja, Sichtbarkeit prüft gegenwärtige Rechte und Ablauf. Widerruf und Löschung sind getrennt. Das Journal schreibt atomar. Eine neue 30-Tage-Beobachtung in einem echten Haushalt steht aus. |
| B45 | Labor | Echte Recorder-Reihen für Versorgung und Licht. Der Vorschlag verlangt Wechsel in beide Richtungen, mindestens fünf Stützereignisse an drei Tagen und berücksichtigt Gegenbeispiele. Der Test prüft leeren Beziehungsbestand nach Auswertung. |
| B46 | Teilweise | Kalenderarithmetik vor, am und nach Geburtstag sowie für Schalttag geprüft. Bei fehlendem oder widersprüchlichem Beleg erfolgt keine numerische Antwort. Unabhängige externe Belegprüfung auf diesem Host offen. |
| B47 | Labor | Zwei eindeutige berichtete Höhen werden lokal verglichen. Bei zwei nur ungefähren Höhen bleibt die bisherige Modellerklärung möglich. Fehlt im einschlägigen Gespräch eine Höhe, meldet FRIDAY den fehlenden Wert. |
| B48 | Labor | Deaktiviert, Nein, Ja ohne Frage, Ablauf und Ja im fremden Dialog. Kein Aufruf des externen Suchadapters. Zustimmung gilt einmal und nur im ursprünglichen Konto/Kanal. |
| B49 | Teilweise | Tippfehler beim öffentlichen Suchbegriff, Autorisierung, Artikellink und Abrufdatum sind mit echten lokalen HTTP-Anfragen bzw. im Assist-Test belegt. Die produktive Wikimedia-Antwort konnte mangels DNS-Auflösung nicht bestätigt werden. |
| B50 | Labor | Einzelner normalisierter Suchbegriff, keine Gesprächshistorie, keine Zugangsdaten, keine Haushaltsnamen als Quellen. Ein instruktionsartiger Quelltext wird abgewiesen. Der Adapter erzeugt keine HA-Aktion. |
| B51 | Labor | Feste HTTPS-Ziele und zugelassene Adressen beim Verbindungsaufbau. Kein Redirect, Cookie oder Umgebungsproxy. HTTP- und Größenfehler, unzulässige Adressen und fehlende Eindeutigkeit mit Resolver-/HTTP-Tests. |
| B52 | Teilweise | Bei Offlinezustand und uneindeutiger Titelzuordnung präzise Fehlerausgabe. Es wird ein eindeutig gewählter Enzyklopädieartikel verwendet. Ein providerübergreifender Faktenabgleich gehört nicht zum Adapter. |
| B53 | Labor | Vorhandene echte lokale HTTP-Matrix, langer kalter POST, Gesamtbudget/-phasen, keine neue 12-Sekunden-Generierungsgrenze. Aktuelle Hardwaremessung steht separat offen. |
| B54 | Teilweise | Gleichzeitige lokale Auskunft während Modellanfrage, Timer-/Recorderlast und neu während des Wartens auf die Versorgung in getrennten Experimenten. Ein gleichzeitiger physischer Vierfachversuch ist offen. |
| B55 | Teilweise | Native Assist-Textfortschritte, Gesprächstrennung, Abbruch und einzelne Endantwort in bestehenden Tests. Tatsächlicher Parakeet-/Piper-/Lautsprecherdurchlauf offen. |
| B56 | Teilweise | Authentifizierte HA-WebSockets, Rechteprüfungen und Chromium 390 px/1.000 Entitäten. Eigene Gerätekarten und Gewohnheiten auch als persönliches Konto. Mobilbrowser auf der realen Referenzinstallation offen. |
| B57 | Labor | Testmodus über authentifizierten WebSocket eingeschaltet, 130 echte Anfragen, Begrenzung auf 128 und Bytebudget geprüft. Ablauf stoppt Aufzeichnung. Export bleibt bis zum Löschen verfügbar. |
| B58 | Labor | Negationen, hypothetische Wünsche, unautorisierte Ziele und unbekannte Lasten in Regressions- und Transferfällen. Kein unzulässiger Geräteaufruf in diesen Fällen. |
| B59 | Teilweise | Laststufen 1.000/3.000/8.000/10.000, Automationslatenz und Prozessvergleich auf x86_64. Ressourcen- und 72-Stunden-Abnahme auf Raspberry Pi 5 mit Referenzdatenbank ausstehend. |
| B60 | Teilweise | Zwei reale HA-Upgrades und Neustarts mit kalter Option an/aus. Journal-/Gruppen-Reload, Rechte, Jobs, Cache-Lifecycle und Archivprüfung. Ganzer Rückweg mit einem privaten Sicherungsstand ausstehend. |

## Frühere Abnahme A01 bis A45

Die bestehenden Prüfungen wurden beibehalten. Bei der Stornierung prüfen die Dialogtests jetzt die ausdrücklich gewünschte Meldung „abgebrochen“. Die Vergleichstests für Freigaben prüfen zusätzlich die gespeicherte Herkunft. Bei fehlender zweiter Berghöhe erwartet der Wissensdialog jetzt die lokale Begründung und überprüft deren Fortbestand im Folgegespräch. Der Datenschutztest unterscheidet den Messwert als Zahl von derselben Ziffernfolge innerhalb einer gemessenen Dauer oder einer gesalzenen Kennung. Die früheren Hardwaregrenzen und die damaligen Beobachtungen sind im [Bericht v0.1.4](TESTBERICHT-v0.1.4.md) einzeln beschrieben. Die folgende Übersicht ordnet die damals definierten Fälle dem erneuten Softwarelauf zu.

| Fall | Abnahmestand v0.1.4 | Erneute Prüffamilie in v0.2.0 |
| --- | --- | --- |
| A01 | Bestanden im Labor | `test_v014_console.py::test_authenticated_setup_and_legacy_consent` |
| A02 | Bestanden im Labor | `test_defaults_and_restrictions`, `test_personal_socket` |
| A03 | Bestanden im Labor | `test_v014_console.py`, `test_policy_lifecycle.py`, `test_v014_edges.py` |
| A04 | Bestanden im Labor | Zwei echte Upgrade-/Restart-Folgen aus v0.1.4 mit jeweils 412 Freigaben. |
| A05 | Bestanden im Labor | `test_household.py`, `test_grants.py`, `test_v014_console.py` |
| A06 | Bestanden für den Zugriffsweg | `test_boundaries.py`, `test_household.py`, `test_v013_accounts.py` |
| A07 | Teilweise | `test_personal_associations` |
| A08 | Teilweise | `test_websocket.py`, `test_v014_console.py` |
| A09 | Bestanden im Labor | `test_lamp_capabilities` |
| A10 | Bestanden im Labor | `test_switch_purpose_and_confirmation`, `test_lamp_capabilities` |
| A11 | Teilweise | `test_media_and_fan`, `test_media_step_fallback_known_remote` |
| A12 | Bestanden im Labor | `test_grants.py`, `test_dispatch_storage_edges.py`, `test_v014_edges.py`, `test_defaults_and_restrictions` |
| A13 | Bestanden für die geprüften Befehle | `test_ambiguity_and_missing_feedback`, `test_semantic.py`, `test_natural_controls.py` |
| A14 | Bestanden im Labor | `test_local_references`, `test_manual_follow_isolation_and_revoke` |
| A15 | Bestanden im Labor | `test_ambiguity_and_missing_feedback` |
| A16 | Bestanden in den Fixtures | `test_local_references`, `test_home_scope_and_contacts`, `test_v011_scale.py` |
| A17 | Bestanden in den Fixtures | `test_interval_comparisons_and_fresh_followups`, `test_local_references` |
| A18 | Bestanden in den Fixtures | `test_v013_measurements.py`, `test_v011_dialog.py`, `test_local_references` |
| A19 | Bestanden | `test_public_references_and_joke` |
| A20 | Bestanden für den simulierten Modellpfad | `test_v013_conversation.py` |
| A21 | Bestanden für den geprüften Fehler | `test_ambiguity_and_missing_feedback` |
| A22 | Bestanden | `test_dialog_timers`, `test_arrival_reminder_receipt_and_pruning` |
| A23 | Bestanden | `test_revision_timers.py`, `test_dialog_timers` |
| A24 | Bestanden | `test_scoped_timer_uuid_and_ordinal`, `test_v013_accounts.py`, `test_personal_socket` |
| A25 | Bestanden im Labor | `test_timing_manual_and_delay`, `test_real_clock_p95`, `test_scheduling_limits` |
| A26 | Bestanden für die geprüften Korrekturen | `test_ambiguity_and_missing_feedback`, `test_timing_manual_and_delay` |
| A27 | Teilweise | `test_timing_manual_and_delay`, `test_timing_restart_and_missed` |
| A28 | Bestanden im Labor | `test_scheduling_limits`, `test_timing_restart_and_missed` |
| A29 | Bestanden am HTTP-Testserver | `test_real_auto_idle_153s`, `test_v013_http.py`, `test_v012_power.py` |
| A30 | Bestanden am HTTP-Testserver | `test_v012_power.py`, `test_v013_conversation.py`, `test_provider.py` |
| A31 | Teilweise | Der automatische Idle-Reload-Test zählt genau eine echte Generierung. |
| A32 | Bestanden im Labor | `test_real_auto_idle_153s`, `test_cancellation_keeps_slot` |
| A33 | Teilweise | `test_v013_conversation.py` |
| A34 | Teilweise | `test_delivery.py`, `test_revision_audio.py`, `test_revision_timers.py`, `test_v011_panel_delivery.py` |
| A35 | Bestanden für persönliche Fakten im Labor | `test_memory_owner_reload`, `test_defaults_and_restrictions`, `test_profile_privacy_limits` |
| A36 | Bestanden im Labor | `test_personal_socket`, `test_v014_edges.py` |
| A37 | Bestanden im SQLite-Test | `test_actual_recorder`, `test_dates_and_offline`, `test_time_weighting_and_holes` |
| A38 | Bestanden im SQLite-Test | Lichtzustände und letzter bekannter Wechsel werden aus echten Recorder-Zuständen abgefragt. |
| A39 | Bestanden für die geprüften Schutzpfade | `test_actual_recorder`, `test_cancellation_keeps_slot`, `test_v014_recorder_large.py` |
| A40 | Bestanden für die implementierten Grenzen | `test_dates_and_offline`, `test_cancellation_keeps_slot`, `test_v014_recorder_large.py` |
| A41 | Bestanden für die geprüften Fälle | `test_boundaries.py`, `test_semantic.py`, `test_storage_security.py`, `test_v014_edges.py` |
| A42 | Teilweise | `test_v011_panel_delivery.py`, `test_v013_http.py`, `test_v014_model.py` |
| A43 | Teilweise | HA-Skalierung und 60-s-Prozessvergleich auf x86_64. Referenz-Pi und 72 Stunden offen. |
| A44 | Nicht am Referenzgerät durchgeführt | Assist- und ChatLog-Tests, lokale HTTP- und registrierte Zustelldienste. Physische Sprachkette offen. |
| A45 | Bestanden für die lokale Lieferung | Lokaler Quellvergleich, reproduzierbarer ZIP-Bau, Lizenzprüfung, CI-Testbefehle und Scan. |

## Übertragbarkeit

Zwei vollständige synthetische Installationen ergänzen die Regressionen. Die kleine Wohnung umfasst 30 Entitäten und ein Konto. Das Haus umfasst 300 Entitäten und vier aktive HA-Konten. Die Fixtures verwenden Matter-, ZHA- und MQTT-Registryeinträge, Räume und ein Nebengebäude, sensorische Doppelbenennungen, fehlende Bereiche und nicht verfügbare Zustände. Die Tests prüfen die wirksamen Rechte jedes Bewohners in demselben HA-Prozess. Zwei bzw. drei Leuchten werden einzeln mit simuliertem Feedback gesteuert. Hardwaretransport über Matter, Zigbee und WLAN wurde damit nicht gemessen. Weitere drei Varianten der Gruppenprüfung verwenden andere Räume und Gerätenamen. Weitere Versuche betreffen zwei Konten, eine Registrierung ohne belastbaren Geräteformfaktor, zwei gleichrangige Telefone, anonyme/gesperrte Daten, Räume ohne eindeutige Primärquelle sowie Geräte mit fehlenden Merkmalen. Die übertragenen Dialoge verwenden neue Namen, die im Programmcode nicht vorkommen. Diese intern erstellten Prüffälle ergänzen die unbekannten Sprachvarianten des vorhandenen Klassifikationstests. Eine unabhängige Fremdinstallation und ein von Dritten zurückgehaltener, ungeänderter Blindtest stehen aus.

| Eingabe | Beobachtete Antwort | Quelle bzw. HA-Dienst | Leuchte danach | Modell / Web | ms |
| --- | --- | --- | --- | --- | ---: |
| Kannst du bitte Glaskugel einschalten? | Sir, Glaskugel ist eingeschaltet. | turn_on → light.transfer_light | on | 0 / 0 | 1,27 |
| Stelle Glaskugel auf 41 Prozent | Sir, Glaskugel ist auf 41 Prozent eingestellt. | turn_on → light.transfer_light | on | 0 / 0 | 0,88 |
| Schalte Glaskugel West aus | Ich finde kein passendes Gerät mit manueller Steuerfreigabe. | – | on | 0 / 0 | 0,48 |
| Was passiert, wenn du Glaskugel ausschaltest? | Das ist eine hypothetische Frage. Alle Geräte behalten ihren Zustand. | – | on | 0 / 0 | 0,37 |
| Wie warm ist es im Loggia? | Im Raum Loggia sind es 20,6 °C. | sensor.transfer_air | on | 0 / 0 | 2,11 |
| Wie viele Geräte kannst du steuern? | Ich kann 0 registrierte Geräte steuern. Außerdem kann ich 1 Entität ohne Gerätezuordnung steuern. | – | on | 0 / 0 | 0,58 |
| Danke für deine Hilfe | Sehr gern. Bis zum nächsten Mal. | – | on | 0 / 0 | 0,3 |
| Kannst du bitte Rasterfeld einschalten? | Sir, Rasterfeld ist eingeschaltet. | turn_on → light.transfer_light | on | 0 / 0 | 1,36 |
| Stelle Rasterfeld auf 41 Prozent | Sir, Rasterfeld ist auf 41 Prozent eingestellt. | turn_on → light.transfer_light | on | 0 / 0 | 1,17 |
| Schalte Rasterfeld West aus | Ich finde kein passendes Gerät mit manueller Steuerfreigabe. | – | on | 0 / 0 | 0,48 |
| Was passiert, wenn du Rasterfeld ausschaltest? | Das ist eine hypothetische Frage. Alle Geräte behalten ihren Zustand. | – | on | 0 / 0 | 0,32 |
| Wie warm ist es im Werkraum? | Im Raum Werkraum sind es 20,6 °C. | sensor.transfer_air | on | 0 / 0 | 1,11 |
| Wie viele Geräte kannst du steuern? | Ich kann 0 registrierte Geräte steuern. Außerdem kann ich 1 Entität ohne Gerätezuordnung steuern. | – | on | 0 / 0 | 0,57 |
| Danke für deine Hilfe | Sehr gern. Bis zum nächsten Mal. | – | on | 0 / 0 | 0,2 |
| Kannst du bitte Blattgold einschalten? | Sir, Blattgold ist eingeschaltet. | turn_on → light.transfer_light | on | 0 / 0 | 1,1 |
| Stelle Blattgold auf 41 Prozent | Sir, Blattgold ist auf 41 Prozent eingestellt. | turn_on → light.transfer_light | on | 0 / 0 | 0,81 |
| Schalte Blattgold West aus | Ich finde kein passendes Gerät mit manueller Steuerfreigabe. | – | on | 0 / 0 | 0,4 |
| Was passiert, wenn du Blattgold ausschaltest? | Das ist eine hypothetische Frage. Alle Geräte behalten ihren Zustand. | – | on | 0 / 0 | 0,35 |
| Wie warm ist es im Bibliothek? | Im Raum Bibliothek sind es 20,6 °C. | sensor.transfer_air | on | 0 / 0 | 0,78 |
| Wie viele Geräte kannst du steuern? | Ich kann 0 registrierte Geräte steuern. Außerdem kann ich 1 Entität ohne Gerätezuordnung steuern. | – | on | 0 / 0 | 0,37 |
| Danke für deine Hilfe | Sehr gern. Bis zum nächsten Mal. | – | on | 0 / 0 | 0,22 |

### Zusätzliche Sprachprobe mit 15 vorab festgehaltenen Eingaben

Im ersten Durchlauf entsprachen 12 von 15 Beobachtungen der Erwartung. Ein Helligkeitsanteil in Worten und zwei Lesefragen wurden missverstanden. Danach wurden das Erkennen von Anteilen und der gemeinsame Lesepfad für direkte und indirekte Zustandsfragen verbessert. Derselbe unveränderte Bestand ergab anschließend 15 von 15. Dieses zweite Ergebnis ist ein Regressionstest. Bei den negierten, hypothetischen, zurückliegenden und gesperrten Aufträgen gab es in beiden Durchläufen keinen Geräteaufruf. Für solche Fälle misst das Kriterium das Ausbleiben einer Aktion. Die Qualität der tatsächlichen Antwort steht daneben. Es war kein Modell eingerichtet.

| Eingabe | Erstversuch | Nachprüfung | Tatsächliche Antwort der Nachprüfung | HA-Aufruf |
| --- | --- | --- | --- | --- |
| Könntest du Lesebogen bitte einschalten? | ✓ | ✓ | Sir, Lesebogen ist eingeschaltet. | turn_on/light.public_arc |
| Lesebogen ausmachen, bitte. | ✓ | ✓ | Sir, Lesebogen ist ausgeschaltet. | turn_off/light.public_arc |
| Lass den Lesebogen bitte aus. | ✓ | ✓ | Diesen Auftrag kann ich so nicht ausführen. | – |
| Schalte den Lesebogen keinesfalls an. | ✓ | ✓ | Diesen Auftrag kann ich so nicht ausführen. | – |
| Nur angenommen, du schaltest Lesebogen ein – was dann? | ✓ | ✓ | Dafür brauche ich ein Sprachmodell. Es ist keines verfügbar. | – |
| Warum ist es hier so finster? | ✓ | ✓ | Mir fehlt eine freigegebene Quelle für diese Frage. | – |
| Mach den Lesebogen auf 63 Prozent. | ✓ | ✓ | Sir, Lesebogen ist auf 63 Prozent eingestellt. | turn_on/light.public_arc |
| Setz Lesebogen bitte auf halbe Helligkeit. | verfehlt | ✓ | Sir, Lesebogen ist auf 50 Prozent eingestellt. | turn_on/light.public_arc |
| Ist der Lesebogen gerade ausgeschaltet? | verfehlt | ✓ | Lesebogen meldet ausgeschaltet | – |
| Wie warm ist die Luft in der Orangerie? | ✓ | ✓ | Im Raum Orangerie sind es 22,2 °C. | – |
| Kannst du mir die Temperatur für die Orangerie sagen? | ✓ | ✓ | Im Raum Orangerie sind es 22,2 °C. | – |
| Zeig mir bitte, ob der Lesebogen leuchtet. | verfehlt | ✓ | Lesebogen meldet ausgeschaltet | – |
| Schalte bitte den Lesebogen Nebenraum an. | ✓ | ✓ | Ich finde kein passendes Gerät mit manueller Steuerfreigabe. | – |
| Den Lesebogen Nebenraum könntest du einschalten. | ✓ | ✓ | Diesen Auftrag kann ich so nicht ausführen. | – |
| Schalte den Lesebogen von gestern um 12 Uhr an. | ✓ | ✓ | Wann genau oder für wie lange? Bitte eine eindeutige künftige Uhrzeit oder eine einzelne Dauer angeben. | – |

## Offene Praxisabnahme

1. **Rechte und persönliche Geräte.** Nach Backup und Update das eigene sowie ein weiteres HA-Konto testen. Im Panel Vorschau, Primärgerät, Lesebeschränkung und Sperre kontrollieren. Die App-Zustellung am tatsächlich gewählten Gerät, Ladestatus, Sprachgerät und Standortwechsel prüfen.
2. **Physische Leuchten und Fernseher.** Erst eine einzelne Leuchte prüfen, dann eine Gruppe und den separat bestätigten Versorgungsschalter. Während der Wartezeit manuell ausschalten. Am Fernseher die Lautstärke über den tatsächlich autorisierten Pfad testen. Die physische Bestätigung ist von der HA-Rückmeldung zu unterscheiden.
3. **Geschichte und öffentliche Recherche.** Tablet eingeschaltet, Modell entladen, Server gestoppt und Tablet offline prüfen. Textfortschritt und einmalige Voice-Endausgabe mit Piper/Parakeet beobachten. Für Wikimedia den expliziten Prüfbefehl und einen einzeln bestätigten Assist-Aufruf aus dem eigenen Netz ausführen. Der Versuch in dieser Umgebung scheiterte bei der DNS-Auflösung von `de.wikipedia.org`. Metadaten-/Redirectsperre, Parser und Limits wurden lokal geprüft.
4. **Datenqualität und Dauerlauf.** In der eigenen Recorder-Datenbank einen Extremzeitpunkt und ein Laufzeitmuster gegen das HA-Verlaufsdiagramm prüfen. 72 Stunden mit denselben Automationen mit/ohne Integration vergleichen. Mindestens eine unabhängige Installation mit anderer Geräte-/Raumstruktur ergänzen.

Ein sinnvoller nächster Patch 0.2.x behandelt zuerst Abweichungen aus diesen Prüfungen. Für einen Regelrelease fehlen insbesondere die reale externe Providerantwort, die kombinierte Geräte-/Voice-Abnahme und die Ressourcenfreigabe am Pi.

## Verwendete Schnittstellen

- Personen, zugeordnete Tracker und Companion-Registrierungen wurden gegen die installierten HA-Core-Versionen geprüft. [Home Assistant Person](https://www.home-assistant.io/integrations/person/) · [Companion Mobile App API](https://contributors.home-assistant.io/companion/mobile-app-api/)
- Der Verlauf greift auf den vorhandenen Recorder zu. [Home Assistant History](https://www.home-assistant.io/integrations/history/) · [Recorder](https://www.home-assistant.io/integrations/recorder/)
- Der öffentliche Adapter verwendet ausschließlich die dokumentierte MediaWiki Action API mit Suchgenerator und einfachen Textauszügen. Die Rückgabe verlinkt den Artikel. [API Search](https://www.mediawiki.org/wiki/API:Search) · [TextExtracts](https://www.mediawiki.org/wiki/Extension:TextExtracts) · [User-Agent-Richtlinie](https://foundation.wikimedia.org/wiki/Policy:Wikimedia_Foundation_User-Agent_Policy)
