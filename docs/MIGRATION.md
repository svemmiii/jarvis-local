# Bestehende Installation auf FRIDAY Local v0.1.2 umstellen

Home Assistant führt `jarvis_local` und `friday_local` als unterschiedliche Integrationen. Das mitgelieferte Werkzeug übernimmt den vorhandenen Einrichtungseintrag einschließlich seiner ID. Die KI-Zugangsdaten, Profil- und Spracheinstellungen stehen in diesem Eintrag. Der private Speicher enthält unter anderem Freigaben, Korrekturen, Timer, Erinnerungen und Anwesenheit. Die Migration bearbeitet Dateien bei angehaltenem Home Assistant. Sie erfordert Python 3.9 oder neuer auf dem Rechner mit dem HA-Konfigurationsverzeichnis.

## Vorbereitung bei HA Container

1. Ein vollständiges Home-Assistant-Backup anlegen und außerhalb des Konfigurationsverzeichnisses aufbewahren. Den bisherigen Integrationsordner zusätzlich bereithalten. Sicherungen können Zugangsdaten enthalten.
2. Das Release-ZIP außerhalb von `/config` entpacken. Auf dem Docker-Host den Quellpfad des nach `/config` gemounteten Verzeichnisses feststellen. Für einen Container namens `homeassistant` zeigt dieser Befehl den Pfad an.

   ```bash
   docker inspect --format '{{range .Mounts}}{{if eq .Destination "/config"}}{{println .Source}}{{end}}{{end}}' homeassistant
   ```

3. Zum entpackten Repository wechseln. Die Pfade in den folgenden Befehlen anpassen. Dieselbe Datei-Identität wie der HA-Prozess oder einen entsprechend berechtigten Administrator verwenden. Bei abweichendem Containernamen den tatsächlichen Namen einsetzen. Einen Zeitpunkt außerhalb unmittelbar fälliger Timer wählen.

   ```bash
   HA_CONFIG=/pfad/zur/ha-konfiguration
   docker stop homeassistant
   cp -a custom_components/friday_local "$HA_CONFIG/custom_components/"
   python3 tools/migrate_domain.py plan --config "$HA_CONFIG"
   ```

   Die Vorschau nennt die betroffenen Speicherdateien. Bei einer Kollision mit einer vorhandenen FRIDAY-Installation bricht das Werkzeug ab. Der Plan setzt genau einen bisherigen Eintrag voraus. Bei einer Neuinstallation direkt die Installationsanleitung verwenden.

4. Den bisherigen Integrationsordner außerhalb von `custom_components` sichern. Die Vorschau sollte nun zum erwarteten Bestand passen. Die Migration erzeugt zuerst einen eigenen privaten Rücksetzpunkt in `.friday-v012-backup`. Ein vorhandenes Sicherungsverzeichnis wird geschützt.

   ```bash
   mv "$HA_CONFIG/custom_components/jarvis_local" "$HA_CONFIG/jarvis_local-v011-sicherung"
   python3 tools/migrate_domain.py apply --config "$HA_CONFIG" --ha-stopped
   docker start homeassistant
   ```

   Erst nach erfolgreichem Abschluss des Python-Befehls starten. Bei HA OS oder einer anderen Installationsart müssen Start und Stopp über die jeweilige Verwaltung erfolgen. Der Python-Befehl benötigt im Wartungsfenster direkten Zugriff auf die Dateien.

5. **Einstellungen → Geräte & Dienste → FRIDAY Local** öffnen. Den bisherigen Eintrag, Modell-ID, Profile und eine bekannte Freigabe prüfen. In der Assist-Pipeline den FRIDAY-Agenten kontrollieren. Danach die Zahl wirksamer Freigaben und die Restzeit eines vorhandenen Timers abfragen. Die Eintrags-ID sowie individuelle Entitäts- und Geräteidentitäten bleiben erhalten. Einen zusätzlichen Einrichtungseintrag anzulegen würde eine zweite Konfiguration erzeugen.

## Was umgestellt wird

Das Werkzeug aktualisiert die Domain des eigenen Eintrags, den privaten Speicherschlüssel, die eigenen Registry-Einträge und deren Verknüpfungen mit Assist-Pipelines. Lediglich die auf diesen Eintrag verweisenden Pipeline-Namen werden angepasst. Ein frei gewählter Gerätename oder eine selbst definierte Entitäts-ID ohne alten Namensbestandteil bleibt nutzbar. Andere Integrationen, die HA-Benutzerverwaltung sowie die ursprüngliche Git-Historie werden beim Vorgang nicht bearbeitet.

Eigene Automationen, Dashboards oder YAML-Skripte können die **alten Diagnose- oder Agenten-IDs** als Text enthalten. Solche Verweise nach der Migration einzeln auf die neuen IDs umstellen. Konfigurationsdateien pauschal zu durchsuchen und blind zu ersetzen kann andere Geräte oder eigene Texte verändern. Bei einem privaten benutzerdefinierten Repository muss nach der vom Eigentümer vorgenommenen GitHub-Umbenennung gegebenenfalls auch dessen Adresse in der Installationsverwaltung aktualisiert werden.

## Rückkehr zur vorherigen Version

- **Direkt nach der Migration, vor Änderungen durch HA.** HA anhalten. Im entpackten Release `python3 tools/migrate_domain.py rollback --config "$HA_CONFIG" --ha-stopped` ausführen. Die Prüfsummen schützen inzwischen geänderte Dateien. Den FRIDAY-Ordner aus `custom_components` herausnehmen und den gesicherten alten Ordner als `custom_components/jarvis_local` zurücklegen. Danach HA starten.
- **Nach bereits erfolgter Nutzung.** HA anhalten, den FRIDAY-Ordner außerhalb von `custom_components` sichern und die alte Integration dorthin als `jarvis_local` zurücklegen. Mit `python3 tools/migrate_domain.py revert --config "$HA_CONFIG" --ha-stopped` den **aktuellen** Bestand zurückübertragen. Erst danach HA starten. Inzwischen abgelaufene oder gelöschte Timer werden dadurch nicht erneut angelegt. Einzelne v0.1.2-Sperren werden für die frühere Version in fehlende Freigaben übersetzt. Die alte Oberfläche kennt weder diese Massenfreigabe-Sperren noch zusätzliche persönliche Profile. Der separate Rücksetzpunkt dieses Vorgangs heißt `.friday-v012-revert`.
- **Bei unterbrochenem Dateischreibvorgang.** HA angehalten lassen. Das Journal enthält die Originaldateien und ihre Prüfsummen. Bei einem abgeschlossenen oder nur teilweise durchgeführten Schreibvorgang lässt sich der Zustand vor der Umstellung mit `rollback` wiederherstellen. Bei einem Rückweg die Option `--backup "$HA_CONFIG/.friday-v012-revert"` angeben. Falls die Prüfung einen unbekannten Zustand meldet, das vollständige HA-Backup in einem Wartungsfenster wiederherstellen.

Für den GitHub-Upload das Archiv in einen bestehenden lokalen Git-Checkout entpacken und den früheren Ordner dort als Entfernung mit aufnehmen. So bleiben die bisherigen Commits erhalten und in der veröffentlichten Version liegt nur die neue Integration.
