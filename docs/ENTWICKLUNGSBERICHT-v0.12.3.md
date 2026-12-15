# Lüftungsassistent v0.12.3 Alpha · Nachprüfung von LOCALGEO

**15. Dezember 2026 · Für die private Abnahme. Keine Veröffentlichung.**

Die nachgestellte örtliche Sturmwarnung in Fürth führt schon ohne Europa-Datenbank zum Ergebnis **„Geschlossen lassen“**. Der Empfehlungs-Binärsensor bleibt aus. Bei einer stärkeren Teilwarnung nur für das entfernte Gebiet entsteht am Testpunkt keine entsprechende Sturmsperre. Die Empfehlungen auf einer Remote-Karte werden beim ersten fehlgeschlagenen Leseversuch zurückgezogen.

## Grundlage

Die Arbeitskopie stammt vollständig aus `lueftungsassistent_v0.12.3_COMPLETE_LOCALGEO_17773388.zip` mit 4.588.553 Bytes und 249 Dateien. Die SHA-256 der Ausgangsdatei lautet `177733884dee57ab20de802f2ce16b60302ad754303a348994dc73b9ee8090f0`. Dieser Stand stimmt mit dem Prüfobjekt im eingereichten Bericht überein. Ältere Stände dienten ausschließlich dem Vergleich. Das Manifest enthält unverändert 0.12.3. Mindestversion bleibt HA 2026.6.0.

Im vorgelegten Zusatzpaket waren auf der Ausgangsdatei 26 der 45 Python-Fälle reproduzierbar auffällig. Mehrere Fälle betreffen dieselbe Ursache. Alle ursprünglichen Projekttests blieben bytegleich. Die unabhängigen Tests liefen separat, außerhalb des Projektordners. Das ZIP enthält zusätzlich 25 neue Python-Fälle und eine JavaScript-Testdatei für die korrigierten Pfade.

## Ergebnis für die gemeldeten Fehler

| Bereich | Korrektur und Gegenprobe |
| --- | --- |
| NINA und DWD | Der Standort wird zuerst in der NINA-Warnfläche geprüft. Zur Unterscheidung einzelner Teilwarnungen steht eine eigenständige DWD-Kreiskarte bereit. Eine gemeinsame Fläche darf nicht willkürlich einer bestimmten Teilmeldung zugerechnet werden. Eine schon vorhandene, geprüfte Europa-Datei kann beim ersten Bedarf ohne Download gelesen werden. |
| Positive Treffer bei Teilstörungen | Jede bestätigte Schließanweisung besitzt ihre ursprüngliche Beobachtungs- und Ablaufzeit. Ein ungeklärter Nachbareintrag verwirft den Beleg nicht. Eine XML-Fehlerantwort, ein fehlender Eintragsschlüssel oder ein unvollständiges Verzeichnis rechtfertigen keine Entwarnung. Der gültige leere Feed bleibt eine wirksame Gegenprobe. |
| CAP-Identität | Die Erkennung von Dubletten verwendet Quelle, Absender, Kennung und Sendezeit. Aktualisierungen und Rücknahmen beziehen sich auf die zeitlich frühere Nachricht. Zwei Behörden mit gleicher Kennung bleiben in beiden Reihenfolgen unterscheidbar. Ungültige Referenzen gelten nicht als sichere Rücknahme. |
| Wohnmobil | Ein unveränderter acht Minuten alter zulässiger Punkt startet die Warnabfrage nicht ständig neu. Der tatsächliche GPS-Zeitstempel zählt. Beschädigte und zukünftige Zeitangaben liefern keine neue Position. Nach Ablauf der 30 Minuten pausiert der Abruf bis zur gültigen Rückkehr. Die Kreisabfrage verwendet den exakt übernommenen Punkt. Der 89-Meter-Fall wurde an einer simulierten Grenze geprüft. |
| Speicher und Netz | Lesbare, geprüfte Bestände funktionieren auch bei Schreibschutz, vollem Datenträger, fremder Schreibsperre und ausgeschöpftem Downloadbudget. Die Vierergrenze pro laufender HA-Instanz und 24 Stunden umfasst erfolgreiche und fehlgeschlagene Übertragungsversuche. Ein Neustart setzt den Arbeitsspeicher zurück. Die kleine CSV wird vor den großen Geometrien geprüft. |
| Warndetails | Bekannte Treffer haben Vorrang. Pro Feed werden bis zu vier neue Detailtexte für noch nicht auflösbare Gebietskennungen geladen. Die Begrenzung betrifft weder bestätigte Treffer noch die bisherigen direkten CAP-Links ohne vorgeschaltete Kennung. Ändert sich die Kartenausgabe, wird das Rohmaterial am selben Standort lokal neu bewertet. Eine fehlende Detailinformation bleibt ungewiss, bis sie vorliegt. |
| Fensteridentität | Die ausgewählte Registeridentität bleibt maßgeblich. Eine umbenannte Entität wird wiedergefunden, ein fremder Rollladen unter dem alten Namen bleibt unbestätigt. Beim Kontaktwechsel nach 299 Sekunden kann ein neu zugewiesenes Fenster die restliche Sekunde nicht übernehmen. Wirklich überlappende Öffnungen bleiben zusammenhängend. |
| Beobachtete Zeit | Die Berechnung zieht unbeobachtete Pausen und die Ausfallzeit beim Neustart ab. Die bereits erreichte Fünf-Minuten-Bestätigung bleibt erhalten. Bei einem alten 0.12.2-Speicher ohne Beobachtungsende wird für eine unbestätigte Sitzung vorsichtshalber keine frühere Dauer angerechnet. Historische Bestätigungen bleiben bestehen. Nach längerem Ausfall genügt eine reine Bewegungsmeldung ohne Position nicht. |
| Fenster auf der Karte | Ein sicher offenes Fenster bleibt offen, auch wenn ein zweiter Kontakt fehlt. Dieser Ausfall hat einen eigenen Hinweis. Bei einem insgesamt unbekannten Zustand wird der technische Hinweis je Ansicht einmal ausgegeben. Gelbe Schrift und punktierte Unterstreichung bleiben erhalten. |
| Remote | Beim Lesefehler, einer Verbindungstrennung und einem vom Server als zwischengespeichert markierten Stand erlischt die aktuelle Handlungsempfehlung. Über 90 Sekunden alte Abrufe gelten auch bei ausbleibender Antwort als veraltet. Ein Aufruf endet nach 15 Sekunden. Die erste vorübergehend fehlgeschlagene Erkennung wird nach 5, 15 und 30 Sekunden erneut versucht. Keine solche Wiederholung nach Berechtigungsfehlern oder einer erfolgreichen leeren Liste. Nach der Wiederverbindung zählt erst eine frische Antwort. |
| Messfelder | Bei Ausfall der lokalen PM2,5-, NO₂- und Windmessung bleiben konfigurierte Felder sichtbar. Ein vorhandener gültiger Ersatz hat Vorrang. Regen an und aus wird getrennt von eventuell fehlenden Vorhersageminuten angezeigt. Die Erweiterungen verwenden die vorhandenen Sprachkataloge für DE, EN und TR. Die Remote-Übertragung enthält dafür keine lokalen Quell-IDs. |

### Standortprobe mit 2.200 ppm CO₂

Testpunkt 49,47° N und 10,96° E, geschlossene Fenster, synthetische CAP-Meldung mit zwei Teilgebieten. Fürth hat die Warnkennung 909573999, Landshut 909274999. Bei 110 km/h in Fürth und 70 km/h in Landshut lieferte der durchgehende Test vom NINA-Abruf bis zum Raum dieselben Ergebnisse auf allen drei HA-Versionen.

| Datenzustand | Fürth / Landshut | Sperre | Raum | Binärsensor |
| --- | --- | --- | --- | --- |
| Ohne Europa-Karte | ja / nein | aktiv | Geschlossen lassen | aus |
| Gültige Datei auf Datenträger, zuvor inaktiv | ja / nein | aktiv | Geschlossen lassen | aus |
| Aktive Europa-Karte | ja / nein | aktiv | Geschlossen lassen | aus |

Eigene Gegenproben vertauschen Reihenfolge und Windwerte unabhängig voneinander. Die allgemeinen fachlichen Schwellenwerte und die 15-%-Ausnahme wurden nicht geändert. Die Komponenten für die Grundbewertung, den Binärsensor, die Begründungsrotation und die HTTP-Abstandssteuerung sind bytegleich mit der Ausgangsdatei. Die Warnaufgabe in `auto_polling.py` erhält nur die lokale Nachprüfung bei Kartenfertigstellung. Es entstand kein zusätzlicher regelmäßiger Internetabruf.

## Datenstand und Nutzungsrechte

- Die Länderkarte mit 254 Zeilen sowie die technischen Topologieregeln für 31 mehrdeutige Geometrien blieben unverändert. Die beiden früheren GZIP-Sammlungen und die kombinierte alte `geodata.sqlite` sind ausgeschlossen.
- Neu sind 402 deutsche Warngebiete auf Kreisbasis mit 462.848 Bytes in `assets/dwd/kreise.sqlite`. Quelle © Deutscher Wetterdienst, [DWD GeoServer](https://maps.dwd.de/geoserver/wfs?service=WFS&version=2.0.0&request=GetCapabilities), Abruf am 15.12.2026. © GeoBasis-DE / [BKG](https://www.bkg.bund.de) 2021 (Daten modifiziert). [Nutzungsbedingungen des DWD](https://www.dwd.de/copyright) und [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Die Koordinaten wurden verlustfrei gespeichert. Alle 402 Geometrien waren laut GEOS gültig und stimmten mit dem WFS überein. Je Gebiet wurden ein Innen- und ein Außenpunkt geprüft. 401 Kennungen kamen zusätzlich im geprüften europäischen Bestand vor. Für alle 401 bestätigte er den jeweiligen Innenpunkt.
- Die amtliche Kreiskarte deckt nicht sämtliche denkbaren Gemeinde-, See- oder Sonderkennungen ab. Unbekannte Kennungen werden nicht durch abgeleitete Gebietsnamen oder gekürzte Ziffern ersetzt.
- MeteoAlarm bleibt ein lokaler Bezug bei tatsächlicher Nutzung, Stand 13.11.2026. Die Überprüfung aller 2.019 Regionen und 1.811 Verweise gelang einschließlich Integritäts- und Fremdschlüsselprüfung. Die 71 früheren Verweise zu 68 ungeklärten Zielen erhalten keine vermuteten Nachfolger. Beide Karten verwenden denselben LRU mit höchstens 48 Einträgen.
- Die beiden MeteoAlarm-Originale und die daraus erzeugte SQLite-Datei werden nicht verteilt. Das [API-Portal](https://api.meteoalarm.org/metadata/v1) nennt CC BY 4.0. Für die automatisierte Nutzung der beiden separaten Dateien aus dem Dokumentenprojekt fehlt weiterhin eine eindeutige Bestätigung. Siehe die [Nutzungsbedingungen](https://meteoalarm.org/en/live/page/terms-and-conditions), `docs/LIZENZPRUEFUNG-MeteoAlarm.md` und `custom_components/lueftungsberater/assets/SOURCES.md` im Paket. Die unabhängige DWD-Lösung klärt diese Frage nicht.

## Prüfprotokoll

| Test | Ergebnis |
| --- | --- |
| HA 2026.6.0 | 10.939 bestanden, zusätzlich 45 von 45 unabhängigen Fällen |
| HA 2026.9.0 | 10.939 bestanden, zusätzlich 45 von 45 unabhängigen Fällen |
| HA 2026.10.4 | 10.939 bestanden, zusätzlich 45 von 45 unabhängigen Fällen |
| Umfang des regulären Satzes | Je Version 10.914 bisherige Prüfungen einschließlich CAPFIX-Historie und 25 neue Fälle. 32.817 Ausführungen im erfolgreichen Gesamtlauf. Die 135 unabhängigen Prüfungen sind separat gezählt. |
| JavaScript | 28 bestehende Dateien und der zusätzliche Test für Wiederholungen, leere Listen, Rechte, Alter und Erholung bestanden |
| Chromium 158.0.8127.0 | Vier reguläre Programme bestanden, darunter 3.456 Layout- und 2.400 Stilprüfungen, Tastatur, Touch, gespeicherte Ansicht, Neustart und getrennte Räume |
| Vier externe Browserprogramme | Alle bestanden. Nach 391 simulierten Sekunden ohne Erfolg keine alte Öffnungsanweisung in Übersicht oder Detail. Keine Überläufe bei 240, 300, 360 und 600 Pixel. 90 Varianten der technischen Hinweise, keine doppelten Hinweise. Regen an und aus im Messprotokoll für beide Datenwege kontrolliert. |
| Entscheidungen | 25.000 Binärsensor- und 50.400 zeitabhängige Auswertungen stimmten mit der geprüften Referenz überein. |
| Kartengrenzen | 419 archivierte und 12.000 synthetische Polygone mit GEOS 3.14.1 verglichen. 417 gültige und 2 ungültige Archivpolygone korrekt unterschieden. |
| Feeds | Alle 38 konfigurierten MeteoAlarm-Länder mit 1.416 archivierten Einträgen und zusätzlich der deutsche Vergleichsfeed mit 575 Einträgen eingelesen. Im Deutschlandbetrieb läuft NINA. |
| HA 2026.6.0 und 2026.12.2 | Getrennte HA-Core-Starts mit isoliertem Netz, zwei Räumen, acht Neuladungen, Mischkontakten, fehlenden Werten, Aktivierung, Konfigurationsmigration 1.15 auf 1.16, Sprachkatalogen und Entladen bestanden |
| v0.12.2 → RECHECK → Neustart | Drei HA-Prozesse auf 2026.9.0 mit zwei Räumen. Alle 18 früheren Entitäten einschließlich Zuordnungen erhalten, genau zwei neue optionale Empfehlungs-Binärsensoren. Die separate Zusatzprüfung berücksichtigt die beiden neuen Sensoren ausdrücklich. |
| LOCALGEO → RECHECK → Neustart | Drei weitere HA-Prozesse auf 2026.9.0. Konfiguration, Räume, Einstellungen und Entitätskennungen identisch. Beim Neustart keine erneute Übertragung der Quellen. |
| Historische Speicher | 27 zusätzliche Übernahmeprüfungen für alte Sitzungen erfolgreich |
| Wiederholungen | Je drei weitere Durchläufe der Fenster-, Remote-, HTTP-Abstands- und Warnungstests auf allen drei HA-Versionen mit je 171 erfolgreichen Fällen, insgesamt 1.539 Ausführungen |
| Projektqualität | Lokale HACS-Schema- und Katalogprüfung, Hassfest, Ruff F/E9, Übersetzungsschlüssel und Platzhalter, englischer Sprachersatz sowie Python-, JSON- und JavaScript-Syntax bestanden. |

Die erste vollständige Zwischenprüfung zeigte drei Fehler je Testumgebung. Ein leerer Sitzungszustand und ein NINA-Datensatz ohne Teilgebiete nutzten unnötig neue Hilfsfunktionen. Außerdem umgingen europäische Kennungen den bisherigen überprüften Geometriezugriff. Die Korrekturen beschränken den Sonderweg auf tatsächlich benötigte Flächen und DWD-Kennungen. Anschließend wurden alle drei vollständigen Testsätze erneut ausgeführt. Die bisherigen 139 Dateien unter `tests/` blieben unverändert.

### Wiederholung der Kernprüfungen

Mit den zum Projekt passenden HA-Testumgebungen, einer geprüften lokalen `LB_REGION_DB` sowie dem historischen `LB_CAPFIX_ROOT` für den gesonderten Bestandsvergleich wurde je Version dieser Aufruf verwendet.

```bash
python -m pytest -q -p no:cacheprovider tests/test_*.py tests/capfix_history.py
```

Die historischen Vergleichsdaten und das separate externe Testpaket liegen außerhalb des Projektarchivs. Für das unabhängige Paket wurden zusätzlich `LB_OLD_ROOT` auf v0.12.2 und `PYTHONPATH` auf den Projektstamm und dessen Ordner `tests` gesetzt. Die Kaltstarttests schalten die globale Test-Datenbank ausdrücklich ab. Die neue DWD-Datenbank kann aus einer lokal vorliegenden WFS-Antwort mit `python tools/build_dwd_districts.py export.json kreise.sqlite` neu erzeugt werden. Der Erzeuger erwartet einen freien Ausgabepfad und prüft die kanonische Ausgabe.

## Laufzeit und Ressourcen

Mediane derselben Last auf demselben Linux-Testsystem. Je Stand neun separate HA-Starts mit zwei Räumen und manueller Warnquelle sowie fünf separate Geografieläufe mit identischen Punkten und einer geprüften lokalen Europa-Datei. Prozessspitzen sind RSS des Testprozesses einschließlich HA und seiner Bibliotheken.

| Messwert | Ausgangsstand LOCALGEO | RECHECK |
| --- | ---: | ---: |
| Einrichtung, Laufzeit in ms | 94,23 | 90,94 |
| Einrichtung, CPU in ms | 49,79 | 46,86 |
| Einrichtung, Spitzen-RSS in MiB | 214,74 | 215,00 |
| 192 kalte Zuordnungen, Laufzeit in ms | 268,09 | 326,30 |
| 192 kalte Zuordnungen, CPU in ms | 222,13 | 212,44 |
| 960 Cachetreffer, Laufzeit in ms | 17,02 | 18,91 |
| 960 Cachetreffer, CPU in ms | 15,04 | 16,13 |
| Geografietest, Spitzen-RSS in MiB | 133,07 | 133,32 |
| Mitgelieferte Datenbanken in Bytes | 3.313.664 | 3.776.512 |
| Mit lokaler Europa-Datenbank in Bytes | 17.539.072 | 18.001.920 |

Die Einrichtungszeiten streuten von 70,17 bis 168,84 ms und beim neuen Stand von 69,80 bis 125,55 ms. Die CPU-Zeit für 192 kalte Zuordnungen sank leicht, während die gemessene Laufzeit stieg. Bei 960 Cachetreffern wurden rund 1,1 ms zusätzliche CPU-Zeit gemessen. Aus den Messungen ergibt sich keine allgemeine Beschleunigung. Die klarste Verbesserung betrifft die Zahl der Netzabrufe.

### Detailabrufe bei Kartenaufbau

Archivierter Polen-Feed mit 434 Einträgen, Warschau, festgesetzter Zeitpunkt passend zum Feed und künstliche Verzögerung von 100 ms je synthetischer Detailantwort. Gezählt wurden nur einzelne CAP-Detailabrufe. Die Simulation dient der Ablaufmessung und trifft keine Aussage über die reale Warnlage.

| Zustand | Detailabrufe zuvor | Detailabrufe jetzt |
| --- | ---: | ---: |
| Ohne Karte während des gesamten Abrufs | 229 | 4 |
| Karte von Beginn an aktiv | 1 | 1 |
| Karte während der ersten Antworten fertig | 229 | 5 |

Die vier noch ungeklärten Abrufe können bei Fertigstellung schon unterwegs sein. Erst danach wird der tatsächlich benötigte Link ergänzt. Im kalten Durchlauf blieb der Feed als unvollständig markiert. Im gesonderten Test einer spät fertiggestellten Karte wurde ein bereits vorhandener Text ohne erneuten HTTP-Abruf verarbeitet. Die Entscheidung verwendet weiterhin die ursprüngliche Beobachtungszeit.

Die beiden echten Downloads umfassten vor möglicher HTTP-Kompression 31.512.769 Bytes. Der gemeinsame Aufbau dauerte bei paralleler Laborlast in einem Lauf 13,36 s mit 4,47 s Prozess-CPU und etwa 12,46 MiB zusätzlichem Spitzen-RSS. Beide Quellprüfsummen, der Datenbankinhalt und die Zuordnung BE001 waren korrekt. Die Dateien werden über feste URLs ohne Standortparameter abgerufen. Andere Wetterabfragen können für die Standortauswertung Koordinaten verwenden.

## Grenzen

Die Messungen stammen aus einer gemeinsam genutzten Linux-Testumgebung. Die Browserprogramme verwenden Chromium 158 und simulierte HA-Antworten. Die reale Wohnung, das Wohnmobil, eine GPS-Fahrt und ein ausgefallener physischer Kontakt wurden nicht getestet. Ein echter Download der beiden vorgegebenen MeteoAlarm-Dateien lief über den Laborproxy. Warnungsverläufe einschließlich der Belastungsprobe für Polen waren lokale Wiederholungen. Die Prüfung umfasst keine flächendeckende Livekontrolle aller Behördenmeldungen.

Die bestehende Konfiguration kann erhalten bleiben. Das Archiv ist ein vollständiger Projektstand. Für die private Aktualisierung den Integrationsordner einschließlich `assets/dwd` vollständig austauschen und die HA-Ablage `.storage` erhalten. Eine Sicherung vor einem Testupdate bleibt sinnvoll. Es erfolgte kein Push, kein Tag, keine Veröffentlichung und kein Nachrichtenversand.
