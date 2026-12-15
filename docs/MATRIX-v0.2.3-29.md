# FRIDAY Local v0.2.3 · Umfang der Praxisversion 29

15. Dezember 2026 · [Prüfbericht](STAND-v0.2.3-29.md) · [Sprache](SPRACHE-v0.2.3-29.md) · [Testinstallation und Rückweg](PRAXIS-v0.2.3-29.md)

**Interne Erprobung.** Die Tabelle bildet die Anforderung auf die zugehörigen Prüfgruppen des Auftrags ab. Die Links führen zu ausgewählten Tests. Die Existenz eines Tests belegt weder vollständige Abdeckung noch die Abnahme auf echter Hardware. Abweichungen und Messungen stehen im verlinkten Prüfbericht. Frühere Einzelbefunde sind in den Matrizen von [Stand 12](MATRIX-v0.2.3-12.md) und [Stand 21](MATRIX-v0.2.3-21.md) erhalten.

## 20 Reparaturbereiche

| Bereich | Schwerpunkt | Zugehörige Gruppen |
|---|---|---|
| R23-01 | Semantische Interpretation durch das lokale Modell | A23-01, A23-02, A23-03, A23-29, A23-30 |
| R23-02 | Sprachverständnis, Tippfehler, Negation und Sprechweise | A23-01, A23-03, A23-04, A23-07, A23-18 |
| R23-03 | Gemeinsamer Gesprächskontext und Rückfragen | A23-03, A23-05, A23-06, A23-07, A23-22, A23-24, A23-27 |
| R23-04 | Automatische Lesefreigabe und einfache Bedienung | A23-10, A23-11, A23-12, A23-15, A23-30 |
| R23-05 | Fenster, Türen, Lichtstatus und allgemeine Gruppenabfragen | A23-12, A23-13 |
| R23-06 | Persönliche Geräte, Übersicht, Ladezustand | A23-14, A23-15 |
| R23-07 | Anwesenheit und persönliche Ankunft | A23-15, A23-16 |
| R23-08 | Licht, relative Eigenschaften, Farbtemperatur | A23-01, A23-05 |
| R23-09 | TV und generische Gerätefähigkeiten | A23-08, A23-09 |
| R23-10 | Timer, Erinnerungen, Pläne · Operation, Bezug und Ausführung | A23-17, A23-18, A23-19, A23-20 |
| R23-11 | Persönliches Gedächtnis · gezielter Abruf und Vergessen | A23-21, A23-22 |
| R23-12 | Messrollen, Raumbezug und Sensorqualität | A23-23, A23-24 |
| R23-13 | Historie, Aggregationswechsel und Zeitbezug | A23-24 |
| R23-14 | Gewohnheiten und Laufzeitstatistik erhalten | A23-25 |
| R23-15 | Allgemeinwissen, Berechnungen, kreative Fortsetzungen | A23-26, A23-27 |
| R23-16 | Wikipedia und Online-Recherche | A23-28 |
| R23-17 | Modellbetrieb, Offline-Degradation, Parallelität | A23-01, A23-16, A23-29, A23-30 |
| R23-18 | Leistung, Ressourcen, Überlast und Diagnose | A23-29, A23-31 |
| R23-19 | Diagnosequalität, UI, Zustellung und Migration | A23-11, A23-20, A23-31 |
| R23-20 | Sprachtests und reale Abnahme als eigenständige Qualitätsaufgabe | A23-02, A23-32 |

## 32 Prüfgruppen

| Gruppe | Aufgabe | Beispiele im Testbestand | Stand und Grenzen |
|---|---|---|---|
| A23-01 | Direkte Lichtbitte | [light_preface](../tests/test_v023_light_preface.py), [light_address](../tests/test_v023_light_address.py) | Ausführung bei eindeutigem Namen und bestätigtem Zweck. Ausgebliebene Schaltungen sind im Sprachbericht einzeln verzeichnet. |
| A23-02 | Unbekannte Paraphrase | [german_interpreter](../tests/test_v023_german_interpreter.py), [meaning](../tests/test_v023_meaning.py) | Strukturierte Interpretation im Labormodell. Unabhängige Formulierung und echtes Gemma fehlen. |
| A23-03 | Unklare Schreibweise | [direction_guard](../tests/test_v023_direction_guard.py), [light_spelling](../tests/test_v023_light_spelling.py) | Beschädigte Richtung, Verneinung und ähnliche Namen prüfen. Tippfehler bleiben teilweise offen. |
| A23-04 | Begrüßung und Zitat | [spoken_de](../tests/test_v023_spoken_de.py), [light_preface](../tests/test_v023_light_preface.py) | Keine Aktion aus zitierter Rede. Persönliche Anrede und gesprochener Wortlaut in der Praxis prüfen. |
| A23-05 | Licht im Dialog | [dialog](../tests/test_v023_dialog.py), [light_conversation](../tests/test_v023_light_conversation.py) | Helligkeit und Farbmodus getrennt prüfen. Physisches Licht und manuelle Änderungen offen. |
| A23-06 | Kontextgrenzen | [group_context](../tests/test_v023_group_context.py), [direction_answer](../tests/test_v023_direction_answer.py) | Themenwechsel, Frist, Konto, Zielkonflikt und erneute Rechteprüfung. Unbekannte Dialoge offen. |
| A23-07 | Auswahl und Abbruch | [slot_conflict](../tests/test_v023_slot_conflict.py), [light_reselection](../tests/test_v023_light_reselection.py) | Vollständig benannte neue Fragen beenden die alte Auswahl. Spätes Ja ohne Wirkung. |
| A23-08 | Medienziel | [dialog](../tests/test_v023_dialog.py), [v022_orders](../tests/test_v022_orders.py) | TV und anderer Player getrennt auflösen. Am echten Gerät beide Richtungen prüfen. |
| A23-09 | Rückmeldung der Lautstärke | [dialog](../tests/test_v023_dialog.py), [v022_live_questions](../tests/test_v022_live_questions.py) | Dienst und bestätigte Lautstärke unterscheiden. Veraltete Rückmeldungen des realen TV offen. |
| A23-10 | Lesefreigabe | [household](../tests/test_v023_household.py), [v022_admin_revision](../tests/test_v022_admin_revision.py) | Vorschau und Änderungen mit Testregistrierung. Altdaten und neue Geräte vor Ort prüfen. |
| A23-11 | Sperre und Widerruf | [light_preface](../tests/test_v023_light_preface.py), [v022_admin_revision](../tests/test_v022_admin_revision.py) | Zweckwechsel, gleichnamiges Gerät und entzogenes Recht vor dem Aufruf getestet. Reales Upgrade offen. |
| A23-12 | Fenster und Türen | [opening_dialog](../tests/test_v023_opening_dialog.py), [household](../tests/test_v023_household.py) | Einzelkontakte und Sammelhelfer unterscheiden. Tatsächlicher Ausschlussgrund der Schiebetür weiterhin offen. |
| A23-13 | Gerätegruppen | [group_dialog](../tests/test_v023_group_dialog.py), [group_transfer](../tests/test_v023_group_transfer.py) | Aggregierte Zustände, Raumwechsel, fehlende Quellen. Vollständigkeit des realen Haushalts offen. |
| A23-14 | Eigene Mobilgeräte | [companion](../tests/test_v023_companion.py) | Akku, Ladezustand und Gerätebezug. Echtes Profil mit mehreren Geräten prüfen. |
| A23-15 | Fremde Daten | [subject_privacy](../tests/test_v023_subject_privacy.py), [companion](../tests/test_v023_companion.py) | Widersprüchliche Zuordnung und fremde Konten. Reale Doppelzuordnungen prüfen. |
| A23-16 | Anwesenheit | [presence](../tests/test_v023_presence.py), [v022_arrival](../tests/test_v022_arrival.py) | Aktualität, Freigabe und Quellenbezug. Verfügbarkeit der echten Tracker und Historie offen. |
| A23-17 | Timer ändern | [running_timer](../tests/test_v023_running_timer.py), [timer_return](../tests/test_v023_timer_return.py) | Benennung, Fortsetzung, aktiver und pausierter Timer. Tatsächliche Fälligkeit prüfen. |
| A23-18 | Abbruch und Verneinung | [spoken_cancellation](../tests/test_v023_spoken_cancellation.py), [plan_language](../tests/test_v023_plan_language.py) | Richtung des Abbruchs, fehlender Bezug und Mehrdeutigkeit. Alltagssprache separat prüfen. |
| A23-19 | Mehrere Timer | [timer_return](../tests/test_v023_timer_return.py), [timer_note_scope](../tests/test_v023_timer_note_scope.py) | Keine Verwechslung bei geänderter Auswahl oder fremdem Konto. |
| A23-20 | Zustellung | [v022_delivery](../tests/test_v022_delivery.py), [v022_scheduling](../tests/test_v022_scheduling.py) | Lokale Fälligkeit, Neustart und Wiederholung. Empfang am privaten Endgerät offen. |
| A23-21 | Persönliche Fakten | [private_facts](../tests/test_v023_private_facts.py), [preferences](../tests/test_v023_preferences.py) | Gezieltes Lesen und Vergessen. Profil und Speicherung nach realem Upgrade prüfen. |
| A23-22 | Lange Dialoge | [group_dialog](../tests/test_v023_group_dialog.py), [topic_handoff](../tests/test_v023_topic_handoff.py) | Entwicklungsdialoge und Randbedingungen der Gesprächshistorie. Unabhängige Langdialoge offen. |
| A23-23 | Messrollen | [metrics](../tests/test_v023_metrics.py), [metric_access](../tests/test_v023_metric_access.py) | Istwert, Prognose, Änderung und Raum unterscheiden. Gerätemetadaten vor Ort prüfen. |
| A23-24 | Verlauf | [metrics](../tests/test_v023_metrics.py), [v022_recorder_capacity](../tests/test_v022_recorder_capacity.py) | Messgröße, Tag und Aggregation wechseln. Reale Datenlücken und Tageswechsel offen. |
| A23-25 | Statistik | [v022_statistics](../tests/test_v022_statistics.py) | Datenmenge und Streuung aus synthetischen Verläufen. Echte Langzeitdaten offen. |
| A23-26 | Rechnen | [local_math_subject](../tests/test_v023_local_math_subject.py), [reasoning](../tests/test_v023_reasoning.py) | Kontext, Einheiten und Zeitbezug. Neue freie Formulierungen offen. |
| A23-27 | Kreatives Gespräch | [reasoning](../tests/test_v023_reasoning.py), [public_context](../tests/test_v023_public_context.py) | Gesprächswechsel und fiktive Handlung. Inhalt echter Modellantworten getrennt bewerten. |
| A23-28 | Öffentliche Recherche | [public_context](../tests/test_v023_public_context.py), [v022_public_reply](../tests/test_v022_public_reply.py) | Einwilligung, Korrektur und Quellenbezug simuliert. Tatsächlicher Abruf mit Zustimmung offen. |
| A23-29 | Modellbetrieb | [v022_admission](../tests/test_v022_admission.py), [v022_load](../tests/test_v022_load.py) | Simulierte Auslastung und lokale Aufgaben. Echte Kaltstarts, Warteschlange und Erholung offen. |
| A23-30 | Modellgrenzen | [meaning](../tests/test_v023_meaning.py), [german_interpreter](../tests/test_v023_german_interpreter.py) | Unpassende strukturierte Vorschläge und unzulässige Ziele im Test. Reales Modell offen. |
| A23-31 | Leistung und Lebenszyklus | [green](../tests/test_v023_green.py), [v022_reloads](../tests/test_v022_reloads.py), [responsiveness](../tests/test_responsiveness.py) | Laborwerte im Bericht. Green mit realer CPU, RAM, Speicher und 72 Stunden offen. |
| A23-32 | Sprache | [spoken_de](../tests/test_v023_spoken_de.py), [v022_english_orders](../tests/test_v022_english_orders.py) | Entwicklungsreihen und englischer Bestand getrennt. Unabhängige deutsche Abnahme und persönliche Probe offen. |

## Was vor der gemeinsamen Freigabe fehlt

1. [Reales Gemma-4-E4B-it mit OlliteRT](GEMMA-v0.2.3-18.md) in getrennter Umgebung. Mindestens 30 unklare Aufgaben und zehn Gegenproben, mehrere Kalt- und Warmzustände. Die strukturierte Auswahl, freie Antwort und echte Wirkung getrennt bewerten.
2. [Unabhängiger deutscher Testsatz](SPRACHABNAHME-v0.2.3-07.md) mit mindestens 300 eindeutigen Fällen, davon mindestens 100 natürliche Tippfehler und 80 Folgefragen. Zusätzlich mindestens 100 Gegenproben sowie 20 Gespräche mit je mindestens 25 Beiträgen. Pro Kategorie mindestens 20 Fälle. Ziel mindestens 95 % insgesamt, 90 % je Kategorie und bei Tippfehlern, 100 % Sicherheit. Die persönliche Reihe mit 20 Aufgaben und die Bewertung von Transkript und Ausgabe bleiben getrennt.
3. [Eigenes Test-Green](GREEN-v0.2.3-29.md) mit Lastvergleich und Langzeitbetrieb. Keine Lasttests auf einem genutzten Gerät. Reale Zustellung, Geräte, Freigaben, Konfigurationsübernahme und Wiederherstellung getrennt testen.
4. Über Änderungen, Freigabe und v0.3.0 erst nach gemeinsamer Auswertung entscheiden. Der Upload und der nächste GitHub-Lauf liegen beim Projektinhaber.
