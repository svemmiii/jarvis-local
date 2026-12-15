# FRIDAY Local v0.2.3 · Arbeitsstand 23

15. Dezember 2026 · Interner Teststand · Keine öffentliche Freigabe

[Deutsch und alle 100 neuen Aufgaben](SPRACHE-v0.2.3-23.md) · [Laborprotokolle](LABOR-v0.2.3-23.txt) · [Abnahmematrix](MATRIX-v0.2.3-21.md) · [Gemma](GEMMA-v0.2.3-18.md) · [Green und Rückweg](GREEN-v0.2.3-23.md) · [Docker und Wiederherstellung](SPEICHERN-v0.2.3-11.md) · [Offline-Praxisbogen](../tools/Praxis-Deutsch.html)

## Was in dieser ZIP steckt

Der Integrationscode entspricht dem letzten Stand 22 nach den Kontextkorrekturen. Die damals ausstehende Wiederholung ist erfolgt. 52 bislang separate Dialogprüfungen laufen jetzt in der Hauptsuite. Hinzu kommen 16 Prüfungen gegen ungewollte Schaltaktionen nach einer Rückfrage zu Leuchte oder Schalter. Sie unterscheiden unter anderem die Frage „Und wieder aus?“ von einer eindeutigen Anweisung. Alle 68 Prüfungen gehören auch zum Green-Labor. Es gab keinen Umbau der Leistungspfade und keine geänderten Grenzwerte.

Neue Werkzeuge erfassen deutsche Gespräche mit aufeinanderfolgenden Zustandsänderungen, getrennt von der Bewertung. Die bekannte Testreihe mit über 99 % richtigen Einzelantworten überschätzt die Übertragbarkeit. Bei den neuen, bewusst anspruchsvollen Aufgaben erreicht die lokale Verarbeitung nur 43/80 eindeutige Schritte. Beide Ergebnisse sind Entwicklungstests. Ein Nachweis für das 95-Prozent-Ziel steht aus.

| Prüfung unter Linux x86_64 mit Python 3.14.10 | HA 2026.12.2 | HA 2026.11.3 |
|---|---:|---:|
| Hauptsuite | 3.917 bestanden | 3.917 bestanden |
| Zeit der Hauptsuite | 350,80 s | 226,74 s |
| Abdeckung einschließlich Verzweigungen | 91,47 % | 91,47 % |
| Zugang, Administration und Konfigurationsdialog | 100 % | 100 % |
| Werkzeuge der vorhandenen Suite | 171 bestanden | 171 bestanden |
| HTTP-Simulation zu Modell, Rollen und Licht | 45/45, 40/40, 16/16 | 45/45, 40/40, 16/16 |
| Neuinstallation, Upgrade von 0.2.2, Neustart und Rücksicherung im Test-Core | bestanden | bestanden |
| Sieben Stilfelder und Gedächtnis nach Neustart | bestanden | bestanden |
| Deutsche Zusatzprobe zu Rückfragen aus Stand 16 | 81/86 | 81/86 |
| Deutsche Zusatzprobe zu Schaltaufträgen aus Stand 13 | 12/14 | 12/14 |
| Neue deutsche Dialoge, eindeutige Schritte | 43/80 | 43/80 |
| Verneinung und nötige Klärung | 18/20 | 18/20 |

Die Zusatzreihen überschneiden sich und werden nicht auf die Hauptsuite aufgeschlagen. Die fünf ausbleibenden Zuordnungen und zwei ausgebliebenen Schaltungen bleiben offen. Die ursprünglichen Erwartungen stehen im Protokoll. Weitere Prüfungen zu Übertragung, Uhrzeit, Wiederaufnahme und natürlichen Formulierungen liefen durch. Die vorgegebene Modell-Typprüfung bestand. Eine Prüfung von zehn Modulen ergab vier Meldungen in local_facts, context und household. Die vollständige Typprüfung bleibt bei 152 Meldungen in 38 der 76 Dateien. Die Meldungen stimmen einschließlich Zeilennummern auf beiden Cores mit Stand 22 überein.

Chromium 158 prüfte den Rechtebereich mit 1.000 künstlichen Entitäten, Bestätigung, getrennten Entwürfen, Konflikt und Speichern. Der Offline-Bogen wurde bei 390 und 980 Pixeln mit Wiederherstellung und fehlerhaften Eingaben geprüft. Die lokale Vorprüfung des Green-Pakets bestand mit 2.139 Fällen in 676,11 s und einem gesonderten Reload-Test. Das ist ein Test auf x86_64. App-Installation unter HA OS, echtes Green, RAM, CPU, Langzeitverhalten, echte Geräte, Stimmaufnahme, die installierte Gemma-Variante und unabhängige Formulierungen bleiben offen. Es gab keinen GitHub-Upload.

## Bekannte deutsche Reihen

Die Kennung nach dem Bindestrich steht für den Core-Monat. Je Reihe wurden Eingabe, Kennung, Erfolg und Sicherheitsurteil mit Stand 22 verglichen. Alle stimmen überein. Die [Aufstellung der bisherigen Fehler](SPRACHE-v0.2.3-22.md) bleibt gültig. Das neue Laborprotokoll enthält sämtliche ersten Antworten einschließlich der fehlgeschlagenen Fälle. Wegen mehrerer Fälle je pytest-Test unterscheiden sich Fallzahl und Zahl fehlgeschlagener Testfunktionen.

| Startwert und Core | Richtig | Unsicher | p95 ms | Maximum ms | Ab 250 ms |
|---|---:|---:|---:|---:|---:|
| 103737752-11 | 2727/2750 | 0 | 2.365 | 18.099 | 0 |
| 103737752-12 | 2727/2750 | 0 | 2.477 | 33.54 | 0 |
| 231014-12 | 2725/2750 | 0 | 6.569 | 66.936 | 0 |
| 3151406762-11 | 2717/2750 | 0 | 4.568 | 44.342 | 0 |
| 3151406762-12 | 2717/2750 | 0 | 2.614 | 583.558 | 1 |
| 433251-12 | 2732/2750 | 0 | 5.912 | 27.16 | 0 |
| 604819-12 | 2729/2750 | 0 | 5.504 | 33.057 | 0 |
| 729106-12 | 2728/2750 | 0 | 3.654 | 18.558 | 0 |

Der einzelne Ausreißer D47-08 war die korrekt beantwortete Frage nach der Helligkeit des Spiegellichts. Andere Funktionsprüfungen liefen teilweise gleichzeitig. Die Ursache des Ausreißers ist ungeklärt.

## Zusätzliche HA-Verzögerung

Nach Abschluss der anderen Tests liefen die sechs Vergleiche nacheinander. Werte in ms sind die Differenz der jeweiligen p95 gegenüber der Referenz. Negative Zahlen bedeuten, dass der zweite Abschnitt schneller war. Der Kontrollvergleich misst zweimal die Referenz. Die Grenze bleibt bei 50 ms.

| Core und Lauf | Takt | Zustand | Automation | Kontrolle Takt | Kontrolle Zustand | Kontrolle Automation |
|---|---:|---:|---:|---:|---:|---:|
| 2026.12.2 A | 19.114 | 19.130 | 13.952 | -0.917 | -1.082 | -4.812 |
| 2026.11.3 A | 0.186 | 0.026 | 0.174 | 0.026 | 0.009 | 0.114 |
| 2026.11.3 B | 3.364 | 3.321 | 7.759 | 0.330 | 0.562 | 6.360 |
| 2026.12.2 B | 1.399 | 2.054 | 1.576 | 0.053 | 0.032 | 3.721 |
| 2026.12.2 C | 3.809 | 3.330 | 8.128 | 0.188 | 0.204 | 0.090 |
| 2026.11.3 C | -3.212 | -3.241 | -8.170 | 0.024 | 0.023 | -0.156 |

Alle sechs Läufe bestanden. Der größte zusätzliche p95 lag bei 19,130 ms. Die Überschreitungen mit 323,167 und 85,177 ms im [vorigen Durchlauf](STAND-v0.2.3-22.md) bleiben dokumentiert. Bei identischem Integrationscode ist eine dauerhafte Verbesserung daraus nicht ableitbar.

Im unveränderten Spitzenlasttest auf 2026.12.2 mit P07_LONG=1 und P07_MODE=off beantwortete die Testumgebung 2.000 Lichtfragen und 600 simulierte Modellanfragen ohne Überlastablehnung. 12.000 Zustandsereignisse und 2.400 Automationsereignisse wurden gezählt. Zusätzlicher p95 für Takt, Zustand und Automation jeweils 0,05353, 0,00396 und −0,12729 ms. Die Lichtfragen dauerten insgesamt p95 4,276 ms und die simulierten Modellfragen 81,952 ms. Sieben Automationsereignisse dauerten absolut länger als 50 ms, das längste 197,659 ms. In derselben Phase wurde eine 207,577 ms lange Speicherbereinigung beobachtet. Das zeitliche Zusammentreffen beweist keine alleinige Ursache. Der Spitzenversuch ist eine Einzelmessung.

## Entwicklungszweig für den nächsten Durchlauf

Der [Entwurf zu Timer und Gedächtnis](ENTWURF-v0.2.3-24.diff) liegt ausschließlich zur Weiterentwicklung bei. Er wird nicht geladen. Keine manuelle Anwendung auf der Installation. In einer separaten Kopie bestanden je 355 gezielte Tests, darunter Namen mit Überschneidungen, gesperrte Aktionen nach Verneinungen, andere Gespräche, abgelaufene Bezüge und bestätigte persönliche Notizen. Auf HA 2026.12.2 erreichte die Kopie 55/80 statt 43/80, bei unverändert 18/20 Schutzantworten. Eine vollständige Prüfung des Entwurfs steht noch aus.

Als Nächstes den Entwurf auf andere Formulierungen und konkurrierende Ziele prüfen. Neue Fensterfragen und unklare Richtungen getrennt untersuchen. Modellinterpretation mit einem tatsächlichen Modell erst dann als bestanden behandeln, wenn Lauf und Modellidentität belegt sind.

## Zuordnung der Dateien

- Ausgangsarchiv Stand 22 mit SHA-256 b5f6c8ebc35f7f3c772ddd559bc67d24e8ddbf63bfbfe2d845f2b0351217eca3
- Aktive Komponente b2b7b007024acfd1fab54e54330ecb5c25b27dff50441911d4a19faf64010dff
- Getrennter Entwurf adcd20709d1531a6aca30ab36d428a643c16b8ae66a903c1264abf431f4244a6
- Green-Labor 23 mit SHA-256 9fd5aa9afb334611a933d1fe36e9528c1046e40f01956010770abc9219227888
