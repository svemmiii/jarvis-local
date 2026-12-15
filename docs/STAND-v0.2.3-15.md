# FRIDAY Local v0.2.3 · Arbeitsstand 15

14. Dezember 2026 · Interner Teststand. **Keine öffentliche Freigabe und keine Lasttests auf einem Produktivsystem.**

## Was sich für den Nutzer ändert

Wenn ein Timer und ein geplanter Schaltauftrag gleichzeitig bestehen, kann sich „Den brauche ich nicht mehr, lösch ihn bitte“ auf den gerade erstellten oder einzig angezeigten Schaltauftrag beziehen. FRIDAY prüft die Zuordnung vor dem Löschen erneut. „Nicht abbrechen“ lässt den Auftrag bestehen. Bei einer fehlenden Erfolgsbestätigung weiterhin in „Zeige meine Zeitaufträge“ nachsehen. Eine abgewiesene Stornierung verhindert die geplante Schaltung nicht.

In der zusätzlichen Sprachprobe stieg die Zahl richtiger Ergebnisse von 76 auf 82 von 96. Davon waren 72 Situationen, in denen beide Aufträge bestehen bleiben mussten. Nur 10 von 24 gewünschten Abbrüchen gelangen. Die wichtigste offene Schwäche ist die Abhängigkeit von der Zeichensetzung. Es gab in dieser Reihe keine Löschung am falschen Ziel und keine Schaltung.

[Sprache](SPRACHE-v0.2.3-15.md) · [Einzelfälle](FAELLE-v0.2.3-15.md) · [Gemma](GEMMA-v0.2.3-15.md) · [Abnahme](MATRIX-v0.2.3-15.md) · [Protokolle](LABOR-v0.2.3-15.txt)

## Tests der eingefrorenen Integration

Linux x86_64 mit Python 3.14.10 in isolierten Testwohnungen. Die Hauptläufe starteten auf getrennten entpackten Kopien derselben Test-ZIP. Die Laufzeitprüfungen liefen wie in der Projektprüfung im Anschluss, ohne Abdeckungsmessung und ohne parallel gestartete fremde Testreihen.

| Prüfung | Core 2026.12.2 | Core 2026.11.3 |
|---|---:|---:|
| Hauptsuite | 3.183 bestanden | 3.183 bestanden |
| Zeit der Hauptsuite | 325,37 s mit fünf Prozessen | 372,41 s mit vier Prozessen |
| Abdeckung einschließlich Verzweigungen, Grenze 90 % | 91,39 % | 91,37 % |
| access, admin, config_flow, gefordert 100 % | 100 % | 100 % |
| Getrennte Laufzeitprüfungen | 4/4 in jedem von 3 Läufen | 4/4 in jedem von 3 Läufen |
| Interpreter mit lokalem HTTP-Testserver | 45/45 | 45/45 |
| Folgefragen und Gruppeninterpreter | 25/25 und 12/12 | 25/25 und 12/12 |
| Raumwechsel und Gruppenvergleich | 64/64 und 32/32 | 64/64 und 32/32 |
| Sprachliche Gegenproben mit nachgeschobenem „Ja“ | 98/98 | 98/98 |

Die zusätzliche Gruppenprobe erreichte auf Core 2026.12.2 erneut 64/64. Die vier bekannten deutschen Testreihen ergaben 10.914 erfüllte von 11.000 Erwartungen. Alle vier blieben wegen der 86 offenen Schritte rot. Die ergänzende Abbruchprobe blieb ebenfalls rot. Diese Entwicklungsreihen werden getrennt von der Hauptsuite ausgewiesen. Weder ihre Prüfkriterien noch die bisherigen Grenzen wurden gelockert. Die Warnungen der Testläufe stehen im Protokoll.

Ruff und die bestehende Mypy-Prüfung von `model.py` waren erfolgreich. Chromium prüfte die Vorschau bei 390 Pixeln und das erneute Auslesen bei 980 Pixeln an beiden Cores. Sieben Persönlichkeitswerte und die Gedächtniseinstellung überstanden den Neustart. Die Ansprache wurde nicht umgestellt. Die getrennte Installationsprobe prüfte Erstinstallation, Upgrade von 0.2.2, Neustart sowie vollständige Rücksicherung auf 0.2.2. Die ursprüngliche Präferenz blieb erhalten, der gelöschte Eintrag blieb entfernt. Es gab keine unerwartete Zustellung.

## Welcher Fehler den vorherigen Lauf betraf

In Stand 14 scheiterte die Stilvorschau beim Aufbau der authentifizierten Verbindung. Der Server meldete eine bereits benutzte Adresse. Die gemeinsame Testumgebung hatte den vom Betriebssystem vergebenen Port vor dem eigentlichen Start wieder freigegeben. Der genaue konkurrierende Prozess im alten Lauf ist unbekannt.

Die neue Einrichtung übergibt den bereits gebundenen Loopback-Socket nur an den zugehörigen lokalen HA-Server. Die Verbindung, die Anmeldung und die Vorschau laufen weiterhin über Home Assistant. Die Übergabe folgt der [Python-Dokumentation zu create_server](https://docs.python.org/3.14/library/asyncio-eventloop.html#asyncio.loop.create_server). Bei einem Fehler vor der Übergabe wird der Socket freigegeben. Es wurde kein automatischer Wiederholungsversuch in die Hauptsuite aufgenommen. Pro Core bestanden 48 gleichartige Vorschauen mit vier parallelen Testprozessen und drei gezielte Prüfungen. Auch die ursprüngliche Vorschau bestand in beiden Hauptläufen. Der produktive HTTP-Server bleibt unverändert. Die Laufzeit auf GitHub wurde hier nicht gemessen.

## Zeitvergleich

Höchste zusätzliche p95-Verzögerung in Millisekunden über Takt, Zustandsmeldung und Automation. Die Kontrolle wiederholt die Referenz ohne FRIDAY. Die Spalten enthalten jeweils das Maximum der drei Differenzen. Sie können sich auf verschiedene Messkanäle beziehen. Die Werte werden weder voneinander abgezogen noch nachträglich bereinigt.

| Reihenfolge | Core | FRIDAY gegenüber Referenz | Kontrolle ohne FRIDAY | Grenze |
|---:|---|---:|---:|---:|
| 1 | 2026.12.2 | −126,737 | −13,293 | 50 |
| 2 | 2026.11.3 | 41,278 | 41,136 | 50 |
| 3 | 2026.11.3 | 0,160 | 0,492 | 50 |
| 4 | 2026.12.2 | −59,336 | 2,550 | 50 |
| 5 | 2026.12.2 | 37,020 | 14,385 | 50 |
| 6 | 2026.11.3 | −69,545 | −0,047 | 50 |

Im ersten Vergleich lag der Referenztakt bereits bei 128,096 ms p95. Die stark negativen Differenzen zeigen eine langsamere Referenz. Daraus lässt sich keine Beschleunigung durch FRIDAY ableiten. Alle Einzelmessungen einschließlich der schwankenden Kontrollen sind dokumentiert. Es gab keinen allgemeinen Leistungsumbau. Die geplanten Spitzenmessungen mit 2.600 Anfragen, Ressourcenmessungen und Langzeitprofile auf einem physischen Green bleiben offen.

## Green-Labor und Paketabgleich

Die noch laufende Vorprüfung von Stand 14 endete mit 1.362 bestandenen Fällen und einem bestandenen Neuladetest. In Stand 15 umfasst die Green-Vorprüfung zusätzlich 40 Sprachprüfungen und drei Prüfungen der Portübergabe. Alle 1.405 Fälle bestanden in 477,09 s im entpackten Green-Paket auf x86_64. Anschließend bestand der Test mit zehn Neuladungen. Die Paketprüfung vor und nach dem Durchlauf war identisch. Dies ist kein HAOS-Build und kein Nachweis auf ARM-Hardware.

| Gegenstand | SHA-256 |
|---|---|
| Vollständiger Ausgangsstand 14 | `6d58d62113e9d7b22f1bddb295cf3afc9da15a4feef5e4d07a6fe1e7961716df` |
| Interne Test-ZIP vor zusätzlichen Berichten und Prüfwerkzeugen | `4f3b6758ff30cc23b21ea8678ed7d836b75fbfc2a2b5a778fd3b157b64389f59` |
| Komponentenabdruck nach `tools/check_pi.py` | `9309cbfcda1186297067cf43eb0ebba1d2e04c7c05f4116656d71a2bb4fee1df` |
| Separates Green-Paket | `36c0ab7cb9eae110c0bb60add1cdcb168dc1b65e6a970a60ff959140c61bee2e` |

Die vollständige Auslieferungs-ZIP enthält zusätzlich die Berichte, den 96-Fälle-Vergleich und die Gemma-Auswertung samt 33 eigenen Prüfungen. Die Integration, Haupttests und GitHub-Prüfung werden beim Packen byteweise mit der geprüften Kopie verglichen. Das separate Green-ZIP bleibt bytegleich. Die Integrationsversion lautet weiterhin 0.2.3. Kein Upload und keine Veröffentlichung.

## Installation und Rückweg

Für den Test auf einem getrennten Docker-System zuerst eine vollständige Sicherung der Konfiguration und des Zustands außerhalb des Systems verwahren. Home Assistant stoppen und den vollständigen Ordner `custom_components/friday_local` aus dem Quellpaket einsetzen. Keine alten Dateien darüberkopieren. Nach dem Start die Freigaben, laufenden Aufträge und gespeicherten Werte prüfen. Für eine Rückkehr den Test-Core stoppen und den früheren Code zusammen mit dem zugehörigen vollständigen Datenstand wiederherstellen. Keine einzelnen Speichereinträge von Hand ändern.

[Speichern, Docker und Wiederherstellung](SPEICHERN-v0.2.3-11.md) · [Getrenntes Green-Labor](GREEN-v0.2.3-15.md) · [Lokaler Modelltest](GEMMA-v0.2.3-15.md)
