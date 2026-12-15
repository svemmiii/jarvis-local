# FRIDAY Local v0.2.3 · Arbeitsstand 08

14. Dezember 2026 · Interne Testversion · [Sprachbeispiele](SPRACHE-v0.2.3-08.md) · [Prüfprotokolle](LABOR-v0.2.3-08.txt) · [Abnahmematrix](MATRIX-v0.2.3-08.md) · [Green und Rücksicherung](GREEN-v0.2.3-08.md)

Die Ausgangsdatei von Stand 07 hat den SHA-256-Wert `a0fc93a1c11c641fb7d979def59e622d91025cc732f891517791a78cc08d4bf1`. Die Komponente von Stand 08 hat nach `tools/check_pi.py` den Fingerabdruck `73c715ef1a6661d9517aeaa648b418a22487d4430ade775c92d00978dc83d7ef` und belegt entpackt 1.867.457 Byte. Die Dateigröße erlaubt keinen Rückschluss auf den RAM-Bedarf. Die Integrationsversion bleibt 0.2.3. Keine geänderten Geschwindigkeits-, Sicherheits- oder Speichergrenzen. Kein Eingriff in den GitHub-Workflow.

## Deutsche Sprache und Kontext

Zustandsfragen mit eingebettetem „ob“, Partikeln, Kurzformen und gebeugten Schaltverben werden nach ihrer Funktion im Satz ausgewertet. Das Original bleibt für Prüfungen erhalten. Neue Kurzformen einer Anweisung benötigen grammatische Hinweise auf eine Bitte oder einen eindeutigen Rückbezug. Die Wendung „wieder aus damit“ kann auf eine einzelne vorausgegangene Schaltung verweisen. Die Abfrage der Restzeit geht bei gültigem Timerbezug an die bestehende Auftragsverwaltung. Es werden keine neuen Aufträge aus der erfragten Zeit erzeugt.

Die vollständigen Prüfungen umfassen 67 neue deutsche Fälle und 62 weitere Prüfungen von Modellvorschlägen und Bestätigungen. Zusätzlich wurden 48 Aufgaben in acht Testwohnungen vor und nach einer gezielten Korrektur mit demselben Skript ausgeführt. Sechs Fehler aus der ersten Ausführung wurden reproduziert. Alle sechs ließen die Geräte unverändert. Die Einzelantworten, auch die Fehlversuche, stehen im Sprachbericht und im Protokoll.

## Helligkeitswünsche mit lokalem Interpreter

Wenn die gewöhnliche lokale Auflösung scheitert, kann FRIDAY bei einer eindeutig benannten dimmbaren Lampe und einer absoluten Helligkeit von 1 bis 100 Prozent den eingerichteten lokalen Interpreter befragen. Das betrifft eng begrenzte deutsche Wünsche mit einer einzigen ausdrücklich genannten Zahl. Angaben wie „um zehn Prozent dunkler“, unklare Mengen, Grenzen oder weitere Aufträge sind dafür keine gültige Grundlage. Die gewöhnlichen direkten Gerätepfade einschließlich ihrer Zahlenprüfungen bleiben erhalten.

1. Der lokale Code prüft die Originalangabe, das benannte Ziel, die Freigabe und die aktuelle Fähigkeit. Der Interpreter erhält den für diesen Zweck geprüften Wortlaut, die Referenz `e1`, die Parameterreferenz `p1` und die zulässigen Antworten für den einzelnen Vorgang.
2. Er kann die Bedeutung „Helligkeit einstellen“ vorschlagen oder um Klärung bitten. Selbst gewählte Werte, fremde Referenzen, abweichende Einheiten, unbekannte Felder und zusätzliche Aktionen sind ungültig. Der Prozentwert kommt ausschließlich aus der Originalanfrage.
3. Der Vorschlag wird als Rückfrage mit Lampe, Raum soweit vorhanden und konkretem Prozentwert ausgegeben. Ein neues, eindeutiges Ja im richtigen Gespräch ist erforderlich. Die Bestätigung gilt höchstens 30 Sekunden und höchstens für die konfigurierte Kontextdauer.
4. Rechte, Katalog, Metadaten, Zuordnung und tatsächliche Fähigkeit werden vor der Schaltung erneut geprüft. Bei Widerruf, Ablauf, abweichender Auswahl oder unklarer Zustimmung bleibt die Schaltung aus. Die normale Ausführung wertet die Zustandsrückmeldung aus. Eine bestätigte Aktion wird nicht durch einen zweiten Modellaufruf entschieden.

Bei aktivierter Diagnose werden die Kandidatenzahl, die Herkunft des Bezugs, die Art der Parameterprüfung und die Zuordnung nach Bestätigung als begrenzte Kennzeichen erfasst. Der neue Test prüft den Vorgang auf fehlende Namen, Originaltexte, Profil-ID und Entitäts-ID im Trace. Bei den Helligkeitsversuchen ist die Modellantwort simuliert. Die Testversion verspricht keine bestimmte natürliche Interpretation durch das reale Gemma-Modell.

## Prüfungen im Labor

Alle Ausführungen fanden unter Linux x86-64 mit Python 3.14.10 in getrennten Testwohnungen statt. Die Funktionstests liefen teilweise gleichzeitig. Die Zeilen überlappen sich und dürfen nicht addiert werden.

| Prüfung | Beobachtung |
|---|---|
| Erste lokale Sprachreihe | 35 von 67, anschließend 66 von 67. Nach der Korrektur alle 67 sowie 200 Bestandsfälle bestanden. |
| Helligkeit und Interpreter | Im ersten Satz 31 von 55 fehlgeschlagen. Danach 116 von 117 einschließlich Bestand. Nach Korrektur der Zielauflösung und sieben zusätzlichen Prüfungen 62 von 62. |
| Zusätzliche Sprachprobe | Zunächst 42 von 48 Aufgaben bestanden, drei von acht Testwohnungen vollständig grün. Dieselben 48 Aufgaben nach der letzten Korrektur auf beiden Core-Versionen vollständig bestanden. |
| Core 2026.11.3 | Zuerst 615 ausgewählte Tests in 133,44 Sekunden bestanden. Nach den sechs Korrekturen 146 betroffene Tests in 46,02 Sekunden sowie die separate Sprachprobe bestanden. Ein vollständiger zweiter HA-Hauptlauf bleibt offen. |
| Green-App mit Core 2026.12.2 | Vor und nach den sechs Korrekturen jeweils 636 von 636 Vorprüfungen bestanden. Endfassung in 183,70 Sekunden, separater Neuladetest in 2,25 Sekunden. Beide Male Identitätsprüfung vor und nach dem Test bestanden. |
| Neuinstallation, Update, Neustart, Rücksicherung | In beiden Fassungen unter 2026.12.2 bestanden. Echte getrennte HA-Prozesse mit künstlichen Daten. Ursprüngliche Vorliebe erhalten, gelöschter Eintrag nach Neustart weiterhin weg. Fehlende Lampe blockiert. Null unerwartete Sendungen. |
| Statische Prüfung | Ruff, Mypy für model.py und lokale Gitleaks-Verzeichnisprüfung bestanden. Keine Prüfung der GitHub-Historie in diesem Lauf. |

Der ältere Core-Test nutzt die isolierte Umgebung aus Stand 07. Beim Aufbau wurde für `av==19.0.0` eine Rückzugswarnung wegen eines Audiodekodierungsfehlers ausgegeben. Es wurde kein Audio verarbeitet. Die Umgebung ist nicht Bestandteil der ZIP.

## Grenzen

Die 95 % deutsche Sprachqualität bleiben ein Ziel. Die oben beschriebenen Dialoge sind nach der Entwicklung bekannte Regressionen. Es fehlen insbesondere eine unabhängige deutsche Testreihe, Gemma-4-E4B-it mit echtem OlliteRT, unbekannte Formulierungen aus der Praxis, Spracheingabe und -ausgabe, echte Geräte und Zustellungen. Keine Hardwareabnahme, kein neuer 2.600-Anfragen-Spitzenlastversuch und keine 72-Stunden-Messung in diesem Arbeitsblock. Das physische Green mit HAOS bleibt das Referenzgerät. Keine Veröffentlichung und keine Freigabe für v0.3.0.

## Hauptlauf auf beiden Fassungen

Die zuerst gepackte Fassung bestand unter Core 2026.12.2 mit drei Prozessen alle 2.414 Haupttests in 334,05 Sekunden bei 1.771 Warnungen. Die Abdeckung mit Zweigen betrug 91,26 %. Die drei separat geprüften Module access.py, admin.py und config_flow.py erreichten jeweils 100 %. Zur Endfassung kamen ausschließlich die letzte Korrektur in spoken.py, ihr neuer Komponentenfingerabdruck und die optionale zusätzliche Sprachprobe hinzu. Die Dokumentation entstand anschließend. Die zweite Hauptprüfung verwendete fünf Prozesse und löschte temporäre Testverzeichnisse erfolgreicher Fälle, um Platz zu sparen. Der GitHub-Workflow behält zwei Prozesse. Die Laufzeiten der unterschiedlichen Laborprüfungen sind kein Maß für die Geschwindigkeit auf GitHub.

Die endgültige Fassung bestand alle 2414 Haupttests in 309,89 Sekunden mit 1779 Warnungen. Abdeckung einschließlich Zweigen 91,24 % bei mindestens 90 %. Die drei gesonderten Modulprüfungen lagen erneut bei jeweils 100 %.

## Getrennte Reaktionsmessungen

Nach Ende der anderen Testprozesse wurden die HA-Versionen nacheinander mit tests/test_responsiveness.py geprüft. FRIDAY_LATENCY_AA=1 ergänzt den Vergleich mit einer zweiten Referenz. Jede Zahlengruppe zeigt den p95 in Millisekunden für **Referenz / Vergleich / Differenz**. A/B misst mit FRIDAY, A/A vergleicht zwei Referenzen bei entladener Integration. Je Modus umfasst die Messung 240 Takte, 240 Zustandsereignisse und 48 Automationsereignisse. Maßgeblich ist für jede Messgröße die zusätzliche Verzögerung von höchstens 50 ms.

| Lauf | Core | Vergleich | Takt | Zustand | Automation |
|---|---|---|---|---|---|
| A | 2026.12.2 | A/B | 1,128 / 313,455 / 312,327 | 1,116 / 313,465 / 312,350 | 1,839 / 328,311 / 326,472 |
| A | 2026.12.2 | A/A | 1,120 / 286,665 / 285,545 | 1,109 / 289,354 / 288,244 | 1,736 / 293,361 / 291,625 |
| A | 2026.11.3 | A/B | 2,426 / 1,129 / -1,297 | 2,246 / 1,127 / -1,120 | 7,115 / 1,877 / -5,238 |
| A | 2026.11.3 | A/A | 1,112 / 1,105 / -0,007 | 1,126 / 1,106 / -0,019 | 2,495 / 1,705 / -0,790 |
| B | 2026.12.2 | A/B | 1,087 / 1,347 / 0,260 | 1,073 / 1,140 / 0,067 | 1,721 / 1,973 / 0,252 |
| B | 2026.12.2 | A/A | 1,099 / 1,046 / -0,053 | 1,106 / 1,066 / -0,040 | 1,423 / 1,388 / -0,035 |

- fin12a mit Exitcode 1 und 2 Vergleichsreihen. 2 failed, 2 passed, 9 warnings in 11.83s
- fin11a mit Exitcode 0 und 2 Vergleichsreihen. 4 passed, 9 warnings in 9.78s
- fin12b mit Exitcode 0 und 2 Vergleichsreihen. 4 passed, 9 warnings in 9.84s

Alle Messungen bleiben dokumentiert. Unterschiedliche Ausgangswerte und frühere Grenzüberschreitungen in Stand 07 begrenzen die Vergleichbarkeit. Negative Differenzen belegen keine Beschleunigung. Die formale Abnahme auf einem getrennten Green bleibt offen.

Im ersten Lauf mit 2026.12.2 scheiterten beide Latenzprüfungen. Auch die Kontrollmessung ohne FRIDAY überschritt die Grenze erheblich. Aus diesen Messungen lässt sich die Ursache nicht eindeutig bestimmen. Anschließend bestand 2026.11.3 alle vier Prüfungen. Die einmalige Wiederholung mit unverändertem Code unter 2026.12.2 bestand ebenfalls alle vier Prüfungen, bei höchstens 0,260 ms zusätzlicher Verzögerung. Das Ergebnis des ersten Laufs bleibt als Fehler erhalten.
