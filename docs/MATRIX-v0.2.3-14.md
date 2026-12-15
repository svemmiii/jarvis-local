# FRIDAY Local v0.2.3 · Ergänzung zur Abnahme, Stand 14

14. Dezember 2026 · [Prüfbericht](STAND-v0.2.3-14.md) · [Vollständige Liste der Reparaturbereiche und Abnahmegruppen](MATRIX-v0.2.3-12.md) · [Zwischenstand 13](MATRIX-v0.2.3-13.md)

Die folgenden Ergebnisse ergänzen die alten Berichte und ersetzen deren Aussagen zu den genannten Teilprüfungen. Nicht erneut ausgeführte Einzelabnahmen bleiben offen. Die Anzahl synthetischer Prüfungen entscheidet nicht über eine Freigabe.

| Bereich | Geprüfte Änderung | Nachweis und Restarbeit |
|---|---|---|
| R23-01, A23-02 | Ein anonymer Gruppenauftrag darf aus „Was leuchtet gerade im Studio?“ die Lichtabfrage ableiten. Die lokale Prüfung verwirft widersprechende Typen, Zustände, Operationen und zusätzliche Felder. Bei „Was läuft?“ oder „Was brennt?“ fehlt die eindeutige Geräteart. | Die simulierten Modellantworten und übermittelten Daten werden getrennt geprüft. Echte Gemma-Auswertung und unvorhergesehene Redeweisen stehen aus. |
| R23-02, A23-01 und A23-03 | Die gemeinsame Verbkorrektur schützt die Richtung und den ersten Buchstaben des Wortstamms bei Du-, Sie- und Kurzformen. Der bestehende Ortsabgleich für einen einzelnen Buchstabentausch muss das tatsächlich genannte Licht und den genau passenden Raum bestätigen. | 98 Negativfälle jeweils mit anschließendem „Ja“. Zwei unklare Varianten werden weiter zurückgestellt. Keine allgemeine Garantie für alle ähnlich klingenden Verben oder gesprochene Eingaben. |
| R23-03, A23-06 und A23-07 | Der Gesprächskontext kann gleichzeitig den Raum und die gewünschte Antwortform wechseln. Keine Übernahme einer Gruppe als Schaltziel. | Identität, frische Zustände, Stopp, Widerruf, Namenskonflikte und unbekannte Räume bleiben Teil der Prüfungen. Bei mehrdeutigem „davon“ mit Raumwechsel wird erneut gefragt. |
| R23-04 und R23-05 | Keine Erweiterung von Leserechten. Verdecktes Kontrollgerät in jeder Testwohnung. Der Schaltzustand einer Steckdose dient nur als ausdrücklich gekennzeichneter Hinweis. | Gesperrte Namen und fremde Kennungen dürfen in den geprüften Antworten und Modellanfragen nicht erscheinen. Tatsächliche Wohnungsgeräte, persönliche Zuordnungen und Schiebetür weiter vor Ort prüfen. |
| R23-11 und R23-19 | Speicherknöpfe und Vorschau unverändert. | Prüfprotokoll zu WebSocket, Chromium, Neustart und Rückweg beachten. Ansprache in der tatsächlichen Konfiguration gesondert beurteilen. |
| R23-17 und R23-20 | Kontrollierte lokale Antworten des Modellservers. Keine Übermittlung an einen echten oder kostenpflichtigen Dienst. | Referenzmodell über OlliteRT, Warm- und Kaltstarts, mindestens 30 echte Interpretationen plus zehn Gegenproben und unabhängige deutsche Abnahme fehlen. |
| R23-18 und A23-31 | Green-Paket mit 1.362 Vorprüfungen. Keine allgemeinen Umbauten an Ressourcen, Warteschlangen, Zeitlimits oder Leistungszielen. | Echte Green-Hardware, Überlast, Ressourcen und Dauerlauf einschließlich Referenzmessungen offen. |

## Freigabestatus

- **G-CORE-23 bleibt offen.** Hochpriorisierte Fehler in frühen Testständen sind ein Grund, nur den aktuellen Laborstand auf einem getrennten System zu prüfen. Aus den hier bestandenen Gegenproben folgt keine Produktionsfreigabe.
- Das unabhängige deutsche Prüfkorpus, der echte Modellbetrieb und die bisher unbekannten Praxisaufgaben bleiben eigenständige Nachweise. Die bisherige englische Basis bleibt erhalten.
- Verweise auf ältere T- und X-Fälle belegen die Herkunft der Regressionstests. Es fand keine vollständige Einzelabnahme aller historischen Anforderungen statt. Es gibt keine Freigabe für neue Autonomie- oder Kommunikationsfunktionen.
