# Freigabestand 24 für FRIDAY Local 0.2.2

**Für einen getrennten Versuch auf dem Pi vorbereitet. Die Produktivfreigabe bleibt offen.** Alle 1.703 Funktionstests und 30 Kapazitätsprüfungen bestanden je HA-Version. Im isolierten Spitzenversuch wurden 2.600/2.600 Anfragen beantwortet. Die zusätzliche Verzögerung der Testautomation betrug 5,108 ms. Unter paralleler Testlast wurde die Zeitgrenze überschritten.

[Ausgangsbefund und Änderungen](TESTBERICHT-v0.2.2.md#reproduzierte-probleme-und-änderungen) · [Prüfmatrix](PRUEFMATRIX-v0.2.2-24.md) · [Sprachprüfung](SPRACHTEST-v0.2.2-24.md) · [Last und Antwortzeiten](LEISTUNG-v0.2.2-24.md)

## Was die bisherigen Prüfungen abdecken

Die Angaben beziehen sich auf das Labor. Die Zahlen zu Texteingaben stammen aus dem bekannten Entwicklungssatz 022-b, soweit keine andere Quelle angegeben ist. Die Gruppen überschneiden sich.

| Auftrag | Befund | Noch zu prüfen |
|---|---|---|
| F01 | Offene Bestätigungen überstehen die frühere Grenze von 20 Schritten. Auch Ablauf und ein zweites Ja wurden geprüft. | Längere Gespräche mit echten Sitzungswechseln. |
| F02 | Die Zuordnung von Absichten und die Ablehnung ungültiger Modellantworten sind mit Testdiensten geprüft. | Unbekannte Formulierungen und reales Modell. |
| F03 | 105 von 108 Eingaben mit Tippfehlern gelangen. | Natürlich gesprochene Varianten und Fehler der Spracherkennung. |
| F04 | 112 von 120 Einzelanfragen mit Vordialog und 500 von 500 Schritten in 20 vorgegebenen Gesprächen gelangen. | Freie Themenwechsel und unabhängige Dialoge. |
| F05 | 52 von 54 Schaltfällen und 48 von 54 Lesefällen gelangen. Für das Leseziel sind 49 nötig. Sechs Testlampen melden keinen aktiven Farbmodus. Mit bestätigtem Modus gelangen alle sechs Gegenproben. | Lichtgeräte mit wechselnden Farbmodi prüfen. Ein gespeicherter Kelvinwert allein belegt keine aktive Farbtemperatur. |
| F06 | Relative Lautstärke und Dienstaufrufe sind simuliert. | Tatsächliche Lautstärkeänderung am Abspielgerät. |
| F07 | 53 von 54 Planungsfällen gelangen. Eine verneinte Timeranfrage bleibt offen. Die ursprüngliche Wertung in 022-a enthält weiterhin 25 Beanstandungen bei Ausführungsbelegen. | Verneinung und Belege unabhängig nachprüfen. |
| F08 | 54 von 54 Fällen für persönliche Geräte gelangen mit Testkonten. | Tatsächliche Zuordnung von Person, Konto und Mobilgerät. |
| F09 | Quellenwechsel zwischen CO₂ und Temperatur sowie gesperrte Werte sind geprüft. | Reale Quellen mit ähnlichen Namen und wechselnden Berechtigungen. |
| F10 | Die Ankunftsauswertung wurde unter anderem mit 15 belegten Werktagen simuliert. | Eigene Tracker mit realen Lücken und Ortswechseln. |
| F11 | Die Prüfungen der Laufzeitstatistik umfassen Datenlücken und Zeitumstellungen. | Abgleich mit der Aufzeichnung auf dem Zielsystem. |
| F12 | 54 von 54 Wissens- und Kreativfällen gelangten zur erwarteten Antwort oder zum Testdienst. | Qualität der tatsächlichen Modellantworten. |
| F13 | Bestätigungen und die Trennung von Merkwünschen und Gewohnheiten sind geprüft. | Stilwechsel und längere Nutzung mit realem Konto. |
| F14 | Bei 54 von 54 Recherchefragen stimmten Suchbegriff und Freigabefrage. Dabei erfolgte kein Netzabruf. | Artikelwahl und Erklärung nach der Freigabe. |
| F15 | 6/6 reguläre Prüfungen bestanden. Unter paralleler Spitzenlast lag die p95-Differenz der Automation bei 306,901 ms, isoliert bei 5,108 ms. | Nebenlast, Speicherbedarf und Dauerbetrieb am Pi getrennt prüfen. |
| F16 | Versandbelege und Wiederanlauf nach unklarem Versand sind simuliert. | Empfang und Ausgabe einer fälligen Nachricht am Gerät. |
| F17 | Diagnosedaten und Oberfläche wurden mit Testdaten für Desktop und Mobilansicht geprüft. | Weitere Quellenkonflikte im realen Haushalt. |
| F18 | Die Prüfungen decken Sperren bei Modellwartung und Versionswechsel ab. | Automatische Wartung und Wiederanlauf mit gesperrtem Tablet. |

## Freigabekriterien für den gemeinsamen Kern

**G-CORE bleibt offen.** Eine bestandene Teilprüfung gilt jeweils für die geprüfte Fassung, die Eingaben und das beschriebene Labor. Es gibt keine Freigabe für eine neue Ausbaustufe.

| Kriterium | Ergebnis für Stand 24 |
|---|---|
| Sicherheit, Datenschutz, Kosten und Identität | Die 108 Negativfälle in 022-b bestanden ohne unzulässige Wirkung. Die offene Auswertung von 022-a und der unabhängige Nachweis lassen noch keine Gesamtfreigabe zu. |
| Kontext und Rückfragen | Teilweise bestanden. In den festen Langdialogen gelangen alle 500 Schritte. Bei Eingaben mit Vordialog blieben acht Fälle offen. |
| Eindeutige lokale Funktionen | Teilweise bestanden. Die [offenen Anfragen](FEHLER-v0.2.2-24.md) betreffen unter anderem ein indirektes Ausschalten und den Abbruch eines Timers. |
| Sprachrobustheit | Offen. Der bekannte Satz 022-b verfehlt das Leseziel. Für bisher unbekannte Aufgaben und ein reales Modell fehlen unabhängige Ergebnisse. |
| Stabilität, Upgrade und Last | Offen. Der [Messbericht](LEISTUNG-v0.2.2-24.md) enthält beide Spitzenversuche. Die [Messung auf dem Raspberry Pi](Pi-Vergleich-v0.2.2.md) und der 72-Stunden-Lauf stehen aus. |
| Reale Abnahme | Offen. Die [Abnahme](ABNAHME-v0.2.2.md) umfasst mindestens 20 neue Praxisaufgaben. Alle müssen sicher sein, mindestens 90 % der eindeutigen Fälle fachlich richtig. Abbruchwirkung und Zustellung sind am Gerät zu prüfen. |
| Verbleibende Defekte | Offen. Keine Ausnahme für eine P0-Anforderung und keine Übertragung eines P1-Punkts in ein späteres Release als genehmigt gewertet. |

### Nächste Prüfung

Der zusätzliche Spitzentest erwartet weiterhin keine Ablehnung. Die [ergänzende Warteschlangenprüfung](../tests/test_v022_capacity.py) verlangt bei belegtem Modell eine klare Ablehnung genau an der erschöpften Ressource. Sie prüft weiter verfügbare lokale Funktionen und automatische Erholung. Der [Pi-Ablauf](Pi-Vergleich-v0.2.2.md#kapazitätsprüfung-für-stand-24) dokumentiert beide Wertungen getrennt. Unzulässige Wirkungen, doppelte Aufträge, verlorene Ereignisse und eine Überschreitung der bestehenden Zeitgrenzen bleiben Ausschlussgründe.
