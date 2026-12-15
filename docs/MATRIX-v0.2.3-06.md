# FRIDAY Local v0.2.3 · Abnahmematrix Stand 06

14. Dezember 2026 · [Messprotokoll](STAND-v0.2.3-06.md) · [Frühere Matrix](MATRIX-v0.2.3-05.md)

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
| R23-12 | Feuchteänderungen und Zielwerte getrennt. Direkt benannter Anstieg und Raumbezug auch bei entzogenem Recht geprüft. | Unbekannte Metadaten, fehlende entfernte Stationen und negative Deltas weiter prüfen. |
| R23-13 | Realer HA-Test-Recorder mit synthetischen Werten. Maximum, Zeitpunkt, Tageswechsel, Wechsel zur Temperatur geprüft. | Weitere Zeiträume und Quellen, Sommerzeitwechsel und Lücken. |
| R23-14 | Gewohnheitslogik bleibt getrennt vom Tagesabruf. Wenige Tage genügen nicht für eine Routine. | Streuung, Wochenendstichproben und Lücken gezielt auswerten. |
| R23-15 | Vorhandene lokale Rechentests und kreative Gesprächsfolgen in früheren Ständen. | Freie Themenwechsel und Erzählfolgen mit echtem Modell. |
| R23-16 | Bestehende Einwilligungs- und Datenschutztests, keine echte Websuche durch das Testsystem. | Tippfehler, Bestätigung und belegte Datumsfolge vollständig nachstellen. |
| R23-17 | Simulierte Modellwege und getrennte lokale Fragen. Kein Modell erforderlich für die geprüften Geräte- und Anwesenheitsfragen. | Reale Modellwarteschlange, Kalt- und Warmstart, Diagnose an und aus. |
| R23-18 | Erneute kontrollierte Vergleichsmessungen, keine Änderung der Ressourcen- oder Geschwindigkeitsgrenzen. | Green, Lastvergleich und 72-Stunden-Messungen. |
| R23-19 | Bedienpanel, Rollenhinweise, Upgrade, Neustart und Rücksicherung im Labor geprüft. | Echte Benachrichtigungszustellung und Hardwarewirkung. |
| R23-20 | Neue Entwicklungsfälle von der regulären Regression getrennt. | Unabhängige deutsche Testdaten, echte Modellaufgaben und freie Praxis mit eigenständiger Bewertung. |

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
| A23-23 | Innenraumsensoren | Unterschiedliche Feuchtequellen und technische Temperaturwerte geprüft. Direkter Abruf nach Name und ID für Feuchteanstieg. |
| A23-24 | Historienwechsel | Raumbezug, Höchstwert, Zeitpunkt, neuer Tag und Temperatur vorgestern geprüft. |
| A23-25 | Statistik | Bestehende Plausibilitätsprüfungen, vollständige neue Reihe offen. |
| A23-26 | Rechnen im Kontext | Bisherige Vergleichsregression. Neue Reihe offen. |
| A23-27 | Kreativdialog | Bisherige Tests, echte neuartige Fortsetzung offen. |
| A23-28 | Wikipedia | Einwilligungsregression vorhanden. Vollständige Folge mit Korrektur offen. |
| A23-29 | Betriebszustände | Lokale HTTP-Simulation, Stopp, Reload und Parallelbetrieb. Echte Hardware offen. |
| A23-30 | Modellgrenzen | Schema und Manipulation, fremde Referenzen und Wiederholungen in synthetischen Fällen. |
| A23-31 | Laufzeit und Stabilität | Siehe Prüfbericht. Physisches Green und Langzeitbetrieb offen. |
| A23-32 | Sprache | Keine neue Holdout-Quote. Die bekannten Dialoge sind Entwicklungsdaten. |

## Freigabe für v0.3.0

| Bedingung | Entscheidung |
|---|---|
| Sprachkern | Offen. Unabhängige Dialoge und echte Gemma-Interpretationen fehlen. |
| Grundfunktionen | Vier Fehler aus Stand 05 korrigiert. Unabhängige Praxisabnahme offen. |
| Sicherheit | Teilnachweise. Keine globale Nullfehlerquote für ungeprüfte Fälle. |
| Leistung | Laborwerte vorhanden. Abnahme auf dem Green fehlt. |
| Stabilität | Neustart und Rollback im Labor bestanden. Dauerlauf offen. |
| Hardware | Geräte-, Sprach- und Zustellnachweise offen. |
| CI und Veröffentlichung | GitHub-Lauf und gemeinsame Freigabe offen. |

Keine Freigabe für Autonomie oder weitere Kanäle. Nächste Schritte sind ein vollständiger Lauf auf dem letzten Nachtrag, die weiteren Messrollen und R23-14 bis R23-16. Englisch bleibt auf Bestandsschutz.
