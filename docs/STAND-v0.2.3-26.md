# FRIDAY Local v0.2.3 · Arbeitsstand 26

15. Dezember 2026 · Interner Teststand. Kein Upload zu GitHub. Kein Test in einer bewohnten Installation.

[Sprachergebnisse und alle Eingaben](SPRACHE-v0.2.3-26.md) · [Einzelbelege](BELEGE-v0.2.3-26/README.md) · [Laborprotokoll](LABOR-v0.2.3-26.txt) · [Änderung nach dem Hauptlauf](NOTIZEN-v0.2.3-26.diff) · [Green und Wiederherstellung](GREEN-v0.2.3-26.md) · [Docker und Rückweg](SPEICHERN-v0.2.3-11.md) · [Gemma-Praxis](GEMMA-v0.2.3-18.md)

## Ergebnis und Grenzen

Die sechs offenen Schritte der zweiten Reihe aus Stand 25 sind behoben. Die neuen Gespräche zeigen eine deutlich geringere Trefferquote als die bekannten Texte. Die Ausführung eines eindeutigen eigenen Timerabbruchs, die Trennung von lokalen Folgefragen und allgemeinen Wissensfragen sowie die Schaltbitte mit eingeschobenem „mir“ bleiben vorrangig. Die deutsche Freigabe ist offen. Es gab keine allgemeine Leistungsoptimierung, Grenzwertänderung oder Erweiterung englischer Funktionen.

## Nachtrag zu Stand 25

Nach dem damaligen Berichtsschluss lagen beide Hauptläufe vollständig vor. HA 2026.11.3 bestand 4.061 Fälle in 437,16 Sekunden bei 91,55 % Abdeckung, HA 2026.12.2 ebenfalls 4.061 Fälle in 447,53 Sekunden bei 91,57 %. Zugang, Administration und Konfiguration erreichten je 100 %. Das entpackte Green-Labor bestand 2.283 Prüfungen und den separaten Reload auf dem Laborrechner. Die Komponentenprüfung vor und nach dem Test war erfolgreich. Diese Ergebnisse gelten ausschließlich für Stand 25.

## Vor der Notizkorrektur

Die erste Fassung in Stand 26 trägt den Komponentenfingerabdruck `ece00c96a5c6bd3985018cb3663a38ad231ae4a6534e85a4a43936b5f79a66b0`. Die Hauptläufe erfolgten auf zwei getrennten Kopien mit Python 3.14.11 unter Linux x86_64. Je vier pytest-Prozesse, aktive Zweigabdeckung und kein Neustart ausgefallener Prozesse. Der getrennte Latenztest wurde wie im Hauptworkflow nicht mit anderen Prüfungen vermischt. Es gab keine isolierte neue Leistungsmessung.

| Prüfung | HA 2026.11.3 | HA 2026.12.2 |
|---|---|---|
| Hauptlauf | 4.112 bestanden, 3.448 Warnungen, 541,98 s | 3.161 bestanden, ein Prozessausfall, 2.582 Warnungen, 426,61 s |
| Abdeckung bei mindestens 90 % | 91,57 % | 84 % im abgebrochenen Lauf, Ziel verfehlt |
| Zugang, Administration und Konfiguration bei 100 % | 100 % | kein vollständiger Nachweis |
| Vorprüfung auf x86 mit 2.334 Fällen | nicht durchgeführt | 2334 bestanden, Reload bestanden |
| Modellrollen und Interpreter, beide simuliert | 40/40 und 45/45 | 40/40 und 45/45 |

Der Prozess gw1 brach im HA-12-Lauf bei „Bitte noch ein Stückchen heller und dann aus“ in `test_v023_light_wording.py` ab. Mehrere Testreihen liefen parallel. Die konkrete Ursache des Abbruchs ist ungeklärt. Es liegt kein protokollierter fachlicher Assertion-Fehler dieses Falls vor. Die separate Wiederholung der vollständigen Datei auf der späteren Fassung bestand alle 79 Prüfungen. Der fehlgeschlagene Hauptlauf bleibt als solcher dokumentiert.

## Gelieferte Fassung

Nach dem ersten großen Teststart ergaben sich bei den neuen Gesprächen drei fehlgeleitete persönliche Fragen. Daher wurden `memory.py` und `router.py` nachträglich korrigiert und weitere 25 Fälle aufgenommen. Die beigefügte Diff-Datei zeigt genau die spätere Änderung im Integrationscode. Sie ist bereits enthalten und darf nicht erneut angewendet werden.

| Prüfung | HA 2026.11.3 | HA 2026.12.2 |
|---|---|---|
| Gezielte HA-Tests zu Zugriff, Gedächtnis, Dialogen und Licht | 303 bestanden | 303 bestanden |
| Drei lokale Gesprächsreihen | bestanden, bestanden, bestanden | bestanden, bestanden, bestanden |
| Technische Modellrollen mit 40 Fällen | bestanden | bestanden |
| Technische Interpreterprüfung mit 45 Fällen | bestanden | bestanden |
| Neu gepacktes Green-Labor auf x86 | nicht durchgeführt | bei Berichtsschluss offen |
| Vollständige Hauptsuite mit 4.137 erwarteten Fällen | ausstehend | ausstehend |

„Bestanden“ in der Zeile zu den lokalen Gesprächsreihen bestätigt ausschließlich die vollständige Aufzeichnung. Die fachlichen Quoten stehen im [Sprachbericht](SPRACHE-v0.2.3-26.md). Die Reihen sind in der Reihenfolge 100 bekannte Fragen, 50 aus Stand 25 und 50 aus Stand 26 aufgeführt. Das technische HTTP-Protokoll meldet weiterhin den fehlenden Auftrag Nr. 51 im ersten und Nr. 5 und 30 im dritten Satz. Die unveränderten Werkzeug- und Auswertungstests einschließlich eines neuen Prüfplanfalls bestanden mit 203 Fällen je Core. Ruff und die bisherige mypy-Prüfung für model.py bestanden. Die neue Green-App verlangt 2.359 erfolgreiche Prüfungen plus separaten Reload. Eine offene Prüfung zählt nicht als Erfolg.

## Ursachen, Prüfungen und Restrisiken

| Auftrag | Befund und Korrektur | Nachweis und Grenze |
|---|---|---|
| R23-01 bis R23-03, R23-07 | Die Reihenfolge Raum vor Gerät ließ den Artikel in die Zielsuche geraten. `light_phrases.room_order` und `router._room_lamp` verlangen eine eindeutige registrierte Raumangabe. `catalog.selection_ready` prüft ausstehende Änderungen. `restore_items` und `operate` behalten die Rechte- und Ausführungsprüfung. | `test_v023_room_dialog.py` mit Sperren, Namensgleichheit, Raumwechsel, Aliasen, unbekanntem Konto, neuer Leuchte und Rechtewechsel. Weitere umgangssprachliche Formen sind offen. |
| R23-02, R23-03, R23-06 | `live_questions._metric_room` prüft einzelne Vertauschungen oder Doppelbuchstaben für definierte Messwertfragen. Berechtigung und tatsächlicher Wert werden erneut geprüft. Bei geänderten Rechten bleibt in `context.Session` nur ein Hinweis für den nächsten Beitrag. | Die bekannte CO₂-Folgefrage liest 861 statt 743 ppm. Die neue verkürzte Messwertfrage bleibt offen. Keine unscharfe Geräteschaltung. |
| Persönliches Gedächtnis, R23-01 bis R23-03 und Schutz persönlicher Daten | Eine höfliche Bitte und Fragen mit „denn“ verfehlten den lokalen Speicherpfad. `memory.private_request` erfasst den Bezug vor dem Antwortmodell. Das Vorschauverfahren bewahrt den Originalwert. `Ja, mach das` gilt ausschließlich für eine aktuelle Notizvorschau. Löschungen brauchen einen exakten Schlüssel. | `test_v023_private_facts.py` prüft Verneinung, Zitat, Ablauf, Revision, Rechte und Namenskollisionen. Die Nachprüfung mit HTTP-Simulation zeigt keine Fehlleitung der drei untersuchten Notizfragen. |
| R23-18 bis R23-20 und A23-32 | Der neue Aufgabensatz wurde vor dem ersten Versuch getrennt fixiert. Vergleich der Antworten und Wirkungen mit und ohne simulierten Modellserver. | Keine unabhängige Sprachabnahme. Reales Gemma, Green, Geräte, freie Formulierungen, Last und die abschließende Gesamtprüfung fehlen. Die bisherige Zuordnung weiterer Anforderungen bleibt im Vorbericht erhalten. |

## Frühere Fehlversuche in diesem Arbeitsblock

Die erste Raumprüfung scheiterte am zu weit gelesenen Artikel. Danach wiesen neun von 43 Raumtests die Auswahl aufgrund eines ausstehenden Registry-Ereignisses ab. Ein Diagnoseversuch zeigte die eigene ausgeschlossene Conversation-Entität. Die Auswahl prüft jetzt bei kleinen Änderungsmengen, ob die Live-Einträge mit dem Index identisch sind. Die Nachläufe bestanden erst 43, dann 51 Fälle. In einem neuen Notiztest wurde die Textrevision irrtümlich wie eine Zahl erhöht. Die Testvoraussetzung verwendet jetzt eine andere Zeichenkette. Das Freigabekriterium ist gleich geblieben.

Ein lokales Startskript enthielt vor vier Aufzeichnungen einen Schreibfehler im Namen des SHA-256-Werkzeugs. Der Prüfplan wurde deshalb abgelehnt, bevor eine Eingabe an Assist ging. Die Aufzeichnungen wurden mit den passenden ursprünglichen Prüfsummen durchgeführt. Die Fehler und die anschließenden Auswertungen stehen im Protokoll. Kein Fehler wurde als erfolgreiche Messung gewertet.

## Paket und Wiederherstellung

- SHA-256 der Ausgangs-ZIP 25 `e5e77df8278f603df7d379ee547244e3c8c506ed56c7ee25034df8b439c0cef1`
- Fingerabdruck der ausgelieferten Integration `5b1b9cad75cdbaef3765d856659d9065ae5a9cd586cc349f3201dc1aea675241`
- SHA-256 des separaten Green-Pakets `7ef7a1755a3ed3fc77940510fe5174e0be27d40070e72574b2c18d4e18a18c89`

Die Quell-ZIP enthält das vollständige Projekt mit Workflows und Berichten. Für die spätere Installation nur den Integrationsordner verwenden. Zuerst eine getrennte Testinstallation sichern. Bei Problemen geplante Testaktionen prüfen, die Instanz stoppen und die zusammengehörige Sicherung von Konfiguration, Zustandsdaten und vorherigem Integrationsordner wiederherstellen. Der genaue Rückweg steht in den oben verlinkten Green- und Docker-Anleitungen. Keine Lasttests in der genutzten Wohnung.
