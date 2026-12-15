# FRIDAY Local v0.2.3 · Arbeitsstand 27

15. Dezember 2026 · Interne Testversion · Keine Veröffentlichung

[Deutsche Sprache und Beispiele](SPRACHE-v0.2.3-27.md) · [Einzelbelege](BELEGE-v0.2.3-27/README.md) · [Protokolle](LABOR-v0.2.3-27.txt) · [Änderungen an Integration, Tests und Werkzeugen](AENDERUNGEN-v0.2.3-27.diff) · [Home Assistant Green](GREEN-v0.2.3-27.md) · [Docker und Wiederherstellung](SPEICHERN-v0.2.3-11.md) · [Praxis mit Gemma](GEMMA-v0.2.3-18.md)

## Was sich für die Bedienung ändert

„Wie viele Timer laufen momentan?“ zählt eigene laufende Timer. „Nee, den Timer bitte doch nicht abbrechen“ erhält den Auftrag. „Brich den laufenden Timer jetzt bitte ab“ brach im vorherigen Stand ab, bevor ein Timer gefunden wurde. Der Text wurde als Timername behandelt. Jetzt wird genau ein laufender Timer ausgewählt. Bei mehreren Treffern ist eine Auswahl nötig. Eine bloße Zustimmung genügt nicht.

Die neue Unterscheidung zwischen Zählen und Abbrechen erfolgt als strukturierter Auftrag über `timer_questions.running_request`. Der Scheduler prüft Konto, persönlichen Zugriff, Status und Restzeit. Unter der Sperre prüft er die Rechte und bei einem Abbruch zusätzlich die Auswahl erneut. Wenn zwischenzeitlich eine Berechtigung, ein Auftrag oder die Sitzung gewechselt hat, entfällt die Ausführung. Auch scheinbare Statuswörter als tatsächlicher Name eines pausierten Timers sind berücksichtigt. Der normale Abbruchweg legt den Beleg an. Die Tests umfassen zwei gleichzeitige Abbrüche, ein anderes Konto, eine Erinnerung und eine veraltete Auswahl.

Fragen nach dem Schaltzustand und kurze Folgefragen lesen den aktuellen Wert. Der lokale Kontaktabgleich erlaubt bei vollständigen Lesefragen eine benachbarte Buchstabenvertauschung. Ähnliche Namen und gesperrte Alternativen werden bei der Eindeutigkeitsprüfung berücksichtigt. Die Korrektur gilt nicht für Schaltziele. Ergänzt wurden die Auswertung von Prozenten und Anteilen sowie der Schutz vor unerwünschtem Löschen bei verneinten Notizaufträgen.

Die Grenzwerte für Sicherheit, Ressourcen und Leistung wurden beibehalten. Es gab keinen allgemeinen Leistungsumbau. Die englischen Texte für die drei Timerzustände wurden mitgeführt. Die weitere Zuordnung der Anforderungen ist in den [früheren Berichten](STAND-v0.2.3-26.md) dokumentiert.

## Prüfung derselben Fassung

Linux x86_64, Python 3.14.11, pro Hauptlauf eine eigene Kopie mit vier Testprozessen und Zweigabdeckung. Komponente einschließlich Texte und Bedienoberfläche sowie der jeweilige Testbaum wurden nach dem Kopieren byteweise über Prüfsummen verglichen. Die Hauptläufe und die zusätzliche Laborprüfung fanden parallel statt. Ihre Dauer erlaubt keine Aussage zur Geschwindigkeit auf Green oder GitHub.

| Bereich | HA 2026.11.3 | HA 2026.12.2 |
|---|---:|---:|
| Hauptsuite ohne separat geplante Reaktionsprüfung | 4.218 bestanden | 4.218 bestanden |
| Zeit der Hauptsuite | 557,51 s | 564,23 s |
| Gesamtdeckung mit Zweigen | 91,57 % | 91,58 % |
| Zugang, Administration und Konfiguration | jeweils 100 % | jeweils 100 % |
| Werkzeugprüfungen | 203/203 | 203/203 |
| Modellrollen und Interpreter, HTTP-Simulation | 40/40 und 45/45 | 40/40 und 45/45 |
| Bekannte Entwicklungsschritte | 199/200 | 199/200 |
| Generierte Aufgaben, erster Versuch | 2.730/2.750 | 2.730/2.750 |
| Fortsetzungen zu allen 20 Fehlschlägen | 70/71 | 70/71 |

Die 37 neuen Timerprüfungen und 44 neuen Sprachprüfungen sind in der Hauptsuite enthalten. Die gesonderten 811 Prüfungen betroffener Bereiche und die Zwischenläufe werden nicht addiert. Beide Versionen bestanden Ruff und die Typprüfung für model.py. Die Browserprüfung mit 1.000 Beispielentitäten und simuliertem HA-Transport bestand in Chromium 158.0.8127.0. Sie enthält Speichern, Entwürfe, Konflikte, Berechtigungen, beide Sprachen und die mobile Ansicht.

## Gesonderte Reaktionsprüfung

- HA 2026.11.3 · 3 passed, 8 warnings in 8.71s · heartbeat -24,463 ms · state_listener -25,638 ms · automation -33,317 ms
- HA 2026.12.2 · 3 passed, 8 warnings in 8.37s · heartbeat -29,915 ms · state_listener -29,987 ms · automation -39,042 ms

Die Werte sind Differenzen der jeweiligen p95-Zeiten gegenüber dem Referenzlauf. Die Obergrenze beträgt 50 ms. Das ist eine kurze Laborprüfung. Es gibt keine neue Abnahme der Spitzenlast, des Speicherbedarfs, der Dauerlast oder der realen Geräte. Die Ziele unter 250 ms lokal und höchstens 3.000 ms für bestätigte Schaltungen sowie sämtliche weiteren Vorgaben gelten fort.

## Green-Paket und Vergleich

Das entpackte Green-Paket bestand 2.440 Funktionsprüfungen und die gesonderte Reload-Prüfung mit HA 2026.12.2 im x86-Labor. Der Komponentenfingerabdruck wurde vor und nach dem Test erfolgreich geprüft.
Die echte Installation der App und die Messreihen auf Home Assistant Green stehen aus. Nachtrag zu Stand 26 – das damalige entpackte Paket bestand nach dem letzten Bericht 2.359 Funktionsprüfungen und den Reload. Der frühere fehlgeschlagene Hauptlauf von Stand 26 bleibt dokumentiert.

## Fehlversuche und offene Punkte

- Der erste technische Vergleich lief nach einem Fehler im lokalen Änderungsskript auf unverändertem Stand 26. Es fehlten Schaltung und Abbruch. Nach der Timerkorrektur fehlte nur die Schaltung. Nach der Korrektur des Lichtauftrags trat beides ein.
- In einer neuen Testwohnung fehlte das Zustellziel für eine Erinnerung. Der Versuch mit 80 von 81 bestandenen Prüfungen wurde aufgenommen. Nach Einrichtung eines simulierten Posteingangs bestanden 81 von 81.
- Beim ersten Aufruf der generierten Reihe war das Testmodul conftest nicht im Suchpfad. Nach Korrektur des Pfades wurde derselbe Plan verwendet. Der Systemstart für Chromium schlug fehl. Der bereitgestellte Chromium-Browser bestand den unveränderten Test.
- Der ältere Auftrag Nr. 51, die 20 generierten Fehlschläge und der neue Folgefehler S1258 bleiben in den Berichten. S1258 ist der nächste konkrete Ansatzpunkt. Die echte deutsche Sprachqualität, die Interpretation unbekannter Aufgaben mit realem Gemma, die Geräte und die Hardwaregrenzen sind offen. Keine Freigabe für den öffentlichen Betrieb.

## Paket und Rückweg

- SHA-256 der Quell-ZIP 26 `aff6fdd366c18f75a7daf912af2af0a812e93a142d60742a8f006cc2118bdc97`
- Fingerabdruck der Integration 27 `6aaf0cb759e06924f368f31b37bc6cbcc07e140719bef1c9a2994def72f8508c`
- SHA-256 Green-Labor 27 `daab615e0a26908f3954ba00c00036cf0744d464372d1f8d006a0be16413167e`

Die vollständige ZIP enthält den Quellcode, die Tests, Workflows und Berichte. Für die spätere Testinstallation wird nur der Ordner `custom_components/friday_local` benötigt. Vorher eine vollständige Sicherung der getrennten Testinstallation anlegen. Bei Problemen Testaufträge kontrollieren, die Testinstanz stoppen und Konfiguration, Zustandsdaten sowie die frühere Integrationsversion aus derselben Sicherung zurückspielen. Die verlinkten Anleitungen enthalten die Einzelschritte. Die separate Green-App gehört ausschließlich auf ein isoliertes Testgerät. Keine Lasttests auf der genutzten Hausinstallation.
