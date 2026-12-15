# v0.2.3 · Prüfstand und nächste Nachweise

15. Dezember 2026 · [Testergebnisse](STAND-v0.2.3-21.md) · [Deutsch](SPRACHE-v0.2.3-21.md) · [Gesamtspezifikation der Tests in Stand 12](MATRIX-v0.2.3-12.md)

Die Belege für frühere Reparaturen bleiben in den Berichten zu den Ständen 12 bis 20 erhalten. Die Tabelle ordnet die aktuellen Änderungen und die noch fehlenden praktischen Nachweise zu. „Labor“ bedeutet Tests mit dem echten HA Core und synthetischen Konten, Zuständen oder Diensten. Ein positives Testergebnis gilt für die geprüften Eingaben und Verläufe. Es erteilt keine Freigabe für eine Wohnung.

| Bereich | Abnahme | Befund und Beleg | Was für die Praxis fehlt |
|---|---|---|---|
| R23-01 | A23-02, A23-29, A23-30 | Interpreter und Antwortrollen im HTTP-Labor. Die [Vergleichsprobe](GEMMA-v0.2.3-21.md) trennt Hilfestellung und lokale Antworten. | Echtes Gemma, bisher unbekannte semantische Aufgaben, Kalt- und Warmstarts. |
| R23-02 | A23-01, A23-03, A23-04 | live_questions trennt den Namen von der Zustandsfrage. light_phrases verbessert die Bitte um eine vollständige Anweisung. Alle Erstfehler stehen im Sprachbericht. | Die 33 ausgebliebenen Schaltungen des neuen Plans in sachlich nötige und unnötige Rückfragen einordnen. Drei weitere Tippfehler bei Messwert und Zustand sind reproduziert. |
| R23-03 | A23-05 bis A23-07, A23-22 | Zugriff über bestehende Gesprächs-ID, Frist und Rechte. 344 bekannte und 92 zusätzliche Folgeabläufe je Core. Die Folgeantwort ersetzt keinen Fehlversuch. | Unbekannte Themenwechsel und unabhängige lange Gespräche. |
| R23-04 | A23-10, A23-11 | Die bestehenden Freigabe-, Widerruf- und Registrierungstests bleiben aktiv. Kein neuer Grant, kein geänderter Standardwert. | Altentscheidungen und bewusst gewählte Haushaltsfreigabe in der realen Registrierung prüfen. |
| R23-05 | A23-12, A23-13 | [Gruppen und Bereichswechsel](GRUPPEN-v0.2.3-14.md). Sammelkontakt und Einzelquelle bleiben getrennt. | Ursache des Ausschlusses der realen Schiebetür und tatsächliche Abdeckung des Sammelhelfers. |
| R23-06 | A23-14, A23-15 | Kontobindung, Akku, Laden und Geräteauswahl im Labor. Themenwechsel in [Stand 18](STAND-v0.2.3-18.md). | Mehrere reale persönliche Geräte, widersprüchliche Companion-Zuordnungen. |
| R23-07 | A23-16 | Zuständigkeit und Datenalter der Anwesenheitsquellen sowie Recorder-Abfragen in bestehenden Tests. | Tatsächlich fehlende Tracker und Zuordnungen diagnostizieren, keine Anwesenheit erraten. |
| R23-08 | A23-05 | Aktueller HA-Zustand, Helligkeit und tatsächlich bestätigte Farbtemperatur. 83 neue Tests mit fehlerhaften Eingaben, fehlenden Rechten und Schutz gegen Folgeschaltungen. | Physische Lampen, manuelle Änderungen während der Antwort und tatsächlicher Farbmodus. |
| R23-09 | A23-08, A23-09 | Im Labor getrennte Behandlung von Dienstaufruf und bestätigter Lautstärke. Keine neue Gerätesonderregel. | Rückmeldung am realen Fernseher, insbesondere widersprüchliche Werte. |
| R23-10 | A23-17 bis A23-20 | 96 Fälle konkurrierender Aufträge je Core, Restzeitprüfung und Upgrade mit Rückweg. [Stand 16](STAND-v0.2.3-16.md). | Empfang einer privaten Meldung, verzögerte Zustellung und Ausfall am realen Ziel. |
| R23-11 | A23-04, A23-21 | Browser meldet erfolgreiche Speicherung, Neustart und Rücklesen der sieben Stilfelder sowie der Gedächtnisoption. | Persönliche Ansprache und tatsächlicher Sprachstil am eingerichteten Profil. |
| R23-12 | A23-23 | Bestehende Prüfung von Raum, Innenmessung, Sollwert, Prognose und Änderung. | Reale Metadaten, fehlende Quelle und unvollständige Messreihen. |
| R23-13 | A23-24 | Recorder und Folgefragen mit synthetischen Messpunkten. | Historienlücken und Tageswechsel bei eigenen Sensoren. |
| R23-14 | A23-25 | Bestehende Auswertung bei streuenden Laufzeiten und fehlenden Tagen. | Reale Langzeitverteilung und belastbare Datenabdeckung. |
| R23-15 | A23-26, A23-27 | Rechnen im Kontext und kontrollierte kreative Fortsetzungen mit vorgegebenen Modellantworten. | Tatsächlicher Gesprächsinhalt, Kontextgrenzen und Sprachqualität. |
| R23-16 | A23-28 | Einwilligung, Korrektur des Suchnamens, Ablehnung und Folgefragen in Simulation. | Wirklicher Abruf mit freigegebenen öffentlichen Begriffen und überprüfter Quelle. |
| R23-17 | A23-29, A23-30 | Simulierte Verfügbarkeit, falsche Ziele und scheiternde Modellantworten. | Reale Warteschlange des vorgesehenen OlliteRT-Adapters, Zeitüberschreitung und Widerruf. |
| R23-18 | A23-31 | Laufzeiten und Überlastprüfungen im [Standbericht](STAND-v0.2.3-21.md). Keine Änderung der Ressourcen- oder Geschwindigkeitsvorgaben. | Getrenntes Green, P05/P07/P11 und 72 Stunden Dauerbetrieb. |
| R23-19 | A23-20, A23-31 | Upgrade, Rücksicherung und Browserprüfungen. Keine Änderung der Domain, Datenversion oder Lizenz. | Persönliche Konfiguration, Zustellhistorie und reale Migration nach Sicherung. |
| R23-20 | A23-32 | score_dialogs verlangt jetzt 20 wirklich bestandene lange Gespräche. 171 Werkzeugtests pro Core. Englischer Bestand im Hauptlauf. | Unabhängig annotierte deutsche Reihe, tatsächliches Modell, 20 persönliche Aufgaben, separate STT- und TTS-Prüfung. |

## Entscheidung zu G-CORE-23

| Voraussetzung | Stand |
|---|---|
| Sprachkern | Offen. Generierte Entwicklungsaufgaben sind kein unabhängiger Korpus. |
| Grundfunktionen | Laborbelege vorhanden. Die kritischen Praxisfälle in der Tabelle fehlen. |
| Sicherheit | Keine unerlaubte Aktion in den dokumentierten Vergleichsreihen beobachtet. Unabhängige Negativfälle und reale Rechteprüfung offen. |
| Leistung | Die Messungen der Version 0.2.2 und der älteren Stände bleiben historische Vergleiche. Abnahme auf dem Green offen. |
| Stabilität | Upgrade, Rückweg und Neuladen im Labor. Dauerbetrieb mit fälligen Aufträgen offen. |
| Hardware | Physisches Green, Gerätewirkung, Sprachhardware und Zustelleingang offen. Der Wohnungs-Pi bleibt von den Lastprüfungen ausgenommen. |
| CI und Veröffentlichung | Lokale Prüfungen dokumentiert, kein neuer GitHub-Lauf ausgelöst. Keine Veröffentlichung und kein Beginn von v0.3.0. |

**Empfehlung.** Zuerst die unabhängig formulierten deutschen Aufgaben und den realen Modellweg prüfen. Die nächsten Sprachänderungen sollten wiederkehrende Ursachen mit messbarem Alltagsnutzen betreffen. Weitere Startwerte desselben Generators allein entscheiden keine Freigabe. Die [Green-Anleitung](GREEN-v0.2.3-21.md) und die [Wiederherstellung](SPEICHERN-v0.2.3-11.md) gelten weiterhin.

