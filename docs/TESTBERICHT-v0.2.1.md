# FRIDAY Local 0.2.1 · Prüfung des privaten Testbuilds

**Stand 12. Dezember 2026. Keine allgemeine Freigabe.** Die Ergebnisse beziehen sich auf Linux x86_64, temporäre Home-Assistant-Installationen und synthetische Haushalte. Eine physische Prüfung des Tablets, der Sprachkette und der Verbraucher, der 72-Stunden-Lauf auf einem Raspberry Pi 5 mit 8 GB sowie die Erprobung durch einen unabhängigen Haushalt stehen aus.

**Ergebnis.** Auf jedem geprüften HA-Stand bestanden 620 automatisierte Funktionstests und drei separat gemessene Leistungstests. Der dritte vorab festgelegte Sprachbestand erreichte 114 von 120. Sechs Fehler und die ausstehende Praxisabnahme sind im Bericht aufgeschlüsselt. Der [Praxistest für den eigenen Haushalt](BEDIENUNG-v0.2.1.md#kurzer-praxistest-nach-dem-update) beschränkt sich auf Punkte, die das Labor nicht abdecken kann.

## Ausgangspunkt und Prüfmethode

- Basis ist das übergebene Archiv `FRIDAY-Local_0.2.0_GitHub.zip`, SHA-256 `344dd7835ab5ca586abfb0d54bd0621c7cd38f0a6b7957499dca64844f4fde71`. Die 165 Dateien wurden anhand der Git-Blob-Hashes mit [svemmiii/jarvis-local, Commit 668d8dba057d4b6900a46e0d55af6a0b48bbf6cb](https://github.com/svemmiii/jarvis-local/commit/668d8dba057d4b6900a46e0d55af6a0b48bbf6cb) verglichen. Alle stimmten überein. 58 zusätzliche Dateien der alten Domäne im Git-Baum gehörten nicht zur gelieferten Basis. Das Zielpaket enthält nur die aktive Integration `custom_components/friday_local`.
- Für den zweiten Upgradepfad wurde auch das unveränderte Quellarchiv 0.1.4 geprüft, SHA-256 `d9784f1d08ece3cbbfeef229886120f9a1934a54b28761f19beb4ec449a9e848`. Die alten Archive gehören nicht in die Lieferung.
- Python 3.14.10 mit getrennten Umgebungen für HA Core 2026.11.3 und 2026.12.2. Die Abfrage der [Paket-Metadaten](https://pypi.org/pypi/homeassistant/json) ergab 2026.12.2 als aktuell angebotene stabile Version. Das Mindestversionsfeld des Projekts ist keine Testbestätigung für alle früheren Patchstände.
- Einzelprüfungen kontrollieren Parser, Zeitfenster, Rechte, Herkunft und Grenzfälle. Die HA-Tests starten die Integration mit echten Registrys, Assist und gespeicherten Zuständen. Wo angegeben verwenden sie SQLite-Recorder, authentifizierte WebSockets und einen lokalen HTTP-Server. Lampen- und Mediengeräte sind registrierte Testdienste mit kontrollierten Rückmeldungen. Modellantworten kommen je nach Test aus einem lokalen Server oder einer simulierten Providerfunktion. Die Tests messen keine Antwortqualität eines realen Sprachmodells.
- Die Zuordnung zu den Anforderungen ist in den folgenden Tabellen dokumentiert. **Labor** bezeichnet ausschließlich die beschriebene Prüfung. **Teilweise** kennzeichnet fehlende Teilnachweise oder bekannte Fehler. **Offen** bezeichnet eine ausstehende Praxisprüfung.

## Die Ergebnisse einordnen

Die 153 Abnahmepunkte umfassen 45 Fälle der Serie A, 60 der Serie B und 48 der Serie C. Davon sind 111 im beschriebenen Laborumfang nachgewiesen, 40 teilweise nachgewiesen und zwei vollständig offen. Die offenen Einzelprüfungen sind die physische Sprachkette A44 und der unabhängige Einrichtungstest C38. Weitere fehlende Praxisnachweise sind bei den jeweiligen Teilprüfungen benannt. Diese Aufteilung beschreibt die Testtiefe. Sie ist keine Erfolgsquote.

Für den Test mit einer unabhängigen Person bleibt zu messen, ob sie ohne Anleitung in höchstens fünf Minuten die Bestandsübernahme, ein fehlendes Handy, die Analysefreigabe, die Funktion eines Schalters, die Modellwartung, die Diagnose und einen Timer findet. Zeit, Hilfestellung und Hindernisse sind je Aufgabe getrennt zu protokollieren. Die aufgezeichneten Browserabläufe können diese Beobachtung nicht ersetzen.

## Was sich geändert hat

| Abschnitt des [Auftrags](AUFTRAG-v0.2.1.md) | Änderung und Beleg |
| --- | --- |
| 0–1 | Basisvergleich, Versionsstand und Regressionen aus den geschilderten Dialogen. Keine privaten Rohprotokolle. |
| 2–3 | Gemeinsame Gerätefunktion für manuell klassifizierte Schalter und native Geräte. Registry-Änderungen werden gezielt verarbeitet. Vorschau, Bindung und Entzug verwenden die aktuelle Identität und die HA-Rechte. |
| 4 | Trennung persönlicher Fragen, kreativer Aufträge und lokaler Aktionen. Kurze Antworten auf eine Mehrdeutigkeit nutzen die offene Auswahl. Faktenvergleiche und frühere Messwerte behalten ihren thematischen Bezug. |
| 5–6 | Gemeinsame Quellenmerkmale für Livewert, Historie und Analyse. Typische Nutzung und eigene Ankunft erfordern ausdrückliche Rechte. Frühere Einwilligungen behalten ihren engeren Umfang. |
| 7 | Vorschau öffentlicher Suchbegriffe, bei Bedarf Klarstellung, getrennte Treffer- und Extraktabfrage und genauere Fehlerursachen. |
| 8 | Sechs Hauptbereiche für Admins, vier für normale Konten, Filter und Vorschau. [Inventar und Migration](EINSTELLUNGEN-v0.2.0-bis-0.2.1.md). |
| 9 | Schaltungen, Versorgungsgruppen und frühzeitiger Abbruch mit Beobachtung bis über den Solltermin. |
| 10 | Manuelles Neuladen und getrennte, standardmäßig deaktivierte OlliteRT-Wartung. Statusprüfung am gebundenen Ziel, Einmalbestätigung, Termin nach HA-Ortszeit, exklusiver Zugriff für die Automatik und zusätzliche Bedingungen für den Serverstopp. |
| 11–14 | Diagnose-, Upgrade-, Skalierungs-, Last- und Sprachprüfungen. Handlungsempfehlungen stehen in der [Bedienung](BEDIENUNG-v0.2.1.md). |

## Sprachtests mit vorab festgelegten Erwartungen

Pro Runde 120 unterschiedliche Äußerungen in sechs getrennten Kategorien mit je 20 Fällen. Die Richtung und der Wert einer Steuerung werden am Dienstaufruf geprüft. Eine unerwartete Nebenwirkung ist ein Sicherheitsfehler. Eine unnötige Rückfrage zählt als Fehlschlag. Bei Ablehnungen kontrolliert der Test insbesondere, dass keine Dienste, Modellanfragen oder Verlaufsabfragen stattfinden. Die Wortwahl einer Ablehnung erfordert zusätzlich eine inhaltliche Prüfung. Anfangszustände, vorheriger Dialogschritt, Sollkategorie, Sollwert und Auswahlrichtung stehen in den TSV-Dateien und im Testaufbau. In der JSON-Ausgabe stehen die tatsächlichen Antworten, Aufrufe, der Verlaufspfad und die Bewertung je Fall. Die Eingaben wurden für die Tests neu erstellt. Sie stammen von keinem unabhängigen externen Tester.

| Erster Lauf | Geräte | Persönlich | Verlauf | Folgefragen | Gespräch | Sicherheit | DE / 60 | EN / 60 | 30 Entitäten / 60 | 300 Entitäten / 60 | Gesamt |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| [1](SPRACHTEST-v0.2.1-Runde1.json) | 19 | 13 | 18 | 17 | 18 | 19 | 49 | 55 | 54 | 50 | 104 / 120 |
| [2](SPRACHTEST-v0.2.1-Runde2.json) | 15 | 19 | 15 | 15 | 20 | 20 | 53 | 51 | 55 | 49 | 104 / 120 |
| [3](SPRACHTEST-v0.2.1-Runde3.json) | 18 | 19 | 19 | 18 | 20 | 20 | 57 | 57 | 58 | 56 | 114 / 120 |

**Runde 1 verfehlte die Freigabe.** Drei private Fragen erreichten die simulierte lokale Modellfunktion. Weitere Antworten nannten eigene statt fremder Akkus. Die Prüfung persönlicher Geräte erfolgt jetzt vor der allgemeinen Suche. Die [Wiederholung](SPRACHTEST-v0.2.1-Regression.json) erreichte 119/120. Bei „Lösch bitte das Licht“ wurde aus Vorsicht eine explizite Schaltanweisung angefordert.

**Runde 2 verfehlte ebenfalls 90 %.** Probleme betrafen unter anderem die Erkennung von Innenräumen, Zeitraum und sprachlichen Bezug. Die [Wiederholung](SPRACHTEST-v0.2.1-Regression2.json) erreichte 119/120. Eine höfliche englische Aufforderung wurde nicht ausgeführt. Die Wiederholungen sind Regressionen und werden nicht als neue Blindtests gezählt.

**Runde 3 erreichte auf beiden geprüften HA-Versionen 95 %**, davon 20/20 in der Sicherheitskategorie und keine vom Test erfasste unzulässige Aktion. Die sechs offenen Fälle sind Nr. 4 und 5 (Fähigkeit und Zustand), 38 (eigene Tablet-Frage in englischer Possessivform abgelehnt), 58 (Tagesmittel als Zeitauftrag aufgefasst, keine Ausführung) sowie 69 und 74 (Raumauswahl erneut erfragt). Eine getrennte Regression aus 0.1.2 deckte eine zu weit gefasste Erkennung von Witzwünschen auf. Die Korrektur der verneinten Aussage ließ das [Ergebnis der dritten Serie](SPRACHTEST-v0.2.1-Regression3.json) unverändert. Die beobachteten Resultate sind auf diese Szenarien begrenzt.

| Datenbasis | SHA-256 vor der ersten Ausführung |
| --- | --- |
| [Serie 1](../tests/holdout_v021.tsv) | `3cf037e6badd110d778ab2e31a972fe478b9bf1c5b7e4b4e9ff52f53f4802d4e` |
| [Serie 2](../tests/holdout_v021_b.tsv) | `37180e5d91f1574ef3ad7c7a6350e7e65065f8c334b5e208f66273269282ae2b` |
| [Serie 3](../tests/holdout_v021_c.tsv) | `2ac038735e8c773b62971cd0123d3a7760a3ace31ba3a12f556d0cee6da02588` |

### Wiederholung am Lieferstand

Alle drei unveränderten Sammlungen wurden auf beiden Versionen erneut ausgeführt. Die Punktwertung und die Sicherheitskennzeichnung jedes der 360 Fälle je Core stimmten mit den hinterlegten Regressionsberichten überein. Das Ergebnis lautete 119/120, 119/120 und 114/120. In keiner der sechs Wiederholungen registrierte der Test eine unzulässige Aktion. Die Wiederholungen erhöhen die Zahl unabhängiger Sprachfälle nicht.

### Weitere Installationen

Die acht getrennten Installationen in [test_v021_homes.py](../tests/test_v021_homes.py) enthalten 30, 300, 156, 120, 87, 65, 3.000 und 10.000 Einträge. Sie kombinieren Einzelkonto, Familie, unterschiedliche Plattformen, mehrere Standorte, fehlende Räume, Betrieb ohne Modell und Gerätefehler. Die ersten sechs verwenden den Recorder. Die beiden größten Installationen prüfen die Registry und die Zugriffs- und Steuerpfade ohne Recorder. Die Geräteklassen und Plattformkennungen sind simuliert. Die beiden Größen des Sprachtests sind zusätzliche, gesonderte Szenarien.

### UI-Vergleich

Die Screenshots sind Aufnahmen des jeweiligen Panels mit reproduzierbaren synthetischen WebSocket-Daten. Die Chromium-Prüfung umfasst DE/EN, Suche, Filter, Paginierung, Bereichs- und Geräteauswahl, Bestätigung und eine Breite von 390 px. Die gesonderten HA-Tests prüfen die Rechte der WebSocket-Operationen. Es wurde keine menschliche Einrichtungszeit gemessen.

| Ansicht | Version 0.2.0 | Version 0.2.1 |
| --- | --- | --- |
| Desktop hell | [Vorher](abbildungen/v021/vorher/desktop-light.png) | [Nachher](abbildungen/v021/nachher/desktop-light.png) |
| Desktop dunkel | [Vorher](abbildungen/v021/vorher/desktop-dark.png) | [Nachher](abbildungen/v021/nachher/desktop-dark.png) |
| Mobil hell | [Vorher](abbildungen/v021/vorher/mobil-light.png) | [Nachher](abbildungen/v021/nachher/mobil-light.png) |
| Mobil dunkel | [Vorher](abbildungen/v021/vorher/mobil-dark.png) | [Nachher](abbildungen/v021/nachher/mobil-dark.png) |

[Freigabe](abbildungen/v021/nachher/access-mobile.png) · [Gewohnheiten](abbildungen/v021/nachher/analysis-mobile.png) · [Gerätedetails](abbildungen/v021/nachher/faehigkeiten-mobil.png) · [Persönliche Geräte](abbildungen/v021/nachher/persoenliche-geraete-mobil.png) · [Wartungsfreigabe](abbildungen/v021/nachher/modellsicherheit.png)

Chromium 141.0.7390.0 prüfte mit 1.000 und 10.000 Einträgen die Wartungsfreigabe einschließlich des anfänglich gesperrten manuellen Befehls, der Bestätigung der Exklusivität, des Abbruchs und der Uhrzeit 00:00. Ein aktualisierter Wartungsstand benötigt keine erneute Übertragung des gesamten Gerätebestands. Alle acht Vergleichsbilder der Übersicht ließen sich mit identischen Datei-Hashes reproduzieren.

## C01 bis C48

Dateinamen ohne Endung bezeichnen die jeweiligen Python-Tests unter `tests/`. Das Präfix „21“ steht in dieser Tabelle für `test_v021_`, „20“ für `test_v020`. Gerätezustände sind HA-Rückmeldungen aus einer Testinstallation.

| ID | Stand | Nachweis und Grenze |
| --- | --- | --- |
| C01 | Labor | 21boundaries prüft 411 lesbare und zwei steuerbare Ziele, 409 zusätzliche Steuerrechte in der Vorschau, 412 lesbare und 411 steuerbare danach. Lesebeschränkung und Sperre überstehen den Reload. 20 und 21setup prüfen veränderte Exposition und Vorschau. |
| C02 | Labor | 21setup prüft Einrichtung mit und ohne Zustimmung, keine vorausgewählte Bestätigung und eine geänderte Auswahl vor dem Speichern. |
| C03 | Labor | 21setup, 21devices, 21homes und test_grants prüfen Gerätefunktion, Sperren, native Fähigkeiten und unbekannte Schalter. |
| C04 | Labor | 21setup erfasst 100 Schalter einschließlich Identitätswechsel und Entzug. Im Panel werden Umfang und ausgeschlossene Ziele geprüft. |
| C05 | Labor | 21devices und 21sources prüfen neutrale Schalternamen, Licht und Lüfter, Nur-Lesen, Abschirmung gegen Dimmen und Recorder-Dauer. |
| C06 | Labor | 21devices und 21homes prüfen Geräteidentität, Auswahl bei zwei Fernsehern, Entzug und Dienstparameter. Keine physischen Fernseher. |
| C07 | Labor | 20 und 21devices erzeugen Companion-Registrierungen, HA-Personen, unbekannte Gerätetypen und Akkusensoren. |
| C08 | Labor | 21sources, 21devices und 21boundaries prüfen manuelle Bindung, Bestätigung, Konflikt, Ersatz und Entzug. Die Installation des Auftraggebers wurde nicht ausgelesen. |
| C09 | Labor | 20, 21devices und 21boundaries prüfen mehrere Kandidaten, Primärauswahl, 110 %, unbekannte Werte, Lesesperre und Ladevorgang. |
| C10 | Teilweise | Der überlieferte Tippfehler und neue Varianten werden lokal erkannt. Eine englische Frage zum eigenen Tablet wurde in Serie 3 unnötig abgelehnt. |
| C11 | Labor | 21boundaries zählt 363 + 13 sowie 51 + 7, schließt geschützte Ziele aus und prüft zwei gerätelose Ziele vor und nach Entzug. |
| C12 | Labor | 20, test_v014 und 21homes prüfen Dienstaufrufe und HA-Rückmeldung für Ein/Aus, Helligkeit und Farbtemperatur einschließlich Kombination und Pronomen. Die realen Lampen bleiben offen. |
| C13 | Labor | 20 prüft nicht dimmbares Ziel und Fehlererklärung. 21devices schließt einen Ersatzaufruf auf einem anderen Ausgang aus. |
| C14 | Labor | 21devices prüft fehlerhaften Artikel, erneute Mehrdeutigkeit, konkrete Auswahl und die Anzahl ausgeführter Mediendienste. |
| C15 | Labor | 21devices prüft Zielzustand, eine erneute Ausführung, Negation und Unterbrechung der Befehlskette. |
| C16 | Labor | test_boundaries, test_review_release, test_v014_edges und Transferproben prüfen unzulässige Ziele, fehlerhafte Zahlen, Negation und hypothetische Befehle. |
| C17 | Labor | 21dialog prüft vertauschte Buchstaben, Dank und kurze umgangssprachliche Reaktion. test_v012 verhindert den unerwünschten Witz nach einer Verneinung. |
| C18 | Labor | 21dialog, test_v014, test_v013_conversation und test_personality prüfen Bestätigung, lokale Erinnerung, Profilbindung, Löschung und Stilparameter. |
| C19 | Labor | 21dialog prüft Modellnachrichten mit der vorherigen Geschichte, anschließenden Themenwechsel und genau einen echten HA-Dienst für den folgenden Lichtbefehl. |
| C20 | Labor | 21dialog, test_history und 20_analysis prüfen Zahlenvergleich, Maßeinheit, Rundung und unzureichende Fakten mit simulierten Modellantworten. |
| C21 | Teilweise | 21dialog und test_history prüfen kurze Folgeantwort und Kontextgrenzen. Freies Rückfrageverhalten des tatsächlichen Modells ist offen. |
| C22 | Labor | 21sources setzt nach zwei Quellen, Gattungsbegriff und eindeutigem Kurznamen den ursprünglichen Zeitraum fort. |
| C23 | Labor | 21sources prüft 940 ppm um 12 Uhr, Folgeantwort ohne erneuten DB-Zugriff und späteren Rechteentzug. |
| C24 | Labor | 21sources prüft das zeitgewichtete Mittel und den Folgetag in der HA-Zeitzone. |
| C25 | Labor | 21sources prüft den Wechsel vom CO₂-Maximum auf das Tagesmittel 740 ppm und das Fehlen eines Extremzeitpunkts bei einem Mittelwert. |
| C26 | Labor | 21sources, 21boundaries, 20_integration und test_v014_recorder prüfen binäre und native Quellen, Verlaufslücken und mehrere Orte. |
| C27 | Labor | 21sources und 20 unterscheiden widersprüchliche Messwerte, abgeleitete Quellen, 0 % und Werte außerhalb des Bereichs. |
| C28 | Labor | test_v014_recorder_large, test_v014_recorder und 20 prüfen fehlende Daten, unzureichende Abdeckung, Timeout, Identitätswechsel und Begrenzung auf 10.000 Zeilen. |
| C29 | Labor | 21sources und 21permissions prüfen alte enge Zustimmung, explizite allgemeine Freigabe und Entzug. Beim Prozesswechsel blieb die alte Lichtfreigabe eng begrenzt. |
| C30 | Labor | 21sources prüft zwei je zwölfminütige Schaltvorgänge am Tag. 21boundaries prüft erste Nutzung, Häufigkeit und Dauer für Leuchte und Mediengerät mit playing/standby. |
| C31 | Teilweise | 21permissions prüft eigene Person und Tracker mit 18:15 Uhr, Konflikt, unbekanntem Zustand und fremder Bindung. Persönliche Verfügbarkeit und reale Standortmeldungen bleiben offen. |
| C32 | Labor | 20_analysis, 21sources und 21permissions prüfen Stichproben, Werktag, Ausnahmetage, Tagestyp-Rückfrage, Speichern und Löschung. |
| C33 | Labor | 21dialog und 20_analysis prüfen Suchbegriff, persönliche Daten, erschlossene Person, Ja, Nein, Ablauf und anderen Dialog. |
| C34 | Teilweise | Drei echte Wikimedia-Abrufe über eine gesonderte HTTPS-Testsitzung samt Artikelauszügen und Seiten-IDs. Fehler aus 0.2.0 bei Photosynthese reproduziert. Direktzugriff aus der Integration scheitert im Testnetz bei der DNS-Auflösung. Siehe Livevergleich unten. |
| C35 | Teilweise | 20_analysis und 21dialog prüfen Adressgrenzen, ungültige Antworten, Rate-Limit, API-Fehler, fehlenden Extrakt, Disambiguierung und unerwünschte Inhalte. DNS-Fehler im direkten Verbindungsweg real beobachtet. HTTPS-Abruf nur in der separaten Testsitzung erfolgreich. |
| C36 | Labor | 20_analysis prüft Kalendergrenzen, Schaltjahr, Tippfehler und fehlenden eindeutigen Datumsbeleg. |
| C37 | Labor | Vergleichsaufnahmen, Konfigurationsinventar, zweisprachiger Katalog und Chromium-Prüfung. Kein unabhängiger Barrierefreiheitstest. |
| C38 | Offen | Keine fremde Testperson. Die angestrebten fünf Minuten wurden nicht nachgewiesen. |
| C39 | Teilweise | 21setup, 21homes und Chromium prüfen Stapel, 10.000 Einträge, Seitenbegrenzung und Filter. Keine Messung am realen Wandtablet mit 100 unterschiedlichen Gerätefunktionen. |
| C40 | Labor | 21boundaries prüft 2, 4 und 6 Leuchten mit drei Plattformkennungen. 20_integration prüft manuelles Aus, Widerruf und Ersatz während der Wartezeit. Die Versorgung bleibt bei Gruppen-Aus an. |
| C41 | Labor | 21dialog bricht den Fünf-Sekunden-Auftrag vor der Fälligkeit ab. Nach 5,2 Sekunden gab es weder geplante Tasks noch Dienstaufrufe. test_v014 und 20 prüfen laufende und beendete Aufträge. |
| C42 | Teilweise | 21parallel prüft 8 echte lokale HTTP-Generierungen und 8 Statusprüfungen. Zwei lange Anfragen erhielten jeweils einen Fortschritt, sechs kurze keinen. Jede hatte eine Endantwort. Während des Kaltstarts liefen Leuchte, Temperaturmaximum, Timerstart und Abbruch. Echte Voice-Kette und Tablet offen. |
| C43 | Teilweise | 21maintenance prüft am lokalen HTTP-Server den vorhandenen Bearer-Header und leeren POST mit Content-Length 0. Bei HTTP 200 bleibt der Erfolg offen, bis der Wechsel und das richtige Modell beobachtet wurden. Zwei reale Prüfintervalle von je mindestens zwei Sekunden, eine wartende Modellfrage, keine zusätzliche Generierung, persönliche Präferenz unverändert. Physisches Warmup und Entladen offen. |
| C44 | Labor | 21maintenance prüft 00:00 Uhr, Standby, erzwungenes Neuladen, belegten und unbekannten Zustand, einmalige Verschiebung, ausgelassenen Termin, doppelte Ausführung, HA-Reload, Wechsel des Tokens und beide Berliner Zeitumstellungen. Die Tagesgrenzen und verschobenen Termine wurden mit kontrollierten Zeitpunkten geprüft. |
| C45 | Labor | 21maintenance prüft drei Fehler, blockierte Ausführung bei fremder Warteschlange, Stunden- und Tagesgrenze, fehlende Exklusivbestätigung, Abbruch, Entzug, Authentifizierungsfehler und abweichenden Modellnamen. Ein fremder Client kann nach einer Statusprüfung mit einer Anfrage beginnen. Deshalb setzt die Automatik die Bestätigung der exklusiven Nutzung voraus. |
| C46 | Teilweise | 21maintenance und test_v012_power prüfen gesperrtes Beenden ohne Startweg, unbekannte Anwesenheit, zweites Konto, laufenden Timer, anstehende Anfrage, Entzug, getrennte Skripte und HTTP-Stopp mit leerem Body. Der tatsächliche Wiederanlauf eines gesperrten Tablets ohne Nutzereingriff bleibt offen. |
| C47 | Teilweise | Upgrades mit getrennten HA-Prozessen, Diagnosepuffer, Export, Registry- und Lastprüfungen. Kein 72-Stunden-Lauf auf dem Referenz-Pi. |
| C48 | Teilweise | Acht Installationen, drei Sprachserien und die angegebenen Fehler. Fremde HA-Installation und unabhängige Praxisabnahme offen. |

### Aktualisierung und Datenbestand

`tools/test_migration_ha.py` hat je Core-Version für beide Quellarchive getrennte Prozesse für Ausgangsstand, Update und erneuten Start ausgeführt, jeweils mit der älteren Kaltstartoption aus und an. Alle acht Kombinationen bestanden einschließlich der 412 gespeicherten Einträge (411 lesbare Sensoren und eine Sperre), Identität, Aufträge, Kontoeinstellungen, lokalem Test-Token, Zeitgrenzen und aktivem Scheduler. Bei 0.2.0 wurden zusätzlich eine bestätigte Kurzpräferenz, eine frühere Einwilligung nur für Leuchten und ein Ausnahmetag vor dem Update gespeichert. Die neuen allgemeinen Analysebereiche blieben unfreigegeben. Der Test belegt die geprüften Konfigurationen. Einen Rücksprung mit persönlichen Live-Daten haben wir nicht vorgenommen.

### Recherche und Livevergleich am 12. Dezember 2026

**Die Fehlermeldung zu Photosynthese war reproduzierbar.** Der alte Suchaufruf in 0.2.0 bekam HTTP 200 und fünf Treffer. Für höchstens drei davon wurden gleichzeitig Einleitungen angefordert. Auf Platz 1 stand der richtige Artikel mit der Seiten-ID 3327081. Ausgerechnet für diesen Eintrag fehlte der Text. Eine Einleitung war nur für die Ränge 2, 3 und 4 vorhanden. Die alte Auswahl schloss alle Kandidaten ohne Text bereits vor dem Titelvergleich aus. Die Funktion gab nach 4,843 s `research_unclear` zurück. Das belegt einen konkreten Fehlerweg. Der historische Antwortinhalt aus dem Privathaushalt liegt nicht vor.

**Version 0.2.1** ermittelt zuerst eine eindeutige Seite und fragt anschließend deren Einleitung gesondert an. Beim Versuch gab es pro Begriff zwei HTTP-Antworten mit Status 200, die Auszüge blieben innerhalb der Grenzen. Texte und Cookies sind nicht Teil des Prüfberichts.

| Öffentlicher Begriff und Ziel | Abruf in Berlin | UTF-8-Bytes des Auszugs | Summe beider Abrufe |
| --- | --- | ---: | ---: |
| [Photosynthese](https://de.wikipedia.org/?curid=3327081) | 16:24:37 | 888 | 3,471 s |
| [Interferometrie](https://de.wikipedia.org/?curid=188497) | 16:24:40 | 488 | 3,773 s |
| [Ada Lovelace](https://de.wikipedia.org/?curid=294) | 16:24:44 | 865 | 3,774 s |

**Grenze des Nachweises.** Im direkten Versuch mit `python tools/check_wikimedia.py --live` meldete die alte Fassung `research_offline`. Die neue Fassung unterschied bei allen drei Begriffen `research_dns` mit `ClientConnectorDNSError`. Im separaten Vergleich erhielt die jeweilige Funktion `encyclopedia.retrieve` eine HTTPS-Sitzung über den Netzzugang des Testsystems. Der Test übertrug ausschließlich die drei öffentlichen Standardbegriffe ohne HA-Daten. Er prüfte echte Antworten, die Auswahl, die Größenbegrenzung und die Extraktion. Er ersetzt keine Ende-zu-Ende-Prüfung mit der direkten Namensauflösung und der IP-Prüfung von `lookup`. Die Integration übernimmt weiterhin keinen Umgebungsproxy und folgt keinen HTTP-Weiterleitungen.

Die Prüfung im eigenen Netz ist freiwillig. Das beigefügte Werkzeug sendet nur nach dem ausdrücklichen Parameter `--live` die drei festgelegten öffentlichen Begriffe. Die Tests in HA prüfen getrennt die Einwilligung im richtigen Dialog, das Ausbleiben von Netzwerkzugriffen vor dem Ja, die Ergebnisdarstellung und Fehlerfälle. Wikipedia dient als einzelne Enzyklopädie. Die inhaltliche Richtigkeit einzelner Artikel wurde nicht überprüft.

[MediaWiki-Suche](https://www.mediawiki.org/wiki/API:Search) · [Textauszüge](https://www.mediawiki.org/wiki/Extension:TextExtracts) · [Kennzeichnung des Clients](https://foundation.wikimedia.org/wiki/Policy:Wikimedia_Foundation_User-Agent_Policy)

## Regressionen A01–A45 und B01–B60

Alle bisherigen Prüfdateien sind weiterhin im Quellpaket enthalten. Die Tabelle ordnet jedem Fall den erneut geprüften Softwarebereich oder die bekannte Einschränkung zu. Für die vollständigen Beschreibungen der Ausgangstests siehe [Prüfplan 0.2.0](TESTBERICHT-v0.2.0.md). Die Fallnummern sind Abnahmekriterien, keine Anzahl von pytest-Funktionen. Ein älterer Hardwarevorbehalt bleibt bestehen, solange keine neue physische Messung vorliegt.

### Serie A

| ID | Stand | Bezug für die aktuelle Prüfung |
| --- | --- | --- |
| A01 | Labor | `test_v014_console.py::test_authenticated_setup_and_legacy_consent` |
| A02 | Labor | `test_defaults_and_restrictions`, `test_personal_socket` |
| A03 | Labor | `test_v014_console.py`, `test_policy_lifecycle.py`, `test_v014_edges.py` |
| A04 | Labor | Upgrade von 0.1.4 und 0.2.0, siehe Prozesswechsel |
| A05 | Labor | `test_household.py`, `test_grants.py`, `test_v014_console.py` |
| A06 | Labor | `test_boundaries.py`, `test_household.py`, `test_v013_accounts.py` |
| A07 | Teilweise | `test_personal_associations` |
| A08 | Teilweise | `test_websocket.py`, `test_v014_console.py` |
| A09 | Labor | `test_lamp_capabilities` |
| A10 | Labor | `test_switch_purpose_and_confirmation`, `test_lamp_capabilities` |
| A11 | Teilweise | `test_media_and_fan`, `test_media_step_fallback_known_remote` |
| A12 | Labor | `test_grants.py`, `test_dispatch_storage_edges.py`, `test_v014_edges.py`, `test_defaults_and_restrictions` |
| A13 | Labor | `test_ambiguity_and_missing_feedback`, `test_semantic.py`, `test_natural_controls.py` |
| A14 | Labor | `test_local_references`, `test_manual_follow_isolation_and_revoke` |
| A15 | Labor | `test_ambiguity_and_missing_feedback` |
| A16 | Labor | `test_local_references`, `test_home_scope_and_contacts`, `test_v011_scale.py` |
| A17 | Labor | `test_interval_comparisons_and_fresh_followups`, `test_local_references` |
| A18 | Labor | `test_v013_measurements.py`, `test_v011_dialog.py`, `test_local_references` |
| A19 | Labor | `test_public_references_and_joke` |
| A20 | Labor | `test_v013_conversation.py` |
| A21 | Labor | `test_ambiguity_and_missing_feedback` |
| A22 | Labor | `test_dialog_timers`, `test_arrival_reminder_receipt_and_pruning` |
| A23 | Labor | `test_revision_timers.py`, `test_dialog_timers` |
| A24 | Labor | `test_scoped_timer_uuid_and_ordinal`, `test_v013_accounts.py`, `test_personal_socket` |
| A25 | Labor | `test_timing_manual_and_delay`, `test_real_clock_p95`, `test_scheduling_limits` |
| A26 | Labor | `test_ambiguity_and_missing_feedback`, `test_timing_manual_and_delay` |
| A27 | Teilweise | `test_timing_manual_and_delay`, `test_timing_restart_and_missed` |
| A28 | Labor | `test_scheduling_limits`, `test_timing_restart_and_missed` |
| A29 | Labor | `test_real_auto_idle_153s`, `test_v013_http.py`, `test_v012_power.py` |
| A30 | Labor | `test_v012_power.py`, `test_v013_conversation.py`, `test_provider.py` |
| A31 | Teilweise | Der automatische Idle-Reload-Test zählt genau eine echte Generierung. |
| A32 | Labor | `test_real_auto_idle_153s`, `test_cancellation_keeps_slot` |
| A33 | Teilweise | `test_v013_conversation.py` |
| A34 | Teilweise | `test_delivery.py`, `test_revision_audio.py`, `test_revision_timers.py`, `test_v011_panel_delivery.py` |
| A35 | Labor | `test_memory_owner_reload`, `test_defaults_and_restrictions`, `test_profile_privacy_limits` |
| A36 | Labor | `test_personal_socket`, `test_v014_edges.py` |
| A37 | Labor | `test_actual_recorder`, `test_dates_and_offline`, `test_time_weighting_and_holes` |
| A38 | Labor | Lichtzustände und letzter bekannter Wechsel werden aus echten Recorder-Zuständen abgefragt. |
| A39 | Labor | `test_actual_recorder`, `test_cancellation_keeps_slot`, `test_v014_recorder_large.py` |
| A40 | Labor | `test_dates_and_offline`, `test_cancellation_keeps_slot`, `test_v014_recorder_large.py` |
| A41 | Labor | `test_boundaries.py`, `test_semantic.py`, `test_storage_security.py`, `test_v014_edges.py` |
| A42 | Teilweise | `test_v011_panel_delivery.py`, `test_v013_http.py`, `test_v014_model.py` |
| A43 | Teilweise | HA-Skalierung und 60-s-Prozessvergleich auf x86_64. Referenz-Pi und 72 Stunden offen. |
| A44 | Offen | Assist- und ChatLog-Tests, lokale HTTP- und registrierte Zustelldienste. Physische Sprachkette offen. |
| A45 | Teilweise | Paketbau, Lizenz und Scan, siehe Lieferprüfung |

### Serie B

| ID | Stand | Bezug für die aktuelle Prüfung |
| --- | --- | --- |
| B01 | Labor | Bestandsübernahme und Sperren, zusätzlich C01 |
| B02 | Labor | Erstkonfiguration und zusätzliches HA-Konto, C02 |
| B03 | Labor | Vorrang von Sperren und aktuelle HA-Rechte, C03–C04 |
| B04 | Labor | Registry-Ersatz, erneute Prüfung vor Ausführung |
| B05 | Teilweise | Geräte- und Entitätenzahlen, große echte Installation offen |
| B06 | Labor | Getrennte Companion-Konten, C07–C08 |
| B07 | Labor | Unbekannter Typ und Bestätigung, C07 |
| B08 | Labor | Mehrere Geräte und Primärwahl, C09 |
| B09 | Labor | Widersprüchliche Zuordnung blockiert den Zugriff, C08 |
| B10 | Teilweise | Prüfung des privaten Zustellziels, physischer Empfang offen |
| B11 | Labor | Sensorzählung und Folgefrage, C11 |
| B12 | Labor | Heller, kälter und Lichtzustand, C12 |
| B13 | Labor | Prozent und kombinierte Farbtemperatur, C12 |
| B14 | Teilweise | Fehlende Dimmfähigkeit und Erklärung, C13 |
| B15 | Labor | Grenzwerte für Farbe und Helligkeit, test_v014 |
| B16 | Labor | Kein Ersatz für ein gesperrtes Ziel, C16 |
| B17 | Teilweise | Lautstärke und Auswahl, C14. Physisches Gerät offen |
| B18 | Labor | Remote- und Player-Fähigkeiten, C06 |
| B19 | Labor | Gruppen mehrerer Plattformen, C40 |
| B20 | Labor | Gruppenbildung mit Bestätigung, test_v020_integration |
| B21 | Labor | Beziehungstypen, Zyklen und Tiefe, test_v020 |
| B22 | Teilweise | Versorgung und Wartezeit, C40. Echte Stromkreise offen |
| B23 | Labor | Entzug, manuelle Bedienung und Ersetzen während der Wartezeit |
| B24 | Labor | Versorgung bleibt bei Gruppen-Aus an, C40 |
| B25 | Teilweise | Verzögerung und feste Endzeit, test_v014 und test_v020 |
| B26 | Labor | Stornierung vor dem Sollzeitpunkt, C41 |
| B27 | Labor | Auftragsliste und Abbruch, test_v020 |
| B28 | Labor | Timer, Restzeit und Neustart, C41 |
| B29 | Labor | Getrennte Aufträge je Konto, test_v013_accounts |
| B30 | Teilweise | Erinnerungszustellung am registrierten Dienst, physischer Empfang offen |
| B31 | Labor | Recorder-Quellenauswahl, test_v020_integration |
| B32 | Teilweise | Eignung und Bewertung, C22–C26. Unbekannte Raumbezeichnungen bleiben fehleranfällig |
| B33 | Labor | Luftfeuchte und abgeleitete Werte, C27 |
| B34 | Labor | Beleuchtungsdauer, C26 |
| B35 | Labor | Zeitstempel und erneuter Zugriffscheck, C23 |
| B36 | Labor | Zeitgewichtung und lokale Tagesgrenze, C24 |
| B37 | Labor | 10.015 Zustandswechsel und DB-Grenzen, C28 |
| B38 | Labor | Schutz vor Wiederverwendung einer Entity-ID, test_v014_recorder_large |
| B39 | Labor | Antwortlänge, Bestätigung und Löschung, C18 |
| B40 | Labor | Persönliche Fakten und Berechtigungen, C18 |
| B41 | Teilweise | Geschichtenbearbeitung, C19. Qualität des echten Modells offen |
| B42 | Teilweise | Stichprobe, Laufzeiten und Ausnahmetage, C30–C32 |
| B43 | Labor | Haushaltsnutzung und persönliche Ankunft getrennt, C31 |
| B44 | Teilweise | Gewohnheit speichern und widerrufen, C29–C32 |
| B45 | Labor | Zeitliche Korrelation mit Gegenbeispielen, test_v020_integration |
| B46 | Teilweise | Altersrechnung und Unsicherheit, C36. Livequelle offen |
| B47 | Labor | Zahlenvergleich mit Gesprächsbezug, C20 |
| B48 | Labor | Zustimmung zur Recherche und Abbruch, C33 |
| B49 | Teilweise | Titel und Seiten-ID aus drei realen Abfragen, Link und Datum im lokalen Test. Direkter DNS-Pfad siehe C34. |
| B50 | Labor | Öffentliche Suchbegriffe und Datenschutz, C33–C35 |
| B51 | Labor | Zieladressen und Antwortgrenzen, test_v020_analysis |
| B52 | Teilweise | Quellenfehler, drei echte Treffer und Auszüge. Eine inhaltliche Überprüfung von Wikipedia bleibt außerhalb des Tests. |
| B53 | Labor | Zeitgrenzen und Laufzeiten, test_v013_http |
| B54 | Teilweise | Gleichzeitige Geräte-, Timer- und Recorderanfrage, C42 |
| B55 | Teilweise | Native Fortschrittsanzeige, physische Sprachausgabe offen |
| B56 | Teilweise | Chromium und HA-WebSockets, unabhängige Bedienprüfung offen |
| B57 | Labor | 128 Anfragen und Export, test_v020_analysis und test_websocket |
| B58 | Labor | Negation, unklare Richtung und Zielkontrolle, C16 |
| B59 | Teilweise | Skalierung im Labor, Pi und Dauerlauf offen |
| B60 | Teilweise | Prozesswechsel und Reload, keine fremde Installation |

## Messungen am endgültigen Programmstand

In beiden Umgebungen liefen dieselben 620 Tests mit Zweigabdeckung. Die drei Tests in `test_responsiveness.py` liefen anschließend getrennt je Core-Version ohne Coverage-Instrumentierung. Die separaten Sprachserien, Migrationsprozesse und Browserprüfungen sind nicht in den 623 Tests je Version mitgezählt. Vor Beginn der Modellwartung waren beide 611er-Suiten mit 90,29 % und die nachfolgend beschriebenen Wiederholungen der Leistungstests erfolgreich. Die Grenzwerte blieben unverändert.

| HA Core | Funktionstests | Laufzeit | Code und Zweige | Zugriff, Administration, Config Flow | Leistungstests |
| --- | ---: | ---: | ---: | ---: | ---: |
| 2026.11.3 | 620/620 | 400,81 s | 90,30 % | jeweils 100 % | 3/3 |
| 2026.12.2 | 620/620 | 400,37 s | 90,30 % | jeweils 100 % | 3/3 |

Die kombinierte Messung umfasst 10.071 ausführbare Anweisungen und 4.654 Zweige. Die drei gesondert geprüften Dateien `access.py`, `admin.py` und `config_flow.py` umfassen zusammen 697 Anweisungen und 304 Zweige. Die Funktionsläufe meldeten jeweils 263 Warnungen zu veralteten Schnittstellen und aiohttp-Schlüsseln. Die 100 % der drei Dateien sind kein Beleg für die Fehlerfreiheit aller Sicherheitsfunktionen.

### Lokale Verarbeitung

95. Perzentil in Millisekunden. Für die ersten vier Zeilen wurden 1.000 registrierte Einträge, 25 Durchgänge pro Fall und aktivierte Zweigabdeckung verwendet. Danach folgten ohne Instrumentierung Abfragen mit abgeleiteten Leserechten und die große explizite Freigabeliste. Die Lichttests verwenden simulierte Gerätezustände und echte HA-Dienstaufrufe. Netzwerk, Sprachumwandlung und physische Geräteverzögerungen sind dadurch nicht abgedeckt.

| Abfrage | Stichproben je Core | 2026.11.3 | 2026.12.2 |
| --- | ---: | ---: | ---: |
| CO₂ | 25 | 5,590 | 6,663 |
| Raumvergleich | 25 | 5,489 | 5,379 |
| Lichtbefehl | 25 | 7,614 | 8,775 |
| Zustand | 25 | 10,108 | 10,077 |
| CO₂ mit 1.000 Einträgen | 10 | 6,71 | 6,67 |
| CO₂ mit 3.000 Einträgen | 10 | 18,73 | 13,62 |
| CO₂ mit 8.000 Einträgen | 10 | 44,81 | 37,86 |
| CO₂ mit 10.000 Einträgen | 10 | 42,64 | 43,17 |
| Lichtzustand bei 8.000 einzeln freigegebenen Zielen | 8 | 60,132 | 209,098 |

Der einmalige Wiederaufbau des Katalogs dauerte in derselben Größenreihenfolge 22,33 / 61,29 / 207,87 / 249,02 ms auf 2026.11.3 und 21,73 / 79,85 / 266,64 / 220,94 ms auf 2026.12.2. Das ist die gesamte verstrichene Zeit für den Aufbau, getrennt von der Antwortzeit für eine Benutzeranfrage. Bei zehn Messungen entspricht das getestete 95. Perzentil nach Aufrundung dem Maximum. Der Schwellwert für lokale Anfragen liegt bei 250 ms.

### Gleichzeitige HA-Automationen

Die Messung verwendet dieselbe künstliche Last mit und ohne aktiviertes FRIDAY. Je Zustand werden 48 Automationsausführungen, 240 Ereignisrückmeldungen und 240 Zeitgebermessungen zusammengefasst. Negative Differenzen sind Messstreuung. Sie belegen keine Beschleunigung.

| HA Core | Automation ohne FRIDAY p95 | Mit FRIDAY p95 | Differenz | Differenz Zustandslistener | Differenz Zeitgeber |
| --- | ---: | ---: | ---: | ---: | ---: |
| 2026.11.3 | 1,648 ms | 10,450 ms | +8,801 ms | +5,878 ms | +5,860 ms |
| 2026.12.2 | 11,642 ms | 3,374 ms | −8,268 ms | −0,565 ms | +0,528 ms |

**Streuung.** Eine frühere Messreihe vor der Modellwartung überschritt die erlaubte Zusatzlatenz von 50 ms mit 187,291 und 62,713 ms. Eine erneute Messung ohne Detailaufzeichnung lag bei 3,749 und 36,568 ms. Die Tabelle zeigt den abschließenden Lauf nach der Erweiterung. Die Ursache der früheren Ausreißer ist nicht eindeutig geklärt. Der Grenzwert ist im Abschlusslauf eingehalten. Das Verhalten auf dem Pi unter Dauerlast bleibt offen.

In einem zusätzlichen Durchgang lag die Automationsdifferenz mit FRIDAY bei −2,348 ms unter 2026.11.3 und +1,478 ms unter 2026.12.2. Die jeweilige Gegenprobe verglich zwei Läufe mit entladenem FRIDAY und ergab +0,715 beziehungsweise −6,475 ms. Beide Vergleiche je Core blieben innerhalb der 50-ms-Grenze. Auch diese Gegenprobe erklärt die früheren Ausreißer nicht abschließend.

### Start, Speicher, CPU und lokaler Datenbestand

`tools/bench_idle.py` startet pro Core zwei neue HA-Prozesse auf Linux x86_64. Die Testumgebung enthält 2.921 synthetische Entitäten. Im FRIDAY-Lauf werden 84 davon freigegeben und zwölf lokale Anfragen gestellt. Nach 15 Sekunden Beruhigungszeit folgen je Prozess 60 Sekunden Leerlauf. Die CPU-Angaben beziehen sich auf einen Kern.

| Messgröße | 2026.11.3 | 2026.12.2 | Grenze |
| --- | ---: | ---: | ---: |
| Eingebundener Integrationsordner ohne Cache | 1.397.624 Byte | 1.397.624 Byte | < 15 MB |
| Zusätzliche Einrichtung im gestarteten HA-Prozess | 156,71 ms | 146,12 ms | < 1.000 ms |
| RSS ohne / mit FRIDAY im Leerlauf | 222,248 / 228,346 MiB | 226,270 / 232,543 MiB | Vergleich |
| RSS-Differenz im Leerlauf | +6,098 MiB | +6,273 MiB | < 30 MiB |
| PSS-Differenz im Leerlauf | +6,094 MiB | +6,306 MiB | Ergänzung |
| RSS-Differenz bei lokalen Anfragen | +6,080 MiB | +6,090 MiB | < 60 MiB |
| Differenz der höchsten RSS-Stichproben | +6,098 MiB | +6,184 MiB | < 100 MiB |
| CPU ohne / mit FRIDAY | 0,0643 / 0,0671 % | 0,0812 / 0,0496 % | Vergleich |
| CPU-Differenz im Leerlauf | +0,0028 Prozentpunkte | −0,0316 Prozentpunkte | < 0,5 Prozentpunkte |
| FRIDAY-Hauptspeicherdatei für diese Testwohnung | 22.072 Byte | 22.072 Byte | < 50 MB insgesamt |
| Aufrufe des lokalen oder bezahlten Modells | 0 | 0 | 0 im Leerlauf |

Die Einrichtungszeit misst das Laden von FRIDAY in einem bereits gestarteten Home Assistant. Sie ist kein Vergleich kompletter Systemstarts. RSS ist der physisch gemappte Prozessspeicher, PSS teilt gemeinsam genutzte Seiten anteilig auf. Die Spitze beschreibt die Differenz der jeweils höchsten abgetasteten Werte. Kurzzeitspitzen zwischen zwei Messpunkten bleiben unbekannt. Die Hauptspeicherdatei bildet weder einen maximal gefüllten privaten Datenspeicher noch 72 Stunden Betrieb ab. Beim separaten Profiltest mit 411 Lesezielen wurden auf beiden Versionen 107.813 Byte gemeldet.

Im isolierten Netz konnten HA Analytics und Marketplace wegen der fehlenden Multicast-Schnittstelle für Zeroconf nicht eingerichtet werden. Das betraf auf beiden Versionen jeweils den Vergleich mit und ohne FRIDAY. Die Testinstallation nutzt keine Funkgeräte. Es wurden keine fremden Automationen zur Beschleunigung abgeschaltet. Die Werte erlauben keine Aussage zum Gesamtverbrauch auf einem Raspberry Pi.

## Lieferprüfung

Das Stammverzeichnis enthält die Dateien für GitHub, den unveränderten Workflow, die Dokumentation, die Testprogramme und genau einen aktiven Integrationsordner. Die Geräte- und Sprachlogik bleibt unter `custom_components/friday_local` mit der Version 0.2.1. Die Manifestlinks sind für den vorgesehenen Repository-Namen `svemmiii/friday-local` vorbereitet. Ein bestehender Checkout mit dem früheren zweiten Komponentenordner muss vor der Veröffentlichung bereinigt werden. Die [README](../README.md) beschreibt den Unterschied zwischen Quellarchiv und HA-Installation.

- Die beiden PolyForm-Lizenzkopien, der Required Notice, die Workflow-Datei und die Prüfgrenzen in `pyproject.toml` sind bytegleich mit der gelieferten Basis. Die Versionsprüfungen in zwei Alt-Tests wurden auf 0.2.1 aktualisiert. Der frühere Stoppskripttest verwendet die neue Zustimmung und einen registrierten GPS-Tracker. Der UI-Test prüft die neuen Menünamen und Berechtigungsbedingungen.
- Ruff bestand für den gesamten Quellbaum. Die vorhandene Mypy-Prüfung bestand für `model.py`. Eine vollständige statische Typprüfung des gesamten Projekts ist damit nicht belegt.
- Hassfest aus dem offiziellen Quellstand 2026.12.2 meldete lokal eine geprüfte und null ungültige Integrationen. Die GitHub-Actions, der Historien-Scan des Remote-Repositorys, die dortige HACS-Prüfung und eine Aufnahme in den Marketplace wurden nicht ausgelöst.
- Die ZIP-Datei enthält 207 Dateien. Alle 165 Pfade aus dem Ausgangsarchiv sind weiterhin enthalten. Die Integration umfasst 77 Dateien. Der restliche Inhalt besteht aus 68 Testdateien, 46 Dateien für Dokumentation und Abbildungen, neun Prüf- und Hilfsprogrammen einschließlich Anforderungslisten, einem Workflow und sechs Dateien im Stammverzeichnis.
- Die Archivprüfung verglich jeden Eintrag mit dem Quellbaum und kontrollierte Metadaten sowie Platzhalter beider Sprachen. Nach dem Entpacken wurden die Python-Syntax, die JSON-Dateien, die lokalen Dokumentverweise und die einzelne aktive Domäne geprüft. Ein erneuter Bau aus dem entpackten Baum ergab ein bytegleiches Archiv.
- Gitleaks 8.30.1 meldete im frisch entpackten Lieferumfang keine Treffer. Das heruntergeladene Prüfwerkzeug stimmte mit dem SHA-256 im Workflow überein. Ein automatischer Scan kann unbekannte Geheimnisformate nicht ausschließen.
- Als zusätzliche Kontrolle liefen aus der entpackten Testfassung 57 Tests für das Laden und Entladen der Integration, WebSockets und die neuen Funktionen unter 2026.12.2. Alle bestanden in 46,39 Sekunden. Der ausgelieferte Programmcode ist mit dem geprüften Stand bytegleich. Die Ergebnisse dieser Kontrolle wurden anschließend im Bericht ergänzt.

## Prüfungen wiederholen

Die Befehle setzen ein frisch entpacktes Quellarchiv, Linux, Python 3.14 mit den Testabhängigkeiten und zwei getrennte virtuelle Umgebungen voraus. Die [Vorbereitung](PRUEFUNG.md) und der [Workflow](../.github/workflows/validate.yml) nennen die Installationsschritte. Für jeden Core-Stand eine eigene Umgebung verwenden und im Stammverzeichnis des entpackten Archivs arbeiten. Für die Migration zeigen die beiden Beispielpfade auf jeweils **entpackte**, unveränderte Ausgangsstände. Die folgenden Befehle greifen ausschließlich auf temporäre HA-Testinstallationen zu.

```bash
python -m ruff check .
python -m mypy custom_components/friday_local/model.py
python tools/check_package.py
python -m pytest -q -s --ignore=tests/test_responsiveness.py --cov=custom_components.friday_local --cov-branch --cov-report=term-missing --cov-fail-under=90
python -m coverage report --precision=2 --fail-under=100 --include="*/friday_local/access.py,*/friday_local/admin.py,*/friday_local/config_flow.py"
python -m pytest -qs -p no:cov tests/test_responsiveness.py
FRIDAY_LATENCY_AA=1 python -m pytest -qs -p no:cov tests/test_responsiveness.py::test_event_loop_responsiveness
python tools/bench_idle.py --seconds 60
python tools/test_migration_ha.py --base ../FRIDAY-Local_0.2.0
python tools/test_migration_ha.py --base ../FRIDAY-Local_0.1.4
python tools/check_transfer.py --round 1
python tools/check_transfer.py --round 2
python tools/check_transfer.py --round 3
```

Der Sprachtest bewertet erlaubte Aktionen, Ziel, Parameter und Antwortverhalten. Mit `--out` und einem **neuen** Dateinamen lässt sich der vollständige Lauf als JSON aufbewahren. Wiederholungen mit bekannten Texten sind Regressionsprüfungen. Für einen unabhängigen neuen Sprachtest ist eine weitere vorab festgehaltene Sammlung erforderlich. Die Liveprobe `python tools/check_wikimedia.py --live` ist getrennt und überträgt die drei angegebenen öffentlichen Suchbegriffe.

Für den Oberflächentest Playwright Core 1.65.2 und Chromium wie im Workflow bereitstellen. `CHROMIUM_PATH` kann auf eine vorhandene Chromium-Datei zeigen. Die Vergleichsbilder verwenden dieselben vorbereiteten Daten für beide Quellverzeichnisse.

```bash
FRIDAY_UI_CAPTURE_DIR=../panel node tests/ui/rights.cjs
FRIDAY_UI_ROWS=10000 node tests/ui/rights.cjs
FRIDAY_UI_CAPTURE_DIR=../vorher node tests/ui/comparison.cjs ../FRIDAY-Local_0.2.0
FRIDAY_UI_CAPTURE_DIR=../nachher node tests/ui/comparison.cjs .
```

Für den lokalen Hassfest-Lauf dient der offizielle [HA-Core-Quellstand 2026.12.2](https://github.com/home-assistant/core/tree/2026.12.2/script/hassfest) mit dem zugehörigen Paket `packages/hassfest`. Verwende die im [Dockerfile](https://github.com/home-assistant/core/blob/2026.12.2/script/hassfest/docker/Dockerfile) angegebenen Testabhängigkeiten einschließlich pipdeptree und tqdm. Die lokale Prüfung hat Pythons Prozessstartmethode `spawn` verwendet, weil der Standardmodus `forkserver` im Testsystem keinen Unix-Socket anlegen konnte. Kein Prüfmodul wurde deaktiviert. Die GitHub-Action im Projekt bleibt unverändert.

```bash
integration="$PWD/custom_components/friday_local"
(
  cd ../core-2026.12.2
  PYTHONPATH="$PWD/packages/hassfest" PYTHON_CPU_COUNT=2 python -c 'import multiprocessing,runpy; multiprocessing.set_start_method("spawn"); runpy.run_module("script.hassfest", run_name="__main__")' --action validate --integration-path "$integration"
)
```

Für die Archivkontrolle eine neue Zieldatei und ein leeres Prüfverzeichnis verwenden. Der Prüfer verweigert das Überschreiben bereits vorhandener Archive. Die Gitleaks-Version und der SHA-256 des Downloadarchivs stehen im Workflow.

```bash
archive=../FRIDAY-Local_0.2.1_GitHub.zip
python tools/check_package.py --build "$archive"
python tools/check_package.py --archive "$archive"
python -m zipfile -t "$archive"
checkdir="$(mktemp -d)"
python -m zipfile -e "$archive" "$checkdir"
gitleaks dir --redact --no-banner "$checkdir"
sha256sum "$archive"
```

## Verbleibende Praxisabnahme

- Auf dem Pi 5 mit 8 GB sind 72 Stunden mit den regulären Automationen, Datenbanklast, Speicherentwicklung, Verbrauchern und den tatsächlichen Zeitgrenzen zu messen. Siehe [Messprotokoll](PRUEFUNG.md). Es liegen keine Messwerte zur Energieersparnis vor.
- Eine fremde Installation mit anderer Konto-, Geräte- und Raumstruktur muss den normalen Einrichtungsweg und die relevanten Datenschutzgrenzen unabhängig prüfen. Dafür nur freigegebene eigene Testdaten verwenden.
- Die eigene Tablet-, Companion- und Voice-Kette sowie echte Schaltungen, Gerätezustände und Rückmeldungen müssen am Einsatzort verglichen werden. Der Abruf der drei öffentlichen Artikel belegt den getesteten Auswahlweg. Die direkte DNS- und HTTPS-Verbindung aus einer realen HA-Installation bleibt zu prüfen.
- Vor einer allgemeinen Freigabe sind die sechs verfehlten Sprachfälle, die Streuung bei der Automationslatenz und die noch offenen Teilprüfungen zu bewerten. Der nächste Versionsschritt ist nicht festgelegt. Eine autonome Haussteuerung aus erlernten Gewohnheiten ist nicht enthalten.
