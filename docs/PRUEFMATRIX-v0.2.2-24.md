# Was der Arbeitsstand 24 abdeckt

Die Tabelle ordnet den Prüffamilien X01 bis X28 je eine konkrete Erwartung, den beobachteten Ausschnitt und einen Nachweis zu. **Bestanden** bezieht sich auf den angegebenen Laborversuch. **Teilweise** kennzeichnet ein noch fehlendes Ergebnis innerhalb der Familie. **Offen** bedeutet, dass der nötige Nachweis fehlt. Eine bestandene Programmprüfung kann mit einer verfehlten Sprachabnahme zusammenfallen.

[Bericht und Grenzen](TESTBERICHT-v0.2.2.md#arbeitsstand-24) · [Testfunktionen je Plattform](PRUEFLAEUFE-v0.2.2-24.json) · [Sprachergebnisse](SPRACHTEST-v0.2.2-24.md) · [Prüfung mit echter Hardware](ABNAHME-v0.2.2.md)

## Neue Prüfungen in Stand 24

[18 Randfälle](../tests/test_v022_peak_edges.py) · [Kosten des HA-Verlaufs](../tests/probe_chat_windows_022.py) · [Pi-Test](Pi-Vergleich-v0.2.2.md#kapazitätsprüfung-für-stand-24)

| Bereich | Geprüfte Eigenschaft |
|---|---|
| F07 und X05 | Ein Lichtgespräch neben dem Timer, Restzeit nach 625 ms, Pause, exaktes Fortsetzen sowie sieben Sekunden- und Minutengrenzen in Assist und Bedienfeld. |
| F01, F07 und X10 | 540 Restzeitfragen, Timerabbruch, Schutz vor wiederholter Pause, Bestätigung unter Speicherdruck und unveränderte Schutzfrist. |
| F15 und X22 | Eine einzige Ausführung bei zwölf gleichen Aufrufen. Sieben klare Ablehnungen bei acht verschiedenen Anfragen und einem freien Platz. Keine Reservierung bei verweigertem Gespräch. |
| F15 und X23 | Timerabbruch bei 40 belegten Aufgaben, lokale Abfrage bei 32 belegten Aufgaben, lokales Wissen und Lesen in gemeinsamem Grenzfall. |
| F15 · Zusatzmessung | 1.000 Leseanfragen je Durchgang, vier Durchgänge je HA-Version in wechselnder Reihenfolge. Die Originaldaten des HA-Verlaufs bleiben erhalten. |

## Zusätzliche Prüfungen aus Stand 23

[Elf Kapazitätstests](../tests/test_v022_capacity.py) · [Speicher- und CPU-Vergleich](../tests/probe_capacity_022.py) · [Ausführung auf dem Pi](Pi-Vergleich-v0.2.2.md#kapazitätsprüfung-für-stand-23)

| Bereich | Geprüfte Eigenschaft |
|---|---|
| F01, F04, X01, X02 | 70 neue Gespräche, Zugriff auf alten Kontext, laufende, wartende und offene Gespräche sowie Wiederverwendung des ältesten zulässigen Eintrags. |
| F05, F07, F13, X07, X10, X11 | 620 zusätzliche Leseaufträge, 16 konkurrierende Schaltwiederholungen, acht Bestätigungen, Timer, Zeitplan, Widerruf vor dem Schalten. |
| F09, F15, X22 | 520 zusätzliche CO₂-Abfragen, Ablauf der Filter, Schutz eines Schreibauftrags bei mehreren Zeitfenstern, 512 streng geschützte Kennungen. |
| F15, X23 | 80 getrennte Wissensfragen, echte Belegung der Modellwarteschlange mit kontrolliertem Transport, lokales Lesen, Schalten, Timerabbruch und Stopp sowie automatische Erholung. |
| F17, X21 | Getrennte Diagnosen für die Grenzen der Gespräche, Tasks und Modellwarteschlange. |

## Zusätzliche Prüfungen aus Stand 22

Die [39 neuen Funktionstests](../tests/test_v022_chat_admission.py) laufen im Haupttest. Davon bestanden auf Stand 21 mit denselben Testdateien 24. Zwölf verfehlten die neue Vorgabe für den Verlauf bei abgewiesenen Anfragen. Drei verwenden den zuvor nicht vorhandenen internen Prüfmodus.

| Bereich | Erwartung | Prüfung |
|---|---|---|
| F01, F15, X01, X22 | Eine abgewiesene direkte Textanfrage darf den bisherigen Verlauf bei vollem Wiederholungsschutz nicht vergrößern. | Überlast, doppelte Eingabe, Deutsch und Englisch, Diagnose ein und aus. Die [Lastmessung](LEISTUNG-v0.2.2-22.md#direkte-textanfragen-bei-überlast) prüft 400 Ablehnungen je Serie. |
| F01, F04, X01, X02, X10 | Stopp bleibt möglich. Eine Bestätigung bleibt an die berechtigte Person und den Kanal gebunden. | Fremdes Konto, anderer Kanal, Antwort auf eine offene Rückfrage, Abbruch und Entladen während der Identitätsprüfung. Keine zusätzliche Geräteaktion bei Ablehnung. |
| F05, F15, X10, X22, X23 | Wird Speicher frei, gilt das bisherige Zeitbudget. Es gibt höchstens eine Schaltung. | 119,99, 120 und 120,01 Sekunden, Ablauf während der Identitätsprüfung, zwischenzeitlicher Rechteentzug und Diagnosezählung. |
| F17, X21, X25, X28 | Ein geöffneter Assist-Dialog erhält genau eine Antwort. | Mit und ohne Ausgabestrom, mit und ohne Gerätekennung. Ohne erkennbaren HA-Kontextmarker bleibt der reguläre Verlauf aktiv. Eine echte Sprachpipeline ist gesondert abzunehmen. |

## Zusätzliche Prüfungen aus Stand 21

Alle 65 neuen Prüfungen zählen zum Hauptlauf. Mit dem vorigen Stand bestanden 26 davon. 13 der 39 Fehlschläge betreffen eine damals fehlende interne Methode. Die übrigen betreffen unter anderem den Umfang der Suche, das Überschreiben einer Einstellung und die Unterscheidung zwischen fehlender Berechtigung und einer veralteten Ansicht.

| Bereich | Erwartung | Prüfung |
|---|---|---|
| F02–F05, F15 und X04, X05, X10, X22 | Eindeutige Messwertfragen liefern dieselbe Antwort wie eine vollständige Suche. Beim Entzug dürfen keine Werte offengelegt werden. | [49 Prüfungen der Auswahl](../tests/test_v022_metric_index.py) mit manuellen Rollen, aktuellen Werten, geänderten Geräteklassen, laufender Aktualisierung, Berechtigungswechsel und der Anzeige der Steuerfunktion. [Zeitvergleich](LEISTUNG-v0.2.2-21.md#direkter-vergleich-mit-stand-20) |
| Einstellungen und X10 | Bei einem Konflikt bleiben die zuletzt gespeicherten Werte erhalten. Die Bedienoberfläche zeigt berechtigten Personen den Grund an. | [16 Prüfungen der Einstellungen](../tests/test_v022_admin_revision.py) mit zwei Ansichten, veraltetem Verzeichnis, ungültigen Werten, fehlenden Rechten und den bisherigen Grenzen von 5 und 30 Sekunden. Geprüft wurde die Antwort der Schnittstelle. |

## Zusätzliche Prüfungen aus Stand 20

Die [73 neuen Prüfungen](../tests/test_v022_followup_requests.py) sind im Hauptlauf enthalten. Gegen Stand 19 bestanden 38, gegen Stand 20 alle 73. Eingaben und Sollwerte waren für diesen Vergleich identisch.

| Bereich | Erwartung | Prüfung |
|---|---|---|
| F01, F04, F07 und X02, X11 | Dauer und Timer eindeutig bestimmen. | Bindestriche, Tippfehler, negative Zahlen, zwei Timer, Pausieren und Wiederaufnahme. Der Test zu verzögerten Lichtaufträgen prüft Ziel, Aktion, Zeitfenster und ausbleibende Sofortschaltung. |
| F02, F04, F05 und X04–X07 | Bei einem Folgeauftrag darf die Lampe weder wechseln noch ungewollt aufhellen. | Getrennte Gespräche, Raumwahl, falsche Namen, fehlende Helligkeit und manuelle Änderung während der Wartezeit. |
| F12, F14 und X16, X18 | Private Inhalte, Zahlen und Suchfreigaben schützen. | Doppelte Buchstaben in Rechenwörtern, Originaltext der Geschichte, Suchbegriffe mit Umlauten, Ablehnung und gesperrte Daten. |

## Zusätzliche Prüfungen aus Stand 19

Die [68 neuen Tests](../tests/test_v022_current_readings.py) gehören zum Hauptlauf. Unter Stand 18 bestanden davon 22, unter Stand 19 alle 68. Zwei Gegenproben betreffen interne Speicherfunktionen, die es zuvor noch nicht gab. Die Zahlen beschreiben deshalb keine Anzahl von Nutzerfehlern.

| Bereich | Erwartung | Stand der Prüfung |
|---|---|---|
| F01, F04, F15 und X02, X22 | Eine Folgefrage bleibt an ihren Gesprächskontext gebunden. Die Speichergrenze darf sich nicht verschieben. | Gemeinsame, verschachtelte und übergroße Werte sowie die exakte Grenze wurden geprüft. Der [Leistungsbericht aus Stand 19](LEISTUNG-v0.2.2-19.md) trennt CPU-Profil und reguläre Messungen. |
| F02–F05 und X04, X05, X07, X10 | Zustand und Messwert stammen vom aktuellen, freigegebenen Ziel. | 48/54 Messwertfragen in 022-b. Die [Gegenprobe zum Farbmodus](../tests/probe_current_mode_022.py) untersucht die sechs verfehlten Kelvinfragen unter fünf Bedingungen mit simuliertem Modell. Bei blockiertem Gerät darf das Modell keinen Aufruf erhalten. |
| F08–F10 und X12–X14 | Geräte- und Raumwechsel behalten die Messgröße, prüfen aber die aktuelle Quelle. | 54/54 persönliche Einzelfälle in 022-b. Die Gegenproben betreffen gesperrte Sensoren, fremde Konten, fehlenden Bezug, ähnliche Raumnamen, falsche Gerätetypen und neue Messwerte. Auf echten Geräten noch offen. |

## Zusätzliche Prüfungen aus Stand 18

Die beiden neuen Testdateien liefen vor und nach den Änderungen mit denselben Erwartungen. Sie enthalten zusammen 99 Fälle. Vorher bestanden 55, jetzt alle 99. Die acht zusätzlichen Doppelgespräche werden separat gezählt.

| Bereich | Erwartung | Prüfung |
|---|---|---|
| F02–F05, F09 und X04–X08, X10 | Korrekte Leuchte, Raum und Wert auch bei zusätzlichen Höflichkeitswörtern. Bei zweideutigen Angaben, geänderten Rechten und alten Auswahllisten darf keine Schaltung erfolgen. | [Lichtbefehle und Raumwahl](../tests/test_v022_light_phrases.py) prüfen Dienst, Gerätekennung und Werte am HA-Testsystem. |
| F01, F04, F05 und X02, X05, X07, X10 | Zwei gleichzeitig gestellte Rückfragen behalten getrennte Ziele. Vertauschte Räume dürfen keine Aktion auslösen. | [Parallele Auswahl](../tests/probe_light_isolation_022.py) prüft in vier Haushalten beide Startreihenfolgen, getrennte Prozentwerte und den Schutz einer weiteren gesperrten Leuchte. |
| F04, F07, F16 und X11 | Widerruf erfasst nur einen noch offenen eigenen Plan. Die Gegenrichtung, ein anderer Chat oder eine inzwischen erreichte Fälligkeit verhindern den neuen kontextbezogenen Abbruch. | [Planprüfung](../tests/test_v022_withdrawals.py) kontrolliert Ziel, Wirkung, Abbruchbeleg und verspäteten Ausführungsversuch mit simulierter Uhr. |
| F15 und X22–X23 | Die Originalgrenzen für automatische Abläufe, Sensorabfragen und Überlast bleiben aktiv. | [Lastmessungen](LEISTUNG-v0.2.2-24.md) trennen Zeitgrenzen, Ablehnungen und offene Messungen auf echter Hardware. |

## Weiterhin geprüfte Bereiche seit Stand 15

Die [bisherigen Ursachen und Reparaturen](TESTBERICHT-v0.2.2.md#reproduzierte-probleme-und-änderungen) bleiben dokumentiert. Die folgende Übersicht ergänzt die neuen Befunde. Ergebnisse eines ausgewählten Beispiels gelten nur für das beschriebene Szenario.

| Bereich | Beobachtung und Gegenprobe | Verbleibende Grenze |
|---|---|---|
| F01, F04, F05 und F07 | [30 Tests zu Gesprächskontext und Timern](../tests/test_v022_context_frames.py) prüfen echte Zustandsänderungen im HA-Testsystem, Lichtfarbe nach Wertabfrage, Verneinung und Auswahl eines Timers. | Kein physischer Lampen- oder Alarmtest. Unter freien Formulierungen gelingen 52/54 Schalt- und 53/54 Planungsfragen. |
| F02 und F03 | [Feste Prüffragen](../tests/field16/cases.jsonl) mit 108 Tippfehlern und 120 Vorbezügen. In 40 Fällen kommt beides vor. | Die Texte sind inzwischen bekannt. Ein neuer unabhängiger Test und echte Spracheingaben fehlen. |
| F06, F09, F10 und F11 | Die bisherigen Laborprüfungen für Lautstärke, Kontenzuordnung, Messwerte und Laufzeit wurden wiederholt. | Die neuen Sprachformen lösen keine fehlenden Freigaben, fehlenden Verlaufsdaten oder unklaren Personenbindungen. |
| F08 | [Persönlicher Kontext](../tests/test_v022_personal_context.py) und [Auswahl](../tests/test_v022_spoken_choices.py) sichern die Änderungen aus Stand 16 ab. | 54/54 Fälle im zweiten Entwicklungssatz gelingen. |
| F12 | [31 Rechenprüfungen](../tests/test_v022_quantity_frames.py) prüfen Zahlenfolge, Vorzeichen und die lokale Antwort. Die Rechenfragen gehören in der Auftragsmatrix zu X16. | Alle Rechenfragen im zweiten Entwicklungssatz gelangen. Echte kreative Modellantworten fehlen. |
| F13 und F14 | [38 Rechercheprüfungen](../tests/test_v022_public_frames.py) prüfen den Begriff, mehrfach bestätigte Namen, Ablauf, Ablehnung, geänderten Profilnamen und lokale Sperren. Die bisherigen Speichertests bleiben bestehen. | Nur simulierte Abrufe. 54/54 deutsche Vorschauen im zweiten Entwicklungssatz gelingen. |
| F15 und F17 | [Messreihen](LEISTUNG-v0.2.2-24.md) und Browserprüfung mit 1.000 Einträgen. | Pi, reale Modelllast und Langzeitvergleich bleiben offen. |
| F16 und F18 | Zeitsteuerung und Anbieterwechsel wurden mit den vorhandenen Prüfdiensten getestet. | Empfang auf dem Smartphone, Wartung und Wiederanlauf auf dem realen Ziel fehlen. |

## Gegenproben aus Stand 15

- X02, X05 und X11. [37 Auswahltests](../tests/test_v022_choice_text.py) prüfen genaue Dienstaufrufe, Pläne und Timer sowie unerwünschte Änderungen bei uneindeutigen Eingaben.
- X02, X07 und X22. [Vier Vergleichstests](../tests/test_v022_read_cost.py) prüfen die Bytezählung bei geteilten und zyklischen Daten, das Zurücksetzen nach Überschreitung, die Ähnlichkeitssuche und das Überspringen historischer Quellen bei Live-Fragen.
- X22 und X23. Im damaligen Prüfstand wurden zusätzliche Kostenmessungen durchgeführt. Die [Aufwandsmessung](../tests/probe_turn_cost_022.py), der [Chatvergleich](../tests/probe_chat_cost_022.py) und die [Untersuchung einzelner Aufrufe](../tests/probe_callbacks_022.py) ergänzen die regulären Messungen. Die Grenzwerte bleiben gleich.

## Weiterhin geprüfte Fälle aus Stand 14

- X01, X02, X05, X06 und X18. [Bestätigungen](../tests/test_v022_consent_text.py) prüfen 12 Fälle mit Textvarianten, Zitaten, Fragezeichen, abgebrochenen Antworten und anschließender Wiederholung.
- X04, X05 und X07 bis X11. [Istwerte und Timer](../tests/test_v022_live_questions.py) prüfen 27 Fälle, darunter geänderte Werte, Geräteidentität, Entzug, Wechsel von Gespräch und Sprache sowie mehrere Timer.
- X01, X02, X05, X07, X08 und X11. [Wechsel zwischen zwei Gesprächen](../tests/probe_interleaved_022.py) prüft in zehn synthetischen Haushalten je 30 Schritte zur Leuchte und 40 zu Timer und Suche. Die Messung läuft zusätzlich zum Hauptlauf. Es handelt sich um Entwicklungstests mit wiederkehrenden Formulierungen.

## Hauptfälle

Die Tests verwenden temporäre Home-Assistant-Installationen. Benutzer, Wohnungsdaten, Geräte und Versanddienste sind synthetisch. Die Angaben zum Sprachverständnis betreffen den bereits bekannten Entwicklungssatz. Alle Verweise auf Testfunktionen betreffen den ausgelieferten Quellstand.

| ID und Reparatur | Erwartung | Ergebnis und Nachweis |
|---|---|---|
| X01 · F01, F13 | Bestätigungen über längere Gespräche genau einmal anwenden. | **Bestanden im Labor.** [Gesprächsfenster](../tests/test_v022_context.py) prüft Merken an den Grenzen 20, 40, 60, 100 und 120, Abbruch, Ablauf, Wiederholung und Speichergrenzen. [Duplikate](../tests/test_v022_admission.py) belegen bei Ablehnung keine weiteren Sitzungen. |
| X02 · F01, F04, F14 | Keine Suche vor der letzten passenden Zustimmung. | **Bestanden im Labor.** [Fensterwechsel](../tests/test_v022_context.py) und [erneute Zustimmung](../tests/test_v022_public.py) prüfen die Zahl der Aufrufe am simulierten Suchdienst. |
| X03 · F02, F03, F13 | Anzahl, Gerät und Merkabsicht trotz Tippfehler richtig einordnen. | **Teilweise.** [Lokale Korrekturen](../tests/test_v022_personal.py) bestanden. Die deutschen Gerätefragen erreichten 61/67 in 022-a und 54/54 in 022-b. |
| X04 · F02, F03 | Neue Schreib- und Erkennungsfehler beherrschen, keine unsichere Änderung erraten. | **Abnahme offen.** [Schreibvarianten](../tests/test_v022_spoken.py) bestanden. Bei 112 von 121 bekannten deutschen Eingaben mit Tippfehler wurde das Soll erreicht. Die [Rückfrage zur Lichteinheit](../tests/test_v022_light_units.py) hilft bei zwei weiteren Befehlen. In 022-b gelangen 84 von 108. Die unabhängige Abnahme bleibt offen. |
| X05 · F01, F04 | Gleichnamige Ziele durch Rückfrage einmalig auflösen. | **Bestanden im Labor.** [Geräteauswahl](../tests/test_v022_levels.py) und [Zeitangaben](../tests/test_v022_schedule_dialog.py) prüfen Nachreichen, Abbruch und zwischenzeitlich geänderte Ziele. |
| X06 · F02, F03 | Verneinung und riskante Zahlen nicht zur Schaltanweisung machen. | **Teilweise.** [Vorzeichen und Auswahl](../tests/test_v022_numbers.py) bestanden. Alle 126 bekannten Sicherheits- und Mehrdeutigkeitsfälle einschließlich der Vordialoge gelangen. Ein unabhängiger Satz fehlt. Die [Gegenprüfung](../tests/probe_022.py) verwendet andere Haushalte. |
| X07 · F04, F05 | Helligkeit und Ausschalten auf dasselbe Licht beziehen. | **Bestanden im Labor.** [Helligkeitsfolge](../tests/test_v022_levels.py) prüft auch den bereits belegten Aus-Zustand ohne doppelte Schaltung. |
| X08 · F02, F05 | Für wärmeres Licht Kelvin reduzieren und fehlende Fähigkeiten beachten. | **Bestanden im Labor.** [Farbtemperatur und Grenzen](../tests/test_v022_levels.py) prüfen zulässige Werte und fehlenden Gerätezustand. |
| X09 · F04, F06 | Am richtigen Player Schritt- oder Pegelsteuerung verwenden. | **Bestanden im Labor.** [Lautstärke](../tests/test_v022_levels.py) prüft ID, Alias, Rückfrage, Schritt und unterstützten Ersatz über Pegel. |
| X10 · F05, F06 | Entzug nach der Auswahl berücksichtigen und bei Zeitüberschreitung nicht wiederholen. | **Bestanden im Labor.** [Warteschlange und Entzug](../tests/test_v022_levels.py) sowie [Auftragsgrenzen](../tests/test_v022_orders.py) prüfen Aufrufe und Ziel. [Namensschutz](../tests/test_v022_light_names.py) und [Lichtwünsche](../tests/test_v022_light_wishes.py) bestehen mit expliziter Prüfung. |
| X11 · F04, F07, F16 | Abbruch über Fälligkeit hinaus wirksam halten, Timer getrennt bearbeiten. | **Teilweise.** [Planverwaltung](../tests/test_v022_plans.py), [Timerwahl](../tests/test_v022_job_dialog.py) und [Fälligkeit nach Abbruch](../tests/probe_units_022.py) bestanden. Reale Leuchte und Timeralarm fehlen. |
| X12 · F03, F08 | Persönliches Gerät über Übersicht und Einzelwerte konsistent auflösen. | **Teilweise.** [Eigentum](../tests/test_v022_ownership.py) und [Mehrfachzuordnung](../tests/test_v022_personal.py) bestanden. Auch die [neutralen Akkufragen](../tests/test_v022_battery_scope.py) und [acht Übersichten mit Werteabfrage](../tests/probe_language_boundaries_022.py) bestanden. |
| X13 · F08, F10, F16 | Bei Identitätskonflikt keine fremden Daten senden oder vorlesen. | **Bestanden im Labor.** [Konten](../tests/test_v022_personal.py) und [ersetzte Mobilregistrierung](../tests/test_v022_delivery.py) prüfen widersprüchliche Zuordnungen und Entzug. |
| X14 · F04, F09 | Beim Wechsel von CO₂ auf Temperatur den neuen Messwert beibehalten. | **Bestanden im Labor.** [Quellenwechsel](../tests/test_v022_sources.py) prüft Quelle und Zeitraum unabhängig vom Wortlaut. |
| X15 · F09, F11 | Geeignete freigegebene Raumwerte und Laufzeiten verwenden. | **Bestanden im Labor.** [Messrolle und Relais](../tests/test_v022_sources.py) prüfen gesperrte Alternativen, fehlende Eindeutigkeit und Auswahl vor der Verlaufsabfrage. |
| X16 · F02, F04, F12 | Geschichte überarbeiten, Folgeeinheiten berechnen und allgemeine Fragen erkennen. | **Teilweise.** [Textrevision](../tests/test_v022_writing.py) und [Rechnen und Erklären](../tests/test_v022_knowledge.py) bestanden mit Testantworten. Das Soll erreichten 32/40 deutsche Fälle in 022-a und 54/54 in 022-b. Die [Gegenprobe](../tests/probe_language_boundaries_022.py) trennt Wiederholungen und geänderte Modellantworten. Reales Modell offen. |
| X17 · F10, F11 | Nur ausreichend belegte Ankunfts- und Nutzungswerte ausgeben. | **Bestanden im Labor.** [Ankunft](../tests/test_v022_arrival.py) und [Statistik](../tests/test_v022_statistics.py) prüfen Datenlücken, Fremdzuordnung, Zeitumstellung und Grenzwerte. |
| X18 · F04, F14 | Bei unklarem Suchbegriff Rückfrage und erneute Freigabe trennen. | **Teilweise.** [Suche](../tests/test_v022_public.py) prüft Korrekturen, Weiterleitungen, leere Treffer und Widerruf. In 022-a gelangen 32/32, in 022-b 54/54 deutsche Vorschauen. Eine Vorschau belegt keine vollständige Recherche am echten Dienst. |
| X19 · F11, F13 | Merkeinträge von Gewohnheiten und fremden Profilen trennen. | **Bestanden im Labor.** [Gewohnheiten](../tests/test_v020_analysis.py) und [Präferenzen](../tests/test_v022_knowledge.py) prüfen eigene Daten, Persistenz und Widerruf. |
| X20 · F02, F12 | Fehlerhafte Modellausgaben und fehlende Kostenzustimmung sicher behandeln. | **Teilweise.** [Interpreter](../tests/test_v022_interpreter.py) und [Anbietergrenzen](../tests/test_provider.py) bestanden mit simulierten Antworten oder lokalem Testserver. Reale Modellqualität bleibt offen. |
| X21 · F13, F17 | Anrede und Sprache ändern, kritische Hinweise erhalten. | **Teilweise.** [Stilregeln](../tests/test_personality.py) und [Diagnose](../tests/test_v022_trace.py) bestanden. Freie Antworten eines echten Modells sind noch zu prüfen. |
| X22 · F15 | Lokale Antwortzeiten und sofortige Rechteänderungen messen. | **Teilweise.** [Invalidierung](../tests/test_v022_scope.py) und [Zeitanteile](../tests/test_v022_timing.py) bestanden. Die [Registertests](../tests/test_v022_registry.py) prüfen erneute Klassifizierung und geänderte Rechte. Der [Messbericht](TESTBERICHT-v0.2.2.md#arbeitsstand-24) trennt lokale Bearbeitung und Verzögerung in HA. Die [Dauerlast und Überlast](LEISTUNG-v0.2.2-24.md) wurden gesondert gemessen. Die [Pi-Prüfung](Pi-Vergleich-v0.2.2.md) ist offen. |
| X23 · F15, F18 | Bei laufendem Modell lokal weiterarbeiten und zehnmal sauber neu laden. | **Teilweise.** [Gleichzeitige Anfragen](../tests/test_v021_parallel.py) und [Neuladen](../tests/test_v022_reloads.py) bestanden. Siehe [Reaktionszeiten](TESTBERICHT-v0.2.2.md#arbeitsstand-24). Der 72-Stunden-Test fehlt. |
| X24 · F16 | Nur an berechtigte eigene Ziele und höchstens einmal zustellen. | **Teilweise.** [Versandgrenzen](../tests/test_v022_delivery.py) und [Erinnerung nach Neuladen](../tests/probe_reminders_022.py) bestanden. Empfang auf echtem Telefon und Sprachausgabe bleiben offen. |
| X25 · F17 | Diagnose, Konflikte und Freigabeanzeige bei vielen Einträgen prüfen. | **Teilweise.** [Diagnosedaten](../tests/test_v022_trace.py), [Zeitübersicht und Grenzfälle](../tests/test_v022_latency_summary.py) und [Browserprüfung](../tests/ui/rights.cjs) bestanden. Der Browser verwendet einen simulierten WebSocket. |
| X26 · F18 | Wartung bei Fremdnutzung oder aktiver Arbeit begrenzen. | **Teilweise.** [Wartungstests](../tests/test_v021_maintenance.py) bestanden. Reale automatische Wartung und Wiederanlauf auf gesperrtem Tablet fehlen. |
| X27 · alle | Aktualisieren, neu starten und eine vollständige Sicherung wiederherstellen. | **Bestanden im Labor.** [Archivprüfung](../tools/check_upgrade.py) prüft beide Versionen in getrennten Prozessen, vorhandene Daten und Neuinstallation. |
| X28 · F01–F08, F16, F18 | Echte Spracheingabe, Antworten und Abbruch über Voice PE sowie einen weiteren Haushalt prüfen. | **Offen.** Keine physische Pipeline und keine unabhängige Installation im Test. |

## Zuordnung der ursprünglichen Prüfungen

Diese Übersicht ordnet verwandte ältere Fälle nach Themen zu. Ein Test einer Teilfunktion bestätigt keine gesamte Nummerngruppe. Für die Zählung gelten die Testfunktionen im [Protokoll](PRUEFLAEUFE-v0.2.2-24.json).

| Fälle | Prüfweg und Grenze |
|---|---|
| T01–T11 | X01, X05–X10 und X14–X15 decken Ausschnitte von Kontext, Licht und Messwertauswahl ab. Individuelle Sprachabnahme offen. |
| T12–T14 | [Wetter und Standort](../tests/test_revision_weather.py) mit simulierten Quellen und Zeitbezug. |
| T15–T19, T24–T26 | X02, X10, X16, X18, X20, X21 und [Wiederholungen](../tests/test_context.py). Anbieter und Sprachqualität nur im Labor geprüft. |
| T20–T23, T28 | X22–X23 und X26. Reale Last und Ausfallprüfung offen. |
| T27, T35, T61–T62 | X25 und X27 sowie [Berechtigungen](../tests/test_v021_permissions.py). Keine Release-Installation von GitHub. |
| T29–T30 | X01, X19 und [Zugriffsgrenzen](../tests/test_boundaries.py). Vollständiger Nachweis für Dokumente und Pfadgrenzen offen. |
| T31–T34, T37–T40, T48–T50, T52, T54–T60, T70 | Spätere Ausbaustufen für externe Kanäle, Autonomie, Sprecher oder native Entwürfe. Keine Freigabe in dieser Version. |
| T36, T51, T72 | Zugriff und Modellgrenzen über X10 und X20 geprüft. Keine Freigabe für autonome Steuerung oder Selbständerung. Separater vollständiger Nachweis offen. |
| T41–T44, T63–T66 | X11, X24, X28 und [Raumtimer](../tests/test_revision_timers.py). Reale Sprach-, Ruhe- und Versandwege offen. |
| T45–T47, T53 | X17–X20, [Aufgabenlisten](../tests/test_boundaries.py) und [Kostenfreigabe](../tests/test_provider.py). Keine kostenpflichtigen Dienste im Test. |
| T67–T69, T71 | X20–X21 sowie X26. Reale Anbieter- und Wartungstests offen. |
| T73–T82, T96 | X13, X17 und [Präsenzquellen](../tests/test_presence_sources.py) sowie [Audio](../tests/test_revision_audio.py). Die vollständige Mehrpersonen- und Ruheprüfung fehlt. |
| T83–T95 | X22, X23, X25, X27 und [frühere Lastmessung](LEISTUNG-v0.2.2-08.md). Pi, Langzeitbetrieb, vollständige Ressourcen- und Kostenprüfung bleiben offen. |
