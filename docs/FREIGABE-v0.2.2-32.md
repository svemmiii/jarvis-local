# Freigabestand 32 für FRIDAY Local 0.2.2

**Für eine getrennte Prüfung auf dem Raspberry Pi vorbereitet. Die Abnahme für den produktiven Einsatz ist offen.** Entwicklerfassung vom 13. Dezember 2026. Die Tests liefen auf Linux x86-64 mit Home Assistant 2026.11.3 und 2026.12.2.

[Ausgangsbefund und Änderungen](TESTBERICHT-v0.2.2.md#reproduzierte-probleme-und-änderungen) · [Aktuelle Ergebnisse](TESTBERICHT-v0.2.2.md#arbeitsstand-32) · [Sprachprüfung](SPRACHTEST-v0.2.2-32.md) · [Leistung](LEISTUNG-v0.2.2-32.md)

## Neu geprüft

Alle 1.892 Hauptfälle einschließlich der 1.841 Fälle aus Stand 30 bestehen je HA-Version, ebenso die getrennten regulären Zeitprüfungen. Keine allgemeinen Performanceänderungen. Die folgende Übersicht führt frühere Laborergebnisse fort. Der [aktuelle Bericht](TESTBERICHT-v0.2.2.md#arbeitsstand-32) grenzt die neu erhobenen Nachweise ab.

## Stand der Reparaturen

Die Angaben beziehen sich auf das Labor. Die Zahlen zu Texteingaben stammen aus dem bekannten Entwicklungssatz 022-b, soweit keine andere Quelle angegeben ist. Die Gruppen überschneiden sich. Die einzelnen Fehlerbeschreibungen und früheren Ergebnisse sind weiterhin im Testbericht enthalten.

| Auftrag | Befund | Noch zu prüfen |
|---|---|---|
| F01 | Offene Bestätigungen überstehen die frühere Grenze von 20 Schritten. Auch Ablauf und ein zweites Ja wurden geprüft. | Längere Gespräche mit echten Sitzungswechseln. |
| F02 | Die Zuordnung von Absichten und die Ablehnung ungültiger Modellantworten sind mit Testdiensten geprüft. | Unbekannte Formulierungen und reales Modell. |
| F03 | 106 von 108 Eingaben mit Tippfehlern gelangen. | Natürlich gesprochene Varianten und Fehler der Spracherkennung. |
| F04 | 114 von 120 Einzelanfragen mit Vordialog und 500 von 500 Schritten in 20 vorgegebenen Gesprächen gelangen. | Freie Themenwechsel und unabhängige Dialoge. |
| F05 | 54 von 54 Schaltfällen und 48 von 54 Lesefällen gelangen. Für das Leseziel sind 49 nötig. Sechs Testlampen melden keinen aktiven Farbmodus. Mit bestätigtem Modus gelangen alle sechs Gegenproben. | Lichtgeräte mit wechselnden Farbmodi prüfen. Ein gespeicherter Kelvinwert allein belegt keine aktive Farbtemperatur. |
| F06 | Relative Lautstärke und Dienstaufrufe sind simuliert. | Tatsächliche Lautstärkeänderung am Abspielgerät. |
| F07 | Alle 54 Planungsfälle bestanden. Die gesonderte Prüfung bestätigte 25 autorisierte Abbrüche mit jeweils passendem Beleg. | Echte Zustellung und Ausbleiben nach Abbruch kontrollieren. |
| F08 | 54 von 54 Fällen für persönliche Geräte gelangen mit Testkonten. | Tatsächliche Zuordnung von Person, Konto und Mobilgerät. |
| F09 | Quellenwechsel zwischen CO₂ und Temperatur sowie gesperrte Werte sind geprüft. | Reale Quellen mit ähnlichen Namen und wechselnden Berechtigungen. |
| F10 | Die Ankunftsauswertung wurde unter anderem mit 15 belegten Werktagen simuliert. | Eigene Tracker mit realen Lücken und Ortswechseln. |
| F11 | Die Prüfungen der Laufzeitstatistik umfassen Datenlücken und Zeitumstellungen. | Abgleich mit der Aufzeichnung auf dem Zielsystem. |
| F12 | 54 von 54 Wissens- und Kreativfällen gelangten zur erwarteten Antwort oder zum Testdienst. | Qualität der tatsächlichen Modellantworten. |
| F13 | Bestätigungen und die Trennung von Merkwünschen und Gewohnheiten sind geprüft. | Stilwechsel und längere Nutzung mit realem Konto. |
| F14 | Bei 54 von 54 Recherchefragen stimmten Suchbegriff und Freigabefrage. Dabei erfolgte kein Netzabruf. | Artikelwahl und Erklärung nach der Freigabe. |
| F15 | Alle sechs regulären Zeitläufe bestanden. Höchster zusätzlicher p95 6,557 ms. Frühere Spitzenfehler bleiben dokumentiert. | Vollständige Pi-Reihe, Ressourcen und Dauerlauf. |
| F16 | Versandbelege und Wiederanlauf nach unklarem Versand sind simuliert. | Empfang und Ausgabe einer fälligen Nachricht am Gerät. |
| F17 | Diagnosedaten und Oberfläche wurden mit Testdaten für Desktop und Mobilansicht geprüft. | Weitere Quellenkonflikte im realen Haushalt. |
| F18 | Die Prüfungen decken Sperren bei Modellwartung und Versionswechsel ab. | Automatische Wartung und Wiederanlauf mit gesperrtem Tablet. |

## Offene Nachweise vor der Freigabe

- [Sprachprüfung](SPRACHTEST-v0.2.2-32.md) mit 992/998 in 022-b. Die sechs Abweichungen bei fehlendem Farbmodus bleiben in der Originalwertung. In 022-a sind 25 Sicherheitsbeanstandungen aufgeklärt. Weitere 23 Fälle sind einzeln bzw. nach identischer Ursache zugeordnet. Die beiden deutschen Zielwerte und der reale Modellversuch bleiben offen.
- [Docker-Labor](PI-DOCKER-v0.2.2-32.md) mit drei Spitzenversuchen auf dem getrennten Pi. RAM, CPU, Start, zehn Reloads, Wiederanlauf und 72 Stunden Dauerbetrieb getrennt belegen. Frühere Messfehler werden nicht verworfen.
- [Praxisprüfung](ABNAHME-v0.2.2.md) mit freigegebenen Geräten, realem Modell, Sprache und Zustellung. Mindestens 20 unbekannte Aufgaben, vollständige Sicherheit und mindestens 90 % fachliche Richtigkeit bei eindeutigen Aufgaben.
- G-CORE bleibt offen. Die öffentliche Freigabe und neue Funktionen folgen erst nach gemeinsamer Auswertung. Englisch bleibt für 0.2.2 Bestandteil der Prüfung. Für spätere Versionen hat Deutsch Vorrang.

Das Archiv enthält das vollständige Projekt. [Update und Wiederherstellung](MIGRATION.md).
