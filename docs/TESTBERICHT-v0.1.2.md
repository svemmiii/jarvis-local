# FRIDAY Local v0.1.2 – Entwicklungs- und Testbericht

**Stand 10. Dezember 2026.** Die ZIP ist ein vollständiges Quellrepository für den eigenen GitHub-Upload. Der bisherige Einrichtungseintrag wird im Wartungsfenster übernommen. Die praktische Freigabe auf Raspberry Pi, Tablet und Sprachgerät steht aus.

## Reproduzierte Fehler

| Befund in v0.1.1 | Änderung und Nachweis |
| --- | --- |
| Nur der beim Setup gespeicherte HA-Eigentümer konnte persönliche Entitätsfreigaben verwenden. Ein anderes angemeldetes Konto erhielt trotz gespeicherter Freigaben keine wirksamen Rechte. | Opt-in für konkrete HA-Konten, getrennt für Lesen und Steuern. Die Prüfung umfasst Konto, HA-Recht, Freigabe, aktuellen Geräteschlüssel, Zweck und Zugangskanal. Im Test kann ein ausgewähltes Lesekonto den CO₂-Sensor lesen. Fremdes Konto und anonymer Textaufruf erhalten den Wert nicht. Ein bereits entzogener Zugriff wird erneut geprüft. |
| Die frühere Verlaufsprüfung erkannte die Frage „In welchem Land liegt er?“ ohne einleitendes „Und“ nicht zuverlässig als Fortsetzung. Die geprüften Tablet-Anfragen enthielten die vorausgehenden Frage-Antwort-Paare nicht. | Pronomen, Rückfragen, Rangfolgen sowie thematischer und dimensionaler Bezug werden im laufenden, authentifizierten HA-Chat ausgewertet. Ein HTTP-Test liest die wirklich gesendeten Nachrichten. Themen- und Benutzerwechsel werden gesondert geprüft. |
| Der nächstliegende statistische Gesprächstyp konnte eine Sachfrage als Witz behandeln. Die Selbstabfrage unterschied „wie viele“ und „wieviele“. | Selbstfragen werden semantisch eingegrenzt. Der kleine Klassifikator verlangt einen passenden Sprechakt, eine Mindestähnlichkeit und Abstand zur zweitbesten Klasse. Kreative Wünsche haben eine eigene Entscheidung. Mehrdeutige Eingaben erteilen keine Schaltfreigabe. |
| Der Provider konnte bei aktiviertem Kaltstart eine kürzere 12-s-Frist für die Generierung wählen. Eine kürzlich erfolgreiche Antwort beweist nicht, dass dasselbe Modell noch geladen ist. | Gemeinsame Gesamtfrist von der Benutzerprüfung bis zur Endantwort. Test mit 45 s Konfiguration und einer absichtlich über 12 s dauernden HTTP-Antwort. Ein zweiter Test hält die Antwort bis zum echten Ablauf einer konfigurierten 15-s-Frist zurück. Phase, Frist und Modellaufrufe werden geprüft. |

Die drei gemeldeten Zugänge auf der Referenzinstallation zeigten denselben Rechtefehler. Aus dem damaligen Bildschirmbild lässt sich weder die dort verwendete Benutzer-ID noch der Zustand jeder Registry-Identität rekonstruieren. Für die damalige Timeout-Meldung fehlt eine gemeinsame HA-/Tablet-Spur desselben fehlgeschlagenen Laufs. Die obigen Ursachen sind im Programm reproduzierbar. Den Einzelfall auf der Referenzinstallation muss die neue Diagnose bestätigen.

## Funktionaler Abnahmestand

| Auftrag | Ergebnis der Softwareprüfung |
| --- | --- |
| 1 · Umbenennung und Update | Aktive Domain, Manifest, WebSocket-Endpunkte, Panel, Agent, Speicher und Texte heißen FRIDAY. Ursprünglicher Required Notice und nötige technische Migrationsverweise bleiben erhalten. Ein echter v0.1.1-Quellstand wurde in einem temporären HA gestartet, mit Optionen, Token, Lesefreigabe und Timer befüllt, gestoppt und migriert. Zwei anschließende FRIDAY-Starts erhielten Eintrags-ID, Eigentümer, FRIDAY-Geräte-ID, Geräteidentität und genau denselben Timer. Zusätzlich wurden bytegenaue Rücknahme, ein unterbrochener Schreibvorgang, Kollisionen und die Rückmigration aktueller Timerdaten getestet. |
| 2–5 · Rechte und Bedienung | Bereich → Gerät → Entität ist die Standardansicht. Einzelausschlüsse überstehen die nächste Gruppenfreigabe. Einzel- und Sprachgeräterechte, geschützte Entitäten und neue Identitäten werden eigenständig geprüft. Ein echtes HA-WebSocket prüft den Adminzugang. Chromium prüft Gruppen, Vorschau, Filter, Einträge ohne Gerät, Paginierung und eine 390-px-Ansicht mit 1.000 Beispielentitäten. Die Effektivwerte im Panel beziehen sich auf das angemeldete Konto, die im Anfrageexport auf das Profil der jeweiligen Frage. |
| 6–9 · Verständnis und Kontext | Deutscher und englischer Wort-/Zeichengruppenklassifikator, kein zusätzliches Laufzeitmodell. 37 getrennte Beispiele für soziale Absichten und fachfremde Eingaben ergaben in diesem kleinen Korpus je 96,2 % Präzision und Trefferquote der positiven Klassen. Python-Daten der Beispielvektoren rund 114 KiB. Zusätzliche Regressionen prüfen zusammengeschriebene Mengenfragen, Themenwechsel, Höflichkeit, unklare Aussagen, Pronomen und die Verweigerung unbeabsichtigter Aktionen. |
| 10–13 · Sensoren, Räume und Berechnung | Automatische Messgröße, Einheit, Quellenart, Bereich, Etage, Standort, technische Geräte, Aliase und freigegebene Metadaten helfen bei der Auswahl. Die Tests trennen CO₂, Raumtemperatur, Außendaten, Prognosen, Status und Wohnmobil. Ein einziger geeigneter Wohnungssensor ohne HA-Raum liefert seinen Wert. Vergleiche berücksichtigen Gleichstand, zwei gezielt genannte Räume sowie frisch gelesene Differenzen. Der lokale begrenzte Rechenparser verarbeitet auch Zahlwörter, Dezimalwerte und kompatible Einheiten. HA-Zeit und Datum kommen aus der konfigurierten Zeitzone. |
| 14–18 · Gespräche und KI | Angeforderte Geschichten, Rätsel und Witze bevorzugen das lokale Modell. Die kleine lokale Sammlung wechselt auf Folgefragen und meldet ihr Ende. Der Prompt übernimmt Sprache, Stil und Funktionsgrenzen. Die lokale Ausgabegrenze variiert nach Aufgabe zwischen 128 und 512 Token. Die Freigabe, Budgetgrenze und Trennung für kostenpflichtige Anfragen bleiben bestehen. Die fünfstufige öffentliche Wissensfrage, der Wechsel zu einem neuen Thema, ein weiterer Benutzer und kreative Anfragen wurden bis zum tatsächlichen HTTP-Request geprüft. |
| 19–20 · Fehlermeldungen und Diagnose | Eigenes Profil und Kanal, effektive Rechte, Quellen und Ausschlüsse, Modellaufrufe, API-Zeit, Restbudget, Verarbeitungsphasen und gemeldete Token sind im begrenzten Export nachvollziehbar. Eine abgelehnte TCP-Verbindung, eine abgelaufene Gesamtfrist, ein abgeschnittenes Modellergebnis und eine fehlende Lesefreigabe wurden getrennt getestet. Der Puffer ist standardmäßig aus und umfasst höchstens 32 Anfragen. Browser und Companion lassen sich ohne unterscheidbare HA-Metadaten nur als persönlicher Assist-Zugang ausweisen. Anfragen an andere Agenten erscheinen nicht in diesem Puffer. |
| 21–24 · Timer, Lernen, Sprache und Sicherheit | Benannte und parallele Timer, Restzeit, Verlängern, Verkürzen, Pausieren/Fortsetzen, Abbruch, Erinnerungen, Zustellwege und Auswahl der gespeicherten Sprache werden mit HA-Diensten getestet. Beim echten Update blieb ein aktiver Timer erhalten. Die deutsche FRIDAY-Zustellung verwendet „Jetzt fällig: …“. Die Herkunft der früher gesehenen englischen Handybenachrichtigung ist offen. Der bestätigte Alias „Computerplatz“ für „Gaming-Ecke“ wird gespeichert und lässt sich zurücksetzen. Das Modell hat keine Ausführungsschnittstelle. Ein Berechtigungsentzug, hypothetische oder verneinte Sätze und ein Gerätewechsel erlauben keine unbestätigte Aktion. |
| 25–30 · Ressourcen, Verpackung und Planung | Die Tests belasten den vorhandenen Index bis 10.000 Einträgen. Das Archiv enthält das Quellrepository einschließlich CI, Tests, Lizenz und Anleitungen. Die bisherige Roadmap und die PolyForm Noncommercial License 1.0.0 gelten weiter. |
| 31 · Kaltstart und Energiemanagement | Vier Zustände wurden über einen lokalen HTTP-Server simuliert. Ein wirklich geschlossener TCP-Port, ein HA-Startskript, geladenes und ausgelagertes Modell sowie verzögerte Antworten werden unterschieden. Beim 12,3-s-Modelllauf bleibt eine unabhängige lokale Rechenfrage innerhalb 1 s beantwortbar. Der Stopppfad schützt laufende Anfragen und verzichtet bei gemeldeter Fremdinferenz oder unklarem Status auf das Herunterfahren. Keine periodischen Modellanfragen im Leerlauf. |

## Gesprächsverlauf am HTTP-Eingang

Einstieg über den echten HA-Dienst `conversation.process` mit authentifiziertem Kontext und derselben Gesprächs-ID. Ein lokaler Testserver las den JSON-Body des Providers, beantwortete die synthetischen Testfragen und meldete definierte Tokenzahlen. Alle vorherigen Frage-Antwort-Paare wurden in der richtigen Reihenfolge mit dem erwarteten Inhalt verglichen.

| Frage | Gesendete vollständige Paare | Umfang des Test-JSON¹ | Ausgabegrenze |
| --- | ---: | ---: | ---: |
| Wie hoch ist der Mount Everest? | 0 | 664 Byte | 128 |
| In welchem Land liegt er? | 1 | 776 Byte | 128 |
| Wie hoch ist der zweithöchste Berg? | 2 | 923 Byte | 128 |
| Wie viel niedriger ist dieser? | 3 | 1.056 Byte | 128 |
| Kannst du das genauer erklären? | 4 | 1.205 Byte | 512 |

¹ Gemessen durch einheitliche UTF-8-Serialisierung des empfangenen JSON, ohne HTTP-Header. Der anschließende Themenwechsel startete mit null Paaren. Lokale HTTP-Laufzeiten des Testservers lagen bei diesen kurzen Antworten im Millisekundenbereich. Die Einwirkung des zusätzlichen Kontexts auf reale Gemma-Inferenz, STT und TTS ist offen.

Im vorliegenden Export von OlliteRT 0.9.7-beta.1 dauerten vier erfolgreiche frühere Chat-Anfragen 5,609 bis 8,790 s, im Mittel 7,537 s. Die Modellliste antwortete in 4 ms. Dieser frühere Warmvergleich enthält keine Messung der neuen FRIDAY-Version. Private Rohprotokolle, Chattexte und Tokens des Benutzers sind kein Bestandteil der ZIP.

## Softwareprüfungen

| Prüfung | Beobachtung |
| --- | --- |
| HA Core 2026.12.1, Python 3.14.10 | 487 reguläre Tests bestanden, anschließend zwei separat ausgeführte Eventloop-Tests bestanden. Zweigabdeckung zusammen mit der Zeilenabdeckung im instrumentierten Lauf 92,72 %. |
| HA Core 2026.11.3 | Ebenfalls 487 reguläre und zwei separate Eventloop-Tests bestanden, instrumentierte Abdeckung 92,72 %. Eine ältere Dezember-Beta wurde nach Erscheinen der stabilen Nachfolgeversion aus der festen Matrix entfernt. |
| Sicherheitskritische Module | Auf beiden Core-Versionen je 100,00 % Zeilen- und Zweigabdeckung für `access.py`, `admin.py` und `config_flow.py`. |
| HA-Konformität | Offizielles Hassfest aus dem Core-Quellstand 2026.12.1 lokal gegen die Integration ausgeführt. Eine geprüfte Integration, null ungültige. Die Worker verwendeten unter Linux den Prozessstartmodus `fork`. |
| Panel | Chromium 158, DE/EN, 1.000 Zeilen, Mobilansicht, Einzel- und Gruppenfreigabe, Vorschau, Ausschluss und Filter erfolgreich. |
| Weitere Prüfungen | Ruff, der Mypy-Projektcheck und die Archivprüfung bestanden. Gitleaks 8.30.1 prüfte die lokal vorliegende Git-Historie. Die ZIP enthält die CI-Konfiguration für den späteren Upload. |
| GitHub/HACS | Für v0.1.2 wurde kein entferntes Workflow-Ergebnis erzeugt. Eine öffentliche HACS-Repositoryprüfung setzt den späteren Upload und die passende Sichtbarkeit voraus. |

## Ressourcenmessungen

Linux x86_64, Python 3.14.10, HA Core 2026.12.1. Die erste Tabelle misst den vollständigen lokalen Assist-Weg für einen CO₂-Wert mit 84 erteilten Freigaben. Pro Größe gab es 14 Abfragen. Bei so wenigen Stichproben entspricht der empirische p95 dem größten Einzelwert.

| Indizierte Entitäten | Index-Neuaufbau | Median der lokalen Antwort | p95 | Speicher der Testfreigaben | Modellaufrufe |
| ---: | ---: | ---: | ---: | ---: | ---: |
| 1.000 | 14,2 ms | 0,73 ms | 4,00 ms | 20.223 Byte | 0 |
| 3.000 | 43,0 ms | 0,69 ms | 1,22 ms | 20.223 Byte | 0 |
| 8.000 | 126,5 ms | 0,66 ms | 1,38 ms | 20.223 Byte | 0 |
| 10.000 | 145,9 ms | 0,74 ms | 1,45 ms | 20.223 Byte | 0 |

Mit 1.000 ausdrücklich freigegebenen Zielen lag der p95 für CO₂ bei 2,19 ms, für den Raumvergleich bei 2,13 ms, für eine manuelle Schaltung bei 2,25 ms und für die Zustandsabfrage bei 5,21 ms (jeweils 25 Messungen). Im separaten Stresstest mit 8.000 **freigegebenen** Zielen ergaben sich 45,21 ms p95 für die Lichtfrage und 12,99 ms für den Weg zum simulierten Modell. Die zusätzliche Automationslatenz p95 betrug 1,21 ms auf Core 2026.12.1 und 15,17 ms auf Core 2026.11.3. Beide Läufe hielten die 50-ms-Grenze ein.

**Installationsumfang.** Der reine Integrationsordner umfasst 960.239 Byte (rund 0,96 MB). Tests, Repositoryunterlagen, generierte Python-Caches und HA selbst sind darin nicht enthalten. Die Integration benötigt keine zusätzlichen Python-Pakete.

**Prozessvergleich mit 2.921 Entitäten.** Zwei frische temporäre HA-Prozesse auf demselben Linux-Host, identische Registries und vorausgeladene HA-Abhängigkeiten. Der FRIDAY-Prozess erhielt 84 Lesefreigaben und zwölf lokale Anfragen. Nach 15 s Beruhigungszeit wurde je Prozess 60 s lang CPU-Zeit gemessen. Speicherwerte stammen aus Linux `smaps_rollup`.

| Messgröße | Basis | Mit FRIDAY | Differenz |
| --- | ---: | ---: | ---: |
| Idle-CPU eines Kerns | 0,082 % | 0,177 % | +0,095 Prozentpunkte |
| Idle-RSS | 224,84 MiB | 229,55 MiB | +4,72 MiB |
| Idle-PSS | 211,36 MiB | 225,30 MiB | +13,94 MiB |
| Median-RSS nach lokalen Anfragen bzw. im Basisprozess | 222,44 MiB | 225,40 MiB | +2,96 MiB |
| Größter abgelesener RSS | 226,42 MiB | 229,77 MiB | +3,36 MiB |
| Einrichtung mit aufgebauter HA-Registry | – | 115,54 ms | – |
| Eigene Nutzdaten | 0 | 19.972 Byte | +19.972 Byte |
| Modellaufrufe | 0 | 0 | 0 |

Ein früherer 25-s-Vergleich mit Speicherabtastung im Prozess ergab +0,65 CPU-Prozentpunkte und überschritt den Zielwert für zusätzlichen Leerlaufverbrauch. Beim 60-s-Lauf lagen die Speicherablesungen außerhalb des CPU-Messintervalls. Die Einrichtungsmessung umfasst das Laden der Integration einschließlich Ersteinrichtung, jedoch keinen vollständigen Kaltstart des Raspberry Pi. Die RSS-Spitze ist das Maximum der Stichproben. Auf dem isolierten Testhost fehlte ein für mDNS verwendbares Netzwerkinterface. Die echten Hardwaregrenzen und die Langzeitstabilität sind damit weiterhin offen.

## Offene Hardwareabnahme

- Raspberry Pi mit der echten Installation und ihren übrigen Containern. Über 72 Stunden zusätzlichen RSS/PSS, CPU, Startzeit, Speicherwachstum und Automationslatenz gegen eine vergleichbare Basis messen. Anschließend den tatsächlich freigegebenen Wohnzimmer-CO₂-Sensor über Eigentümerkonto, berechtigtes Zweitkonto und gebundenes Sprachgerät prüfen.
- Samsung-Tablet mit dem installierten OlliteRT und Gemma. Bei geladenem und entladenem Modell, beendetem Server und fehlendem Netz testen. Bei gesperrtem Display Start- und Stoppskript separat auslösen, Zeitstempel im FRIDAY-Export mit OlliteRT vergleichen und die fünf Wissensfragen mit Kontext erneut messen.
- Physisches Voice-Gerät einschließlich Wake Word, Parakeet, Piper, Zwischenansage und unterbrechbaren Folgegesprächen. Timer auf Deutsch und Englisch über Anwesenheit, Abwesenheit und Neustart hinweg ablaufen lassen. Zur Herkunft des Push-Texts den ausgewählten Assist-Agenten und den auslösenden HA-Dienst gemeinsam erfassen.

Die ZIP eignet sich für diesen Praxistest. Die endgültige Produktivfreigabe setzt die Hardwareabnahme einschließlich Dauertest voraus.

[Ursprünglicher Auftrag](ENTWICKLUNGSAUFTRAG.md) · [Auftrag v0.1.2 mit Punkt 31](AUFTRAG-v0.1.2.md) · [Migration und Rückweg](MIGRATION.md) · [Modellstart](MODELLSTART.md) · [Prüfverfahren](PRUEFUNG.md)
