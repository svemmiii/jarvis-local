# FRIDAY Local · Green-Labor

Nur auf einem separaten Home Assistant Green mit Testdaten. Kein Produktivgerät, keine fremde Installation. Während der Prüfung teilt sich die App die Hardware mit Home Assistant OS. Ein Test kann das System auslasten. Die Anleitung im App-Ordner heißt `README.md`.

1. Vor dem Versuch Sicherung und Wiederherstellungsschlüssel extern sichern. Nach dem Image-Bau das Testnetz gegenüber Wohnung und Internet sperren. Zugriff vom Testrechner behalten.
2. Unter **Konfiguration** die tatsächlich angezeigten Versionsnummern von Home Assistant OS und Core eintragen. Im Feld `profil` zuerst `vorpruefung` stehen lassen. Nur am dedizierten Green `separates_testgeraet` aktivieren und speichern.
3. Einmal **Starten** wählen. Das Protokoll nennt den Ausgabeordner. Die App endet selbstständig. Der Zustand „Gestoppt“ allein ist kein Prüfergebnis.
4. Über Samba in `app_configs` den Ordner der lokalen App `local_friday_green` öffnen. Gesamten datierten Unterordner einschließlich `Status.json` und `Ergebnisse.md` sichern. Erst nach bestandener Vorprüfung weitere Profile einzeln ausführen.
5. Die Reihenfolge lautet `messreihe`, `kontrolle`, `ressourcen`, `dauerreferenz` und `dauerlauf`. Die letzten zwei Profile benötigen jeweils mindestens 72 Stunden. Bei Überhitzung, Platzmangel oder Problemen **Stoppen**. Einen unterbrochenen Durchlauf als unvollständig archivieren.

Keine HA-Zugangsdaten angeben. Die App installiert FRIDAY nur in temporären Prüfprozessen. Die echte Sprach-, Modell- und Geräteprüfung bleibt separat.
