# Update auf FRIDAY Local v0.2.2

## Von v0.2.1 auf v0.2.2

Arbeitsstand 32 ist eine Testversion. Für HA Container gilt die [Anleitung für den isolierten Raspberry Pi mit vollständiger Sicherung und Wiederherstellung](PI-DOCKER-v0.2.2-32.md). Lasttests nur auf dem getrennten Testsystem mit simulierten Geräten durchführen. Eine praktische Installation folgt anschließend auf einer eigenen Instanz.

Gegenüber Stand 31 ändern sich weder Speicherformat noch Domain, Versionsnummer oder Rechtekonfiguration. Der kurze Timerbezug ist flüchtig. Nach dem Neuladen muss ein abgebrochenes Gespräch neu begonnen werden. Der strenge Wiederholungsschutz nutzt weiterhin 512 Einträge mit 120 Sekunden Gültigkeit. Reine Lesezugriffe werden seit der Kapazitätstrennung gesondert behandelt. [Überlastverhalten](BEDIENUNG-v0.2.2.md#bei-überlast)

1. Sichere den vollständigen zusammengehörigen Stand mit Integration, Konfiguration, Registry, privatem Speicher und bei Bedarf Recorder. Bewahre das bisherige Archiv auf. Prüfe aktive Schaltpläne und Fälligkeiten vor dem Wechsel. Wähle einen Zeitpunkt ohne ausstehende Schaltungen.
2. Halte HA an und ersetze ausschließlich den Ordner `custom_components/friday_local` vollständig. Starte HA. Behalte den vorhandenen Eintrag. Domain, Konfigurationseintrag und vorhandene Speicherschlüssel bleiben gleich. Für diesen Schritt gibt es kein Umbenennungsskript.
3. Prüfe Rechte und Sperren, Gerätezuordnungen, offene Timer und Erinnerungen, bestätigte Angaben, Modelloptionen und Diagnose. Alte Aufträge erhalten rückwirkend keine erfundene Registrierung. Neue Aufträge speichern ergänzende Angaben zur Identität und zum Versand. Beim Neustart kann ein nicht mehr eindeutig belegter Schaltplan als blockiert enden. Prüfe den Verlauf vor einem neuen Auftrag.
4. Eine bereits bewusst aktivierte Automatik bleibt bei unveränderter Verbindung und gültiger Bindung erhalten. Prüfe die exklusive Nutzung vor einem manuellen Modell-Reload. [Weitere Hinweise zur Wartung](BEDIENUNG-v0.2.2.md).
5. Sichere für den Rückweg auch den neuen Stand. Stoppe HA und stelle die zusammengehörige alte Sicherung einschließlich Code und Daten wieder her. Version 0.2.1 akzeptiert die erweiterten Daten neuer Aufträge nicht durchgehend. Ein isolierter Austausch der Python-Dateien ist deshalb ungeeignet. Berücksichtige bereits ausgeführte Aktionen und Fälligkeiten seit der Sicherung, damit sie nicht doppelt ausgelöst werden.

Bei Leuchten, die nur wegen der Wortendung „-glocke“ oder „-glocken“ als geschützt galten, ändert sich die für Freigaben verwendete Kennung. Alte Rechte gelten nicht für die neue Einordnung. Falls du eine solche Leuchte verwenden möchtest, prüfe Ziel und Funktion und bestätige die Auswahl neu. Einträge mit anderen Risikomerkmalen bleiben geschützt.

Noch offene Gesprächsrückfragen gehen beim Neuladen verloren. Kontrolliere nach dem Start zunächst die Liste der bereits gespeicherten Timer und Erinnerungen. Wiederhole eine offene Anweisung nur, wenn der gewünschte Eintrag fehlt.

Die [Laborprüfung](TESTBERICHT-v0.2.2.md) verwendet synthetische Daten. Sie ersetzt keinen Wiederherstellungsversuch deiner eigenen Sicherung.

## Historische Updates auf v0.2.1

## Von v0.2.0 oder v0.1.4 auf v0.2.1

1. Plane die Aktualisierung für eine Zeit ohne fällige Aufträge. Sichere die vorhandene Installation mit Konfiguration, Registry, privatem Speicher und Recorder. Bewahre auch die bisherige Integrationsversion auf. Notiere vor dem Wechsel je ein freigegebenes und ein gesperrtes Ziel sowie offene Timer.
2. Ersetze bei angehaltenem Home Assistant den Ordner `custom_components/friday_local` vollständig durch den gleichnamigen Ordner aus der ZIP. Starte HA wieder. Behalte den vorhandenen Eintrag. Für diese beiden Quellversionen ist kein Umbenennungsskript erforderlich.
3. Vergleiche unter **FRIDAY Local → Übersicht** die Rechte und unter **Timer & Aufgaben** die offenen Aufträge. Eine noch ausstehende Bestandsübernahme wird über **Geräte & Zugriff → Automatische Gerätefreigabe** mit Vorschau bestätigt. Prüfe danach deine bisherigen Sperren.
4. Eine frühere Einwilligung nur für Leuchten bleibt eng begrenzt. Zusätzliche Auswertungen brauchen eine bewusste Auswahl unter **Persönlichkeit & Lernen → Gewohnheiten**. Kontrolliere die eigenen Telefone und Tablets unter **Geräte & Zugriff → Personen & Geräte**. Weitere Schritte stehen in der [Bedienung](BEDIENUNG-v0.2.1.md).
5. Die bisherigen Zeitgrenzen, Schlüssel und Skriptbindungen bleiben gespeichert. Die neue Wartung beginnt deaktiviert. Auch ein bestehendes Stoppskript darf erst nach gesonderter Zustimmung wieder automatisch laufen. Die lokale Datei `.storage/friday_local.maintenance.<Eintrags-ID>` hält die Wartungsfreigabe und den letzten Stand getrennt von persönlichen Daten. Das Zugangstoken wird dort nicht erneut gespeichert.
6. Bei einem Rückweg die zwischenzeitlichen Änderungen und Aufträge prüfen, HA anhalten und den konsistenten alten Stand einschließlich Integration und Daten aus demselben Backup wiederherstellen. Prüfe vor dem Weiterbetrieb Berechtigungen, Fälligkeiten und mögliche zwischenzeitliche Zustellungen. Ein Backup kann auch neuere Änderungen außerhalb von FRIDAY zurücksetzen.

Die folgenden Abschnitte dokumentieren ältere Versionswechsel mit den damals gültigen Menübezeichnungen.

## Von v0.1.4 auf v0.2.0

1. Ein vollständiges Home-Assistant-Backup einschließlich Konfiguration, Registry, persönlichem FRIDAY-Speicher und gegebenenfalls Recorder erstellen. Die v0.1.4-ZIP dazu aufbewahren.
2. Im bestehenden Checkout den Inhalt des neuen Quellarchivs übernehmen. Für die HA-Installation den Integrationsordner `custom_components/friday_local` vollständig austauschen und HA neu starten. Der vorhandene Konfigurationseintrag bleibt zugeordnet.
3. In der Seitenleiste unter **Rechte & Sicherheit** das gewünschte Konto kontrollieren. Für bestehende Geräte die Alltagsregeln und die Bestandsübernahme auswählen, Vorschau lesen und bestätigen. Eine Lesebeschränkung oder Sperre lässt sich für ein einzelnes Gerät gezielt auf Standard zurückstellen.
4. Existierende persönliche Fakten, Timer, Zeitpläne und die Modellkonfiguration prüfen. Neue Zusatzfunktionen verlangen eigene Zustimmungen. Die Auswahl von Primärgeräten und Beziehungen ist an Registry-Identitäten gebunden.
5. Für einen vollständigen Rückweg HA stoppen und das zusammengehörige Backup mit v0.1.4 wiederherstellen. Der ältere Stand kann die neuen Regeleinträge und ergänzten privaten Einstellungen nicht vollständig interpretieren. Eine reine Rückkopie der alten Python-Dateien ist kein geprüfter Daten-Rollback.


## Bisheriger Zwischenschritt von v0.1.3 oder v0.1.2 auf v0.1.4

1. Vor dem Austausch einen Zeitraum ohne unmittelbar fällige Aufträge wählen. Ein konsistentes vollständiges HA-Backup einschließlich Code, Konfiguration und privatem Speicher erstellen und geschützt aufbewahren. Einen bekannten gesperrten Sensor, eine freigegebene Lampe und die Restzeit eines vorhandenen Timers für den Vergleich notieren.
2. HA anhalten, den Ordner `custom_components/friday_local` vollständig durch den gleichnamigen Ordner aus der ZIP ersetzen und HA starten. Eintrag und Daten bleiben liegen. Für diesen Versionsschritt ist kein Migrationsskript nötig.
3. Am bisherigen Eintrag v0.1.4, Modell-ID, Profile und eine bekannte Sperre prüfen. Timer, Zustellbelege und die bestehende Auswahl des Gesprächsagenten kontrollieren. Bei einer laufenden Lieferung empfiehlt sich der Blick auf den Beleg, bevor derselbe Auftrag nochmals erteilt wird.
4. Der Zugang arbeitet zunächst mit den bisherigen Rechten. Für den erweiterten Zugang **FRIDAY Local → Rechte & Sicherheit** öffnen, gewünschte Regeln wählen, **Änderungen prüfen** und die Vorschau bestätigen. Die Vorschau kennzeichnet bisher geeignete unzugeordnete Entitäten mit unklarem Altstatus. Sie bleiben aus der automatischen Regel heraus. Eine solche Quelle lässt sich bei Bedarf einzeln bewusst freigeben. Später neu registrierte geeignete Geräte können die bestätigten Regeln übernehmen.
5. Die bisherigen normalen und kalten Modellfristen bleiben gespeichert. Die neue automatische Strategie gilt lokal ab Werk. Für die bisherige manuelle Strategie im Modellmenü den Automatikschalter ausschalten. Automatik nutzt den längeren Rahmen auch dann, wenn die alte Option für Kaltstart ausgeschaltet war. Kostenpflichtige Anfragen und externe Weitergabe bleiben getrennt.

### Daten und Rückweg

Der bestehende Config Entry und der HA Store `friday_local.<Eintrags-ID>` bleiben auf Datenversion 1. Der zweite Store `friday_local.personal.<Eintrags-ID>` (Version 1) enthält ausdrücklich bestätigte Fakten, persönliche Optionen, zeitgesteuerte Geräteschaltungen und deren Belege. Beide befinden sich unter `.storage`. Die neue Richtlinie wird mit `policy_version` und dem Stichtag im Eintrag gespeichert. Ein erneuter Start erweitert keine Freigaben. Aktive und pausierte Timer sowie Erinnerungen bleiben im bestehenden Store. Bei einem unsicheren Schaltauftrag nach einem Ausfall wird kein versäumter Gerätebefehl nachgeholt.

Für die Rückkehr zu v0.1.3 zuerst offene Zeitaufträge in der Seitenleiste prüfen und beenden, HA anhalten und Code **und** Daten aus demselben vorherigen Backup wiederherstellen. Der alte Code kann die neuen Sperren, privaten Fakten und Zeitaufträge nicht vollständig darstellen. Eine reine Rückstufung des Codes kann den später gewünschten Zugriff verfälschen. Nach der Wiederherstellung bei zunächst deaktivierter Integration abgelaufene Fälligkeiten, Zustellbelege und zwischenzeitlich entzogene Rechte abgleichen. Im Zweifel die Integration deaktiviert lassen, bis fällige Aufträge und Sicherheitsregeln geklärt sind. Neue Einträge und Änderungen seit dem Backup sind im zurückgespielten Stand nicht enthalten. Sicherungen können persönliche Notizen und Zugangsdaten enthalten.

## Ältere Installation mit JARVIS Local v0.1.0 oder v0.1.1

Die folgenden Schritte gelten ausschließlich für den früheren Domainwechsel. Bei neu angelegten persönlichen Aufgaben ist eine Rückkehr über alte Werkzeuge ungeeignet. Den dazugehörigen Sicherungsstand verwenden.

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
