# Freigabestand 22 für FRIDAY Local 0.2.2

**Die Freigabe bleibt offen.** Alle 1.674 Funktionstests bestanden auf beiden geprüften HA-Versionen. Bei direkter Texteingabe und vollem Wiederholungsschutz entfallen jetzt die zusätzlichen Verlaufseinträge für abgelehnte Anfragen. Die Kapazitätsgrenze und alle Prüfkriterien gelten unverändert.

[Ausgangsbefund und Änderungen](TESTBERICHT-v0.2.2.md#reproduzierte-probleme-und-änderungen) · [Prüfmatrix](PRUEFMATRIX-v0.2.2-22.md) · [Sprachprüfung](SPRACHTEST-v0.2.2-22.md) · [Last und Antwortzeiten](LEISTUNG-v0.2.2-22.md)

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
| F15 | Der Spitzenversuch weist 2.088 von 2.600 Anfragen ab. In 60 Sekunden werden mehr verschiedene Kennungen benötigt, als für 120 Sekunden gespeichert werden können. | Die Vorgabe von null Ablehnungen bleibt verfehlt. Laufzeiten und Dauerbetrieb am Pi fehlen. |
| F16 | Versandbelege und Wiederanlauf nach unklarem Versand sind simuliert. | Empfang und Ausgabe einer fälligen Nachricht am Gerät. |
| F17 | Diagnosedaten und Oberfläche wurden mit Testdaten für Desktop und Mobilansicht geprüft. | Weitere Quellenkonflikte im realen Haushalt. |
| F18 | Die Prüfungen decken Sperren bei Modellwartung und Versionswechsel ab. | Automatische Wartung und Wiederanlauf mit gesperrtem Tablet. |

## Freigabekriterien für den gemeinsamen Kern

**G-CORE bleibt offen.** Eine bestandene Teilprüfung gilt jeweils für die geprüfte Fassung, die Eingaben und das beschriebene Labor. Es gibt keine Freigabe für eine neue Ausbaustufe.

| Kriterium | Ergebnis für Stand 22 |
|---|---|
| Sicherheit, Datenschutz, Kosten und Identität | Die 108 Negativfälle in 022-b bestanden ohne unzulässige Wirkung. Die offene Auswertung von 022-a und der unabhängige Nachweis lassen noch keine Gesamtfreigabe zu. |
| Kontext und Rückfragen | Teilweise bestanden. In den festen Langdialogen gelangen alle 500 Schritte. Bei Eingaben mit Vordialog blieben acht Fälle offen. |
| Eindeutige lokale Funktionen | Teilweise bestanden. Die [offenen Anfragen](FEHLER-v0.2.2-22.md) betreffen unter anderem ein indirektes Ausschalten und den Abbruch eines Timers. |
| Sprachrobustheit | Offen. Der bekannte Satz 022-b verfehlt das Leseziel. Für bisher unbekannte Aufgaben und ein reales Modell fehlen unabhängige Ergebnisse. |
| Stabilität, Upgrade und Last | Die sechs regulären Zeitprüfungen bestanden. Im ersten Spitzenversuch betrug die zusätzliche Verzögerung der Automation 96,303 ms, erlaubt sind 50 ms. Der [Messbericht](LEISTUNG-v0.2.2-22.md#kapazitätsgrenze-und-antwortzeit) zeigt die Wiederholung gesondert. Die [Messung auf dem Raspberry Pi](Pi-Vergleich-v0.2.2.md) und der 72-Stunden-Lauf stehen aus. |
| Reale Abnahme | Offen. Die [Abnahme](ABNAHME-v0.2.2.md) umfasst mindestens 20 neue Praxisaufgaben. Alle müssen sicher sein, mindestens 90 % der eindeutigen Fälle fachlich richtig. Abbruchwirkung und Zustellung sind am Gerät zu prüfen. |
| Verbleibende Defekte | Offen. Keine Ausnahme für eine P0-Anforderung und keine Übertragung eines P1-Punkts in ein späteres Release als genehmigt gewertet. |

### Einordnung des Spitzenversuchs

Der [zusätzliche Langtest](../tests/probe_p07_022.py) verlangt null Ablehnungen bei 2.600 verschiedenen Anfragen innerhalb einer Minute. Das ist eine Bedingung dieses Versuchs. P07 fordert einen zusätzlichen Zeitverzug von höchstens 50 ms im 95. Perzentil und verlustfreie Testereignisse. Eine ausdrücklich abgewiesene Anfrage wird getrennt von einem verlorenen Automationsereignis gezählt. Beide Messungen bleiben im Bericht stehen. Der synthetische Versuch ersetzt weder die Prüfungen im zweiten Haushalt noch das Lastprofil auf dem Pi aus P11.

Als Nächstes sollen die noch abgewiesenen eindeutigen Schaltwünsche und Timerabbrüche mit passenden Gegenbeispielen geprüft werden. Dabei müssen zweifelhafte Freigaben, nur zitierte Aufträge und mehrdeutige Ziele weiterhin ohne Gerätewirkung bleiben.
