# FRIDAY Local v0.2.3 · Korrektur für die GitHub-Prüfung

## So übernimmst du die Korrektur

Für den bereits korrigierten Stand `265bb6c` reicht das kleine ZIP. Entpacke die Dateien direkt ins Hauptverzeichnis von `svemmiii/friday-local`. Überprüfe vor dem Commit die vier geänderten oder neuen Dateien, insbesondere die versteckte Datei `.gitleaksignore` neben `.gitleaks.toml`. Falls der Browser sie beim Hochladen auslässt, nutze einen lokalen Git-Client. Das vollständige ZIP enthält dieselben Änderungen und alle übrigen Dateien von Arbeitsstand 29.

Erstelle einen neuen Commit und prüfe den dadurch gestarteten Lauf. Das erneute Starten des alten Laufs prüft weiterhin den alten Stand. Es ist weder eine Änderung der Git-Historie noch ein Update der installierten Integration nötig.

## Ursache und Nachweis

Im [ersten Lauf](https://github.com/svemmiii/friday-local/actions/runs/49626746587) lagen Dateien zweier Projekte zusammen. Darunter waren überschriebene Tests und zusätzliche Abhängigkeiten. Der [korrigierte Upload](https://github.com/svemmiii/friday-local/commit/265bb6cf5f8ce2ea53771865717afe631f6666c1) stimmt in allen 1.218 Dateien bytegenau mit dem Quellpaket von Stand 29 überein.

Der [Scanner im Folgelauf](https://github.com/svemmiii/friday-local/actions/runs/49628192786/job/152841707318) prüft auch entfernte Dateien in früheren Commits. Die drei Treffer aus `015c6a0` sind zwei Übersetzungsschlüssel für die CO₂-Lüftung und eine künstliche Kennung für einen Home-Assistant-Test. Die Ausnahmen beziehen sich jeweils nur auf den exakten Commit, Pfad, Regelbezeichner und die Zeile. Keine Verzeichnisse oder Regeln wurden pauschal ausgenommen.

Gitleaks 8.30.1 hat lokal dieselben 14 Commits mit 272.432.601 Byte geprüft. Vor der Korrektur gab es drei Treffer, danach keinen. Bei der Kontrollprobe mit den gleichen Texten in einem anderen lokalen Commit meldete der Scanner alle drei erneut. Der Paketprüfer nimmt die Ausnahmedatei künftig verbindlich ins Quellarchiv auf. Ein neuer Test prüft den unveränderten Inhalt im ZIP und die Beschränkung auf einzelne Fundstellen.

Die Integration, ihre Berechtigungen, das Green-Labor und die Leistungsgrenzen bleiben unverändert. Die Korrektur ist für das Repository bestimmt. Sie ist keine neue Hardwareabnahme oder öffentliche Freigabe.
