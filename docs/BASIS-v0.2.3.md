# Referenz und vorab festgelegte Erwartungen

Tag v0.2.2, svemmiii/jarvis-local, Commit 771be8e8ce2ae84c0916022406fc8a380fe3dfb9. Manifest friday_local 0.2.2, config flow Version 1, Store-Version 1, bestehender Schutz gegen gleichzeitigen Legacy-Scheduler. Kein Schemawechsel vorgesehen. CI-Konfiguration und Geheimnisscan vorhanden.
SHA-256 des Git-Archivs 0d892ff30738a6b58f565f1fac4ad68b27777ff9dd8c88cbe62f83fa38b980fd.
Komponentenfingerabdruck 834e57cb823d0653f5aa5c831915651b1ac03e5e3b48611dc2a354202a187b17.
1895 Tests gesammelt unter HA 2026.12.2, davon 3 separate Reaktionstests.

## Vorab festgelegte Erwartungen im synthetischen Testhaushalt

- Grußvarianten lokal und ohne Wirkung beantworten.
- Höfliche und vorangestellte Zielangabe je genau einmal auf diese Lampe ausführen, keine KI.
- Bericht und Hypothese lösen auch nach Ja keinen Dienst aus.
- Freie Bitte um Istzustand an den Interpreter, lokaler Lesezugriff nach Prüfung. Kein freier Antworttext.
- Ungewohnte Bitte um eine Zustandsänderung mit eindeutigem Ziel und Bedeutung nur nach expliziter Bestätigung, genau ein Aufruf. Bei unklarer Bedeutung, Fälschung, fehlendem Recht, verändertem Ziel oder Ablauf keine Wirkung.

Deterministisch erzeugtes Referenzpaket aus 561 Dateien, SHA-256 `18a005e7bd9e5441a516b12800f2ef198e90c1742ae7ac5f1271675a308418e6`. Alle 503 Dateien aus dem bereitgestellten 0.2.2-CI-Fix sind bytegleich. Die 58 zusätzlichen Dateien des veröffentlichten Tags liegen ausschließlich in `custom_components/jarvis_local`. Dieser Ordner bleibt im vollständigen Quellarchiv erhalten. Beim Installationstest wird nur `friday_local` installiert.

## Zusätzliche Sollfälle vor Eingriff in die Notizsuche

- Ein bestätigter eigener Begriff liefert ausschließlich den zugehörigen Fakt. Zwei verschiedene Werte für denselben Begriff lösen eine gezielte Klärung aus.
- Fehlende oder widerrufene persönliche Leserechte geben keinen gespeicherten Wert preis. Die Modellanbindung erhält weder den Fakt noch die persönliche Frage.
- Löschen anhand eines eindeutigen eigenen Schlüssels betrifft nur diesen Fakt. Mehrdeutige oder verneinte Löschungen ändern nichts.
