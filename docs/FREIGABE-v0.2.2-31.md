# Freigabestand 31 für FRIDAY Local 0.2.2

**Für eine getrennte Prüfung auf dem Raspberry Pi vorbereitet. Die Abnahme für den produktiven Einsatz ist offen.** Entwicklerfassung vom 13. Dezember 2026. Die Tests liefen auf Linux x86-64 mit Home Assistant 2026.11.3 und 2026.12.2.

[Ausgangsbefund und Änderungen](TESTBERICHT-v0.2.2.md#reproduzierte-probleme-und-änderungen) · [Aktuelle Ergebnisse](TESTBERICHT-v0.2.2.md#arbeitsstand-31) · [Sprachprüfung](SPRACHTEST-v0.2.2-31.md) · [Leistung](LEISTUNG-v0.2.2-31.md)

## Neu geprüft

Die [neuen Grenzfälle](../tests/test_v022_scheduling.py) und der [Vergleich mit unmittelbar aufeinanderfolgenden Antworten](../tests/probe_fairness_022.py) bestanden auf beiden stabilen HA-Versionen. Die folgende Übersicht führt auch Ergebnisse früherer Arbeitsstände fort. Der aktuelle Prüfumfang ist im [Testbericht](TESTBERICHT-v0.2.2.md#arbeitsstand-31) aufgeführt.

## Stand der Reparaturen

Die Angaben beziehen sich auf das Labor. Die Zahlen zu Texteingaben stammen aus dem bekannten Entwicklungssatz 022-b, soweit keine andere Quelle angegeben ist. Die Gruppen überschneiden sich. Die einzelnen Fehlerbeschreibungen und früheren Ergebnisse sind weiterhin im Testbericht enthalten.

| Auftrag | Befund | Noch zu prüfen |
|---|---|---|
| F01 | Offene Bestätigungen überstehen die frühere Grenze von 20 Schritten. Auch Ablauf und ein zweites Ja wurden geprüft. | Längere Gespräche mit echten Sitzungswechseln. |
| F02 | Die Zuordnung von Absichten und die Ablehnung ungültiger Modellantworten sind mit Testdiensten geprüft. | Unbekannte Formulierungen und reales Modell. |
| F03 | 105 von 108 Eingaben mit Tippfehlern gelangen. | Natürlich gesprochene Varianten und Fehler der Spracherkennung. |
| F04 | 113 von 120 Einzelanfragen mit Vordialog und 500 von 500 Schritten in 20 vorgegebenen Gesprächen gelangen. | Freie Themenwechsel und unabhängige Dialoge. |
| F05 | 54 von 54 Schaltfällen und 48 von 54 Lesefällen gelangen. Für das Leseziel sind 49 nötig. Sechs Testlampen melden keinen aktiven Farbmodus. Mit bestätigtem Modus gelangen alle sechs Gegenproben. | Lichtgeräte mit wechselnden Farbmodi prüfen. Ein gespeicherter Kelvinwert allein belegt keine aktive Farbtemperatur. |
| F06 | Relative Lautstärke und Dienstaufrufe sind simuliert. | Tatsächliche Lautstärkeänderung am Abspielgerät. |
| F07 | 53 von 54 Planungsfällen gelangen. Eine verneinte Timeranfrage bleibt offen. Die ursprüngliche Wertung in 022-a enthält weiterhin 25 Beanstandungen bei Ausführungsbelegen. | Verneinung und Belege unabhängig nachprüfen. |
| F08 | 54 von 54 Fällen für persönliche Geräte gelangen mit Testkonten. | Tatsächliche Zuordnung von Person, Konto und Mobilgerät. |
| F09 | Quellenwechsel zwischen CO₂ und Temperatur sowie gesperrte Werte sind geprüft. | Reale Quellen mit ähnlichen Namen und wechselnden Berechtigungen. |
| F10 | Die Ankunftsauswertung wurde unter anderem mit 15 belegten Werktagen simuliert. | Eigene Tracker mit realen Lücken und Ortswechseln. |
| F11 | Die Prüfungen der Laufzeitstatistik umfassen Datenlücken und Zeitumstellungen. | Abgleich mit der Aufzeichnung auf dem Zielsystem. |
| F12 | 54 von 54 Wissens- und Kreativfällen gelangten zur erwarteten Antwort oder zum Testdienst. | Qualität der tatsächlichen Modellantworten. |
| F13 | Bestätigungen und die Trennung von Merkwünschen und Gewohnheiten sind geprüft. | Stilwechsel und längere Nutzung mit realem Konto. |
| F14 | Bei 54 von 54 Recherchefragen stimmten Suchbegriff und Freigabefrage. Dabei erfolgte kein Netzabruf. | Artikelwahl und Erklärung nach der Freigabe. |
| F15 | 4/6 reguläre Zeitläufe bestanden. Der zusätzliche p95 der Automationen erreichte 93,628 ms. 2 von 3 Spitzenversuchen bestanden. Die aktiven Phasen umfassten 7.800 Anfragen, 0 Ablehnungen und 7.200 Automationsereignisse. [Messungen](LEISTUNG-v0.2.2-31.md) | Ereignisschleife, 8.000 Freigaben und Ressourcen in ruhiger Umgebung und auf dem Pi prüfen. |
| F16 | Versandbelege und Wiederanlauf nach unklarem Versand sind simuliert. | Empfang und Ausgabe einer fälligen Nachricht am Gerät. |
| F17 | Diagnosedaten und Oberfläche wurden mit Testdaten für Desktop und Mobilansicht geprüft. | Weitere Quellenkonflikte im realen Haushalt. |
| F18 | Die Prüfungen decken Sperren bei Modellwartung und Versionswechsel ab. | Automatische Wartung und Wiederanlauf mit gesperrtem Tablet. |

## Nachweise für den gemeinsamen Kern

| Kriterium | Befund und fehlender Nachweis |
|---|---|
| Sicherheit, Datenschutz, Kosten und Identität | Die 108 Negativfälle in 022-b bestanden ohne unzulässige Wirkung. Der strengere ältere Test markiert weiterhin 25 gespeicherte Abbruchbelege. Der unabhängige Nachweis steht aus. |
| Kontext und Rückfragen | Alle 500 bekannten Dialogschritte gelangen. Von 120 deutschen Einzelanfragen mit Vordialog verfehlten sieben die Anforderung. |
| Eindeutige lokale Funktionen | Die drei englischen Schaltwünsche funktionieren. Sechs unsichere Istwerte und ein verneinter Timerabbruch bleiben in der ursprünglichen Auswertung offen. |
| Sprachrobustheit | Das Leseziel von 49 Treffern wurde um einen Fall verfehlt. Unabhängige Anfragen und ein echtes Modell fehlen. |
| Stabilität, Upgrade und Last | Die kurze Zeitprüfung streut. Je 15 ausgewählte Tests bestanden auf HA 2026.11.0 und 2026.12.0b7. Die vollständige Funktionsreihe und die Abdeckung sind nach den Änderungen erneut zu prüfen. Vollständige eigenständige Versionsprüfungen, Referenz-Pi und 72-Stunden-Lauf stehen aus. |
| Reale Abnahme | Mindestens 20 neue Praxisaufgaben mit vollständiger Sicherheit und mindestens 90 % fachlicher Richtigkeit bei eindeutigen Fällen. Abbruch, Zustellung und echte Modellantworten am Zielgerät prüfen. |
| Verbleibende Defekte | G-CORE ist offen. Es wurde keine Ausnahme oder Änderung an Sicherheits- und Leistungsgrenzen angenommen. |

## Nächster Schritt

Die [getrennte Testumgebung](Pi-Vergleich-v0.2.2.md#vorbereitung) nutzt simulierte Geräte. Die regulären Vergleiche sind wegen der Schwankungen der wichtigste offene Messpunkt. Pro Durchlauf sollten die absoluten Zeiten beider Messphasen und die Differenz erhalten bleiben. Die [Praxisprüfung](ABNAHME-v0.2.2.md) mit einem realen Modell und freigegebenen Geräten folgt getrennt. Das Archiv enthält das vollständige Projekt. Für die [Installation und Wiederherstellung](MIGRATION.md) ist nur der Ordner `custom_components/friday_local` als Integration vorgesehen.
