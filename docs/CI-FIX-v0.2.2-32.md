# Arbeitsstand 32 · GitHub-Prüfung vom 13. Dezember 2026

**Der Fehler liegt in der Bewertung eines dokumentierten SHA-256-Werts.** Alle 50 Meldungen im [Lauf 49151001109](https://github.com/svemmiii/jarvis-local/actions/runs/49151001109/job/151197610227) betreffen dieselbe berechnete Dateiprüfsumme. Keiner dieser 50 Treffer ist ein Zugangsschlüssel. Die Untersuchung bezieht sich auf den geprüften Commit und die eingesetzten Regeln.

## Für den vorhandenen GitHub-Stand

1. Das vollständige Archiv lokal entpacken. In seinem Hauptverzeichnis liegt die Datei `.gitleaks.toml`. Der führende Punkt gehört zum Namen.
2. Für den gemeldeten Fehler genügt es, diese eine Datei im Hauptverzeichnis des Repositorys neben `README.md` als neuen Commit hinzuzufügen. Wenn der Browser die Datei beim Hochladen ausblendet, in GitHub **Add file → Create new file** verwenden. Den exakten Namen angeben und den gesamten Inhalt der lokalen Datei einfügen.
3. Unter **Actions** den neu gestarteten Lauf prüfen. Beim Wiederholen des alten Laufs verwendet GitHub weiterhin den alten Commit. Die Historie muss nicht geändert werden. Eine Neuinstallation von Home Assistant ist für diese Korrektur nicht erforderlich.

Die vollständige ZIP enthält zusätzlich eine aktualisierte Paketprüfung, die die Konfigurationsdatei beim erneuten Packen mit aufnimmt. Dazu kommen diese Dokumentation, die Verweise darauf und der neue Archivname in der [Pi-Anleitung](PI-DOCKER-v0.2.2-32.md). Die FRIDAY-Komponente entspricht einschließlich Übersetzungen und Oberfläche bytegenau dem geprüften Arbeitsstand 32. Die zusätzliche ältere JARVIS-Komponente im GitHub-Repository gehört nicht zum FRIDAY-Quellarchiv. Sie blieb bei den Vergleichsläufen im lokalen Git-Klon erhalten.

## Ausgangsbefund

Der [betroffene Commit](https://github.com/svemmiii/jarvis-local/commit/871e90afb99b40c220f317af8e3df83d23f4fa49) enthält alle 501 Dateien von Stand 32 unverändert. Die beiden GitHub-Jobs für HA 2026.11.3 und 2026.12.2 bestanden mit jeweils 1.892 Haupttests sowie drei gesonderten Zeitprüfungen. Auch die Oberfläche und die Marktplatzprüfung waren erfolgreich. Die Prüfung der Abhängigkeiten wurde bei diesem Ereignis übersprungen.

Die GitHub-Ausgabe des Jobs `secrets` zeigte 50 Treffer und den Fehlercode 1. Die lokale Wiederholung mit dem im Workflow festgelegten, per SHA-256 geprüften Gitleaks 8.30.1 lieferte dieselbe Anzahl und denselben Umfang der untersuchten Git-Daten. Der redigierte Bericht ordnete alle 50 Treffer dem aktuellen Commit und der Regel `generic-api-key` zu. Die ältere Historie verursachte keine dieser 50 Meldungen.

Die Regel erkennt das Wort `access` im Dateinamen und die lange Zeichenfolge hinter dem JSON-Schlüssel. In 25 Berichten von `PRUEFLAEUFE-v0.2.2-08.json` bis `PRUEFLAEUFE-v0.2.2-32.json` steht dieser Wert mehrfach für verschiedene Testläufe. Für jede Fundstelle wurde die gesamte JSON-Zeile mit dem tatsächlich berechneten Wert aus [access.py](../custom_components/friday_local/access.py) verglichen.

~~~text
89b421b8e35d083356bc091af9252f2d7b3a416dac4393b9c4fa3a4007cfb34e
~~~

## Reichweite und Gegenproben

Die [Konfiguration](../.gitleaks.toml) erbt die Standardregeln. Die Ausnahme verlangt gleichzeitig die Regel `generic-api-key`, einen der 25 exakt begrenzten Berichtspfade und die vollständige JSON-Zeile mit dem ursprünglichen Dateischlüssel und genau dem verifizierten SHA-256-Wert. Ein zukünftiger Bericht oder eine neue Prüfsumme fällt außerhalb dieser Ausnahme. Es gibt keine pauschale Ausnahme für Dokumentation, Commits, Dateiendungen oder Schlüsseltypen. Der Scan der gesamten Historie und sein Fehlerstatus bleiben im [Workflow](../.github/workflows/validate.yml) unverändert.

| Lokale Prüfung mit Gitleaks 8.30.1 | Ergebnis |
|---|---|
| Unveränderter GitHub-Stand einschließlich Historie | 50 Treffer und Exitcode 1 |
| Ursprüngliche Dateien als Verzeichnis | 50 Treffer |
| Erster Konfigurationsentwurf | 50 Treffer in der Historie und 49 im Verzeichnis. Ein von Gitleaks mitgelieferter führender Zeilenumbruch war nicht berücksichtigt. |
| Sauberer Klon mit genau einem zusätzlichen lokalen Commit für die Konfiguration | 0 Treffer und Exitcode 0, auch mit allen lokalen Referenzen |
| Zwölf synthetische Prüfzeilen in einem getrennten lokalen Testrepository | Ohne die Konfiguration zwölf Treffer. Mit der Konfiguration bleiben alle zehn abweichenden Fälle erkennbar. Ausschließlich die zwei exakten Referenzzeilen sind ausgenommen. |
| Dieselben Testdateien anschließend entfernt | Der Historienlauf erkennt weiterhin alle zehn abweichenden Fälle. |

Zu den Gegenproben gehörten ein anderer Wert an genau derselben Stelle, ein geänderter Feldname, zusätzlicher Text, ein anderer Schlüssel, weitere Dateien, Berichte 07 und 33 sowie eine andere Version. Die Testdaten waren künstlich erzeugte Prüfsummen. Kein Klartextfund und keine Rohprotokolle aus dem Scanner wurden in dieses Archiv aufgenommen.

## Lokal nachprüfen

Im Hauptordner eines vollständigen Git-Klons mit Gitleaks 8.30.1 ausführen. Für einen reinen ZIP-Auszug ist nur der Verzeichnistest möglich. Bei einem neuen Befund keine Ausnahme hinzufügen, bevor die jeweilige Fundstelle geprüft ist.

~~~bash
sha256sum custom_components/friday_local/access.py
gitleaks git --redact --no-banner .
gitleaks dir --redact --no-banner .
python3 tools/check_package.py
~~~

Die lokalen Gegenproben sind keine erneute GitHub-Ausführung. Es wurde nichts veröffentlicht. Für die Produktfreigabe gilt weiterhin der [Abnahmestand 32](FREIGABE-v0.2.2-32.md).

[Gitleaks 8.30.1 und Konfiguration](https://github.com/gitleaks/gitleaks/blob/v8.30.1/README.md) · [GitHub zum Wiederholen von Läufen](https://docs.github.com/en/actions/how-tos/manage-workflow-runs/re-run-workflows-and-jobs)
