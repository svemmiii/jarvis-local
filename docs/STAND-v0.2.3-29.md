# FRIDAY Local v0.2.3 · Arbeitsstand 29

15. Dezember 2026 · Interne Praxisversion · Keine öffentliche Freigabe

[Erste Schritte und Rückweg](PRAXIS-v0.2.3-29.md) · [Deutsch und Modellwege](SPRACHE-v0.2.3-29.md) · [Anforderungsmatrix](MATRIX-v0.2.3-29.md) · [Belege](BELEGE-v0.2.3-29/README.md) · [Protokolle](LABOR-v0.2.3-29.txt) · [Änderungen zu 28](AENDERUNGEN-v0.2.3-29.diff) · [Separates Green-Labor](GREEN-v0.2.3-29.md)

## Einschätzung für die praktische Prüfung

Die Integration ist für eine kontrollierte Erprobung in einer getrennten Testinstallation vorbereitet. Offene Schaltwünsche, die begrenzte Aussagekraft der Sprachproben und die Messwerte unten bleiben Teil der Bewertung. Zur öffentlichen Freigabe fehlen unabhängige Sprache, reales Gemma-4-E4B-it mit OlliteRT, echte Geräte, private Zustellung und die Messungen auf einem physischen Home Assistant Green. Keine Veröffentlichung, kein Eingriff in die Wohnung, kein Start von v0.3.0.

## Änderungen und Gegenproben

- Bei der Bitte um eine einzelne Lichtschaltung mit einleitender Wendung prüft die Spracherkennung den Originaltext, Anrede oder Begünstigten, die unmittelbar formulierte Richtung und einen einzigen wörtlichen Namen. Zustandsfragen und mehrere Aufträge bleiben getrennt. Bei einem Schalter ist der freigegebene Zweck Beleuchtung erforderlich.
- Eine Richtungsfrage kann sich nun auf den geprüften Lichtschalter beziehen. Bei späterer Zustimmung allein bleibt die Schaltung aus. Die nächste neue Richtung wird nur im gültigen Gespräch und nach erneuter Prüfung berücksichtigt.
- Der Test vor der Änderung scheiterte in 20 von zunächst 46 neuen Fällen. Ein erster Durchlauf mit der Korrektur bestand 370 Prüfungen. Weitere Tests änderten gezielt im Wartezustand vor dem Dienstaufruf den Zweck, fügten einen zweiten passenden Namen hinzu oder erklärten das Gespräch für ungültig. In der ersten Serie lösten drei dieser sechs Tests trotz Änderung einen Aufruf aus. In der erweiterten Serie betraf das sechs von 22 Fällen, darunter auch die bestehende Form „Leselicht an, bitte“. Die zweite Serie enthält die erste.
- Die zentrale Prüfung in router.py wird jetzt im Pfad für diese Einzelaufträge auch im reservierten Geräteplatz direkt vor dem Dienstaufruf aufgerufen. Alle 487 gezielten Prüfungen bestanden danach. Die 68 neuen Fälle sind in der Hauptsuite enthalten. Die früheren Fehlversuche sind unter pre12, racebefore12 und raceall12 im Protokoll erhalten.

## Prüfumfang der ausgelieferten Fassung

Linux x86_64 mit Python 3.14.11. Beide HA-Versionen liefen auf separaten, gegen die Auslieferung abgeglichenen Kopien mit je vier Testprozessen und Zweigabdeckung. Die Reaktionsprüfung wurde wie im Workflow getrennt ausgeführt. Die Testdauer bei parallelen Laborläufen eignet sich nicht für einen Vergleich mit GitHub oder Green.

| Test | HA 2026.11.3 | HA 2026.12.2 |
|---|---:|---:|
| Hauptsuite | 4.386 bestanden | 4.386 bestanden |
| Dauer der Hauptsuite | 573,02 s | 583,14 s |
| Zweig- und Zeilenabdeckung zusammen | 91,58% | 91,57% |
| Zugang, Administration und Konfiguration | 100 % | 100 % |
| Warnungen im Hauptlauf | 3.722 | 3.722 |
| Testwerkzeuge | 203/203 | 203/203 |
| Modellrollen und Interpreter, HTTP-Simulation | 40/40 und 45/45 | 40/40 und 45/45 |
| Frühere Dialogschritte | 199/200 | 199/200 |
| Generierte Aufgaben A | 2.741/2.750 | 2.741/2.750 |
| Generierte Aufgaben B | 2.736/2.750 | 2.736/2.750 |
| Generierte Aufgaben C | 2.741/2.750 | 2.741/2.750 |
| Auswahl und Themenwechsel | 64/64 | 64/64 |

Ruff und die Typprüfung für model.py bestanden auf beiden Versionen. Die UI-Prüfung mit Chromium, simuliertem HA-Transport und 1.000 Entitäten umfasste Speichern, getrennte Entwürfe, Vorschau, Konflikte, Freigaben, Deutsch, Englisch und mobile Darstellung. Die übrigen Prüfungen werden nicht zur Hauptsuite addiert. Warnungen sind im Protokoll enthalten. Dazu gehören wiederkehrende Hinweise von aiohttp zu Anwendungsschlüsseln und Meldungen zu veralteten Schnittstellen.

Die Sprachpläne A, B und C melden jeweils 9, 11 und 7 fehlgeschlagene pytest-Gruppen unter 125. Diese Gruppen enthalten 9, 14 und 9 einzeln verfehlte Aufgaben. Nr. 51 der älteren Dialogreihe verfehlt die gewünschte Schaltung und der zugehörige technische Vergleich bleibt rot. Die Auswertung des historischen Folgetests meldet 32 Fehler in 71 Abläufen. Der separate Abgleich der tatsächlichen Aufrufe bestätigt für diese 32 Abläufe die einmalige Erfüllung bereits im ersten Schritt. Details und Berichtigung zur Modellzuordnung in [Sprache](SPRACHE-v0.2.3-29.md).

## Getrennte Reaktionsprüfung

Nach Abschluss der parallelen Testprozesse wurden die HA-Versionen nacheinander geprüft. Die Werte zeigen jeweils die p95-Differenz zur Referenz in Millisekunden. Jeder Einzelwert muss höchstens 50 ms betragen. Die Diagnose ergänzt eine Referenz gegen eine zweite Referenz ohne aktive Integration. Eine Wiederholung in umgekehrter Versionsreihenfolge bleibt eine eigene Messung.

| Lauf | HA Core | Taktgeber | Zustandsereignis | Automation | Ergebnis |
|---|---|---:|---:|---:|---|
| Erstlauf | 2026.11.3 | -0,026 | -0,013 | 0,078 | bestanden |
| Erstlauf | 2026.12.2 | 1,933 | 1,884 | 4,607 | bestanden |
| Diagnose | 2026.11.3 | 0,261 | 0,101 | 0,291 | bestanden |
| Referenz gegen Referenz | 2026.11.3 | 0,012 | 0,049 | -0,080 | bestanden |
| Diagnose | 2026.12.2 | 45,601 | 35,605 | 35,069 | bestanden |
| Referenz gegen Referenz | 2026.12.2 | -7,627 | -7,632 | -12,494 | bestanden |
| Gegenreihenfolge | 2026.12.2 | 0,648 | 0,446 | 0,853 | bestanden |
| Gegenreihenfolge | 2026.11.3 | 125,731 | 125,754 | 115,881 | **verfehlt** |

**1 von 6 gemessenen Vergleichen mit aktiver Integration über 50 ms.** Größter zusätzlicher p95-Wert mit aktiver Integration in dieser Runde 125,754 ms. [Alle Einzelmessungen](BELEGE-v0.2.3-29/latenz.json). Die Grenzwertüberschreitung von 216,842 ms beim Erstlauf auf HA 2026.11.3 in [Stand 28](STAND-v0.2.3-28.md) bleibt dokumentiert. Die Ursache des damaligen Ausschlags lässt sich aus einem anderen Lauf nicht ableiten. Kein allgemeiner Leistungsumbau und keine Anhebung der Grenzwerte.

Die Prüfung im x86-Labor ersetzt die Last- und Ressourcenabnahme auf Green nicht. Für lokale Verarbeitung gelten weiterhin unter 250 ms p95, für bestätigte Schaltungen höchstens 3.000 ms p95. Für warme einfache Modellantworten gelten 5 s p50 und 10 s p95, für komplexe 15 s p95. Zusätzlicher RAM unter 30/60/100 MB bei Leerlauf, regulärer Last und Spitze, zusätzliche Leerlauf-CPU unter 0,5 % eines Kerns, zusätzlicher HA-Start im Median unter 1 s, persistente eigene Daten unter 50 MB. Die übrigen Anforderungen zu Sicherheit, Leerlauf, Ereignissen und Lebenszyklus bleiben verbindlich.

## Pakete und Rückweg

Die ausgepackte Green-App bestand 2.608 Vorprüfungen und einen separaten Reload auf dem x86-Testsystem mit HA 2026.12.2. Der Komponentenfingerabdruck wurde vor und nach diesen Tests geprüft. Auch die alternative Verpackung für Test-Core 2026.11.3 wurde erstellt und geprüft. Ausgeliefert wird die Variante 2026.12.2. Kein ARM-Build, keine Messung auf einem physischen Green, kein 72-Stunden-Lauf.

- Größe des Integrationsordners ohne Python-Zwischenspeicher 2.021.551 Byte, Grenzwert 15 MB. Die größere Quell-ZIP enthält auch historische Berichte, Workflows und Testmaterial.
- SHA-256 der Basis-ZIP 28 `d6041d691d6df663af0cf984f243995bd748719462b19cb93840a1691fc92a56`
- Inhaltsfingerabdruck der Integration 29 `a110ba17043d8aa167cfc75610d905e1b583c773263076934b42b128757cfb6f`
- SHA-256 des Green-Labors 29 `37998bb87a9a5a7e2550cad9ae151dd93537a9a9d4ad50eb4351cbcc515488cc`

Das Projekt enthält die Quellfassung einschließlich der bisherigen Berichte. Vor Änderungen die getrennte Installation vollständig sichern. Bei Problemen Testaufträge kontrollieren und den zusammengehörigen alten Stand von Daten, Konfiguration und Code wiederherstellen. [Anleitung für HA Container](PRAXIS-v0.2.3-29.md) und [Green](GREEN-v0.2.3-29.md). Keine Lasttests auf genutzter Hardware. Die lokalen Prüfungen belegen keinen neuen GitHub-Lauf.
