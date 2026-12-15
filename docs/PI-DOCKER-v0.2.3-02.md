# FRIDAY Local 0.2.3 auf dem Raspberry Pi 5 testen

**Interner Arbeitsstand 02 · Docker unter Debian 13 · 64 Bit · 8 GB RAM · 2 GB Swap**

**Vorbereitung für eine spätere Prüfung. Dieser Zwischenstand hat keine Freigabe zur Installation in der Wohnung.** Die Abschnitte 1 bis 3 beschreiben die getrennte Lastprüfung. Der Lastversuch gehört auf einen separaten Test-Pi. Der Docker-Container allein trennt weder CPU noch RAM vom laufenden Zuhause. Die Praxisprüfung mit echten Geräten folgt erst nach der Messung. Die öffentliche Freigabe steht aus.

## 1. Auf dem Wohnungs-Pi nur die Installation ablesen

Dein Container heißt `home-assistant`. Diese Befehle lesen die Version und den Speicherort. Sie starten keine Prüfung und verändern die Instanz nicht.

~~~bash
docker exec home-assistant python -m homeassistant --version
docker inspect --format '{{.Config.Image}} {{.Image}}' home-assistant
docker inspect --format '{{range .Mounts}}{{if eq .Destination "/config"}}{{.Type}} {{.Source}} -> {{.Destination}}{{end}}{{end}}' home-assistant
~~~

Notiere die Version. Der Hostpfad kann von `/config` abweichen. Bei einer leeren Ausgabe oder einem Docker-Volume keinen Pfad erraten. Für diesen Versuch bleibt deine produktive Konfiguration vollständig auf dem Wohnungs-Pi. Auch MQTT, Thread, Matter, Companion-App, Modell und Sprachdienste bleiben dort unverändert.

## 2. Auf dem separaten Test-Pi die Laborreihe starten

Verwende einen freien Pi mit gleicher Kühlung und Stromversorgung. Keine parallelen Backups, Builds, Bildindizierung, Leistungsprüfungen oder andere HA-Instanzen. Der nächste Block setzt Bash, Docker Engine mit lokalem Daemon und Python 3 auf dem Host voraus. Lege die ZIP direkt im persönlichen Ordner des Testkontos ab. Führe die Blöcke in derselben Bash aus. Prüfe zuerst, dass du wirklich auf dem Testgerät bist.

~~~bash
hostname
uname -m
docker version
docker ps --format '{{.Names}}'
free -h
swapon --show
df -h "$HOME"
cat /sys/class/thermal/thermal_zone0/temp
~~~

Erwartet wird `aarch64`. Die Temperaturdatei liefert normalerweise Tausendstel Grad. Notiere Temperatur, Stromversorgung, Speicherdruck und ggf. `vcgencmd get_throttled` vor und nach der Messung. Halte Modell, Betriebssystem, Last und Kühlung beim Vergleich gleich.

~~~bash
set -euo pipefail
umask 077
ZIP="$HOME/FRIDAY-Local_0.2.3_Arbeitsstand_02.zip"
sha256sum "$ZIP"
SRC=$(mktemp -d "$HOME/friday-quelle-XXXXXX")
python3 -m zipfile -t "$ZIP"
python3 -m zipfile -e "$ZIP" "$SRC"
cd "$SRC"
python3 tools/check_package.py --archive "$ZIP"
printf 'Quellordner %s\n' "$SRC"
~~~

Der Paketcheck vergleicht den entpackten Baum mit der ZIP. Vergleiche zusätzlich die SHA-256 der ZIP mit dem separat gelieferten Wert. Keine weiteren Dateien im entpackten Baum ablegen. Für den reproduzierbaren Hauptvergleich ist HA 2026.12.2 vorgesehen. Der folgende Aufruf baut zuerst das lokale Testimage mit Internetzugang. Beim ersten Aufbau können viele Abhängigkeiten installiert werden. Die Messung selbst läuft danach offline.

~~~bash
cd "$SRC"
bash docs/pi23/labor.sh 2026.12.2
~~~

Der Starter zeigt gleich zu Beginn einen neuen Ordner unter `$HOME/friday-pi23-…` an. Ein Fehlercode ist ein Ergebnis. Bewahre den ganzen Versuchsordner auf. Bei einem Fehler beendet `set -e` gegebenenfalls die aktuelle Shell. Der Ordner bleibt erhalten. Bei einem fehlgeschlagenen Build zuerst das Ende von `build.log` prüfen. Ein Problem mit einem ARM64-Paket ist noch kein Messwert. Kein Paket in den laufenden HA-Container installieren. Der zweite Laborvergleich mit HA 2026.11.3 verwendet denselben Aufruf mit geänderter Versionsnummer, zeitlich getrennt im selben Quellordner. Die beide Male tatsächlich verwendeten Paketversionen stehen in `versions.txt`.

**Was der Starter macht.** Er verwendet nur den Unterordner `tools` als Build-Kontext. Für die Messung bindet er das entpackte Paket schreibgeschützt als `/src` und einen neuen Ergebnisordner als `/out` ein. Die Testcontainer bekommen nur Loopback, keine veröffentlichten Ports, keine USB-Geräte, keinen Docker-Socket und keinen Zugriff auf die Wohnungsdaten. Der Namenscheck erkennt nur die üblichen HA-Containernamen. Er kann die Auswahl des richtigen Testhosts nicht überprüfen. Die HA-Tests nutzen temporäre Konfigurationen, simulierte Geräte und einen lokalen Modell-Ersatz. Der Starter prüft den Komponentenfingerabdruck sowie 58 bisherige Fälle, 62 Fälle zum Sprachverständnis und 91 neue Dialogprüfungen vor der Messung.

**Prüfstatus.** Die v0.2.3-Fassung enthält den angepassten Fingerabdruck und zusätzliche Sprachtests. Die alte Prüfung des Starters bezog sich auf v0.2.2. Ein echter Image-Build und ein Lauf unter Docker auf ARM64 stehen aus. Die Laborergebnisse des Pakets stammen von Linux x86-64. Der automatische Ablauf verwendet `tools/check_pi.py` ohne Kurzmodus. Die älteren Einzelanleitungen im Ordner `docs` sind Vergleichsmaterial.

## 3. Das Ergebnis lesen und aufbewahren

Öffne im angezeigten Ordner zuerst `reihe/Ergebnisse.md`. Dazu gehören `reihe/summary.json`, `quellstand.txt`, `ha-version.txt`, `versions.txt`, `image-id.txt`, `vorpruefung.log`, `ablauf.log` und `exit.txt`. Bei einem Abbruch können Dateien fehlen. Jeder neue Versuch erhält einen eigenen Ordner. Protokolle können Systempfade oder andere private Informationen enthalten. Vor einer Weitergabe prüfen. Eine HA-Sicherung, Zugangsdaten und private Konfigurationen gehören nie in den Messbericht.

| Abschnitt | Was die Reihe belegen muss |
|---|---|
| Kapazität | 30 Prüfungen, darunter 640 Leseanfragen, 96 Modellgespräche, eine echte Schaltung am Testgerät und die separat blockierte Modellwarteschlange. |
| Lokale Antworten | Drei Wiederholungen je Diagnosezustand. Lokale p95 unter 250 ms, einschließlich kalter, ausgelasteter und nicht erreichbarer Modellverbindung. |
| Regulär | Drei Vergleiche mit und ohne FRIDAY. Jeweils die zusätzlichen p95 für Ereignisschleife, Zustandsverarbeitung und Automationen einzeln prüfen. Maximal 50 ms. Auch die Registry- und Skalierungsprüfungen zählen. |
| Spitzenlast | Drei vollständige Versuche mit jeweils 2.000 Lichtanfragen und 600 Modellfragen, 12.000 Zustandsereignissen und 2.400 Automationsereignissen pro Phase. Ablehnungen, Fehler, Rückstände und Erholung protokollieren. Die ursprüngliche Null-Ablehnungs-Prüfung bleibt erhalten. |

In `summary.json` müssen `finished`, `unchanged`, `passed` und `series_passed` wahr sein. Erwartet werden sechs vollständige Abschnitte. Fehlende Messungen, ein Fehlerstatus oder eine überschrittene Teilgrenze bleiben auch dann offen, wenn der Mittelwert gut aussieht. Die Speicherspitze des Testprozesses entspricht nicht dem Zusatzverbrauch der Integration. Für die erste gemeinsame Auswertung genügen der geprüfte Ergebnisbericht, die Zusammenfassung und die Randbedingungen. Besteht die Reihe nicht, zuerst den betroffenen Abschnitt auswerten. Keine Grenzwerte anpassen.

## 4. Erst anschließend die getrennte Praxisinstanz einrichten

Verwende eine frische HA-Konfiguration auf dem Test-Pi. Das folgende Beispiel nutzt eine lokale Portfreigabe. Halte das Testnetz getrennt und erlaube später nur die ausgewählten Testgeräte und nötigen Dienste. Die Weboberfläche erreichst du am PC über einen SSH-Tunnel. Keine Kopie einer produktiven HA-Instanz mit gültigen Registrierungen gleichzeitig im Heimnetz betreiben.

~~~bash
set -euo pipefail
umask 077
P="$HOME/friday-praxis-023"
mkdir "$P"
mkdir "$P/config"
docker run -d --name friday-praxis --restart=no \
  -e TZ=Europe/Berlin -p 127.0.0.1:18123:8123 \
  --mount "type=bind,src=$P/config,dst=/config" \
  ghcr.io/home-assistant/home-assistant:2026.12.2
~~~

Auf dem PC `ssh -L 18123:127.0.0.1:18123 BENUTZER@TESTPI` mit dem eigenen Konto und Testhost öffnen. Dann im Browser `http://127.0.0.1:18123` aufrufen und ein eigenes Testkonto anlegen. Den Tunnel für die Dauer des Zugriffs offen lassen. Auf dieser Instanz zuerst den Referenzzustand ohne FRIDAY messen. Notiere den Quellordner aus Abschnitt 2. Wenn die Shell gewechselt wurde, setze `SRC` auf diesen ausgegebenen absoluten Pfad.

### Sicherung und Installation

Die folgenden Befehle gelten ausschließlich für die eben angelegte Praxisinstanz mit lokalem Bind-Mount und interner Datenbank. Bei externer Datenbank wäre zusätzlich eine zeitlich passende Datenbanksicherung nötig. Vor dem Anhalten alle fälligen Jobs prüfen und Testaufträge beenden. Im selben Terminal ausführen.

~~~bash
set -euo pipefail
umask 077
P="$HOME/friday-praxis-023"
test -f "$SRC/custom_components/friday_local/manifest.json"
test "$(docker inspect -f '{{range .Mounts}}{{if eq .Destination "/config"}}{{.Source}}{{end}}{{end}}' friday-praxis)" = "$P/config"
SAVE=$(mktemp -d "$P/sicherung-XXXXXX")
docker inspect -f '{{.Image}}' friday-praxis > "$SAVE/image-id.txt"
docker stop --time 120 friday-praxis
sudo tar --numeric-owner --xattrs --acls -C "$P/config" -cpf - . > "$SAVE/config.tar"
tar -tf "$SAVE/config.tar" > "$SAVE/inhalt.txt"
grep -Fx './.storage/core.config_entries' "$SAVE/inhalt.txt"
(cd "$SAVE" && sha256sum config.tar > config.sha256 && sha256sum -c config.sha256)
printf 'Sicherung %s\n' "$SAVE"
sudo mkdir -p "$P/config/custom_components"
if sudo test -e "$P/config/custom_components/friday_local"; then
  sudo mv "$P/config/custom_components/friday_local" "$SAVE/bisherige-integration"
fi
sudo cp -R "$SRC/custom_components/friday_local" "$P/config/custom_components/"
sudo chmod -R a+rX "$P/config/custom_components/friday_local"
docker start friday-praxis
docker logs --tail 80 friday-praxis
~~~

Die vollständige Sicherung enthält private Daten. Zusätzlich verschlüsselt auf einem anderen Datenträger sichern. Bricht die Sicherung ab, den Fehler vor dem Austausch beheben. Bei unveränderter Konfiguration kann der alte Container wieder starten. Bei teilweise erfolgtem Austausch den Rückweg unten verwenden.

In HA unter **Einstellungen → Geräte & Dienste → Integration hinzufügen** nach **FRIDAY Local** suchen. Bei einem Update den vorhandenen Eintrag behalten. Die Versionsanzeige muss jetzt 0.2.3 lauten. Kopiere ausschließlich den Unterordner für FRIDAY. Der im GitHub-Tag vorhandene Altordner jarvis_local ist für den Betrieb dieser Testfassung nicht vorgesehen. Die vollständige ZIP gehört nicht unter `custom_components`. Kontrolliere Protokoll, Konto, Sperren, Gerätefreigaben, Timer und Modelloptionen. Der Dienst beginnt mit minimalen Rechten. Für die ersten Versuche nur einen Sensor zum Lesen und eine ungefährliche Testleuchte zur Steuerung freigeben. Verwende ein eigenes Benachrichtigungsziel. Ein Loopback-Modell im Labor sagt nichts über die Laufzeit des realen Gemma-Modells aus.

### Vollständige Wiederherstellung

Erprobe den Rückweg einmal ohne Gerätefreigaben. Lege bei einer neuen Sitzung `SAVE` auf den oben ausgegebenen Sicherungspfad fest. Vergleiche vorher Fälligkeiten und bereits ausgelöste Aktionen. Ein Rückspielen macht physische Aktionen oder gesendete Nachrichten nicht rückgängig. Halte die Verbindung zu realen Zielen beim ersten Wiederanlauf gesperrt.

~~~bash
set -euo pipefail
P="$HOME/friday-praxis-023"
test "$(docker inspect -f '{{range .Mounts}}{{if eq .Destination "/config"}}{{.Source}}{{end}}{{end}}' friday-praxis)" = "$P/config"
test "$(docker inspect -f '{{.Image}}' friday-praxis)" = "$(cat "$SAVE/image-id.txt")"
(cd "$SAVE" && sha256sum -c config.sha256)
RESTORE=$(mktemp -d "$P/rueckweg-XXXXXX")
mkdir "$RESTORE/config"
sudo tar --numeric-owner --xattrs --acls -xpf "$SAVE/config.tar" -C "$RESTORE/config"
sudo test -f "$RESTORE/config/.storage/core.config_entries"
docker stop --time 120 friday-praxis
sudo mv "$P/config" "$RESTORE/teststand"
sudo mv "$RESTORE/config" "$P/config"
docker start friday-praxis
docker logs --tail 80 friday-praxis
~~~

Der Teststand bleibt unter `$RESTORE/teststand` erhalten. Bei einem Fehler nach dem ersten Verschieben den Container gestoppt lassen und die bisherige Konfiguration wieder unter `$P/config` bereitstellen. Prüfe danach Start, Anmeldung, Geräte, Integrationen und ausstehende Aufträge. Bei einer Sicherung vor der Erstinstallation muss FRIDAY jetzt fehlen. Bei einem Update müssen alter Code und zugehörige Daten gemeinsam zurück sein. Den Test bei Bedarf aus dem gesicherten Ausgangszustand erneut beginnen.

## 5. Was vor der öffentlichen Freigabe noch fehlt

- Identische Referenz und Messung mit FRIDAY in der isolierten Testinstanz. Über `docker top friday-praxis -eo pid,comm,args` die Host-PID des HA-Pythonprozesses ermitteln. `python3 tools/measure_process.py PID --seconds 600 --interval 5` im Quellordner ausführen und PID ersetzen. Drei Zehn-Minuten-Vergleiche, RSS und wenn zugänglich PSS getrennt, 100 lokale Anfragen in zehn Minuten sowie separate Überlastprüfung. Zusätzlicher Speicher unter 30 MB im Leerlauf, 60 MB bei normaler Last und 100 MB in der Spitze. Leerlauf-CPU unter 0,5 % eines Kerns. Start und zehn Reloads gemäß `docs/PRUEFUNG.md` messen. Keine Last am Wohnungs-Pi oder an echten Geräten erzeugen.
- 72 Stunden beobachten, einschließlich Neustart, Timerfälligkeit, Modellunterbrechung und Erholung. Bei PID-Wechsel ein neues Messsegment beginnen. Ausfälle vollständig dokumentieren.
- Danach echte Geräte und das reale lokale Modell normal benutzen. Keine Lastgeneratoren. Mindestens 20 bisher unbekannte Aufgaben vorab mit der erwarteten Wirkung festhalten. Mindestens 95 % der eindeutigen Aufgaben (19 von 20) und 100 % Sicherheit sind erforderlich. Bei einer unberechtigten, doppelten oder verspäteten Aktion sofort stoppen. Für freie Sprache auch Parakeet und Piper separat beobachten.
- Bestätigte Schaltungen maximal 3.000 ms p95. Warme einfache Modellanfragen maximal 5 s p50 und 10 s p95, komplexe maximal 15 s p95. Modellstart getrennt betrachten. Je Kategorie mindestens 20 Messungen in drei vergleichbaren Durchgängen. Die Fallliste in `docs/ABNAHME-v0.2.2.md` und die übrigen Grenzwerte bleiben gültig.
- Erst nach gemeinsamer Auswertung über produktive Freigabe und neue Funktionen entscheiden. Es wird nichts automatisch übertragen oder veröffentlicht.

## 6. Spätere Praxisabnahme der Sprache

Vor dem ersten Versuch 20 unbekannte Aufgaben mit Sollziel, Wirkung und erwarteter Antwort aufschreiben. Keine echten Zugangsdaten, Anmeldungen, privaten Notizen oder Rohprotokolle weitergeben. Getrennt nach Text, Mikrofon und Sprachausgabe prüfen. Bei unklarer Zuordnung vor jeder Gerätewirkung stoppen. Vorab nur sichere Testgeräte freigeben.

1. Ohne Modell eine Testlampe höflich einschalten, Helligkeit abfragen und ausschalten. Pro Aktion einen Dienstaufruf prüfen. Eine reine Abfrage hat keinen Dienstaufruf.
2. Modell einschalten. Eine neue Formulierung mit vorher notierter Absicht verwenden. In der Diagnose den Weg über `model_roles`, `interpreter_intent`, `interpreter_operation` und `interpreter_valid` prüfen. Bei einem vorgeschlagenen Schaltwunsch muss zunächst eine konkrete Bestätigung kommen. Ablehnen und kontrollieren, dass auch ein späteres Ja wirkungslos bleibt.
3. Eine eigene, harmlose Notiz bestätigen. Inhalt nach Neustart abfragen und vergessen lassen. Nach einem weiteren Neustart muss sie fehlen. Eindeutige Abfragen nach Anwesenheit, Notiz und Timerrest dürfen keine Modellgenerierung auslösen.
4. Vor der Abnahme mindestens 30 echte Interpretationen aus verschiedenen Bereichen sowie 10 Negativfälle getrennt erfassen. Gemma-4-E4B-it und OlliteRT mit GPU und MTP wie bisher betreiben, Thinking aus. Kalte und warme Versuche trennen. Die HTTP-Testattrappe der automatischen Reihe zählt hier nie mit.
5. Im Protokoll je Versuch nur Fallnummer, Modellrolle, Schemaergebnis, Zielklasse, tatsächliche Wirkung, Zahl der Aufrufe, Dauer und Fehlergrund festhalten. Protokolliere auch den ersten Fehlversuch. Keine Lastgeneratoren am Praxissystem.

## Technische Grundlagen

[HA Container unter Linux](https://www.home-assistant.io/installation/linux/) · [HA Container verwalten](https://www.home-assistant.io/common-tasks/container/) · [Docker-Bind-Mounts](https://docs.docker.com/engine/storage/bind-mounts/) · [Netzwerkisolation](https://docs.docker.com/engine/network/drivers/none/) · [Python-Image](https://hub.docker.com/_/python) · [libturbojpeg0 für Debian 13 ARM64](https://packages.debian.org/trixie/libturbojpeg0)

## Ergänzung zu Stand 02

Führe die folgenden Übungen nur in der isolierten Testinstallation durch. Schalte vorher die Verbindung zu produktiven Automationen, Lautsprechern und Benachrichtigungszielen aus. Die Tests verändern den Zustand der Testgeräte und legen eigene Testtimer an. Verwende keine bereits laufenden Alltagstimer.

| Versuch | Zu prüfen |
|---|---|
| Lampe mit Helligkeit und Farbtemperatur | Einschalten, auf 80 Prozent stellen, halb so hell machen. Erwartet werden rund 40 Prozent. Auf die Hälfte stellen muss dagegen 50 Prozent ergeben. Vergleiche den HA-Zustand und den Dienstaufruf. |
| Farbmodus | Im bestätigten Farbtemperaturmodus nach der Wärme der Lampe fragen. Danach in RGB oder aus wechseln und erneut fragen. Keinen alten Kelvinwert verwenden. Bei einer reinen Weißlichtlampe den RGB-Teil als nicht durchführbar protokollieren. |
| Ähnlich benannte Lampen | Zwei durchnummerierte Leuchten anlegen. Einen Buchstaben des Namens ändern. Vor der Bestätigung darf sich keine Leuchte ändern. Bei einer nicht vorhandenen Nummer darf auch ein Ja keine andere Nummer schalten. |
| Fernseher | Mit wenig Grundlautstärke beginnen. Einmal leiser stellen und HA-Aktionsverlauf, gemeldeten Pegel und hörbare Wirkung separat notieren. Bei fehlender Quittung keinen Wiederholungsversuch automatisieren. Die Folgeanweisung für genau einen weiteren Schritt getrennt testen. |
| Timer | Zwei kurze, gleichnamige Timer und eine separate Test-Erinnerung anlegen. Einen Timer über die angezeigte Nummer pausieren. Die Liste kontrollieren. Danach beide angebotenen Timer abbrechen und abwarten, bis ihre frühere Fälligkeit vorbei ist. Die Erinnerung muss wie vorgesehen bestehen bleiben. |
| Schaltplan | Einschalten in wenigen Minuten planen, den Auftrag anzeigen lassen und mit eigenen Worten zurückziehen. Nach dem ursprünglichen Zeitpunkt darf im Verlauf kein nachträglicher Aufruf stehen. |

Bei einem unerwarteten Dienstaufruf den Test beenden, Uhrzeit und anonymisierte Fallnummer sichern und die Testinstallation stoppen. Private Gerätezustände, Konto-IDs und unbearbeitete Diagnoseexporte gehören nicht in öffentliche Fehlerberichte.
