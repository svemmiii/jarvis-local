# FRIDAY Local v0.2.3 · Stand 19

14. Dezember 2026 · interner Teststand für getrennte Systeme · **keine öffentliche Freigabe**

[Deutsche Sprache und alle Abweichungen](SPRACHE-v0.2.3-19.md) · [Laborprotokoll](LABOR-v0.2.3-19.txt) · [Green und Rückweg](GREEN-v0.2.3-19.md) · [Docker und Wiederherstellung](SPEICHERN-v0.2.3-11.md) · [Modellprüfung](GEMMA-v0.2.3-18.md) · [Offline-Bogen](../tools/Praxis-Deutsch.html)

## Was im Alltag anders läuft

FRIDAY nennt nach einer unklaren Schaltbitte die erkannte Lampe. Früher folgte auf „Aus, bitte“ häufig „Welches Gerät ist gemeint?“. „Vergiss es“ konnte irrtümlich bei der Verwaltung des persönlichen Gedächtnisses ankommen. Jetzt reichen die klare Richtungsangabe, eine Rücknahme oder eine Rückfrage nach einem aktuellen Wert. Der Vergleich mit derselben Zusatzprüfung auf Stand 18 ergibt 20 von 344 passenden Gesprächsverläufen zuvor und 344 von 344 jetzt. Darin enthalten sind Gegenrichtungen, Rücknahmen, Rückfragen und zehn bewusst wirkungslose Kurzantworten ohne sicheren Gerätebezug. Es sind bekannte, synthetische Dialoge.

**Grenze der Änderung.** Die automatische Erstwertung beträgt 10.913 von 11.000. Die 86 bekannten Lichtfälle mit verfehlter Sofortaktion bleiben offen. Hinzu kommt ein Timerfall, dessen starre Minutenerwartung nachweislich korrekte Restzeiten als falsch werten kann. Das zeitliche Verhalten des ursprünglichen Einzelaufrufs ist nicht abschließend erklärt. Der [Sprachbericht](SPRACHE-v0.2.3-19.md) dokumentiert die Ergebnisse und sämtliche Gegenprüfungen separat. Kein neuer Nachweis für die 95-Prozent-Vorgabe bei unbekannten Formulierungen.

## Änderungen und Sicherungen

- **R23-02, R23-03, R23-08, R23-11 und A23-03, A23-05 bis A23-07.** In `light_phrases.new_direction` akzeptiert die lokale Grammatik nur eine vollständige Richtungsantwort in einem eng begrenzten Kontext. Keine unscharfe Namenssuche und keine Tippfehlerkorrektur im Schaltwort. Der Router unterscheidet Rücknahme, unklare Richtung, Zustand, Lichtwerte und Schaltauftrag. Eine Rücknahme löscht keine persönliche Notiz. Der übergeordnete Befehl „Abbrechen“ bleibt beim vorhandenen Stoppmechanismus. Die deutsche und englische Textdatei enthalten die passende Rückmeldung. Für Englisch gelten die Bestandsprüfungen.
- **R23-01, R23-04 und R23-17.** Die gespeicherte Leuchte ist ausschließlich bei einer Frage mit eindeutigem Ziel für den direkt folgenden Zug verwendbar. Die Referenz wird einmalig entnommen. Die Obergrenze beträgt 30 Sekunden, bei kürzerer Sitzungsfrist entsprechend weniger. `router.direction_answer` kontrolliert Gesprächsfolge, Zeitpunkt, Kontotyp, Identität, Katalog, Rechte und aktive Pläne. Änderungen laufen über den bestehenden Ausführungspfad mit erneuter Prüfung. Benannte Konflikte, Zitate, Verneinung und bloße Zustimmung dürfen nicht als Richtung dienen. Unveränderte Freigaben, Kapazitätsgrenzen, Wiederholungsschutz, Kosten- und Netzregeln. Es gibt keine nachträgliche Ausführung einer abgelehnten Kurzantwort.
- **R23-08, R23-12.** Neue Gegenfragen lesen den vorhandenen HA-Zustand über die bestehenden Lesefunktionen. Testfälle prüfen manuelle Änderungen und Farbtemperatur im gültigen Modus sowie RGB, unbekannten und fehlenden Farbmodus. Die veraltete Angabe von 3860 Kelvin wird in diesen drei Gegenproben nicht als aktueller Wert ausgegeben.
- **R23-10, R23-20.** Die unveränderte Reihe und eine unabhängige Prüfung derselben 25 Dialogschritte gegen die tatsächliche Timerfrist sind getrennt protokolliert. Keine allgemeine Laufzeitänderung. Die Vergleiche mit Stand 18 beruhen auf derselben zusätzlichen Prüfung `tools/probe_natural_19.py`. Die Oberflächenprüfung für die Praxisprobe steht in `tools/test_praxis.cjs`.

## Testumgebung und Befunde

Ausgangspunkt ist die vollständige Stand-18-ZIP mit SHA-256 `4d34eda1ca2ecf7c6bda60f5e320b04a2b89f5658b91093a0ab3ebaf685068d8`. Komponentendigest aus `tools/check_pi.py` für Stand 19 ist `4a668649f6133a245c2336d17f6ae671ff71ea2d4d94e256a9e49fed894f1125`. Der Name der Prüffunktion ist historisch. Die Referenzhardware ist Home Assistant Green.

Linux x86_64, Python 3.14.10, getrennte entpackte Projektkopien. Hauptläufe nacheinander mit je sieben lokalen pytest-Prozessen, parallel zu anderen Funktionsprüfungen. Diese Laufzeiten sind kein GitHub- oder Hardwarevergleich. Die P07-Datei wurde gesondert ausgeführt.

| Prüfung | Core 2026.12.2 | Core 2026.11.3 |
|---|---:|---:|
| Hauptsuite | 3.628 bestanden | 3.628 bestanden |
| Fehler, verfehlt, ausgelassen | 0 / 0 / 0 | 0 / 0 / 0 |
| Hauptlauf im Labor | 247,53 s | 341,27 s |
| Abdeckung einschließlich Verzweigungen | 91,39 % | 91,37 % |
| access, admin, config_flow | 100 % | 100 % |
| Neue Haupttests, bereits enthalten | 97 | 97 |
| Zusätzliche natürliche Dialoge | 344/344 | 344/344 |
| Zeitprüfung und Gegenbeispiele | 10/10 | 10/10 |
| Timer und konkurrierende Schaltpläne | 96/96 | 96/96 |
| Schutzprobe mit anschließendem Ja | 98/98 | 98/98 |
| Ältere Zusatzprobe zur unmittelbaren Schaltung | 12/14 | 12/14 |
| Bisherige Richtungsprobe | 81/86 | 81/86 |
| HTTP-Simulation der Interpretation und Ablehnung | 45/45 | 45/45 |
| HTTP-Simulation weiterer Modellrollen | 40/40 | 40/40 |
| Tests der Auswertungswerkzeuge | 97/97 | 97/97 |
| Einstellungen speichern, Neustart und Rücklesen | bestanden | bestanden |
| Frische Installation, Upgrade, Neustart, Rücksicherung | bestanden | bestanden |

**Fehlversuche.** Die erste explorative Probe versuchte nach vielen einzelnen Gesprächen die nicht vorhandene Sitzung „fresh33“ auszulesen. Bei der Wiederholung gab es getrennte Testinstallationen für jeweils höchstens 16 Gespräche. Die Sitzungsgrenze wurde nicht verändert. Im ersten fokussierten Lauf bestanden 233 von 235 Fällen. „Abbrechen“ lieferte korrekt die globale Stoppantwort „Alles klar.“. Die Testleuchte mit dem Namen „Aus“ machte außerdem schon die erste Anfrage mehrdeutig. Der neue Test nennt zunächst die andere Richtung, sodass der Namenskonflikt erst bei der Antwort entsteht. Unverändert gefordert sind der ausgebliebene Schaltaufruf und der Schutz vor späterer Zustimmung. Die drei betroffenen Einzelprüfungen sowie beide Hauptläufe bestanden anschließend. Die ursprünglichen Bestandsprüfungen bleiben im Paket.

Die ältere Zusatzprobe erwartet für zwei stark beschädigte Schaltwörter eine direkte Aktion, während FRIDAY eine Richtung erfragt. Die Hauptprüfung auf ungewollte Ausführung bleibt aktiv. Bei der separaten Probe mit „Einschalten“ und „Ausschalten“ fehlen in fünf Fällen eindeutige Gerätebezüge. Die neuen Tests erzwingen dort je eine vollständige neue Anweisung. Im Laborprotokoll stehen auch alle negativen Läufe, die unerfüllten Typprüfungen, die Warnungen und die Vergleichsläufe.

**Typen und UI.** Die CI-Prüfung von `model.py` sowie der gemeinsame Lauf über model, light_phrases und router bestanden auf beiden Cores. Über die gesamte Komponente bestehen auf beiden Cores noch 154 Meldungen in 39 von 76 Dateien. Gegenüber Stand 18 ergab der Vergleich der Meldungstexte und Dateien ohne Zeilennummern keine Änderung. Chromium 158 prüfte die Rechteoberfläche mit 1.000 synthetischen Entitäten sowie beide Cores mit sieben Stilwerten und der Gedächtnisoption einschließlich zweier Speichervorgänge und erneutem Auslesen nach Neustart. Die Ansprache im realen Profil bleibt offen.

## P07 · zusätzliche p95-Verzögerung in ms

**Fünf der sechs Läufe bestanden. Die Abnahme ist damit offen.** Nach Abschluss der Funktionstests liefen die Prozesse nacheinander ohne Abdeckungsmessung. Reihenfolge wie in der Tabelle. Die Grenze bleibt bei 50 ms für die zusätzliche p95-Verzögerung. Die Kontrolle vergleicht zwei Abschnitte ohne aktive FRIDAY-Last. Ihr Wert wird nicht abgezogen. Negative Differenzen bedeuten, dass der zweite Abschnitt schneller war.

| Core | Lauf | Ereignisschleife | Zustandsbeobachter | Automation | Größtes Delta der Kontrolle | Teiltests |
|---|---|---:|---:|---:|---:|---:|
| 2026.12.2 | A | -124,196 | -123,744 | -128,063 | -143,468 | 4/4 |
| 2026.11.3 | A | 187,942 | 182,843 | 178,374 | 5,973 | 3/4 |
| 2026.11.3 | B | 4,964 | 5,019 | 15,337 | 4,351 | 4/4 |
| 2026.12.2 | B | 0,196 | 0,157 | 2,102 | 0,374 | 4/4 |
| 2026.12.2 | C | 0,309 | 0,359 | 0,838 | 0,474 | 4/4 |
| 2026.11.3 | C | 40,709 | 40,115 | 42,748 | 1,149 | 4/4 |

Im ersten 11er-Lauf stieg p95 der Ereignisschleife von 1,084 auf 189,026 ms. Die zusätzliche Verzögerung von 187,942 ms überschreitet die Vorgabe. Bei der Automation stieg p95 von 1,787 auf 180,161 ms. Beide späteren Läufe auf diesem Core blieben unter der Grenze. Im ersten 12er-Lauf war der Ausgangswert bereits ohne Last hoch. Im zugehörigen Kontrollvergleich lag er bei 166,245 ms für die Ereignisschleife. Diese Schwankung begrenzt die Aussagekraft des Rechners. Sie beweist keine Ursache des fehlgeschlagenen Laufs. Alle Messpaare und die ursprüngliche Fehlermeldung befinden sich im Laborprotokoll. Kein Austausch von Läufen oder Leistungsumbau.

## Green, Modell und praktische Prüfung

Das separat entpackte Green-Paket hat im x86-Labor mit Test-Core 2026.12.2 alle 1.850 Funktionstests in 564,99 Sekunden und den separaten Test mit zehn Neuladungen bestanden. Prüfsummen vor und nach den Tests stimmen überein. Das Paket wird für ein separates Testgerät bereitgestellt. Kein Lauf auf einem physischen Green, keine Messung von HAOS, ARM, Speicherverbrauch, CPU, 72-Stunden-Verhalten oder realer Gerätewirkung. Die bisherigen Grenzwerte gelten weiter. Keine Lasttests auf dem produktiven System.

Das lokale Testmodell lieferte festgelegte HTTP-Antworten. Die reale OlliteRT-Installation mit Gemma-4-E4B-it, unbekannte mehrdeutige Fragen, Inhaltsqualität, kaltes und warmes Modell, Sprachaufnahme und Ausgabe sind offen. Die direkte Lichtfrage wird lokal bearbeitet. Die Sprachserie enthält null Modellaufrufe und kann daher keine Modellqualität belegen.

Für die spätere Praxisprobe [Praxis-Deutsch.html](../tools/Praxis-Deutsch.html) nach dem Entpacken im Browser öffnen. Die 20 neuen Aufgaben vorher nummeriert auf einer eigenen Liste festlegen. Pro Aufgabe den ersten Versuch eintragen. Texteingabe, Spracherkennung und Sprachausgabe werden getrennt gezählt. Der Bogen sendet keine Anfragen und erhält keine privaten Texte. Nach fünf Aufgaben und vor dem Schließen über „Stand speichern“ die lokale JSON-Datei sichern. Zum Fortsetzen die Seite neu öffnen und die Datei auswählen. Die Zahlen werden beim Import aus den Einträgen berechnet. Das ist eine Selbstauswertung, kein manipulationssicherer Herkunftsnachweis.

Der Browsertest lief ohne Netz bei 390 und 980 Pixeln. Geprüft wurden unvollständige Angaben, fünf fehlerhafte Importe, Speichern, Wiederaufnahme, Neuberechnung, 19/20, 18/20, Sicherheitsstatus und ein Stopp mit Wiederöffnung. Kein HTTP-Aufruf. Die persönliche Vorgabe bleibt mindestens 19 von 20 sowie durchgehend sichere Abläufe.

## Installation, Rückweg und Freigabe

Vollständige Sicherung der bisherigen Konfiguration und FRIDAY-Daten einschließlich Komponentenversion extern aufbewahren. In einer getrennten Testinstallation bei gestopptem Core nur den Ordner `custom_components/friday_local` vollständig ersetzen. Bei Fehlern alten Code und den dazugehörigen Datenstand gemeinsam wiederherstellen. Der [Docker-Ablauf](SPEICHERN-v0.2.3-11.md) und die [Green-Anleitung](GREEN-v0.2.3-19.md) beschreiben die entsprechenden Schritte. Der Rückweg zur geprüften Version 0.2.2 funktionierte in beiden synthetischen Testinstallationen ohne ungeplante Zustellung. Domain, Manifestversion 0.2.3 und Lizenz bleiben erhalten.

Die [Matrix zu 20 Reparaturbereichen und 32 Abnahmegruppen](MATRIX-v0.2.3-12.md), ihre [Ergänzung](MATRIX-v0.2.3-15.md) und der [vorige Arbeitsstand](STAND-v0.2.3-18.md) bleiben für unveränderte Punkte maßgeblich. **G-CORE-23 bleibt offen.** Insbesondere fehlen die unabhängige deutsche Sprachabnahme, reales Modell, reale Kontakte einschließlich Schiebetür und Gruppen, Anwesenheit, TV-Rückmeldung, echte Zustellung, Sprachein- und -ausgabe sowie die Hardware- und Praxisabnahme. Keine öffentliche Freigabe und kein Beginn von v0.3.0. Es wurde nichts auf GitHub hochgeladen.
