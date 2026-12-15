# Entwicklungstests und Messprotokoll

**Ab v0.2.3 Stand 03 gilt [Home Assistant Green unter HAOS](GREEN-v0.2.3-08.md) als Referenz.** Die folgenden Docker- und Pi-Schritte bleiben für frühere Messungen und optionale Vergleiche erhalten.

[Aktueller Prüfbericht 0.2.2](TESTBERICHT-v0.2.2.md#arbeitsstand-32) · [Getrenntes Docker-Labor](PI-DOCKER-v0.2.2-32.md) · [Prüfbericht für v0.2.1 mit A01–A45, B01–B60 und C01–C48](TESTBERICHT-v0.2.1.md) · [Frühere Prüfung von v0.1.4](TESTBERICHT-v0.1.4.md)

## Tests wiederholen

Eine temporäre HA-Konfiguration dient als Testwohnung. Der Testbenutzer, seine Geräte und die Zustellziele entstehen für den jeweiligen Test. Die lokale Vorprüfung benötigt Python 3.14.2 oder neuer aus der Reihe 3.14 und eine Linux-Umgebung. Der CI-Runner verwendet Ubuntu 24.04. Zusätzliche Abhängigkeiten der HA-Standardkomponenten sind auf dem Runner für die isolierte Testinstallation erforderlich.

```bash
python3.14 -m venv .venv
source .venv/bin/activate
python -m pip install 'homeassistant==2026.12.2' -r tools/test-requirements.txt
python tools/test_requirements.py > /tmp/friday-test-deps.txt
python -m pip install -r /tmp/friday-test-deps.txt
python -m ruff check .
python -m mypy custom_components/friday_local/model.py
python -m pytest -q -n 2 --dist=load --maxschedchunk=4 --max-worker-restart=0 --durations=15 --ignore=tests/test_responsiveness.py --cov=custom_components.friday_local --cov-branch --cov-report=term-missing --cov-fail-under=90
python -m coverage report --precision=2 --fail-under=100 --include="*/friday_local/access.py,*/friday_local/admin.py,*/friday_local/config_flow.py"
python -m pytest -qs -p no:cov tests/test_responsiveness.py
```

Für die zweite Umgebung dieselben Schritte mit Core 2026.11.3 wiederholen. Die CI verwendet diese beiden Versionen. Ruff prüft den Python-Code, Mypy vorerst den Typvertrag des Datenmodells. Die Coverage-Ausgabe weist fehlende Zweige aus. Die CI verlangt mindestens 90 % kombinierte Abdeckung und 100 % für access.py, admin.py sowie config_flow.py. Die Abdeckung weiterer Module und die hardwarebezogenen Abnahmekriterien stehen im Testbericht. Die Matrix bei neuen HA-Versionen einschließlich verfügbarer Vorabversion aktualisieren.

Hassfest läuft bei jedem Workflow-Durchlauf. Die HACS-Prüfung läuft bei öffentlichen Repositories. Der lokale Hassfest-Lauf dieser Version ist im Testbericht dokumentiert. Die Marketplace-Prüfung benötigt die endgültigen GitHub-Metadaten einschließlich Beschreibung, Themen und Release gemäß den aktuellen Katalogregeln. Der Secret-Scan durchsucht die eingecheckte Historie. Dependency Review untersucht Abhängigkeitsänderungen in Pull Requests und benötigt den GitHub-Dependency-Graph. Der Teststand eines ZIPs und der Lauf eines auf GitHub veröffentlichten Workflows werden im Testbericht getrennt ausgewiesen.

[Home Assistant – Custom Integration veröffentlichen](https://contributors.home-assistant.io/marketplace/guides/integrations/) · [Validierung](https://contributors.home-assistant.io/marketplace/reference/validation/)

## Was der Kurzbenchmark misst

Der Test richtet 1.000 synthetische, ausdrücklich zum Lesen freigegebene Entitäten ein. Ein Licht erhält zusätzlich die manuelle Steuerfreigabe. Vier Anfragen wärmen den Prozess auf. Alle 104 Anfragen verwenden dieselbe Gesprächs-ID. Ein separater Test öffnet bis zu 64 unabhängige Sitzungen und erwartet bei erschöpfter Kapazität für die nächste eine begründete Ablehnung. Anschließend prüft der Laufzeittest über die öffentliche Conversation-API 25 Durchgänge mit je einer CO₂-Abfrage, einem Raumvergleich, einem Lichtbefehl und einer Statusabfrage. Jede Antwort wird auf den erwarteten Inhalt kontrolliert. Der Schaltvorgang verwendet den HA-Servicebus sowie eine simulierte, direkt im Prozess bestätigte Zustandsänderung. Der Test prüft null Modellaufrufe und p95 unter 250 ms pro Kategorie. Der Median und das 95. Perzentil (nächsthöherer Rang) erscheinen als JSON in der Testausgabe. STT, TTS, Funklatenz und ein reales Modell gehören in den gesonderten Gerätetest.

## Ressourcenabnahme auf dem Referenz-Pi

Verwende einen separaten Testrechner mit synthetischen Registrierungen und isolierten Zielen. Die produktive Konfiguration bleibt auf dem Wohnungs-Pi. HA-Version, externe Dienste, Zahl der Entitäten und Hardwareprofil für beide Durchläufe gleich halten. Pro Zustand drei Wiederholungen mit identischer Aufwärmphase messen. In jedem Durchlauf dieselbe laufende HA-Prozess-ID vom Host verwenden. Bei HA als Hauptprozess des Containers ermittelt `docker inspect --format '{{.State.Pid}}' <Containername>` die PID. Bei einem Init-Prozess im Container die PID des Python-HA-Prozesses per `docker top` ermitteln.

```bash
python3 tools/measure_process.py HA_PID --seconds 600 --interval 5
```

`HA_PID` durch die numerische Prozess-ID ersetzen. Der Helfer liest Prozessdaten aus Linux-procfs. CPU entspricht einem Anteil an einem CPU-Kern. RSS und PSS erscheinen in KiB. Für PSS braucht das ausführende Konto Lesezugriff auf `smaps_rollup`. Ein fehlender PSS-Wert erscheint als `null`. Der beobachtete Spitzenwert ist die höchste Stichprobe im angegebenen Intervall. Aufwärmzeit und die Prozesse externer Sprachdienste separat erfassen.

| Messung | Durchführung und Auswertung |
|---|---|
| Idle | Je zehn Minuten mit und ohne FRIDAY, mindestens drei Durchläufe. Differenzen in RSS/PSS und CPU ausweisen. Ziel unter 30 MB und 0,5 % eines Kerns. |
| Normal-/Spitzenlast | 100 lokale Anfragen über zehn Minuten. Separater Lauf mit gefüllter Providerwarteschlange, Timeout, konkurrierendem Lichtbefehl und Registry-Änderungen. Ziele für zusätzliches RAM unter 60 bzw. 100 MB. |
| Start | Je drei Kaltstarts mit und ohne Integration. Dasselbe HA-Bereitschaftssignal verwenden und Median der Zusatzdauer gegen 1 s prüfen. |
| Reload und Dauerlauf | Zehn Reloads, fünf Minuten Ruhe, danach Aufgaben-, Listener-, Dateideskriptor- und Speicherstände vergleichen. Über 72 Stunden einen Neustart, Timerfälligkeiten und einen Provider-Ausfall mit Wiederkehr einbeziehen. |
| Voice und Modell | Dasselbe physische Voice PE, dieselbe STT-/TTS-Pipeline und dieselbe Modell-ID. Je 20 Sprachbeispiele und Warm-/Kaltzeiten getrennt messen. Gerät, Firmware, beobachtete Wirkung und nicht verfügbare Funktionen protokollieren. |
| Releasevergleich | Unterschiede über 10 % bei einer P05-Kennzahl begründen. Das erste Release setzt die Referenz erst mit den bestandenen Hardwareläufen. |

Der 72-Stunden-Verlauf kann mit konstantem Speicherbedarf in eine neue CSV geschrieben werden. Auf dem Docker-Host liefert `docker top friday-praxis -eo pid,comm,args` die PID des Home-Assistant-Pythonprozesses. In den folgenden Befehl dessen PID einsetzen. Losgelöst davon einen Vergleichslauf mit demselben HA-Zustand und deaktivierter Integration erfassen.

```bash
python3 tools/measure_process.py HA_PID --seconds 259200 --interval 60 --series friday-72h.csv
```

Jede Zeile enthält vergangene Zeit, Prozess-CPU-Ticks, RSS und soweit lesbar PSS. Bei einem geplanten HA-Neustart nach dem Neustart eine neue Datei mit der neuen PID beginnen und beide Zeitabschnitte im Abnahmeprotokoll zuordnen. Die CSV bleibt auch bei Unterbrechung bis zur letzten geschriebenen Stichprobe lesbar. Ein paralleler Lastwechsel anderer Integrationen gehört als Ereignis ins Protokoll.

Die Prozessmessung umfasst Home Assistant insgesamt. Der Vergleich zweier sonst identischer Durchläufe schätzt den Zusatzbedarf der Integration. Geräte- und Freigabeprüfungen stehen im Entwicklungsauftrag unter T01–T96.

## Kurzprobe mit Voice PE und OlliteRT

Den CO₂-Sensor im Bereich Wohnzimmer im Eigentümerprofil und für das gebundene Sprachgerät zum Lesen freigeben. Im Assist-Textchat „Wie hoch ist das CO₂ im Wohnzimmer?“ eingeben und den Wert mit dem Sensorzustand in HA vergleichen. Dieselbe Frage mit Parakeet und Piper am Voice PE sprechen. Für die Ein-Sekunden-Frage vom Ende der Frage bis zum **ersten hörbaren Wort** messen. 20 Durchgänge mit Uhrzeiten und der p95-Zeit dokumentieren. Unter **Einstellungen → Sprachassistenten → ⋮ → Debug** den Durchgang nach Uhrzeit auswählen. Dort sind Spracherkennung, Verarbeitung und Sprachausgabe einzeln sichtbar. [Assist-Debugansicht](https://www.home-assistant.io/voice_control/troubleshooting/)

1. Zwei freigegebene Testlampen in Wohnzimmer und Küche einschalten. „Schalte das Licht im Wohnzimmer aus“ sagen, danach „Und die Küche?“. Die Küche muss an bleiben. „Nur den Zustand“ muss den aktuellen HA-Zustand nennen. Im zweiten Durchlauf „Auch ausschalten“ sagen und den einzelnen Schaltvorgang im Logbuch prüfen.
2. „Stelle bitte einen Timer für 7 Minuten“ und „Timer für 10 Sekunden, bitte“ sprechen. Namen und Fälligkeit prüfen, auf die kurze Ansage warten und den langen Timer beenden. Im deutschen Assist-Textdialog zusätzlich „Timer für 1.000 Sekunden“ eingeben. Erwartete Dauer sind 16 Minuten und 40 Sekunden. Im zweiten Raum einen freigegebenen Raumtimer abfragen.
3. Das vereinbarte Hörfenster nutzen, die Folgefrage stellen, dann eine laufende Antwort mit „Stopp“ unterbrechen. Ruhe- und Wachzustand getrennt prüfen. Bei Piper die gehörte Lautstärke am Aufstellort protokollieren.
4. Den OlliteRT-Server auf dem Tablet beenden. Von einem gebundenen Gerät ohne Modellstart-Freigabe eine Wissensfrage stellen. Der Server muss beendet bleiben. Beim einzeln freigegebenen Gerät dieselbe Frage stellen und im Skriptverlauf den einmaligen Start prüfen. Zeit bis zur Antwort, Zwischenmeldung und Ergebnis am Tablet festhalten.

## Browserprüfung

Der Workflow führt die Freigabeverwaltung mit Playwright Core 1.65.2 in Chromium aus. Eine feste Testantwort ersetzt den authentifizierten WebSocket-Transport für den Browsertest. Die Backend-Freigaben werden separat in einer echten HA-Testinstanz geprüft.

```bash
npm install --no-save --no-package-lock playwright-core@1.65.2
npx playwright-core install chromium
node tests/ui/rights.cjs
```


## Archiv und Eventloop prüfen

Aus dem Repository-Stamm erstellt `python tools/check_package.py --build FRIDAY-Local_0.1.0_GitHub.zip` ein neues Quellarchiv. `--archive DATEI.zip` prüft Größe und Inhalt jeder Datei gegen den Quellbaum und kontrolliert unter anderem die konsistente Version, die Workflow-Datei und deutsche und englische Sprachkataloge.

Der Eventloop-Test vergleicht dieselbe HA-Instanz ohne, mit, mit und ohne FRIDAY. Erfasst werden ein regelmäßiges Zeitsignal, Zustandsereignisse und Aktionen einer HA-Automation. Die Höchstgrenze beträgt 50 ms **zusätzliche p95-Verzögerung** je Messgröße. Ein zweiter Test misst bei 8.000 Freigaben die längste Unterbrechung des Zeitsignals während einzelner Geräte- und Wissensfragen. Er gibt verstrichene Zeit und CPU-Zeit des Eventloop-Threads getrennt aus.

Die Ursachenanalyse läuft auf einem Linux-Testsystem mit der CPython-Standardereignisschleife über folgenden Befehl.

```bash
FRIDAY_LATENCY_AA=1 FRIDAY_LATENCY_DETAIL=1 python -m pytest -qs -p no:cov tests/test_responsiveness.py -k event_loop
```

`baseline_control` führt alle vier Messphasen mit entladenem FRIDAY aus. Die JSON-Ausgabe schlüsselt für verspätete Automationsaktionen die Zeit bis zur tatsächlichen Ereignisauslösung (`before_emit_ms`) und die Zeit von dort bis zur Aktion (`after_emit_ms`) auf. Zusätzlich erscheinen zeitlich überlappende Callbacks, Wartezeiten des Betriebssystems über die angeforderte Dauer hinaus und Garbage-Collection-Pausen. Mit `FRIDAY_LATENCY_DETAIL=1` werden auch Aufrufe der HA-Zustandsverwaltung sowie der Rechte- und Profilaktualisierung zeitlich erfasst. Verschachtelte Zeiten überlappen sich. Für die Aufzeichnung allein auf Callback-Ebene genügt `FRIDAY_LATENCY_TRACE=1`. Die Zusatzmessung ist auf den Testprozess begrenzt. Beim Referenzvergleich auf dem Pi auch HA-Version, aktive Integrationen, parallele Last und die Messwerte ohne FRIDAY mitprotokollieren. Tritt die Verzögerung dort wieder auf, kann der HA-Profiler während eines eigenen kurzen Durchlaufs ein Zeitprofil erstellen. [HA-Profiler](https://www.home-assistant.io/integrations/profiler/)


## Zusatzprüfungen für v0.1.3

Die normale Suite enthält die neuen HTTP-, Profil-, Messwert- und Gesprächsfälle. Für eine Einzelprüfung in der Testumgebung den folgenden Ausschnitt ausführen. Für die Migration wird zusätzlich ein separat entpackter Originalstand v0.1.2 benötigt. Die Testskripte verwenden temporäre Testdaten.

```bash
python -m pytest -qs tests/test_v013_*.py tests/test_websocket.py
python tools/test_migration_ha.py --base /pfad/zur/entpackten-v0.1.2
python -m pytest -qs -p no:cov tests/test_v011_scale.py tests/test_benchmark.py tests/test_v013_measurements.py::test_two_profiles_411_reads tests/test_responsiveness.py
```

[Ergebnisse, Reproduktionswege und offene Geräteabnahme](TESTBERICHT-v0.1.3.md)

## Reproduzierbare Zusatzprüfungen für v0.1.2

In einer für die oben genannten HA-Tests eingerichteten Python-Umgebung aus dem Repository starten. Die Migrationsprobe erwartet einen separat entpackten, unveränderten Quellstand v0.1.1. Sie erstellt eine temporäre Testwohnung und führt die beiden Domains in getrennten Python-Prozessen aus.

```bash
python tools/test_migration_ha.py --legacy /pfad/zum/entpackten-v0.1.1-repository
python -m pytest -qs tests/test_v012.py tests/test_v012_power.py tests/test_v012_migration.py
python -m pytest -qs -p no:cov tests/test_v011_scale.py tests/test_benchmark.py tests/test_responsiveness.py
python tools/bench_idle.py --seconds 60
```

Der letzte Befehl erzeugt unter Linux zwei frische HA-Prozesse mit identischen 2.921 synthetischen Registrierungen. Der zweite Prozess lädt FRIDAY, vergibt 84 Lesefreigaben und führt zwölf Abfragen aus. CPU wird während einer ruhigen Messphase ohne wiederholtes Auslesen von Prozessspeicherdaten ermittelt. Auf echter Hardware bleibt anschließend das längere Messverfahren erforderlich. [Messwerte und Einschränkungen](TESTBERICHT-v0.1.2.md)

## Zusätzliche Prüfungen für v0.1.4

Mit `python -m pytest -qs tests/test_v014*.py` die neuen Funktions- und Fehlertests wiederholen. Die Recorder-Fixture startet eine isolierte HA-Instanz mit SQLite. Die Modelltests verwenden HTTP auf Loopback. Die realen Wartezeiten sind Teil der Prüfung. Die interaktive Seitenleiste hat zusätzlich einen Chromium-Test in `tests/ui/rights.cjs`. Hardware, Migration und Dauerbetrieb sind im [Testbericht](TESTBERICHT-v0.1.4.md) getrennt ausgewiesen.
