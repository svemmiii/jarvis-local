# FRIDAY Local v0.2.3 · Stand 18

14. Dezember 2026 · interner Teststand für eine getrennte Umgebung · **keine öffentliche Freigabe**

[Deutsche Dialoge und sämtliche 86 Erstabweichungen](SPRACHE-v0.2.3-18.md) · [Modellprüfung](GEMMA-v0.2.3-18.md) · [Green und Rückweg](GREEN-v0.2.3-18.md) · [Docker und Wiederherstellung](SPEICHERN-v0.2.3-11.md) · [Laborprotokoll](LABOR-v0.2.3-18.txt)

## Ergebnis im Alltag

Bei „Einschalten“ ohne Ziel wartet FRIDAY auf die Benennung eines Geräts. Wenn die nächste Äußerung eine eigenständige Frage zum Akkustand des eigenen Tablets ist, soll FRIDAY diese Frage beantworten und die offene Schaltanweisung verwerfen. Ein späteres „Ja“ darf den alten Auftrag nicht ausführen. Nach einer mehrdeutigen neuen Lichtanfrage zählt nur die neu ausdrücklich angegebene Richtung für eine eindeutig zugeordnete und weiterhin steuerbare Leuchte.

Bei „Wie ist der Akkustand meines Mobilgeräts?“ darf die nächste Antwort „Das Tablet“ den zuvor erfragten Akkustand vervollständigen. Bei einer allgemeinen Frage zu den eigenen Mobilgeräten nennt FRIDAY nach der Auswahl zuerst die verfügbaren Angaben. Auf einen früher erfragten persönlichen Wert greift es dabei nicht automatisch zurück. Eine ausdrücklich korrigierte Messgröße hat Vorrang. Eine ungültige Auswahl verlängert die laufende Frist nicht.

## Technische Änderungen

- **R23-02, R23-03, R23-06 und R23-08.** Der Entwurf aus Stand 17 ist jetzt in überarbeiteter Form aktiv. Der alte Patch in den historischen Berichten darf nicht erneut angewendet werden. In `router.py` unterscheiden `replaceable_question` und `changed_question` offene, noch ziellose Ein/Aus-Anfragen und Lese-Rückfragen von anderen Dialogzuständen. Die Behandlung eines Themenwechsels darf selbst nur lesen oder nachfragen. Rückfragen zu einer benannten Testleuchte behalten keine mutmaßliche Richtung. Eine fortgesetzte historische Messung bleibt beim ausdrücklich genannten Datum.
- **R23-01, R23-03 und R23-06.** `interpreter.py` verwendet den lokalen Auftrag mit typisierter Messgröße und derselben Frist. Die Zielauswahl bleibt bei den vorhandenen Prüfungen in `people.py`. Kontrolliert werden unter anderem Rechteentzug, andere Unterhaltung, schon vor der Rückfrage eingegangene Antwort, Abbruch, Zitat, Verneinung und fremder Besitz. Kein neues Berechtigungsmodell. Keine Geräte, Messwerte oder Namen für die Testwohnung im Laufzeitcode.
- **R23-12 und R23-13.** Bei historischen Folgefragen wird die alte Quelle nur bei vorhandenem Bezug verwendet. Der Aggregationstyp muss feststehen. Fehlende Ergebnisse dürfen keine Zahlen vortäuschen. Die Rückfrage nach einem Ort darf nicht auf ein leeres Element des vorherigen Gesprächs zugreifen.
- **R23-17 und R23-20.** Die Testwerkzeuge überprüfen die Zahl der Modellaufrufe und die Rollen für eine zweite Aufgabenreihe. Zu jeder Wissens- oder Geschichtenfortsetzung im echten Modellmodus bleiben beide Antworten ausschließlich lokal zur Bewertung verfügbar. Die Aufgaben selbst wurden beibehalten.
- **R23-18.** Das Green-Testprogramm gibt das temporäre Testverzeichnis eines erfolgreich beendeten Falls sofort frei. Das verhindert, dass sich die kopierten Testinstallationen über den gesamten Lauf ansammeln. Im ersten Versuch zu Stand 17 war das Laborlaufwerk vollgelaufen. Bei der parallelen Wiederholung war außerdem die Einstellung zum Abschalten des pytest-Caches überschrieben worden. Der serielle Lauf dieses Stands behält die vorgesehene Einstellung bei und prüft das Paket vor und nach dem Test. Keine Änderung der Integration zur pauschalen Beschleunigung.

## Prüfstand

Ausgangspunkt ist die vollständige ZIP aus Stand 17 mit SHA-256 `9a2f005e1114ad92232979adffeaae3a527434070cfdb23fe4327f3941107dbd`. Beide entpackten Kopien liefen in eigenen Testumgebungen auf Linux x86_64 mit Python 3.14.10. Die Hauptläufe erfolgten nacheinander mit jeweils sieben lokalen pytest-Prozessen, einzelnen parallel laufenden funktionalen Zusatzproben und denselben Abdeckungsanforderungen wie im Workflow. Der Workflow selbst blieb unverändert. Die Zeitwerte der Hauptläufe sind keine Hochrechnung für GitHub oder Green.

| Test auf der ausgelieferten Integration | Core 2026.12.2 | Core 2026.11.3 |
|---|---:|---:|
| Hauptsuite ohne gesonderte P07-Datei | 3.531 bestanden | 3.531 bestanden |
| Ausgelassen, Fehler, fehlgeschlagen | 0 / 0 / 0 | 0 / 0 / 0 |
| Dauer der Hauptsuite im Labor | 234,25 s | 284,17 s |
| Abdeckung inklusive Verzweigungen | 91,41 % | 91,39 % |
| access, admin, config_flow | 100 % | 100 % |
| Neue Haupttests, bereits in 3.531 enthalten | 90 | 90 |
| Themenwechsel, geprüfte Schritte | 540/540 | 540/540 |
| Timer und konkurrierende Schaltaufträge | 96/96 | 96/96 |
| Schutzprobe mit nachfolgendem Ja | 98/98 | 98/98 |
| Ältere Zusatzprobe, direkte Schaltung | 12/14 | 12/14 |
| Ursprünglich schwierige Fälle mit neuer Richtungsangabe | 81/86 | 81/86 |
| HTTP-Simulation, Interpretation und Ablehnung | 45/45 | 45/45 |
| HTTP-Simulation, zusätzliche Modellrollen | 40/40 | 40/40 |
| Speichern und Rücklesen im Browser nach Neustart | bestanden | bestanden |
| Neuinstallation, Upgrade und Rücksicherung auf 0.2.2 | bestanden | bestanden |

Die 90 neuen Tests bestehen aus 20 längeren Gesprächen, 16 Fällen mit konkurrierenden Richtungen und 54 Prüfungen mit offenen Rückfragen. Bei der ersten Entwicklungsprobe scheiterten 41 von 48 Fällen. Nach der Korrektur bestanden 48, anschließend auch die sechs zusätzlichen Fristprüfungen. Warnungen sind im Laborprotokoll enthalten. Keine Testschwelle wurde herabgesetzt. Zwei bestehende Prüfungen wurden aus dem Bereich der Zusatzwerkzeuge in die Hauptsuite aufgenommen. Die bisherigen Aufrufpfade bleiben nutzbar.

Die tatsächlichen Browserläufe mit Chromium 158 prüften unter anderem getrennte Entwürfe, Vorschau, zwei Speichervorgänge und nach einem Neustart das erneute Auslesen von sieben Stilwerten und der Gedächtnisoption bei 390 und 980 Pixeln. Ein eigener Browserlauf verwendete 1.000 synthetische Entitäten. Die Prüfung zur Ansprache im persönlichen Haushalt bleibt beim Praxistest.

## Typprüfung und Entwicklungswerkzeuge

Die in der CI vorgeschriebene Prüfung von `model.py` besteht auf beiden Cores. Auch der gemeinsame Lauf über model, router, interpreter, people und retrospect ist fehlerfrei. Der ergänzende Lauf über alle 76 Komponentenmodule meldet auf beiden Versionen noch **154 Typfehler in 39 Dateien**. Stand 16 hatte 163 Meldungen und Stand 17 hatte 165. Ein Vergleich der Meldungen nach Datei und Meldungstext ohne Zeilennummern ergab keine neuen Befunde gegenüber beiden Ständen. Elf aus Stand 17 wurden behoben, davon sechs in retrospect, drei im Router und je eine in people und interpreter. Die übrigen Meldungen sind noch nicht vollständig fachlich bewertet. Eine erfolgreiche CI-Prüfung einzelner Dateien ist kein fehlerfreier Gesamtbefund.

Die 97 Tests der Auswertungswerkzeuge bestehen einschließlich der Fälle für gemischte Versionen, doppelte Kennungen, fehlende Nachweise und unzulässige Modellaufrufe. Das erste gemeinsame Auslesen der Aufgabengruppe M01 bis M40 misslang wegen der fehlerhaften Präfixbehandlung. Auch die 24 anfangs fehlgeschlagenen Werkzeugtests bleiben dokumentiert. Die Einzelheiten einschließlich der Nachprüfung stehen im [Modellbericht](GEMMA-v0.2.3-18.md).

## Zusätzliche HA-Verzögerung

Drei Messungen pro Core in getrennten Prozessen nach Ende der funktionalen Prüfungen, einschließlich der Green-Vorprüfung. Keine parallelen Testreihen, keine Abdeckungsmessung oder zusätzliche Diagnoseinstrumentierung. Die Reihenfolge wechselte zwischen den Core-Versionen. Die bisherige Grenze liegt bei 50 ms für die zusätzliche p95-Verzögerung. Werte in Millisekunden. Ein negativer Wert bedeutet, dass der zweite Abschnitt in dieser Messung schneller war. Der Kontrolllauf vergleicht zwei Referenzabschnitte ohne aktive FRIDAY-Last. Er wird nicht von der Messung abgezogen.

| Core | Lauf | Ereignisschleife | Zustandsbeobachter | Automation | Größtes Delta der Kontrolle | Gesamttests |
|---|---|---:|---:|---:|---:|---|
| 2026.12.2 | A | 0,164 | 0,012 | -0,610 | 0,163 | 4/4 |
| 2026.11.3 | A | 4,466 | 4,842 | 18,136 | 0,562 | 4/4 |
| 2026.11.3 | B | 1,769 | 1,615 | 3,141 | 0,161 | 4/4 |
| 2026.12.2 | B | 2,385 | 1,755 | 0,026 | 1,051 | 4/4 |
| 2026.12.2 | C | 1,982 | 1,114 | 2,511 | 1,409 | 4/4 |
| 2026.11.3 | C | 29,812 | 22,017 | 36,218 | 25,306 | 4/4 |

Das größte gemessene Delta mit FRIDAY lag bei **36,218 ms**. Alle sechs vollständigen Durchläufe bestanden. Jedes Ergebnis enthält auch den Kontrollversuch und die Prüfungen mit großen Beständen. Die Messdaten einschließlich der p95-Ausgangswerte stehen unter perf12a bis perf11c im Laborprotokoll. Die vorherigen Überschreitungen in [Stand 17](STAND-v0.2.3-17.md) bleiben dokumentiert. Die Messungen auf diesem Rechner belegen keine dauerhafte Einhaltung im Haushalt oder auf dem Green. Eine Ursache der früheren Schwankungen ist daraus nicht ableitbar.

## Paket und Wiederherstellung

Der serielle Vorlauf aus der Green-ZIP auf dem Testrechner mit Core 2026.12.2 bestand mit 1.753 von 1.753 Prüfungen und einem separaten Neuladetest. Die Integritätsprüfung vor und nach dem Durchlauf bestand. Die XML-Auswertung bestätigte für beide Cores exakt die gleichen 3.531 unterschiedlichen Testkennungen. Alle 1.753 Kennungen der Green-Vorprüfung und der Neuladetest sind darin enthalten. Die App verwendet weiterhin die eigene isolierte Testumgebung. Es wurde kein ARM64- oder HAOS-Hardwaretest durchgeführt.

| Gegenstand | SHA-256 |
|---|---|
| Integration | `fc2f7ec24ad4605fc3ca2abcd61aa55f04f57fe507776a7c82daabb99c6afdb2` |
| Quellpaket für die Haupttests | `d4c7c68c7da03f6d5e2abea471f1cd8c69f5f393309df94dd448bc8c98be76ba` |
| Paket mit abschließenden Prüfwerkzeugen für Upgrade und Rücksicherung | `96aad9f6ff145ea1e489304cfad9b47bbf279aa613149ed5360ca4b6b24fdd42` |
| Green-Testpaket | `5a676cc6c584be14e4460f72b79e2ba208f55e9a7a88d93f9f8fa26d9f95142d` |

Das erste Green-Archiv wurde nach der Korrektur der temporären Ablage vor dem Vorlauf neu gebaut. Für die Ergebniszuordnung ist die obige Green-Prüfsumme maßgeblich. Seit dem Start der Haupttests blieben Integrationscode, Tests und Workflow unverändert. Die Programme in tools wurden zur Auswertung und Speicherverwaltung der Laborprüfung ergänzt. Die endgültige ZIP ergänzt gegenüber dem Upgrade-Versuch nur Berichte, README und Änderungsübersicht.

Für die Praxis zuerst eine vollständige externe Sicherung von Konfiguration und FRIDAY-Daten einschließlich der bisherigen Version erstellen. Ausschließlich in einer getrennten Testinstallation bei gestopptem Core den Ordner `custom_components/friday_local` vollständig ersetzen. Beim Rückweg Integration und zusammengehörigen Datenstand gemeinsam wiederherstellen. Keine Lastversuche auf der produktiven Wohnung. Der [Docker-Ablauf](SPEICHERN-v0.2.3-11.md) bleibt für die vorhandene Docker-Installation gültig. Für die Hardwareabnahme gilt das [Test-Green](GREEN-v0.2.3-18.md).

## Nachweise und Grenzen

Die [Matrix zu den 20 Reparaturbereichen und 32 Abnahmegruppen](MATRIX-v0.2.3-12.md) und die [Ergänzung](MATRIX-v0.2.3-15.md) bleiben mit den neueren Ergebnissen der Stände 16 bis 18 gültig. Die damals offenen Abbruchfälle bestehen inzwischen in der dokumentierten Testkonstellation. Die verbliebenen Erstabweichungen, Vorbehalte zu Datenquellen und die Qualität unbekannter Sprache bleiben offen. Die englische Basis wurde über die bisherigen Tests mitgeprüft.

**G-CORE-23 bleibt offen.** Ausstehend sind insbesondere der unabhängig vorbereitete deutsche Prüfkorpus, echte Gemma-Interpretationen und Inhaltsprüfung, das physische Green samt Last- und Langzeitprofilen, reale Kontakte und Berechtigungen, Anwesenheit, Fernseher, Zustellung, Sprachein- und -ausgabe und die spätere Praxisprobe. GitHub-Laufzeit und öffentliche Prüfungen sind lokal nicht nachgewiesen. Es wurde nichts veröffentlicht. Eine neue Entwicklungsstufe wird erst nach gemeinsamer Auswertung freigegeben.
