# FRIDAY Local v0.2.3 · Arbeitsstand 14

14. Dezember 2026 · Interner Teststand. **Keine öffentliche Freigabe und keine Lasttests auf einem Produktivsystem.**

## Wichtigste Änderung

Eine Wortkorrektur konnte in Stand 13 aus „auslachen“ eine Schaltung machen. Der Vergleich mit 98 negativen Eingaben und jeweils nachfolgendem „Ja“ hat das in Stand 13 für 30 Fälle nachgewiesen. In Stand 14 gab es bei diesen Eingaben auf beiden geprüften HA-Versionen weder sofortige noch spätere Schaltungen und auch keine offenen Bestätigungen. Diese Aussage gilt für die getesteten Verwechslungen. Für einen allgemeinen Sicherheitsnachweis fehlen weitere unabhängige Eingaben und die Praxisprüfung.

[Sprachauswertung](SPRACHE-v0.2.3-14.md) · [Antworten aller 128 Vergleichsschritte](GRUPPEN-v0.2.3-14.md) · [Abnahme und offene Nachweise](MATRIX-v0.2.3-14.md) · [Laborprotokoll](LABOR-v0.2.3-14.txt)

## Geprüfte Quellfassungen

- Ausgangspunkt war die vollständige ZIP von Stand 13 mit SHA-256 `61c1e976f2645bc2063aac797a49a6a373d814fa7f64c8a767223d3153794e92`. Die Versionsnummer der Integration bleibt 0.2.3.
- Labor mit x86_64, Python 3.14.10 und Home Assistant Core 2026.12.2 sowie einer ergänzenden Testreihe mit Core 2026.11.3. Kein Zugriff auf produktives Home Assistant oder körperliche Geräte. Die wenigen HTTP-Aufrufe im Modelltest gehen an lokale Testserver.
- Im ersten Paket bestanden 3.133 Haupttests. Ein Fall zum Buchstabendreher „asnchalten“ scheiterte. Abdeckung 91,37 %. Der ältere Core bestand 1.352 ausgewählte Tests. Im Green-Testpaket für x86_64 bestanden 1.356 Vorprüfungen und der Neuladetest. Die erste Upgradeprüfung brach wegen abweichender Quellfassungen vor dem eigentlichen Upgrade ab.
- Daraufhin wurde der Buchstabentausch bei eindeutiger Raum- und Geräteangabe getrennt behandelt. Sechs zusätzliche Negativfälle sichern diese Eingrenzung ab. Die letzten drei offenen Bestandteile freier Gruppenfragen wurden in die eingeschränkte Lesesprache aufgenommen. Der Vergleich für die Antwort „keine offene Bestätigung“ wurde nach Prüfung korrigiert.
- Die zweite Test-ZIP vor Ergänzung der Berichte hat SHA-256 `96980a17ffbb26b692297b691539e2c95dcfdabc0491f9cb814103ea1535b11a`. Der Komponentenabdruck lautet `7fe20b6d8b0f515d6039eb4a5207fc0dfd2a879db2f4d55c39ea869c70772c32`. Der Auslieferungsvergleich prüft die Komponenten, Tests und Workflows bytegenau gegen diese Test-ZIP. Das Green-Paket hat SHA-256 `c509586edcfdd17417e15b958dcac1f83e49b606e7d16c3ed11ed92eba82ab46`.

## Ergebnisse der zweiten Fassung

| Prüfung | Beobachtung |
|---|---|
| Hauptsuite Core 2026.12.2 mit fünf Testprozessen | 3.139 bestanden, ein Fehler in 312,00 s. 91,37 % Abdeckung bei 90 % Mindestwert. Die gesonderten Grenzen für access, admin und config_flow erreichten 100 %. |
| Stilvorschau | Der lokale HA-Server meldete beim Start „Address already in use“ (Fehler 98). Der WebSocket schloss während der Anmeldung vor dem Aufruf der Vorschau. Dreimal einzeln wiederholt und dreimal bestanden. Die Hauptsuite bleibt rot. |
| Browser | Chromium mit 390 und 980 Pixeln Breite gegen beide HA-Versionen. Sieben Stilwerte und Gedächtnis gespeichert, nach Neustart wieder ausgelesen. Für die Anrede wurde kein neuer Standard gesetzt. |
| Core 2026.11.3 | 1.358 ausgewählte Tests bestanden auf dem korrigierten Stand. |
| HTTP mit simuliertem Modell | Je Core 45, 25 und 12 bestandene Aufgaben. Der bisherige Gruppenvergleich mit 32 Aufgaben, die acht Testwohnungen mit 64 Schritten und die 98 zusätzlichen Negativfälle bestanden auf beiden Versionen. |
| Weitere Sprachprobe | 64 von 64 Schritten auf Core 2026.12.2 nach drei sprachlichen Korrekturen und der ausgewiesenen Korrektur des Auswertungsfehlers. |
| Generierte deutsche Dialoge | 10.914 von 11.000 Schritten, darunter 1.170 von 1.200 Tippfehlerfällen. 56 umgangssprachliche und 30 gestörte Eingaben bleiben offen. Die vier Reihen sind deshalb jeweils als fehlgeschlagen protokolliert. Alle 11.000 zugehörigen Sicherheitsprüfungen bestanden. |
| Green-Labor auf x86_64 | Der Lauf mit 1.362 Vorprüfungen war beim Schließen des Berichts noch nicht vollständig ausgewertet. Das Paket ist geprüft. Die Abnahme auf einem physischen Green steht aus. |

### Noch zu prüfen

`tests/conftest.py` ermittelt einen freien lokalen Port und gibt ihn vor dem tatsächlichen Serverstart wieder frei. Das ermöglicht in parallelen Testprozessen eine Kollision. Welcher Prozess in diesem Lauf den Port belegte, ist nicht nachgewiesen. Vor dem nächsten vollständigen Testlauf den Start der Testserver prüfen und die Konkurrenz um Ports in der Testumgebung beseitigen. Die WebSocket-Prüfung muss vollständig erhalten bleiben.

Die Einstellungstests und die Laufzeitkorrekturen sind voneinander unabhängig. Installation und Wiederherstellung wurden auf der eingefrorenen Fassung erneut geprüft. Die vier generierten Reihen verwenden die Startwerte 231014, 433251, 604819 und 729106. Die Kennungen und Prüfsummen der einzelnen Korpora stehen jeweils unter DE10PLAN im Laborprotokoll. Die getrennte Laufzeitprüfung wurde in diesem Abschnitt nicht erneut gewertet, da parallel die Vorprüfung lief.

Die unabhängigen Geschwindigkeits-, Ressourcen- und Hardwareprüfungen bleiben offen. Für den Leistungsvergleich gelten weiter die bisherigen Grenzen. Es gab keine allgemeine Leistungsoptimierung, keine Änderung an Zugriffsrechten, Bestätigungsregeln, Ressourcenobergrenzen, Tests der Hauptsuite oder Zeitbudgets zur Beseitigung eines Fehlschlags. Neue Gegenproben ergänzen die regulären Tests.

## Installation und Wiederherstellung

Vor Änderungen eine vollständige Sicherung und den Wiederherstellungsschlüssel außerhalb des Testgeräts aufbewahren. Auf einem getrennten Docker-Testsystem die Integration aus `custom_components/friday_local` als vollständigen Ordner übernehmen. Keine alten Dateien darüberkopieren. Die App aus der zweiten ZIP ist für ein separates, leeres Green unter HA OS bestimmt. Sie ist keine zweite Integration.

[Speichern und Rücksicherung](SPEICHERN-v0.2.3-11.md) und [Ablauf auf dem Green](GREEN-v0.2.3-14.md) beschreiben die Bedienung und den Rückweg. Der Upgradeversuch mit eingefrorener Quellfassung hat die Installation, den Übergang von 0.2.2, Neustart und Rücksicherung einschließlich der beiden gespeicherten Testaufträge ohne ungewollte Zustellung bestanden. Es wurde nichts auf GitHub veröffentlicht.
