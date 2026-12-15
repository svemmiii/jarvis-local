# FRIDAY Local v0.2.3 · Abnahmematrix Stand 07

14. Dezember 2026 · [Messprotokoll](STAND-v0.2.3-07.md) · [Frühere Matrix](MATRIX-v0.2.3-06.md)

„Geprüft“ bezieht sich jeweils auf die beschriebenen synthetischen Testfälle mit Home Assistant. Die normale Suite enthält bestehende T- und X-Regressionen. Eine vollständige neue Einzelabnahme aller T- und X-Anforderungen, echter Geräte, externer Kanäle oder der gesamten Version liegt nicht vor. Die folgenden Verweise auf ältere Stände beschreiben die Herkunft des jeweiligen Tests. Der Hauptlauf dieses Stands wird im Prüfbericht gesondert ausgewiesen.

## Reparaturbereiche

| Bereich | Aktueller Nachweis oder Ursache | Offener Schritt |
|---|---|---|
| R23-01 | `meaning.decode_request` und `interpreter` prüfen strukturierte Vorschläge gegen lokale Kandidaten. Testantworten und HTTP-Prüfserver in Stand 01. | Reale unbekannte Aufträge mit Gemma prüfen. |
| R23-02 | Höfliche Frageform für gebundene Timerpause und Fortsetzung geprüft. Verneinung bleibt ein Veto. | Freie, bisher unbekannte Formulierungen. |
| R23-03 | Getrennte Referenzen für Licht, Timer und persönliche Geräte. „Darüber“ wird in `MobileQuery.continues` an die letzte gültige Geräteregistrierung gebunden. | Längere Themenwechsel, abgelaufene Slots und Modellbezüge praktisch auswerten. |
| R23-04 | `policy.derive` und `policy.allows` trennen die Haushaltsleseregel von persönlichen Daten. Auswahlhilfe ohne neue Berechtigung. | Breite persönliche Automatik und Migration unklarer Altentscheidungen bleiben offen. |
| R23-05 | `household` trennt Einzelwerte, Räume und Gruppen. Türnamensfilter und Sammelausschluss in Stand 04 nachgestellt. | Tatsächliche Registereinträge der Wohnung unbekannt. |
| R23-06 | Getrennte Ladeinformationen, Kontobindung und belegte Zusatzkategorien. 31 neue Fälle. | Weitere Android- und iOS-Varianten und unvorhergesehene Formulierungen prüfen. |
| R23-07 | `Presence.guidance`, `arrival.binding` und `homecoming.fetch` trennen aktuelle Lage, Zeitfenster und Gewohnheit. 17 neue Fälle. | Reale Tracker mit unregelmäßiger Meldung, widersprüchliche Zuordnungen und tatsächliche Abdeckung prüfen. |
| R23-08 | Dialogtests für Licht, Helligkeit, aktuelle Farbmodi und ungültige Kelvinwerte aus Stand 02. | Display-Ausschluss und reale Lampen. |
| R23-09 | TV-Klasse und relative Schritte in `abilities` und `equipment`, Rückmeldung wird getrennt ausgewertet. | Verhalten des Fernsehers am Gerät verifizieren. |
| R23-10 | Benannte Timer über Status, Verlängerung, Pause, Fortsetzung, Veto und Löschbeleg geprüft. | Echte Zustellung, tatsächliche Fälligkeit, SAT und konkurrierende UI im Feld. |
| R23-11 | Bestätigte Vorlieben, Anrede, Auswahl kurzer Notizen, Verdrängung, Reload und Prozessneustart geprüft. | Weitere Sprachen und offene Paraphrasen außerhalb der begrenzten lokalen Zuordnung sind kein abgeschlossener Nachweis. |
| R23-12 | Explizit benannte negative Feuchte-, CO₂- und Temperaturänderungen mit Rechteentzug geprüft. Raum- und Zielwerte getrennt. | Unbekannte Metadaten, fehlende entfernte Stationen und mehrdeutige Messrollen praktisch prüfen. |
| R23-13 | Realer HA-Test-Recorder mit synthetischen Werten. Maximum, Zeitpunkt, Tageswechsel, Wechsel zur Temperatur geprüft. | Weitere Zeiträume und Quellen, Sommerzeitwechsel und Lücken. |
| R23-14 | Fünf beobachtete Wochenendtage und ein Tag mit Lücke. Stark gestreute Schaltzeiten mit 10 Tagen. Datenlücken sichtbar, kein verlässliches Muster. | Weitere reale Verteilungen im Recorder, die Quelle und die Zuordnung vor Ort prüfen. |
| R23-15 | Tageslänge einschließlich Zeitumstellung, Woche, Höhendifferenz, unzulässige Bereiche sowie fünf Erzählfolgen mit anschließendem Gerätebefehl. | Antwortinhalte stammen aus Modellattrappen. Unbekannte Formulierungen und tatsächlicher Modellkontext offen. |
| R23-16 | Vorschau, Ablehnung, Tippfehler, korrigierter Name und Folgealter bei bestätigtem Geburtsdatum. Bei fehlender eindeutiger Grundlage keine Altersangabe. | Nur simulierter Abruf. Echte Artikel, Namenszusätze, alternative Datumsformate, nicht erkannte private Begriffe und freie Rechercheformen offen. |
| R23-17 | Simulierte Modellwege und getrennte lokale Fragen. Kein Modell erforderlich für die geprüften Geräte- und Anwesenheitsfragen. | Reale Modellwarteschlange, Kalt- und Warmstart, Diagnose an und aus. |
| R23-18 | Erneute kontrollierte Vergleichsmessungen, keine Änderung der Ressourcen- oder Geschwindigkeitsgrenzen. | Green, Lastvergleich und 72-Stunden-Messungen. |
| R23-19 | Bedienpanel, Rollenhinweise, Upgrade, Neustart und Rücksicherung im Labor geprüft. | Echte Benachrichtigungszustellung und Hardwarewirkung. |
| R23-20 | Separates Auswertungswerkzeug mit Hashbindung und 26 Prüfungen an künstlichen Zählwerten. | Echter unabhängig annotierter und eingefrorener Korpus, OlliteRT, unbekannte Praxis und unabhängige Bewertung fehlen. |

## Abnahmetestgruppen

| Gruppe | Soll | Nachweis und Grenze |
|---|---|---|
| A23-01 | Lokale eindeutige Steuerung | Synthetische Schaltformen mit gezählten Dienstaufrufen. |
| A23-02 | Freie Paraphrase | Testmodell und HTTP. Reale Inferenz fehlt. |
| A23-03 | Tippfehler und Zielkonflikt | Ähnliche Geräte, unklare Zahlen, Verneinung und verweigerte Aktionen geprüft. |
| A23-04 | Gruß und Zitat | Teilprüfung, freie Sprache offen. |
| A23-05 | Durchgängige Lichtfolge | Synthetische Folge einschließlich aktiven Farbmodus geprüft. |
| A23-06 | Kontextgrenzen | Fremder Chat, Themenwechsel, entzogenes Recht und Kontowechsel geprüft. |
| A23-07 | Zielauswahl | Nummer, Name, Bestätigung, Abbruch und späteres Ja geprüft. |
| A23-08 | TV-Auswahl | TV, Lautsprecher und konkurrierende TVs geprüft. |
| A23-09 | TV-Rückmeldung | Endpunkte und unbestätigte Zustände simuliert, Hardware offen. |
| A23-10 | Leseautomatik | Vorschau, Bestätigung, Alt- und Neuentitäten in Stand 04. |
| A23-11 | Widerruf | Registry-Austausch, Rechte während Inferenz und Verlauf, Einzelblockade. Vollständige Altdatenmigration offen. |
| A23-12 | Fenster und Türen | Sammelhelfer, externe Öffnungsrolle, Teilabdeckung und unbekannte Werte geprüft. |
| A23-13 | Zustandsgruppen | Licht, Schalter, Lüfter, Steckdosen und Raumgrenzen synthetisch. |
| A23-14 | Persönliche Geräte | Direkte Akkuabfrage, Anschluss, Laden, Übersicht und Folgefrage geprüft. |
| A23-15 | Fremde Geräte | Kein Übertrag einer persönlichen Referenz auf ein zweites Konto. Konflikte und fehlende Zuordnung geprüft. |
| A23-16 | Anwesenheit und Heimkehr | Standortkonflikt, veraltete Meldung, getrennte aktuelle, tägliche und typische Heimkehr, zwei Übergänge, Rechteentzug. |
| A23-17 | Timerstatus und Änderung | Identität und Fälligkeit über die höfliche Pause und Fortsetzung im Testdialog geprüft. |
| A23-18 | Planabbruch | Bestehende direkte und listenbezogene Fälle geprüft. Abbruch nach verlorenem Timerbezug separat offen. |
| A23-19 | Timergruppen | Vorhandene Auswahl-, Ablauf-, Rechte- und Belegtests. |
| A23-20 | Zustellung | Im Updateversuch null unerwartete Sendungen. Echter Empfang offen. |
| A23-21 | Persönliche Fakten | Lokaler Abruf und gezielte Löschung ohne Modell, abgelaufene Auswahl, Kontowechsel, Neustart. |
| A23-22 | Lange Gespräche | 47 Gesprächspaare, Bestätigung an Position 20/21, externe Antworten simuliert. Separat Verdrängung und echter HA-Prozesswechsel. |
| A23-23 | Innenraumsensoren | Getrennte Ist- und Differenzwerte einschließlich negativer Änderungen. Direktabfrage und anschließende Sperre geprüft. |
| A23-24 | Historienwechsel | Raumbezug, Höchstwert, Zeitpunkt, neuer Tag und Temperatur vorgestern geprüft. |
| A23-25 | Statistik | Median, Quartile, Mittelwert, Ausreißer, Lücken und Mindestmenge anhand synthetischer Ereignisse geprüft. |
| A23-26 | Rechnen im Kontext | Zwei genannte Höhen, unzulässige Intervalle, lokale Tages- und Wochendauer, Zeitumstellung und bisherige Kondenswasserfrage am Fenster. |
| A23-27 | Kreativdialog | Fünf Fortsetzungen, darunter eine fiktive Schaltung. Anschließend genau eine autorisierte Schaltung der Testlampe. Echte Inferenz offen. |
| A23-28 | Wikipedia | 25 neue Fälle einschließlich Namenskorrektur, erneuter Zustimmung, Geburtstag, Themenwechsel, Ablauf und Abwehr privater Angaben. Nur Testdaten. |
| A23-29 | Betriebszustände | Lokale HTTP-Simulation, Stopp, Reload und Parallelbetrieb. Echte Hardware offen. |
| A23-30 | Modellgrenzen | Schema und Manipulation, fremde Referenzen und Wiederholungen in synthetischen Fällen. |
| A23-31 | Laufzeit und Stabilität | Siehe Prüfbericht. Physisches Green und Langzeitbetrieb offen. |
| A23-32 | Sprache | [Auswertung](SPRACHABNAHME-v0.2.3-07.md) vorbereitet. Keine neue unabhängige Sprachquote. |

## Freigabe für v0.3.0

| Bedingung | Entscheidung |
|---|---|
| Sprachkern | Offen. Unabhängige Dialoge und echte Gemma-Interpretationen fehlen. |
| Grundfunktionen | Vier Fehler aus Stand 05 korrigiert. Unabhängige Praxisabnahme offen. |
| Sicherheit | Teilnachweise. Keine globale Nullfehlerquote für ungeprüfte Fälle. |
| Leistung | Zwei von sechs A/B-Messungen über 50 ms zusätzlichem p95. Ursache ungesichert. Abnahme auf dem Green fehlt. |
| Stabilität | Neustart und Rollback im Labor bestanden. Dauerlauf offen. |
| Hardware | Geräte-, Sprach- und Zustellnachweise offen. |
| CI und Veröffentlichung | GitHub-Lauf und gemeinsame Freigabe offen. |

Keine Freigabe für Autonomie oder weitere Kanäle. Als Nächstes folgen die offenen Grenzfälle der Modellanbindung, Diagnose und Abnahme mit echter Inferenz. Englisch bleibt auf Bestandsschutz.
