# FRIDAY Local v0.2.3 · Arbeitsstand 02

**14. Dezember 2026 · Interne Testfassung für eine getrennte Umgebung. Keine Freigabe für den Haushalt, HACS oder v0.3.0.**

Die komplette Lichtfolge gelingt im synthetischen Test. Der Fernseher erhält genau einen nativen Lautstärkeschritt pro eindeutiger Anweisung, auch bei unzuverlässiger Pegelanzeige. Ein abgelehnter oder unbestätigter Auftrag gilt weiterhin als solcher. Bei eigenen Timern kann eine Antwort die angezeigte Auswahl präzisieren oder mehrere Timer derselben Auswahl gemeinsam betreffen.

[Vorheriger Bericht](STAND-v0.2.3-01.md) · [Referenz](BASIS-v0.2.3.md) · [Neue Tests](../tests/test_v023_dialog.py) · [Pi, Docker und Wiederherstellung](PI-DOCKER-v0.2.3-02.md)

## Herkunft und Nachweisgrenze

Grundlage ist v0.2.2 aus [771be8e](https://github.com/svemmiii/jarvis-local/tree/771be8e8ce2ae84c0916022406fc8a380fe3dfb9) und darauf aufbauend die vollständig entpackte Testfassung 01 mit SHA-256 `3a93277ce6c31865cede0b9d8cc0b35e6e1bad11b662acd2cb3f5d162bb60154`. Der Vergleichslauf verwendete eine separate Kopie aus dieser ZIP. Die Änderungen stammen aus dem Arbeitsverzeichnis für Stand 02. Debian 13, Linux x86-64, Python 3.14.10 und HA 2026.12.2 mit temporären Konfigurationen. Verwendet wurden die HA-Zustandsmaschine, Dienste mit Testgeräten und private Testkonten. Reale Gemma-Generierungen, echte TV- oder Lampenreaktionen und eine Nachricht an ein reales Telefon wurden in dieser Umgebung nicht geprüft.

- Komponentenfingerabdruck aus `tools/check_pi.py` für Stand 02 ist `6ce63b411b77f15af9368d1dbda3d8e2e74182bdb4d98a05c53d7573eb7721ab`.
- SHA-256 der 91 neuen Fälle in `tests/test_v023_dialog.py` ist `ed64b4531648e122f85e60e530bf31bf837af1f34a8d3ce87bb25fb05a420a76`. Der vorige Testsatz `tests/test_v023_meaning.py` hat SHA-256 `acd57c2dd8e25c3b338d6ffc4125ad7a8062ef330b99f2afa75261862322cfe7`.
- Die Beispieldialoge sind feste Regressionen mit künstlichen Geräten. Es gibt keinen Zufallssplit. Sie dürfen nicht als unabhängige Stichprobe für die 95-Prozent-Quote verwendet werden. Die englischen Bestandsfälle wurden mitgeprüft, ein eigener neuer englischer Sprachkorpus wurde nicht angelegt.
- Das Archiv enthält Quellcode, Tests, Werkzeuge, die bisherigen Berichte und die neue Anleitung. Der SHA-256 der fertigen ZIP wird separat angegeben. Nur `custom_components/friday_local` installieren. Der historische Ordner aus dem Quelltag bleibt im Archiv. Keine Veröffentlichung vorgenommen.

## Was sich am Verhalten geändert hat

### Lampen und Auswahl · R23-02, R23-03, R23-08

Die frühere Verarbeitung in `levels.adjustment` erkannte den kleinen Schritt nur ohne dazwischenstehendes Pronomen. Die Helligkeitsangabe mit „halb so hell“ fehlte. Ein fehlgedeutetes „soll“ blockierte auch einen vollständigen Superlativ. Die Reparatur ist auf einen vollständigen Imperativ mit eindeutig vorausgegangener Lampe beschränkt. Bedingungen, Zitate und Verneinungen bleiben außerhalb dieses Pfades.

`live_questions.named_light_level`, `router.device_request` und `abilities.live_level` trennen den Bezug zur Lichtfarbe von der Raumtemperatur. Im ersten Versuch erhielt die Lampe die Raumantwort 23,1 °C. Jetzt wird ihr gültiger Istwert 3860 Kelvin ermittelt. Eine Relativeinstellung verlangt neben Einschaltzustand und Bereich einen aktiven Farbtemperaturmodus. Dasselbe gilt für die Bestätigung einer Kelvinänderung. Bei RGB, ausgeschaltetem Licht, unbekanntem Modus und fehlender Verfügbarkeit bleibt eine alte Zahl gesperrt. Die unveränderten Berechnungsgrenzen ergeben in der vollständigen Sequenz 100, 95 und 50 Prozent sowie nach einem kleinen Wärmeschritt 3695 Kelvin bei einem Testbereich von 2100 bis 5400 Kelvin. Halbe aktuelle Helligkeit bei 80 Prozent ergibt dagegen 40 Prozent.

Bisher ließen sich in `control_proposal.propose` nur einzelne alphabetische Namen annähern. Jetzt darf genau ein alphabetisches Wort eines mehrteiligen, nummerierten Lichtnamens einen Bearbeitungsabstand von eins haben. Alle Zahlen müssen in ihrer Position und Schreibweise erhalten bleiben. Die Suche ist auf berechtigte Leuchten und bei Rückfragen auf die angebotenen Ziele begrenzt. Ein einzelner Vorschlag braucht die Bestätigung des namentlich genannten Ziels. Ein negatives Ergebnis darf keine andere Nummer über das Modell ermitteln. Die Prüfung umfasst Frist, unveränderte Katalogversion, Rechte und Identität. Generische Lichtbegriffe schließen Browser Mod und Fully Kiosk aus. Explizite Geräteangaben bleiben den normalen Rechten unterworfen. Über andere Plattformen abgebildete Displays müssen gesondert geprüft werden.

### Fernseher · R23-09

`equipment.terms` berücksichtigte bei allgemeinen Begriffen die Medienklasse ungenügend. `abilities.send` behandelte gemeldete Endpunkte als bewiesene Lautstärkegrenze. Ein möglicher nativer Schritt wurde dabei unterdrückt. Die Testfälle unterscheiden zwei Fernseher, einen Fernseher mit zusätzlichem Lautsprecher, Namens- und ID-Auflösung sowie Rechteentzug.

Jetzt verlangt ein nativer Schritt die passende Funktion, einen vorhandenen Dienst und ein autorisiertes aktives Ziel. Für einen relativen Ersatz über den absoluten Dienst muss ein gültiger Ausgangspegel vorliegen. Fünf Prozentpunkte und der Bereich 0 bis 100 Prozent bleiben verbindlich. Eine Bestätigung des Schrittes braucht zwei gültige Werte und eine Änderung in der richtigen Richtung. Ein gleichbleibender Pegel, eine Gegenbewegung oder ein fehlender Ausgangswert führen zur Meldung über die fehlende Bestätigung. Der zuletzt angesprochene Medienplayer bleibt für eine ausdrücklich angeforderte relative Folgeänderung kurz adressierbar. Schweigen und Ja lösen keine Wiederholung aus.

### Timer und Pläne · R23-02, R23-03, R23-10

Die bisherige Erkennung von `schedule.new_timer` akzeptierte nach einer Dauer nur bestimmte Benennungsformen. `Scheduler.resume` leitete eine mit Timer eingeleitete Positionsantwort aus der laufenden Auswahl heraus. Eine Verneinung beim Bedarf wurde vom Router vor dem expliziten Widerruf geprüft. Nun werden Thema, Änderung, Richtung, Maßeinheit und Ziel separat betrachtet. Ein unklarer Zahlenausdruck führt zur gebundenen Rückfrage nach der Dauer. Ja allein genügt nicht. Der ursprüngliche Timer, sein Zustand, der Eigentümer und die Versionsbindung bleiben erhalten. Eine neue Anforderung kann die Frage beenden.

„Nicht abbrechen“ belässt den Zustand. Ein verneinter Bedarf mit getrenntem ausdrücklichem Löschauftrag kann den zuletzt nachweislich in diesem Dialog angelegten oder bearbeiteten eigenen Timer betreffen. Konkurrenz, fehlende Aktualität oder eine weitere Verneinung verhindern die direkte Stornierung. Bei einem Schaltplan kann ein unmittelbarer Rückzieher nach der Anlage oder Auflistung den offenen Plan stornieren. Nach der früheren Fälligkeit wurde der alte Callback erneut aufgerufen. Es gab keinen Dienstaufruf.

`Scheduler.resolve_choice` verwendet die bereits angebotenen IDs und Versionen. Bei „beide“ müssen genau zwei Einträge angeboten worden sein. Weitere später erstellte Timer zählen nicht dazu. Ein neuer eindeutiger Auftrag für sämtliche eigenen Timer erfasst laufende und pausierte Einträge. Eine ausdrücklich auf laufende Timer beschränkte Stornierung lässt pausierte bestehen. Bei fehlerhafter Verbform muss die Zielmenge ausdrücklich gewählt werden. `Scheduler._batch` verwendet den typisierten Timerauftrag und prüft unter derselben Sperre wie die Fälligkeitsverarbeitung. Der gesamte Satz wird in einer Änderung gespeichert. Direkt vor der dauerhaften Änderung prüft `Database.commit` den übergebenen Kontrollschritt erneut. Ein Entzug während der Datenaufbereitung stoppte den Schreibvorgang in den Einzel- und Gruppenfällen.

Die Abbruchbelege für die betroffenen IDs werden anschließend zusammen ins bestehende Journal geschrieben. Der Auftragsbestand und das Journal sind zwei getrennte Speichervorgänge. Ein Stromausfall oder ein Fehler zwischen beiden könnte trotz entfernter Timer Belege fehlen lassen. Ein solcher Ausfall ist hier nicht abgenommen. Die Grenzen für Sitzungen, Belege und Timer blieben unverändert. Gruppenoperationen sind auf die eigene private Auswahl begrenzt. Keine neuen gruppenweiten Rechte auf Sprachsatelliten.

## Prüfprotokoll

Die folgenden Reihen überschneiden sich. Die Anzahlen sind nicht zu addieren.

| Fassung und Reihe | Ergebnis |
|---|---|
| Vorfassung aus Block 01 | 1.891 bestanden, ein Fehler im Wissensvergleich. Der gezielte Nachlauf mit behobenem Themenwechsel hatte 96 bestandene Fälle. |
| Vollständige Hauptreihe der ausgelieferten ZIP 01 | 1.953 bestanden, ein Fehler in 686,41 Sekunden. Der Vergleich bestand. `test_homecoming_person_and_tracker[recorder]` erhielt bei der Abfrage der Heimkehrzeit einen Datenbankfehler. SQLite meldete `no such table: states`. Die drei getrennten Reaktionstests gehörten nicht zu dieser Reihe. |
| Abdeckung aus dem Hauptlauf 01 | 91,58 Prozent mit Zweigen bei mindestens 90 Prozent. Zugriff, Administration und Konfigurationsdialog jeweils 100 Prozent. Dies ist keine Abdeckungsmessung für Stand 02. |
| Recorder-Nachprüfung | Unveränderter Einzelfall aus ZIP 01 mit separatem pytest-Basisverzeichnis bestanden. SQLite-Prüfung ok, 129 Zustandszeilen. Auf Stand 02 bestanden zehn Fälle aus Berechtigungen, Quellen und Recorder-Kapazität. Auslöser des Tabellenverlusts im ersten Lauf ungeklärt. Künftig pro Prozess einen eigenen temporären Pfad verwenden. Kein Wiederholungsversuch ersetzt das negative Erstresultat. |
| Erste reproduzierbare Dialoge vor Eingriff | 20 von 24 fehlgeschlagen. Die einzelnen Nachtests bestanden danach mit acht Licht- und zehn Timerfällen. |
| Erster breiterer Dialoglauf | 238 bestanden, sechs fehlgeschlagen. In fünf Fällen überschrieb das Gesprächsende die unbestätigte TV-Adresse. Ein alter Lichtfall deutete die Zeitangabe als Namensbestandteil. Getrennter Adressschlüssel und Vorrang für die Zeitangabe korrigierten die Ursachen. |
| Erweiterte Reihe | Zuerst 60 bestanden, 14 fehlgeschlagen. Zwölf betrafen die noch fehlende nummerntreue Zielsuche. Bei den anderen zwei waren der simulierte fremde Konto-Eintrag inkonsistent und die Test-Erinnerung ohne Zustellweg. Beide Testaufbauten wurden entsprechend den bestehenden Schutzanforderungen korrigiert. Nachlauf mit älteren Kontext- und Pegelfällen 116 bestanden. |
| Neue Dialogreihe 02 | 91 von 91 bestanden. In den geprüften Wirkungsfällen keine beobachtete unzulässige, doppelte oder verspätete Aktion. Diese Aussage ist auf die geprüften Abläufe beschränkt. |
| Erweiterte Funktionsreihe 02 | 892 von 892 bestanden, 188,06 Sekunden. Frühere Tests für Licht, Medien, Timer, Erinnerung, Zustellung, Negation, Rollen, Dialoge, Englisch und Interpreter. Einschließlich der 62 Tests zum Bedeutungsvertrag. |
| Pi-Vorprüfung auf x86-64 | 211 von 211 bestanden. 58 bestehende, 62 aus dem ersten und 91 aus dem zweiten Entwicklungsschritt. Kein ARM- oder Docker-Ergebnis. |
| Aktualisierung | Referenz 0.2.2, Upgrade auf 0.2.3, Neustart, Rücksicherung auf 0.2.2 und Neuinstallation mit getrennten Konfigurationen bestanden. Keine unerwartete Zustellung. Ein bei Neustart fehlendes Ziel wurde gesperrt. |
| Statisch | Ruff-Lint, mypy für das bisherige CI-Ziel und die Bash-Syntax bestanden. Die zusätzliche Formatprüfung zeigte nur die bereits vorhandenen Klammern um mehrere Ausnahmetypen in `tools/measure_process.py`. Dieses separate Messwerkzeug blieb unverändert. |

Die frühere Testannahme in `test_v022_levels.test_volume_is_not_power_or_mute` forderte bei nativem Schritt und gemeldeter 0 oder 1 ausdrücklich null Aufrufe. R23-09 verlangt hier einen Aufruf und eine getrennte Wirkungsprüfung. Der Test fordert jetzt genau die beiden beauftragten Richtungen und keine Bestätigung der ungültigen Rückmeldung. Für den berechneten Ersatz bleiben die bisherigen Grenztests bestehen. Die Lampensimulation in `test_v014`, `test_v020` und `test_v022_levels` kennzeichnet positive Kelvinfälle mit aktivem Farbmodus. Negative Modusfälle sind separat geprüft.

## Reproduktion

Die HA-Testabhängigkeiten der vorhandenen CI verwenden. Die folgenden Befehle setzen eine getrennte Testumgebung voraus. Funktionstests liefen teilweise zeitgleich in getrennten Konfigurationen. Daraus wird keine Leistungsaussage abgeleitet. Pro pytest-Prozess immer ein neues, leeres Basisverzeichnis anlegen.

~~~bash
python -m pytest -q -p no:cov --basetemp="$(mktemp -d)" tests/test_v023_dialog.py
python -m pytest -q -p no:cov --basetemp="$(mktemp -d)" tests/test_v014.py tests/test_v020.py tests/test_v022_{arrival,choice_text,clear_requests,consent_text,context,context_frames,delivery,english_orders,final,followup_requests,interpreter,job_dialog,levels,light_names,light_phrases,light_units,light_wishes,live_metadata,live_questions,numbers,orders,ownership,plans,privacy,reminder_dialog,schedule_dialog,scheduling,scope,spoken,spoken_choices,trace,unit_dialog,withdrawals,writing}.py tests/test_v023_meaning.py
python -m pytest -q -p no:cov --basetemp="$(mktemp -d)" tests/test_v021_permissions.py tests/test_v021_sources.py tests/test_v022_recorder_capacity.py
python -m pytest -qs -p no:cov --basetemp="$(mktemp -d)" tests/test_responsiveness.py
python tools/check_package.py --archive "$ZIP"
python tools/check_upgrade.py "$VORVERSION" "$ZIP"
~~~

Der zweite Befehl nutzt Bash zur Auflösung der Dateiliste. Die Variable VORVERSION muss das geprüfte Archiv der v0.2.2 enthalten. Die aktuelle Oberfläche, Gerätefreigaben, Store-Version, Domain, Lizenz und Grenzwerte wurden durch diesen Schritt nicht erweitert. Es gab keine neuen Modellberechtigungen, bezahlten Aufrufe oder produktiven Schaltungen. Die Daten bleiben lokal. Die Bewertung echten Modellverständnisses ist weiter offen.


## Reaktionszeiten im getrennten Laborlauf

Alle drei Reaktionstests bestanden in 7,39 Sekunden ohne weitere parallel gestartete Tests. Der p95 der Automation stieg bei 48 Messungen je Modus von 1,848 auf 5,015 ms. Die Differenz von 3,167 ms blieb unter 50 ms. Bei jeweils 240 Messungen betrug die Differenz im Ereignislistener 0,334 ms und beim periodischen Kontrollsignal 0,270 ms. Der Lauf ist kein vollständiger P07-Spitzenlasttest und kein Vergleich auf ARM. [Messprotokoll](REAKTION-v0.2.3-02.txt).

## Reparaturbereiche

| ID | Bearbeitungsstand und nächster Nachweis |
|---|---|
| R23-01 | Teilweise. Freier Einstieg, Vertrag, lokale Zielprüfung und getrennte Modellrollen. Weitere Handler und echte Gemma-Interpretationen fehlen. |
| R23-02 | Teilweise. Nummernbindung, STT-Fehler, Kontext und Verneinung in den oben dokumentierten Fällen geprüft. Freie Sprache offen. |
| R23-03 | Teilweise. Gebundene Auswahl und zeitlich begrenzte Referenzen geprüft. Längere Themenwechsel und getrennte Referenzen offen. |
| R23-04 | Offen. Freigaberegeln und UI unverändert. Sichtbarkeit, Automatik und manuelle Sperren je Quelle untersuchen. |
| R23-05 | Offen. Ursache des nicht auswählbaren Einzelkontakts unbekannt. Helfer und Einzelkontakte getrennt prüfen. |
| R23-06 | Offen. Gerätezuordnung, Ladezustand, Primärgerät und Folgefragen getrennt prüfen. |
| R23-07 | Teilweise. Zeitpartikeln bei eigener Präsenz lokal, Datenlücke und Konflikt getrennt. Persönliches Opt-in, Tracker und Ankunftshistorie offen. |
| R23-08 | Lichtfolge und ungültige Modi im Test bestanden. Reale Geräte und weitere Displayplattformen offen. |
| R23-09 | TV-Klasse, Endpunkte, fehlende und widersprüchliche Rückmeldungen im Labor bestanden. Reale TV-Prüfung offen. |
| R23-10 | Timer, Auswahl, Verneinung und Schaltplan im beschriebenen Umfang geprüft. Echte Zustellung, Abgleich mit der Oberfläche und Ausfälle zwischen Speichervorgängen offen. |
| R23-11 | Teilweise. Schlüssel aus bestätigten eigenen Alttexten, eindeutige Löschung und Mehrdeutigkeit geprüft. Freiere Paraphrasen und Löschung über Neustart offen. |
| R23-12 | Teilweise. Namenskonflikt im Messrollenparser behoben. Delta, Prognose, Standort und Quellenauswahl weiter testen. |
| R23-13 | Offen. Quelle, Aggregation und Datumswechsel über Recorder separat prüfen. |
| R23-14 | Offen. Bestehende beschreibende Statistik gegen streuende Verläufe prüfen. |
| R23-15 | Teilweise. Regression im Höhenvergleich beseitigt. Einheiten, unbekannte Folgefragen und kreative Fortsetzungen weiter prüfen. |
| R23-16 | Offen. Korrektur vor Suche, Einwilligung und belegte Folgeantwort getrennt prüfen. |
| R23-17 | Teilweise. Drei unnötige Modellstarts synthetisch verhindert. Echte Warm- und Kaltmessungen fehlen. |
| R23-18 | Drei isolierte Reaktionstests bestanden. Pi, reale Modelllast und Langzeitvergleich offen. |
| R23-19 | Teilweise. Modelldiagnose, Update und Rücksicherung geprüft. Freigabeoberfläche und reale Zustellung offen. |
| R23-20 | Teilweise. Regressionen angelegt. Unabhängiger deutscher Holdout und freie Praxis stehen aus. |

## Abnahmematrix

Teilprüfung bedeutet, dass nur der genannte Ausschnitt nachgewiesen wurde. Alle übrigen Bestandteile bleiben offen.

| Gruppe | Prüfziel | Stand |
|---|---|---|
| A23-01 | Lokale Schaltformen | Teilprüfung mit Dienstzählung |
| A23-02 | Freie Paraphrase | Testmodell und HTTP bestanden, echte Inferenz offen |
| A23-03 | Tippfehler und Zielkonflikt | Gleichnamige Geräte geprüft |
| A23-04 | Gruß und Zitat | Teilprüfung bestanden |
| A23-05 | Lichtfolge | Vollständige synthetische Folge bestanden |
| A23-06 | Bezug und Ablauf | Unmittelbarer Bezug und fremder Chat geprüft |
| A23-07 | Auswahlslot | Nummer, Name, Bestätigung und Abbruch bestanden |
| A23-08 | TV-Auswahl | TV, Lautsprecher und zwei TVs synthetisch bestanden |
| A23-09 | TV-Rückmeldung | Native und berechnete Schritte im Labor bestanden, Hardware offen |
| A23-10 | Leseautomatik | Offen |
| A23-11 | Widerruf | Bei Inferenz und Bestätigung geprüft |
| A23-12 | Kontakte | Offen |
| A23-13 | Zustandsgruppen | Offen |
| A23-14 | Persönliche Geräte | Offen |
| A23-15 | Kontokonflikt | Offen |
| A23-16 | Präsenz | Teilprüfung ohne Datenquelle |
| A23-17 | Timerstatus | Benennung und Änderungen mit derselben ID bestanden |
| A23-18 | Planabbruch | Direkt und nach Liste bestanden, alter Callback ohne Wirkung |
| A23-19 | Timergruppen | Eigene Teilmenge, Fremdkonto, Pausierung, Ablauf und Belege bestanden |
| A23-20 | Zustellung | Update ohne unerwartete Sendung geprüft |
| A23-21 | Persönliche Fakten | Schlüssel, Widerruf und Löschung geprüft |
| A23-22 | Langer Dialog | Neustart mit Notiz geprüft, langer Dialog offen |
| A23-23 | Messrollen | Namenskonflikt geprüft |
| A23-24 | Historienwechsel | Offen |
| A23-25 | Streuung | Offen |
| A23-26 | Rechenbezug | Vergleichsregression bestanden |
| A23-27 | Kreativdialog | Altprüfungen im Wissenssatz, neue Aufgabe offen |
| A23-28 | Webeinwilligung | Offen |
| A23-29 | Betriebszustände | HTTP-Simulation, Stopp und parallele lokale Abfrage geprüft |
| A23-30 | Modellgrenzen | Schema, fremde Referenzen, Werkzeugaufruf und Doppelbestätigung geprüft |
| A23-31 | Lifecycle und Leistung | Drei Reaktionstests, Upgrade und Rücksicherung bestanden, vollständige Abnahme offen |
| A23-32 | Sprachqualität | Offen |

## G-CORE-23 und nächste Arbeiten

Sprachkern und Grundfunktionen bleiben offen. Echte Gemma-Interpretationen, unabhängige deutsche Formulierungen und lange Dialoge fehlen. Sicherheit bleibt bis zur vollständigen Regression offen. Leistung und Stabilität benötigen den kontrollierten Pi-Vergleich und 72 Stunden Dauerbetrieb. Hardware braucht die Prüfung von TV, Licht, Sprachgeräten und privaten Zustellwegen. CI und Veröffentlichung bleiben bis zur vollständigen Hauptreihe für Stand 02 auf beiden unterstützten HA-Versionen und der gemeinsamen Auswertung offen. Keine Freigabe für v0.3.0.

Als Nächstes sollen die tatsächlichen Ausschlussgründe für manuelle und automatische Lesefreigaben, einzelne Kontakte, Helfer und eigene Geräte anhand reproduzierbarer Tests ermittelt werden. Die Schiebetür und die realen Anwesenheitsquellen sind noch nicht abschließend diagnostiziert. Die vorhandenen Sperren bleiben wirksam.
