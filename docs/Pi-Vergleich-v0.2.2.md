# Home Assistant auf dem Pi 5 unter Last vergleichen

Dieser Versuch misst, wie sich FRIDAY auf die Verzögerung von Home Assistant auswirkt. Er verwendet ausschließlich Testgeräte, eine temporäre HA-Konfiguration und einen Modellserver auf der Loopback-Adresse. Der Versuch ändert keine produktive Konfiguration. Er erzeugt absichtlich hohe Last. Verwende dafür ein isoliertes Testsystem mit Python 3.14 und genügend freiem Speicherplatz. Auf dem Testgerät sollten während der Messung keine weiteren Lasttests, Backups oder Updates laufen. Ein parallel laufender produktiver HA-Server kann die Messung beeinflussen und selbst Verzögerungen erfahren.

## Vergleich für Stand 32

Für den aktuellen Stand die [Docker-Anleitung](PI-DOCKER-v0.2.2-32.md) verwenden. Der [Starter](pi32/labor.sh) ruft den unveränderten vollständigen Plan mit drei regulären Vergleichen und drei Spitzenversuchen auf. Die Abnahmekriterien umfassen auch die getrennten Ressourcen- und Langzeitmessungen. Die folgenden Abschnitte dokumentieren frühere Versuche und Diagnosemöglichkeiten. Sie sind keine weiteren Pflichtaufrufe für den ersten Test.

[Messwerte aus der Hauptsuite](LEISTUNG-v0.2.2-32.md) · [Geräte und Modell](ABNAHME-v0.2.2.md)

## Vergleich für Stand 31

Die [Vorbereitung](#vorbereitung) führt zum Standardlauf mit drei Spitzenversuchen. Der folgende Block zeigt den Standardlauf und die ergänzenden Prüfungen im bereits eingerichteten, isolierten Testsystem. Führe den Standardlauf nur einmal pro Ausgabeordner aus. Jeder erneute Lauf erhält einen neuen Ordner.

~~~bash
python tools/check_pi.py --output ../friday-pi-31
python -m pytest -qs -p no:cov tests/test_v022_scheduling.py tests/test_v022_admission.py
python -m pytest -qs -p no:cov tests/probe_fairness_022.py
python tools/diagnose_p07.py --pairs 2 --sections --output ../friday-pi-31-diagnose
python -m pytest -qs -p no:cov tests/probe_large_turns_022.py
~~~

Die zweite Zeile nach dem Standardlauf prüft die Reaktion auf eine Serie von Lichtabfragen. Für beide Wege muss die Ausgabe mit `FAIR31` genau 64 Aufrufe und 64 vor der jeweiligen Antwort bearbeitete Rückrufe melden. `marker_p95_ms` enthält die Wartezeit einer bereits zur Ausführung bereiten HA-Aufgabe. Die Antwortzeit von FRIDAY steht separat in `answer_p95_ms`. Die Prüfung verwendet ausschließlich die Testleuchte, ohne Schaltauftrag an ein echtes Gerät.

Die abschließenden Diagnosebefehle grenzen langsame Automationen und den Test mit 8.000 Freigaben ein. Die Detailmessung verlangsamt den Ablauf selbst. Werte daher den Standardlauf mit seinen ursprünglichen Kriterien aus und behalte auch Fehlversuche. Die Ausgabe `GRANTS28` enthält die CPU-Zeit je Anfrage, die Anzahl vorausgewählter Ziele sowie beobachtete Speicherbereinigungen. Der Name der Ausgabe entspricht dem Zeitpunkt der Einführung des Werkzeugs.

[Folgen für HA und Vergleichsmessungen](LEISTUNG-v0.2.2-31.md) · [Überlast mit voller Modellwarteschlange](#vergleich-für-stand-29) · [Geräte und Rechte](#vergleich-für-stand-30) · [Praxistest](ABNAHME-v0.2.2.md)

## Vergleich für Stand 30

Der [Standardlauf](../tools/check_pi.py) umfasst alle drei Spitzenmessungen. Die [Vorbereitung](#vorbereitung) unten endet bereits mit diesem Lauf. In einer eingerichteten, isolierten Testumgebung lauten die Befehle im entpackten Hauptordner wie folgt.

~~~bash
python tools/check_pi.py --output ../friday-pi-30
python -m pytest -qs -p no:cov tests/test_v022_live_metadata.py tests/test_v022_registry.py
python -m pytest -qs -p no:cov tests/probe_catalog_022.py
~~~

Verwende einen neuen Ausgabeordner. Die Ergebnisse der beiden Zusatzbefehle erscheinen im Terminal. Sie ändern die erste Auswertung nicht. Der zweite Befehl prüft die Gerätezuordnung und Rechte. Der dritte misst gezielt die Zeit pro Vorgang. Die Zeile mit `CATALOG30` enthält je 25 Gruppen mit 100 Aufrufen. Die Einheit ist hier die Mikrosekunde. Die Antwortzeiten in den HA-Lastprüfungen stehen dagegen in Millisekunden. Vergleiche beide HA-Versionen getrennt und wiederhole die Messungen unter denselben Bedingungen.

Die [Messergebnisse](LEISTUNG-v0.2.2-30.md) dokumentieren auch die Versuche mit Stand 29. Der zusätzliche [Test unter kombinierter Überlast](#vergleich-für-stand-29) gehört weiterhin zum Prüfumfang. Die Eignung für das Zielgerät erfordert zusätzlich den [Praxistest](ABNAHME-v0.2.2.md).

## Vergleich für Stand 29

Für Stand 29 gilt der unveränderte Standardlauf aus Stand 28. Er enthält alle drei Spitzenmessungen. Die folgenden Befehle setzen eine [eingerichtete Testumgebung](#vorbereitung) voraus. Verwende je Messung einen neuen Ausgabeordner. Die beiden Zusatzmodule prüfen anschließend separat die neuen Sprachformen, Rechteentzug, Mehrfachzustellung und die Kombination aus voller Modellwarteschlange und vollem Wiederholungsschutz.

~~~bash
python tools/check_pi.py --output ../friday-pi-29
python -m pytest -qs -p no:cov tests/test_v022_english_orders.py tests/probe_addressed_022.py
~~~

Bei 32 bestandenen Zusatzprüfungen stehen in den beiden Zeilen mit `ADDRESSED29` jeweils vier Schaltungen, vier ausgeführte Modellaufrufe und 512 exakte Einträge. Zu diesem gezielten Überlastversuch gehören genau eine Ablehnung an der Modellwarteschlange und eine Ablehnung bei ausschließlich geschützten Einträgen. Im separaten Spitzenversuch mit 2.600 Anfragen gilt weiter das Ziel von null Ablehnungen.

Die [Labormessungen](LEISTUNG-v0.2.2-29.md) enthalten den Vergleich mit Stand 28. Bei einer Grenzüberschreitung bleibt das Ergebnis erhalten. Eine nachfolgende [Zusatzdiagnose](#vergleich-für-stand-27) darf die Messung ergänzen.

## Vergleich für Stand 28

Der [Prüflauf](../tools/check_pi.py) benötigt das vollständige entpackte Projekt in der [separaten Testumgebung](#vorbereitung). Der folgende Aufruf bezieht sich auf das frühere Paket.

~~~bash
python tools/check_pi.py --output ../friday-pi-28
~~~

Verwende einen neuen Zielordner, auf dem du Schreibrechte hast. Das Werkzeug überschreibt keine vorhandene Messung. Es installiert keine Integration in einem laufenden Home Assistant und benötigt keine Anmeldung an einer echten Instanz. Der Abbruch mit Strg+C beendet den gemeinsamen Vordergrundlauf. Das letzte abgeschlossene Ergebnis bleibt im Ordner. Eine abgebrochene Reihe ist unvollständig.

### Ablauf und Auswertung

| Schritt | Last und Prüfung | Zu beachten |
|---|---|---|
| Kapazität | 30 Prüfungen mit unter anderem 640 lokalen Leseanfragen, 96 Modellgesprächen und einer anschließenden Geräteaktion | Die getrennte Überlastprüfung füllt den Modellpfad mit einer laufenden Anfrage und vier Wartenden. |
| Lokale Antwortzeiten | 1.000 Testziele, je drei Wiederholungen mit und ohne Diagnose, zusätzlich Kaltstart, volle Modellwarteschlange und Offlinefall | Das lokale p95 muss unter 250 ms bleiben. |
| Reguläre Last | Drei frische Prozesse mit jeweils drei Reaktionstests | Die zusätzliche HA-Verzögerung und die Thread-CPU-Zeit bei 8.000 Freigaben unterliegen getrennten 50-ms-Prüfungen. |
| Spitzenlast | Drei getrennte Versuche mit je 2.000 Lichtfragen und 600 Modellfragen | Pro aktiver Reihe sind 2.400 Automationsereignisse und 12.000 Zustandsereignisse vorgesehen. Keine Ablehnungen in diesem festgelegten Spitzenversuch. |

Allein die vier Abschnitte je Spitzenversuch beanspruchen insgesamt mindestens sechs Minuten für die drei Versuche. Hinzu kommen Startzeiten und alle übrigen Prüfungen. Währenddessen keine weiteren Testprogramme starten. Die angezeigte Prozess-CPU und der maximale RSS des Testprogramms enthalten die HA-Testinstanz und den Prüfaufwand. Für die zusätzlichen Ressourcen gelten die [gesonderten Vergleichsmessungen](PRUEFUNG.md#ressourcenabnahme-auf-dem-referenz-pi).

- **Ergebnisse.md** enthält die Übersicht. Negative Differenzen können bei langsamer Referenz entstehen. Beurteile die absoluten Werte mit.
- **summary.json** enthält die Messwerte, die Versionen und die Prüfsummen. Eine vollständige erfolgreiche Standardreihe erfordert `finished`, `unchanged` und `series_passed` jeweils auf `true`. Selbst eine erfolgreiche Reihe belegt nur diese synthetischen Prüfungen.
- **Einzelprotokolle** bleiben für die lokale Fehlersuche erhalten. Sie können Pfade und Hinweise zum Testsystem enthalten. Für die Auswertung reichen zunächst die Übersicht und die zusammengefasste JSON-Datei nach Durchsicht. Das Werkzeug lädt keine Berichte hoch.
- **Fehler** führen zu einem Fehlerstatus. Weitere Schritte werden auch nach einer fehlgeschlagenen Messung versucht. Eine gekürzte Laborprobe mit `--single-peak` hat immer `series_passed=false`. Sie kann keinen Wiederholungsnachweis liefern.

Wenn bei 8.000 Freigaben eine Grenze überschritten wird, lässt sich anschließend mit `python -m pytest -qs -p no:cov tests/probe_large_turns_022.py` der Ablauf separat aufzeichnen. Die Zeile `GRANTS28` enthält die Auswahlgröße, Pausen und die längste CPU-Zeit je Anfrage. Diese Diagnose kann das Zeitverhalten beeinflussen. Sie wiederholt den Test mit neuer Messung und kann die Ursache eines früheren Ausreißers allein nicht beweisen.

Die ältere Anleitung beschreibt die Einzelbefehle und die zusätzliche Untersuchung von Verzögerungen. Für Stand 28 ist der gemeinsame Prüflauf der Einstieg.

## Vergleich für Stand 27

Verwende nach der Vorbereitung pro Versuch ein neues Verzeichnis. Führe die Reihen nacheinander auf der isolierten Testinstanz aus. Wiederhole die Spitze mindestens dreimal mit getrennten Ausgabeverzeichnissen. Die Zusatzdiagnose folgt nach den regulären Vergleichen.

~~~bash
python tools/check_capacity.py --output ../kapazitaet-27
python tools/measure_p07.py --plan regular --output ../regulaer-27
python tools/measure_p07.py --plan peak --output ../spitze-27-1
python tools/diagnose_p07.py --pairs 3 --output ../diagnose-27
~~~

Das [Diagnosewerkzeug](../tools/diagnose_p07.py) startet je Paar zwei eigene Prozesse. Es wechselt die Reihenfolge zwischen FRIDAY und einer Vergleichsmessung mit entladenem Eintrag. Die Datei `summary.json` enthält auch fehlgeschlagene Läufe. Die vollständigen lokalen Testprotokolle können Systempfade enthalten. Vor einer Weitergabe prüfen. Bei unvollständigen Messungen oder einem fehlgeschlagenen Test meldet das Werkzeug einen Fehlerstatus.

Nur für eine getrennte Fehlersuche kann der letzte Aufruf in einem weiteren neuen Verzeichnis mit `--sections` erfolgen. Das aktiviert zusätzliche Zeitmarken für ausgewählte Codezeilen unter Python 3.14. Diese Messung kann selbst erhebliche Verzögerungen erzeugen. Ihre Werte gehören nicht in die reguläre Abnahme. Hinweise zur Methode geben die Python-Dokumentationen zu [Speicherbereinigung](https://docs.python.org/3.14/library/gc.html#gc.callbacks) und [lokalen Ereignissen](https://docs.python.org/3.14/library/sys.monitoring.html) sowie der [HA-Leitfaden zur Ereignisschleife](https://developers.home-assistant.io/docs/asyncio_blocking_operations/).

## Vorbereitung

Notiere Hardware, Kühlung, Stromversorgung, freien Arbeitsspeicher, Betriebszustand und laufende Dienste. Für einen direkten Vergleich der beiden Arbeitsstände müssen das Pi-Modell, die Testdaten, die HA-Version und die weiteren Lasten gleich bleiben. Die Laborläufe verwendeten Python 3.14.10 und HA 2026.12.2. Auf 2026.11.3 liefen die regulären Messungen und ein Spitzenversuch separat. Prüfe bei der Installation, ob die benötigten Pakete für ARM64 verfügbar sind. Der hier beschriebene Pi-Ablauf ist vorbereitet. Eine Durchführung auf einem Pi ist noch offen.

Im entpackten Hauptordner in einer getrennten Linux-Testumgebung ausführen. Für native Abhängigkeiten können ein C/C++-Compiler und die Systembibliothek libturbojpeg nötig sein. Die Installation der Testabhängigkeiten braucht eine Internetverbindung.

```bash
python3.14 -m venv .venv
source .venv/bin/activate
python -m pip install 'homeassistant==2026.12.2' -r tools/test-requirements.txt
python tools/test_requirements.py > .venv/ha-test-deps.txt
python -m pip install -r .venv/ha-test-deps.txt
python tools/check_pi.py --output ../friday-pi-31
```

Für die erweiterte Dauerlastprüfung kann anschließend `python tools/measure_p07.py --plan reference --output ../pi-referenz-31` ausgeführt werden. Der [Messablauf](../tools/measure_p07.py) startet je Versuch einen frischen Python-Prozess. Der Referenzplan dauert bereits durch seine Lastphasen mindestens 24 Minuten. Er kombiniert drei unveränderte Kurzprüfungen und je drei längere Versuche mit vier verschiedenen Konfigurationen. Dabei wechselt die Reihenfolge der Konfigurationen. Jeder Durchgang bleibt im Ergebnis erhalten. Eine fehlgeschlagene Messung führt am Ende zu einem Fehlerstatus. Verwende je Messreihe ein neues Ausgabeverzeichnis.

| Konfiguration | Erste und letzte Phase | Beide mittleren Phasen |
|---|---|---|
| control | FRIDAY entladen | FRIDAY ebenfalls entladen. Diese A/A-Kontrolle zeigt die Streuung. |
| sustained | FRIDAY entladen | FRIDAY geladen, normale Diagnose aus |
| diagnostic | FRIDAY entladen | FRIDAY geladen, normale Diagnose an |
| split | FRIDAY entladen | FRIDAY geladen, Diagnose aus. Der Modellserver läuft während aller vier Phasen in einem getrennten Prozess. |

Die Integration ist für die anfängliche Vorbereitung installiert. Für jede Referenzphase wird der Eintrag entladen und sein Zustand geprüft. Das misst den Unterschied zwischen geladenem und entladenem Eintrag innerhalb einer HA-Testinstanz. Für den separaten Vergleich von RAM, Start und Leerlauf in zwei frischen Prozessen siehe [Ressourcenprüfung](PRUEFUNG.md) und [Leerlaufversuch](../tools/bench_idle.py).

## Ergebnisse lesen

Die Datei `summary.json` enthält Softwareversionen, Prüfsummen, Einzelergebnisse und Phasendaten. Die privaten Protokolle enthalten unter Umständen lokale Pfade und technische Angaben. Prüfe sie vor einer Weitergabe. Die zusammengefasste Messdatei enthält weder die Modelltexte noch produktive Gerätewerte. Prüfe zuerst, ob alle Läufe vollständig sind und den Status 0 haben.

- Jede lange Phase dauert 30 Sekunden und enthält 6.000 Zustandsereignisse und 1.200 geplante Automationen. Pro Bedingung werden jeweils zwei Phasen zu 2.400 Automationen zusammengefasst. Einzeldauern umfassen auch Verspätungen vor der Auslösung. Alle geplanten Ereignisse werden nachgeholt.
- Die Dauerlast enthält je Phase zwölf neue Modellgespräche und 200 Abfragen des Lichtzustands im selben Lichtgespräch. Der Testserver wartet jeweils 75 ms. Referenz und aktive Phase erhalten dieselben Modellanfragen. Keine Grenzwerte oder Sitzungszähler werden während der Belastungsphasen geändert.
- Vergleiche je Durchgang unter `results` die p50-, p95-, p99- und Maximalwerte von `automation`, `state_listener` und `heartbeat`. Die Differenz der p95-Werte steht in `delta_ms`. Jede dieser drei Differenzen darf höchstens 50 ms betragen. Negative Werte können dadurch entstehen, dass die Vergleichsphase langsamer war. Ein einzelner hoher Maximalwert ist gesondert relevant.
- Unter `phases` trennen `before_emit` und `after_emit` die Wartezeit bis zur Auslösung und die anschließende Verarbeitung. Prüfe Überlappungen mit Speicherbereinigung, lange Rückrufe sowie die CPU-Zeit von Prozess und Hauptthread. Verschachtelte Zeiten überlappen sich. Die CPU-Zeit des separaten Testservers steht in `server_ms`. Diese fehlt bei gemeinsamem Prozess, weil sie in dessen Gesamtzeit enthalten ist.

## Zusätzliche Belastungsprobe

```bash
python tools/measure_p07.py --plan peak --output ../pi-spitzenlast-12
```

Diese Probe behält auch die hohe Anfragerate des bisherigen Kurztests über alle 30 Sekunden bei. Jede aktive Phase sendet 300 neue Modellfragen und 1.000 Lichtabfragen. FRIDAY verwaltet höchstens 32 Gespräche gleichzeitig und merkt sich bis zu 512 Anfragekennungen für 120 Sekunden. Ab Stand 23 kann FRIDAY bestimmte abgeschlossene Abfragen kompakter speichern. Eine Ablehnung zählt in dieser historischen Vergleichsprüfung weiterhin als Fehlschlag. Der Test läuft bei einer regulären Auslastungsmeldung bis zum Ende weiter und dokumentiert die erste betroffene Anfrage und die Auslastung. Nach einer Ablehnung gibt es keinen ersatzweisen Modellaufruf. Die Referenz hat dann mehr HTTP-Aufrufe. Aus den Laufzeiten dieses Überlastfalls allein lässt sich daher kein fairer Geschwindigkeitsvergleich ableiten.

Der Plan `regular` führt nur den unveränderten Kurztest dreimal aus. Der Plan `short` vergleicht bei dessen ursprünglicher Anfragerate dreimal Diagnose aus, Diagnose an und A/A mit erweiterter Zeitmessung. Der Langzeittest über 72 Stunden sowie die Prüfung mit realem Modell und Sprachhardware bleiben eigenständige Schritte.

## Vergleich für Stand 26

Referenz ist Stand 25. Jeweils dieselbe HA- und Python-Version, Prozessoraffinität, Kühlung und Geräteanzahl verwenden. In einer eigenen Testumgebung ohne produktive Konten und ohne konkurrierende Testaufträge messen. Die bestehenden Programme `measure_p07.py` und `check_capacity.py` bleiben unverändert. Für jedes Paket unter einem eigenen Pfad speichern.

~~~bash
python tools/check_capacity.py --output ../pi-kapazitaet-26
python tools/measure_p07.py --plan regular --output ../pi-regulaer-26
python tools/measure_p07.py --plan peak --output ../pi-spitze-26
python -m pytest -qs -p no:cov tests/test_v022_public_reply.py tests/test_v022_recorder_capacity.py
~~~

Die [Zusatzdiagnose](LEISTUNG-v0.2.2-26.md#reproduktion) hilft bei auffälligen Latenzen. Jede Zeitmessung und die Erfassung des Speicherbedarfs getrennt ausführen. Die Speicherbereinigung bleibt in ihrer normalen Konfiguration aktiv. Über die Abnahme entscheiden die ursprünglichen Grenzwerte und alle Wiederholungen einschließlich der Fehlversuche.

## Vergleich für Stand 25

Vergleichspaket ist Arbeitsstand 24. Gleiche HA-Version, gleiche Lastprofile und unveränderte Grenzwerte verwenden. Die 30 Kapazitätsprüfungen sind gegenüber Stand 24 unverändert. Zwischen den Lastläufen dürfen keine Funktionsprüfungen, Backups oder weiteren Messprogramme laufen. Die Sprachprüfung separat starten.

~~~bash
python tools/check_capacity.py --output ../pi-kapazitaet-25
python -m pytest -qs -p no:cov tests/test_v022_clear_requests.py
~~~

Die Prüfungen verwenden temporäre Testinstanzen. Für einen ausführlichen Vergleich gelten der Ablauf und die Zeitgrenzen im folgenden Abschnitt. Die [Laborergebnisse](LEISTUNG-v0.2.2-25.md) dokumentieren auch Durchläufe mit Nebenlast.

## Kapazitätsprüfung für Stand 24

Nach der Einrichtung der getrennten Python-Umgebung genügt für den kurzen Kapazitätstest im entpackten Hauptordner dieser Befehl.

~~~bash
python tools/check_capacity.py --output ../pi-kapazitaet-24
~~~

Verwende einen neuen Ordner pro Lauf. [Das Skript](../tools/check_capacity.py) ruft die HA-Testumgebung mit simulierten Geräten auf. Es braucht keinen Zugriff auf die laufende HA-Instanz und verwendet keine privaten Konfigurationsdateien. In `summary.json` stehen Plattform, Version, Prüfsummen, 30 Einzelbewertungen und die Messwerte für 640 lokale Leseanfragen, 96 neue Modellgespräche und eine Schaltung. `result.xml` und `run.log` dienen der lokalen Fehlersuche. Bei einem Fehler bleiben die vorhandenen Ergebnisse erhalten.

1. Prüfe zuerst `passed` und die 30 Einzelergebnisse. Erforderlich sind 640 korrekte Leseantworten, 96 Modellantworten und genau ein Schaltaufruf. Die Warteschlangenprüfung blockiert den simulierten Transport und prüft parallel am echten Warteschlangencode eine aktive Erzeugung und vier Wartende. Nur die nächste zusätzliche Modellfrage soll an der vollen Warteschlange scheitern.
2. Führe für beide Fassungen auf demselben freien Testgerät die Pläne `regular`, `peak` und `reference` mit jeweils eigenen Ergebnisverzeichnissen aus. Wiederhole die Einzelmessung `peak` mindestens dreimal je Fassung. Der Kapazitätstest selbst benötigt Stand 24. Benutze für den Vergleich mit Stand 23 die unveränderte Spitzenprüfung aus dem jeweiligen Paket.
3. Bewerte die Grenzen getrennt. Das lokale p95 muss unter 250 ms bleiben, die zusätzliche p95-Verzögerung je HA-Messgröße bei höchstens 50 ms und eine bestätigte Schaltung im kontrollierten Test bei höchstens 3.000 ms. Je Laststufe müssen alle 2.400 Automationsereignisse und 12.000 Zustandsereignisse erfasst werden. Vergleiche die Zahl tatsächlich beantworteter Fragen vor dem Zeitvergleich.
4. Die Größe der Python-Datenstrukturen ist kein Prozessmesswert. Prüfe die Differenzen für RAM und CPU mit gleich konfigurierten Testinstanzen und dem [Ressourcenverfahren](PRUEFUNG.md). Die bisherigen Budgets bleiben bestehen. Die getrennten Versuche mit echtem Modell, Sprache, Geräten und über 72 Stunden bleiben erforderlich.

Die 18 zusätzlichen Fälle verwenden virtuelle Geräte. Sie prüfen unter anderem 540 Restzeitfragen mit anschließendem Abbruch, die exakte Restzeit beim Pausieren und den letzten wiederverwendbaren Platz bei gleichzeitig eintreffenden Schaltbefehlen. Ein Prüffall verschiebt ausschließlich die simulierte Uhr des FRIDAY-Timers. Alle HA-Fristen und die Lasttests verwenden weiterhin ihre ursprünglichen Uhren.

### Aufwand langer Gespräche messen

Diese Zusatzmessung läuft nach den Lastversuchen einzeln. Für die spätere Auswertung reichen die Zeilen mit der Kennung `CHAT24`. Jede Zeile enthält die Zeitmessungen von vier Abschnitten mit je 250 Anfragen.

~~~bash
python -m pytest -qs -p no:cov tests/probe_chat_windows_022.py
~~~

Die Prüfung wiederholt 1.000 Lichtfragen mit einer und mit 40 Gesprächskennungen. Sie schreibt keine privaten Nachrichten in das Ergebnis. Die p95-Werte dieser Diagnose haben eine andere Bezugsgröße als die Verzögerung von Automationen und ersetzen keine Abnahme.

### Timer mit echter Wartezeit nachprüfen

Der gesonderte Dialogtest stellt einen Ablauf aus dem ZIP-Test von Stand 23 mit 625 ms zusätzlichem Abstand nach. Er gehört zum Laborvergleich und verändert die unveränderte Spitzenprüfung nicht. Die 30 Standardprüfungen vergleichen die Sekundenübergänge mit einer kontrollierten Uhr. Der separate Versuch mit echter Wartezeit kann bei einem stark ausgelasteten System auch mehr als eine Sekunde Abstand erreichen. Die Zeile `CLOCK24` zeigt den gemessenen Abstand, die beiden Antworten und die gespeicherte Restzeit.

~~~bash
python -m pytest -qs -p no:cov tests/probe_clock_delay_022.py
~~~

## Kapazitätsprüfung für Stand 23

Der folgende historische Aufruf bezieht sich auf das Paket von Stand 23. Im aktuellen Paket gilt die Prüfung mit 30 Ergebnissen weiter oben.

Nach der Einrichtung der getrennten Python-Umgebung genügt für den kurzen Kapazitätstest im entpackten Hauptordner dieser Befehl.

~~~bash
python tools/check_capacity.py --output ../pi-kapazitaet-23
~~~

Verwende einen neuen Ordner pro Lauf. [Das Skript](../tools/check_capacity.py) ruft die HA-Testumgebung mit simulierten Geräten auf. Es braucht keinen Zugriff auf die laufende HA-Instanz und verwendet keine privaten Konfigurationsdateien. In `summary.json` stehen Plattform, Version, Prüfsummen, zwölf Einzelbewertungen und die Messwerte für 640 lokale Leseanfragen, 96 neue Modellgespräche und eine Schaltung. `result.xml` und `run.log` dienen der lokalen Fehlersuche. Bei einem Fehler bleiben die vorhandenen Ergebnisse erhalten.

1. Prüfe zuerst `passed` und die zwölf Einzelergebnisse. Erforderlich sind 640 korrekte Leseantworten, 96 Modellantworten und genau ein Schaltaufruf. Die Warteschlangenprüfung blockiert den simulierten Transport und prüft parallel am echten Warteschlangencode eine aktive Erzeugung und vier Wartende. Nur die nächste zusätzliche Modellfrage soll an der vollen Warteschlange scheitern.
2. Führe für beide Fassungen auf demselben freien Testgerät die Pläne `regular`, `peak` und `reference` mit jeweils eigenen Ergebnisverzeichnissen aus. Wiederhole die Einzelmessung `peak` mindestens dreimal je Fassung. Der Kapazitätstest selbst benötigt Stand 23. Benutze für den Vergleich mit Stand 22 die unveränderte Spitzenprüfung aus dem jeweiligen Paket.
3. Bewerte die Grenzen getrennt. Das lokale p95 muss unter 250 ms bleiben, die zusätzliche p95-Verzögerung je HA-Messgröße bei höchstens 50 ms und eine bestätigte Schaltung im kontrollierten Test bei höchstens 3.000 ms. Je Laststufe müssen alle 2.400 Automationsereignisse und 12.000 Zustandsereignisse erfasst werden. Vergleiche die Zahl tatsächlich beantworteter Fragen vor dem Zeitvergleich.
4. Die Größe der Python-Datenstrukturen ist kein Prozessmesswert. Prüfe die Differenzen für RAM und CPU mit gleich konfigurierten Testinstanzen und dem [Ressourcenverfahren](PRUEFUNG.md). Die bisherigen Budgets bleiben bestehen. Die getrennten Versuche mit echtem Modell, Sprache, Geräten und über 72 Stunden bleiben erforderlich.
