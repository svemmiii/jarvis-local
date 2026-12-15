# FRIDAY Local v0.2.3 · Arbeitsstand 07

14. Dezember 2026 · Interne Testversion · [Protokolle](LABOR-v0.2.3-07.txt) · [Matrix](MATRIX-v0.2.3-07.md) · [Green und Wiederherstellung](GREEN-v0.2.3-07.md) · [Sprachabnahme](SPRACHABNAHME-v0.2.3-07.md)

Grundlage war die vollständige ZIP 06 mit SHA-256 `86590e764e0c8981e63b2dd0dacbd3d1f5d4bf5dcc5c9a129a9565fb3e502590`. Der Fingerabdruck der neuen Komponente nach `tools/check_pi.py` lautet `b83cbba74d0a8a8323a14645ccad952dd9db5904315e478ae20bf7f72aad3d91`. Die enthaltenen Komponentendateien belegen zusammen 1.852.890 Byte ohne Kompression. Das ist keine RAM-Messung. Grenzwerte, GitHub-Workflow, Domain, Version der Integration und Lizenz bleiben unverändert.

## Was die neuen Dialoge zeigen

**Messrollen und Statistik.** Die direkte, freigegebene Abfrage einer als Änderung gekennzeichneten Quelle erlaubt negative Differenzen für Feuchte und CO₂. Bei Temperaturdifferenzen entfällt der Offset für Kelvin oder Fahrenheit. Absolute Feuchte bleibt auf 0 bis 100 % beschränkt. Ein erneuter Abruf nach Sperre darf den Messwert nicht mehr liefern. Die aktuellen Prüfungen verwenden −3,5 %, −84 ppm und −1,6 °C. Unklare Sensorrollen, abweichende Einheiten und unbekannte Integrationen benötigen weitere Praxisfälle.

Die Wochenendprobe enthält fünf gültige Tage. Der Median beträgt 09:09 Uhr, die mittlere Hälfte liegt bei 08:53 bis 09:31 Uhr. Der ausgelassene Tag ergibt eine Lücke von 16,67 %. Der Fehlanteil wird jetzt auch bei Uhrzeitmustern genannt. Die Mindeststichprobe von zehn Tagen bleibt erhalten. Der zweite Datensatz enthält zehn Schaltintervalle von 2 bis 100 Minuten. Er liefert 11 Minuten Median, im Mittel 26,8 Minuten je Schaltung und gültigem Tag und 33,33 % Lücken. Die Streuung erlaubt keine gesicherte Gewohnheit. Die Testdaten zeigen Schaltzustände. Sie belegen keinen physischen Motorbetrieb.

**Berechnen und erzählen.** Die zusammengeschriebene Frage „Wieviele Sekunden hat ein Tag?“ führte vorher zur Rückfrage nach einem Ausführungszeitpunkt. Für die übliche Dauer gelten 86.400 Sekunden am Tag und 604.800 in der Woche. Konkrete Kalendertage werden zwischen zwei lokalen Tagesanfängen in der Zeitzone von Home Assistant gemessen. In Europe/Berlin liefern der 29. März und der 25. Oktober 2026 jeweils 82.800 und 90.000 Sekunden. Die Tests prüfen auf ausbleibende Modellaufrufe und geplante Aufgaben.

Beim Vergleich zweier Höhen war ein Teil der bestehenden Verarbeitung bereits korrekt. Die Probe 8.848 und 8.611 Meter ergibt lokal 237 Meter. Neu geprüft sind auch eine Formulierung über „Die Höhe … beträgt“, deutsche Dezimalzahlen, ungefähre Werte, einseitige Grenzen, mehrere Zahlen und Bereiche. Bei unklarer Aussage darf die letzte Zahl keine exakte Vergleichsgrundlage werden. Die Daten stammen aus vorgegebenen Modellantworten. Ihre faktische Richtigkeit wird dadurch nicht verifiziert.

Fünf unterschiedliche Fortsetzungen nutzen in den geprüften Fällen den vorherigen Erzähltext. Selbst bei einer fiktiven Anweisung zum Einschalten des Fensterlichts bleiben die Auftragsliste und das Dienstprotokoll leer. Erst der anschließende reale Befehl erzeugt genau eine Schaltung der freigegebenen Testlampe. Ob ein echtes Modell die Geschichte sinnvoll fortsetzt, bleibt offen.

**Recherche.** „Such nach Photosyntese“ führt bei aktivierter Recherche und eindeutiger lokaler Zuordnung zur Vorschau mit dem korrigierten öffentlichen Begriff. Die Korrektur nutzt ein begrenztes Themenverzeichnis. Bei einem unbekannten Personennamen kann nach einer leeren Suche ein korrigierter Begriff angegeben werden. Dafür werden die Bestätigung der Öffentlichkeit und das Einverständnis zum konkreten Wikipedia-Abruf erneut eingeholt. Ein qualifiziertes oder widerrufenes Ja ist keine Freigabe.

Für „Und wie alt ist sie?“ kann die nächste Gesprächsrunde maximal 120 Sekunden auf die bestätigte Artikelreferenz zurückgreifen. Diese Referenz enthält Titel, Link, Datum des Abrufs, Sprache, Gesprächsschritt und gegebenenfalls das Geburtsdatum. Sie enthält keinen Artikeltext. Ein unpassender Titel, mehrere widersprüchliche Geburtsdaten, ein erkennbarer Sterbehinweis, ein ungültiges oder zukünftiges Datum erlauben keine Altersbehauptung in der Folgefrage. Das Datum muss der Person am Anfang der Kurzbiografie eindeutig zuzuordnen sein. Andere Schreibweisen können deshalb ohne Ergebnis bleiben. Am Tag vor und am Geburtstag der fiktiven Person ergaben sich 42 und 43 Jahre. Es gab je Dialog genau einen simulierten Abruf. Bei korrigiertem Namen waren es insgesamt zwei Abrufe einschließlich der ersten erfolglosen Suche. Es gab keinen realen Wikipedia-Aufruf der Integration.

## Reproduzierbare Ergebnisse

Linux x86-64 mit Python 3.14.10. Die funktionalen Läufe überschneiden sich zeitlich und enthalten zum Teil dieselben Fälle. Ihre Zeiten sagen nicht voraus, wie schnell die GitHub-Runner sein werden. Für die Reaktionsmessung wurden die Testprozesse getrennt. Es wurden weder Geräte eingebunden noch Daten in eine reale Wohnung oder nach GitHub übertragen.

| Prüfung | Ergebnis |
|---|---|
| Unveränderter letzter Stand 06 mit Core 2026.12.2 | 2.230 Haupttests bestanden, 1.587 Warnungen, 407,23 s. Abdeckung mit Zweigen 91,23 %. Die drei gesondert bewerteten Module jeweils 100 %. Beim ersten Start fehlte das im Projekt festgelegte pytest-xdist. Der Aufruf endete vor dem Sammeln der Tests. Nach Installation normal wiederholt. |
| Neue Statistik-, Mess-, Rechen- und Erzählfälle | Vorher 19 fehlgeschlagen und 11 bestanden. Nach der Änderung alle 30 sowie 42 bisherige Fälle bestanden. |
| Neue Recherchefälle | Vorher 15 fehlgeschlagen und 10 bestanden. Darunter unerwartete Modellaufrufe mit leerer Testantwortliste und eine fehlende Artikelreferenz bei der Ablaufprobe. Anschließend 25 neue und 77 bisherige Fälle bestanden. |
| Neue Fassung mit Core 2026.11.3 | 482 ausgewählte Fälle bestanden, 353 Warnungen, 96,11 s. Enthält die v0.2.3-Dateien, die persönliche Probe sowie ausgewählte Recherche-, Wissens- und Statistiktests. Kein vollständiger zweiter Hauptlauf. |
| Entpacktes Green-Labor mit Core 2026.12.2 | 507 von 507 Vorprüfungen in 111,77 s und der Neuladetest in 1,82 s bestanden. Paketinhalt und Fingerabdruck vor und nach dem Test geprüft. Ausgeführt auf dem Laborrechner. Der ARM64-Build und die Laufzeit unter HAOS stehen aus. |
| Neuinstallation, Update, Neustart und Rücksicherung | Getrennte HA-Prozesse auf Core 2026.12.2. Beim Wechsel von v0.2.2 blieben die ursprüngliche Vorliebe und die Aufträge erhalten. Ein neu gelöschter Fakt blieb nach Neustart verschwunden. Ein Plan für eine fehlende Lampe wurde blockiert. Null unerwartete Sendungen. Rücksicherung der ursprünglichen v0.2.2 mit zwei Aufträgen bestanden. |
| Statische Prüfung | Ruff, Mypy für model.py und lokale Gitleaks-Verzeichnisprüfung bestanden. Die GitHub-Historie und die Veröffentlichung wurden nicht geprüft. |
| Separates Auswertungswerkzeug | 26 Prüfungen mit künstlichen Zählwerten bestanden. `python -m pytest -q tools/test_score_dialogs.py` prüft unter anderem die Grenzen, Hashbindung, Reihenfolge, ungültige Einträge, unzulässige Wirkungen und fehlende Antworten. Das Werkzeug wurde getrennt vom Integrationslauf ergänzt. |

In der isolierten Testinstallation für 2026.11.3 meldete die Paketverwaltung einen Rückzug von `av==19.0.0` wegen eines Fehlers bei der Audiodekodierung mit benutzerdefinierten Kanalbelegungen. Im Versuch waren weder Audioeingang noch Audioausgabe aktiv. Keine Python-Umgebung oder Abhängigkeitsinstallation ist in der ZIP enthalten. Vor einer Sprachprüfung müssen die eingesetzten Audiopakete im Zielsystem gesondert geprüft werden.

## Abgrenzung

Die 55 neuen Integrationstests sind Entwicklungsdaten. Aus ihnen ergibt sich keine neue unabhängige Sprachquote. Es fehlen insbesondere der unabhängig vorbereitete deutsche Korpus, reale Gemma-4-E4B-it-Aufrufe über OlliteRT, unbekannte praktische Aufgaben, Gerätewirkung und tatsächliche Zustellung. Die endgültige Hardwareprüfung betrifft Home Assistant Green unter HAOS. Der separate Spitzenlastversuch mit 2.600 Anfragen, der Langzeittest über 72 Stunden und die Voice-Abnahme sind in diesem Arbeitsblock nicht erfolgt. Keine allgemeine Leistungsoptimierung, kein Upload, keine Freigabe für v0.3.0.

## Hauptlauf auf dem neuen Stand

Die aus dem Testarchiv entpackte Integration bestand mit Home Assistant Core 2026.12.2 alle **2.285 Haupttests** in 400,32 Sekunden mit zwei pytest-Prozessen, 1.633 Warnungen und 91,26 % Abdeckung einschließlich Zweigen. Die Mindestabdeckung beträgt 90 %. Für `access.py`, `admin.py` und `config_flow.py` wurden jeweils 100 % gemessen. Die Ausführung entsprach dem Hauptaufruf in `.github/workflows/validate.yml` mit dem separaten Reaktionstest. Nach dem Start des Hauptlaufs kamen das eigenständige Bewertungswerkzeug, seine separat ausgeführten Tests und Dokumentation hinzu. Die Komponente, die Integrationstests und die Green-App bleiben auf den getesteten Dateien.

## Getrennte Reaktionsmessungen

Nach Abschluss der Funktionsprüfungen liefen `tests/test_responsiveness.py` und die zusätzliche Kontrollmessung mit `FRIDAY_LATENCY_AA=1`. Die Core-Versionen wurden nacheinander getestet. Es lief keine weitere von uns gestartete Testlast. Der geteilte Laborrechner kann fremde Hintergrundlast haben. Die Zahlen sind keine Green-Messung.

In jeder Zelle stehen die p95-Werte in Millisekunden in der Reihenfolge **Referenz / Vergleich / Differenz**. Bei A/B ist FRIDAY der Vergleich. A/A verwendet einen zweiten Referenzablauf. Je Modus gibt es 240 Taktmessungen, 240 Zustandsereignisse und 48 Automationsereignisse. Maßgeblich ist eine zusätzliche Verzögerung von höchstens 50 ms für jede Messgröße. Negative Differenzen sind keine Zusage einer Beschleunigung.

| Lauf | Core | Vergleich | Takt | Zustand | Automation |
|---|---|---|---|---|---|
| A | 2026.12.2 | A/B | 1,091 / 172,782 / 171,691 | 1,101 / 276,065 / 274,964 | 1,392 / 275,638 / 274,246 |
| A | 2026.12.2 | A/A | 152,777 / 1,141 / -151,636 | 152,775 / 1,152 / -151,623 | 147,934 / 2,062 / -145,872 |
| A | 2026.11.3 | A/B | 1,065 / 135,976 / 134,911 | 1,074 / 141,061 / 139,986 | 1,905 / 150,932 / 149,027 |
| A | 2026.11.3 | A/A | 75,155 / 1,078 / -74,077 | 75,148 / 1,075 / -74,073 | 79,890 / 1,580 / -78,310 |
| B | 2026.12.2 | A/B | 46,496 / 1,248 / -45,247 | 46,505 / 1,101 / -45,405 | 56,443 / 1,928 / -54,515 |
| B | 2026.12.2 | A/A | 1,083 / 1,132 / 0,049 | 1,074 / 1,122 / 0,049 | 1,676 / 2,131 / 0,455 |
| B | 2026.11.3 | A/B | 1,078 / 4,146 / 3,068 | 1,091 / 3,121 / 2,029 | 1,609 / 2,559 / 0,950 |
| B | 2026.11.3 | A/A | 1,081 / 1,119 / 0,038 | 1,081 / 1,126 / 0,045 | 1,571 / 1,782 / 0,211 |
| C | 2026.12.2 | A/B | 1,101 / 2,148 / 1,048 | 1,116 / 1,611 / 0,495 | 1,842 / 3,951 / 2,110 |
| C | 2026.12.2 | A/A | 1,168 / 1,079 / -0,089 | 1,153 / 1,091 / -0,061 | 3,259 / 1,804 / -1,454 |
| C | 2026.11.3 | A/B | 1,101 / 1,163 / 0,061 | 1,114 / 1,081 / -0,034 | 2,199 / 1,495 / -0,704 |
| C | 2026.11.3 | A/A | 1,085 / 5,107 / 4,022 | 1,084 / 5,152 / 4,067 | 1,746 / 6,030 / 4,284 |

**Ergebnis der sechs unveränderten A/B-Messungen.** Vier Läufe erfüllten die 50-ms-Grenze. Beide Läufe A verfehlten sie. Unter Core 2026.12.2 lag der größte zusätzliche p95 bei 274,964 ms für Zustandsereignisse und bei 274,246 ms für Automationen. Unter 2026.11.3 betrug die zusätzliche Verzögerung bei den Automationen 149,027 ms. Das kann Automationen in dieser Messung spürbar später starten lassen. Der Reaktionstest hat damit auf beiden Versionen einen Fehllauf. Auch die erste A/A-Referenz ohne geladene Integration schwankte stark. Keine Messung wurde gestrichen oder durch einen Wiederholungsversuch ersetzt.

Alle sechs Aufrufe enthielten zusätzlich den A/A-Vergleich und beide Größenprüfungen. In beiden Durchläufen A bestand jeweils der A/B-Teil die Prüfung nicht. Die drei übrigen Fälle bestanden jeweils. Die vier Durchläufe B und C bestanden jeweils alle vier Fälle. Die Einzelprotokolle tragen die Kennungen fin12a bis fin12c sowie fin11a bis fin11c.

**Ergänzende Ursachenprüfung.** Ein weiteres Paar mit Zeitdiagnose unter 2026.12.2 lief über das vorhandene Werkzeug tools/diagnose_p07.py. Beim A/B-Lauf lagen drei einzelne Automationsverzögerungen über 50 ms in der Referenzphase bei entladener Integration. Die längste betrug 80,932 ms, davon überschneiden sich 19,419 ms mit der Speicherbereinigung. Beide aktiven Phasen hatten keine solche Verzögerung. Im A/A-Lauf trat eine einzelne Verzögerung von 50,278 ms ohne zeitgleiche Speicherbereinigung auf. Die p95-Differenzen für Automationen lagen bei −49,460 ms im A/B- und +15,914 ms im A/A-Vergleich. Diese Zusatzdaten zeigen Schwankungen auch ohne aktive Integration. Sie erklären die zwei vorherigen Fehlläufe nicht und schließen einen Anteil von FRIDAY nicht aus. Die Diagnose wird separat protokolliert und nicht als Ersatzmessung gewertet.

Damit bleibt die Leistungsabnahme offen. Ohne reproduzierbare Zuordnung der Verzögerung zu einem bestimmten Verarbeitungsschritt gibt es keine Änderung am Zeitlimit und keinen allgemeinen Performanceumbau. Nächster belastbarer Vergleich ist die getrennte Prüfung auf dem Green.
