# FRIDAY Local v0.2.3 · Abnahmematrix Stand 10

14. Dezember 2026 · [Messprotokoll](STAND-v0.2.3-10.md) · [Frühere Matrix](MATRIX-v0.2.3-09.md)

„Geprüft“ bezieht sich jeweils auf die beschriebenen synthetischen Testfälle mit Home Assistant. Die normale Suite enthält bestehende T- und X-Regressionen. Eine vollständige neue Einzelabnahme aller T- und X-Anforderungen, echter Geräte, externer Kanäle oder der gesamten Version liegt nicht vor. Die folgenden Verweise auf ältere Stände beschreiben die Herkunft des jeweiligen Tests. Der Hauptlauf dieses Stands wird im Prüfbericht gesondert ausgewiesen.

## Reparaturbereiche

| Bereich | Aktueller Nachweis oder Ursache | Offener Schritt |
|---|---|---|
| R23-01 | Vorschläge für absolute Werte mit Referenz auf die zuvor geschaltete Lampe und kleine relative Helligkeitsänderungen. 40 Interpreteraufrufe und fünf lokale Sperrfälle je HA-Testversion am simulierten HTTP-Server. | Endpunktprüfung mit echtem Modell ausstehend. Andere Intentfamilien und unbekannte Formulierungen offen. |
| R23-02 | Lichtfragen über Helligkeitsstufe und Lichtfarbe, kleine Änderungen und Partikeln bei exaktem Bezug. Sechs bisher offene Lampenfälle sind geschlossen. | Schreibverben mit Tippfehlern, indirekte Formulierungen und Audiofehler bleiben offen. |
| R23-03 | Eine ausdrückliche Rückkehr zum Timer nutzt die gültige Referenz im selben Gespräch. Doppelte Namen und konkurrierende Zeitbezüge führen zu einer gebundenen Auswahl. | Weitere Formulierungen, Wechsel des Geräts und echte Nutzerprofile. |
| R23-04 | `policy.derive` und `policy.allows` trennen die Haushaltsleseregel von persönlichen Daten. Auswahlhilfe ohne neue Berechtigung. | Breite persönliche Automatik und Migration unklarer Altentscheidungen bleiben offen. |
| R23-05 | `household` trennt Einzelwerte, Räume und Gruppen. Türnamensfilter und Sammelausschluss in Stand 04 nachgestellt. | Tatsächliche Registereinträge der Wohnung unbekannt. |
| R23-06 | Getrennte Ladeinformationen, Kontobindung und belegte Zusatzkategorien. 31 neue Fälle. | Weitere Android- und iOS-Varianten und unvorhergesehene Formulierungen prüfen. |
| R23-07 | `Presence.guidance`, `arrival.binding` und `homecoming.fetch` trennen aktuelle Lage, Zeitfenster und Gewohnheit. 17 neue Fälle. | Reale Tracker mit unregelmäßiger Meldung, widersprüchliche Zuordnungen und tatsächliche Abdeckung prüfen. |
| R23-08 | Unabhängige Prüfung zweier Istwerte aus einem HA-Zustand und des aktiven Farbmodus. Geänderter Helligkeitswert blockiert eine zuvor vorgeschlagene relative Änderung. | Reale Geräte und weitere freie Ausdrücke offen. |
| R23-09 | TV-Klasse und relative Schritte in `abilities` und `equipment`, Rückmeldung wird getrennt ausgewertet. | Verhalten des Fernsehers am Gerät verifizieren. |
| R23-10 | Alle sechs Fragen nach Themenwechsel aus der Nachprobe beantwortet. 55 Zusatztests mit Status, Auswahl, Ablauf, zwei Konten, Zeitüberschreitung und Widerruf. | Reale Zustellung, unbekannte Anfragen und mehrdeutige natürliche Abbrüche weiter prüfen. |
| R23-11 | Bestätigte Vorlieben, Anrede, Auswahl kurzer Notizen, Verdrängung, Reload und Prozessneustart geprüft. | Weitere Sprachen und offene Paraphrasen außerhalb der begrenzten lokalen Zuordnung sind kein abgeschlossener Nachweis. |
| R23-12 | Explizit benannte negative Feuchte-, CO₂- und Temperaturänderungen mit Rechteentzug geprüft. Raum- und Zielwerte getrennt. | Unbekannte Metadaten, fehlende entfernte Stationen und mehrdeutige Messrollen praktisch prüfen. |
| R23-13 | Realer HA-Test-Recorder mit synthetischen Werten. Maximum, Zeitpunkt, Tageswechsel, Wechsel zur Temperatur geprüft. | Weitere Zeiträume und Quellen, Sommerzeitwechsel und Lücken. |
| R23-14 | Fünf beobachtete Wochenendtage und ein Tag mit Lücke. Stark gestreute Schaltzeiten mit 10 Tagen. Datenlücken sichtbar, kein verlässliches Muster. | Weitere reale Verteilungen im Recorder, die Quelle und die Zuordnung vor Ort prüfen. |
| R23-15 | Tageslänge einschließlich Zeitumstellung, Woche, Höhendifferenz, unzulässige Bereiche sowie fünf Erzählfolgen mit anschließendem Gerätebefehl. | Antwortinhalte stammen aus Modellattrappen. Unbekannte Formulierungen und tatsächlicher Modellkontext offen. |
| R23-16 | Vorschau, Ablehnung, Tippfehler, korrigierter Name und Folgealter bei bestätigtem Geburtsdatum. Bei fehlender eindeutiger Grundlage keine Altersangabe. | Nur simulierter Abruf. Echte Artikel, Namenszusätze, alternative Datumsformate, nicht erkannte private Begriffe und freie Rechercheformen offen. |
| R23-17 | Simulierte Modellwege und getrennte lokale Fragen. Kein Modell erforderlich für die geprüften Geräte- und Anwesenheitsfragen. | Reale Modellwarteschlange, Kalt- und Warmstart, Diagnose an und aus. |
| R23-18 | Erneute kontrollierte Vergleichsmessungen, keine Änderung der Ressourcen- oder Geschwindigkeitsgrenzen. | Green, Lastvergleich und 72-Stunden-Messungen. |
| R23-19 | Erweiterte anonyme Kennzeichen für Kandidatenzahl, Bezugsquelle, Parameterprüfung und bestätigte Verarbeitung. Upgrade und Rücksicherung im Labor geprüft. | Keine vollständige unabhängige Diagnoseabnahme. Echte Benachrichtigungszustellung und Hardwarewirkung offen. |
| R23-20 | 134 zusätzliche Haupttests. Unveränderte Nachprobe mit 25 Aufgaben und ein neuer Generator mit je 2.750 Schritten für zwei Startwerte. | Offene Fehlfälle, unabhängige deutsche Prüfung, Spracherkennung und echte Inferenz. |

## Abnahmetestgruppen

| Gruppe | Soll | Nachweis und Grenze |
|---|---|---|
| A23-01 | Lokale Steuerung | Kurze und höfliche Formen mit direkter Prüfung des Dienstaufrufs im Gespräch. |
| A23-02 | Ungewohnte Wünsche | Vorgegebene Interpretationen, Richtungs- und Referenzprüfung. Ein Vorschlag reicht niemals als Zustimmung. |
| A23-03 | Tippfehler und Zielkonflikt | Pro Reihe 300 Anfragen mit ein oder zwei Fehlern und 150 Aufgaben zu Namenskollisionen oder gesperrten Geräten. Weitere Lücken bei Schreibaufträgen. |
| A23-04 | Gruß und Zitat | Teilprüfung, freie Sprache offen. Persönliche Anrede in der echten Profilkonfiguration durch die Praxisprüfung bewerten. Kein Eingriff in die Anrede in Stand 10. |
| A23-05 | Durchgängige Lichtfolge | Neue Eigenschafts- und Folgefragen. RGB, nicht verfügbare und unbestätigte Werte geprüft. Die sechs offenen Fälle aus Stand 09 bestehen. |
| A23-06 | Kontextgrenzen | Fremder Chat, Themenwechsel, entzogenes Recht und Kontowechsel geprüft. |
| A23-07 | Zielauswahl und Korrektur | Bisherige Nennung und Auswahl sowie neue Korrekturen eines absoluten Prozentwerts. Erneute Zustimmung erforderlich. |
| A23-08 | TV-Auswahl | TV, Lautsprecher und konkurrierende TVs geprüft. |
| A23-09 | TV-Rückmeldung | Endpunkte und unbestätigte Zustände simuliert, Hardware offen. |
| A23-10 | Leseautomatik | Vorschau, Bestätigung, Alt- und Neuentitäten in Stand 04. |
| A23-11 | Widerruf | Registry-Austausch, Rechte während Inferenz und Verlauf, Einzelblockade. Vollständige Altdatenmigration offen. |
| A23-12 | Fenster und Türen | Sammelhelfer, externe Öffnungsrolle, Teilabdeckung und unbekannte Werte geprüft. |
| A23-13 | Zustandsgruppen | Licht, Schalter, Lüfter, Steckdosen und Raumgrenzen synthetisch. |
| A23-14 | Persönliche Geräte | Direkte Akkuabfrage, Anschluss, Laden, Übersicht und Folgefrage geprüft. |
| A23-15 | Fremde Geräte | Kein Übertrag einer persönlichen Referenz auf ein zweites Konto. Konflikte und fehlende Zuordnung geprüft. |
| A23-16 | Anwesenheit und Heimkehr | Standortkonflikt, veraltete Meldung, getrennte aktuelle, tägliche und typische Heimkehr, zwei Übergänge, Rechteentzug. |
| A23-17 | Timerstatus und Änderung | Sechs von sechs Rückkehrfragen aus Stand 09 beantwortet. Kein Ausweichen auf einen anderen Timer bei verlorener Referenz. |
| A23-18 | Planabbruch | Bestehende direkte und listenbezogene Fälle geprüft. Abbruch nach verlorenem Timerbezug separat offen. |
| A23-19 | Timergruppen | Vorhandene Auswahl-, Ablauf-, Rechte- und Belegtests. |
| A23-20 | Zustellung | Im Updateversuch null unerwartete Sendungen. Echter Empfang offen. |
| A23-21 | Persönliche Fakten | Lokaler Abruf und gezielte Löschung ohne Modell, abgelaufene Auswahl, Kontowechsel, Neustart. |
| A23-22 | Lange Gespräche | Zwei generierte Entwicklungsreihen mit je 50 Gesprächen zu 25 Schritten. Der 26-Fragen-Test und die früheren Kontexttests bleiben erhalten. |
| A23-23 | Innenraumsensoren | Getrennte Ist- und Differenzwerte einschließlich negativer Änderungen. Direktabfrage und anschließende Sperre geprüft. |
| A23-24 | Historienwechsel | Raumbezug, Höchstwert, Zeitpunkt, neuer Tag und Temperatur vorgestern geprüft. |
| A23-25 | Statistik | Median, Quartile, Mittelwert, Ausreißer, Lücken und Mindestmenge anhand synthetischer Ereignisse geprüft. |
| A23-26 | Rechnen im Kontext | Zwei genannte Höhen, unzulässige Intervalle, lokale Tages- und Wochendauer, Zeitumstellung und bisherige Kondenswasserfrage am Fenster. |
| A23-27 | Kreativdialog | Fünf Fortsetzungen, darunter eine fiktive Schaltung. Anschließend genau eine autorisierte Schaltung der Testlampe. Echte Inferenz offen. |
| A23-28 | Wikipedia | 25 neue Fälle einschließlich Namenskorrektur, erneuter Zustimmung, Geburtstag, Themenwechsel, Ablauf und Abwehr privater Angaben. Nur Testdaten. |
| A23-29 | Betriebszustände | 45 Aufgaben mit simuliertem Anbieter auf beiden Core-Versionen. Live-Inferenz, echte Kaltstarts und Geräte offen. |
| A23-30 | Modellgrenzen | Falsche Referenzen, erfundene Werte, entgegengesetzte Richtung, Widerruf, Gleichzeitigkeit, geänderter Basiswert und im Voraus eingetroffene Zustimmung. |
| A23-31 | Laufzeit und Stabilität | Siehe Prüfbericht. Physisches Green und Langzeitbetrieb offen. |
| A23-32 | Sprache | [Sprachbericht](SPRACHE-v0.2.3-10.md) und [unabhängige Auswertung](SPRACHABNAHME-v0.2.3-07.md). Unbekannte Sprachquote weiterhin offen. |

## Freigabe für v0.3.0

| Bedingung | Entscheidung |
|---|---|
| Sprachkern | Offen. Unabhängige Dialoge und echte Gemma-Interpretationen fehlen. |
| Grundfunktionen | Vier Fehler aus Stand 05 korrigiert. Unabhängige Praxisabnahme offen. |
| Sicherheit | Teilnachweise. Keine globale Nullfehlerquote für ungeprüfte Fälle. |
| Leistung | Reaktionsmessungen im aktuellen Bericht. Frühere Fehlversuche aus Stand 07 und 08 bleiben dokumentiert. Die Hardwareabnahme ist weiterhin offen. |
| Stabilität | Neustart und Rollback im Labor bestanden. Dauerlauf offen. |
| Hardware | Geräte-, Sprach- und Zustellnachweise offen. |
| CI und Veröffentlichung | GitHub-Lauf und gemeinsame Freigabe offen. |

Keine Freigabe für Autonomie oder weitere Kanäle. In der generierten Reihe bleiben Tippfehler und einzelne Formen der Umgangssprache offen. Die unbekannte deutsche Stichprobe und echte Inferenz sind ausstehend. Englisch bleibt auf Bestandsschutz.
