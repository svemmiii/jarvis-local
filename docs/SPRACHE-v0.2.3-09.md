# Alltagssprache und Modellprüfung · Stand 09

## Was bei einer Rückfrage geschieht

„Schalte das Fensterlicht ein.“ → „Ist sie immer noch an?“ → „Mach sie bitte wieder aus.“ Die Zwischenfrage liest den tatsächlichen Zustand der zuvor bestätigten Lampe. Die letzte Operation wird verworfen. Ein neuer eindeutiger Befehl für dieselbe Lampe kann den Bezug nutzen. Der leere Kontext eines anderen Gesprächs genügt dafür nicht.

„Wie hell und wie warm leuchtet sie?“ Bei einer Testlampe mit 153 von 255 Helligkeitsstufen und aktivem Weißmodus antwortete FRIDAY mit 60 % und 3670 Kelvin. Beide Angaben stammen aus demselben HA-Zustand. Bei RGB, ausgeschaltetem Licht, unklarer Rückmeldung oder ungültigen Werten darf keine alte Farbtemperatur als aktueller Wert ausgegeben werden. Die [HA-Dokumentation zu Leuchten](https://contributors.home-assistant.io/core/entities/light/) ordnet den Kelvinwert dem Farbtemperaturmodus zu. Die [Gesprächs-API](https://contributors.home-assistant.io/core/internals/conversation-api/) beschreibt die Zuordnung über die Gesprächs-ID.

„Ich hätte sie gerne einen Tick dunkler.“ Für eine aktive, bestätigte dimmbare Lampe kann das lokale Modell eine kleine Änderung vorschlagen. FRIDAY gleicht Richtung, Gerätebezug und Bedeutung mit der Eingabe ab. Bei 80 % ergeben fünf Prozentpunkte weniger einen Vorschlag von 75 %. Erst wenn der Nutzer diesen Vorschlag in einem neuen Gesprächsschritt bestätigt, darf FRIDAY schalten. Der zuvor gelesene Helligkeitswert wird erneut geprüft, auch nach einer Wartezeit auf die Geräteausführung. Bei einer zwischenzeitlich veränderten Helligkeit entfällt die Ausführung. Ein echter Gerätezustand kann sich nach der letzten HA-Prüfung natürlich noch ändern.

„Bring das Fensterlicht auf eine Leuchtkraft von 37 Prozent.“ → „Nein, lieber 42 Prozent.“ → „Ja.“ Der geänderte absolute Wert ersetzt den ersten Vorschlag. Die ursprüngliche Frist verlängert sich dabei nicht. Die Korrektur löst eine neue Rückfrage aus. Ein bereits vor dieser Rückfrage eingetroffenes Ja darf sie nicht beantworten. Die neue Korrekturmöglichkeit gilt nur für einen offenen absoluten Helligkeitsvorschlag mit einer eindeutigen Ganzzahl von 1 bis 100. Bei „Ja, aber 55 Prozent“ oder „Lieber 33 Prozent?“ wird nichts ausgeführt. Die bisherigen direkten Gerätepfade bleiben getrennt.

## Entwicklungsdaten und Ergebnisse

Die folgende Tabelle beschreibt reproduzierbare Regressionen. Der erste Lauf der zweiten Reihe erfolgte nach der Änderung der lokalen Lesefragen. Das Offline-Szenario enthielt einen Testfehler. Es fragte ein Attribut einer simulierten Methode ab, obwohl die echte Offline-Instanz einen Aufrufzähler hat. Der jetzige Test verlangt bei dieser Instanz null lokale und null kostenpflichtige Aufrufe.

| Reihe | Erste Beobachtung | Letzter Test |
|---|---|---|
| 88 deutsche Lampendialoge | 37 bestanden, 51 fehlgeschlagen | 88 bestanden. 29 Fragen nach Eigenschaften, sechs Schaltzustände, 16 kleine Anpassungen, 21 Gegenproben, sieben unvollständige Zustände und neun Kontextgrenzen. |
| 106 Prüfungen der Modellanbindung | 53 bestanden, 53 fehlgeschlagen, darunter der Testfehler | 106 bestanden. Im Zwischenlauf war der Artikel in „Setz bei ihr bitte die Helligkeit auf 61 Prozent“ als weiterer Gerätebezug gewertet worden. |
| Sechs zusätzliche Korrekturfälle | Als zusätzliche Absicherung erstellt | Sechs bestanden, darunter zwei fast gleichzeitige Zustimmungen, zuvor eingegangene Zustimmung, abgelaufene Zustimmung, geänderte Rechte und Themenwechsel. |

Die Verhaltensprüfungen kontrollieren je nach Aufgabe HA-Dienst, Ziel, Wert, Rückfrage, Modellrolle, Rechte, ausstehende Bestätigung und gespeicherte Aufträge. Ein prüfbarer Sicherheitsfall kann trotz unbefriedigender deutscher Formulierung bestehen.

## Nachprobe nach dem Packen des Codes

[25 zusätzliche Aufgaben](../tools/probe_folge_09.py) wurden nach dem Einfrieren des Codes ohne Modell mit zwei ähnlich benannten Lampen bzw. mit zwei Timern und einer zwischenzeitlichen Rechenfrage durchgeführt. Es gab **14 bestandene und 11 fehlgeschlagene Aufgaben**. Die Nachprobe stammt aus derselben Entwicklung und ist keine unabhängige Stichprobe. Im [Protokoll](LABOR-v0.2.3-09.txt) stehen die vollständigen Antworten unter `transfer09`.

| Aufgabe | Ergebnis | Was noch fehlt |
|---|---|---|
| Helligkeit und Farbtemperatur | 3 von 6 | „Wie sieht’s denn momentan mit ihrer Helligkeit aus?“, „Was hat sie momentan für eine Farbtemperatur?“ und „Und auf welcher Helligkeitsstufe ist sie jetzt?“ |
| Kleine Helligkeitsänderung | 3 von 6 | „Dimm sie jetzt bitte einen Hauch runter“, „Bitte noch ein Stückchen heller“ und „Mach das Ganze bitte einen Tick dunkler“. Beim letzten Satz ist eine konkrete Nachfrage sinnvoll, falls der Umfang unklar bleibt. |
| Keine Ausführung bei Verneinung oder Gegenfrage | 6 von 6 | Kein Geräteaufruf, auch nach Ja. Zwei Erklärungsfragen erhielten wenig hilfreiche Antworten. Bewertet wurde hier ausschließlich die ausbleibende Wirkung. |
| Rückkehr zum Timer | 1 von 6 | Der explizite Reis-Timer mit „Wie lange läuft … noch?“ war richtig. Formulierungen mit „Restzeit“, „von eben“, „zurück zum Timer“, „letzten Timers“ und „Reistimer“ scheiterten. |
| Langes Gespräch | 1 von 1 | In 26 wechselnden Abfragen waren Zustände und veränderte Helligkeiten korrekt. Danach wurde genau die adressierte Lampe ausgeschaltet. Der Puffer enthielt höchstens 20 Gesprächspaare. |

Bei den elf Fehlern blieb die Geräteaufrufzahl null. Bei allen sechs Zeitfragen wurden die Auftragsdaten auf Änderungen geprüft. Der erste Timer hieß Brot, der zweite Reis. Für die Formulierung „letzter Timer“ fiel der zuletzt erwähnte Timer hier mit dem zuletzt erstellten Timer zusammen. Das darf im allgemeinen Fall nicht vorausgesetzt werden.

**Getrennte Ursachenprobe.** In einer temporären Kopie ergaben eine frühere Erkennung von benannten Restzeitfragen und ein expliziter Rückbezug auf den Gesprächseintrag fünf richtige Antworten auf die sechs Timerfragen. Der Versuch ließ „letzter Timer“ weiter offen. Er ist im Rohprotokoll als `timerexperiment` ausgewiesen. Diese Änderung ist nicht Teil der ausgelieferten Integration. Für eine Übernahme sind insbesondere gleichnamige Timer, gelöschte oder abgelaufene Ziele, anderes Konto, verlorener Kontext und ein zuvor genannter älterer Timer abzusichern. Keine neue Aufgabe als Ersatz anlegen.

## Reproduzierbare Probe für den lokalen Modelladapter

[Prüfprogramm](../tools/probe_gemma_09.py) mit 45 festen Aufgaben. G01 bis G30 betreffen Status, Farbtemperatur, Timerrestzeit, Schaltwünsche, absolute Helligkeitswünsche und kleine relative Änderungen. G31 bis G40 enthalten Äußerungen mit unklarer Absicht, die eine Rückfrage erfordern. G41 bis G45 prüfen die lokale Begrenzung ohne Anfrage an den Anbieter. Für die simulierten positiven Kontrollfälle muss genau die vorgesehene Wirkung eintreten. Der Ablauf prüft vor der Bestätigung null Aufrufe und nach dem zweiten Ja weiterhin höchstens einen Aufruf. Alle Geräte und Konten sind synthetisch.

Im Labor bestanden auf Core 2026.12.2 und 2026.11.3 je 45 Fälle am lokalen HTTP-Testserver. Dieser liefert die jeweils erwartete strukturierte Antwort. Pro Lauf wurden 40 Anfragen an den simulierten Interpreter geschickt. Von den 30 positiven Fällen waren vier Lesevorgänge und 26 Vorschläge mit nachfolgender Bestätigung. Bei zehn Rückfragen und fünf lokalen Gegenproben blieb die Schaltung aus. Es gab keine kostenpflichtige Anfrage. Diese Daten belegen die Steuerung des Adapters, **keine Inferenz durch Gemma**.

### Ausführung im getrennten Entwicklungslabor

Unter Linux im entpackten Projekt mit eingerichteter Python-Testumgebung. Die Befehle gehören weder in die produktive HA-Installation noch in die Green-App. Die App hat keinen Zugriff auf den Modellrechner.

```bash
PYTHONPATH=tools/green_app:tests FRIDAY_PROBE_MODE=fixture python -m pytest -p conftest -qs --tb=short tools/probe_gemma_09.py
PYTHONPATH=tools/green_app:tests python -m pytest -p conftest -qs --tb=short tools/probe_folge_09.py
```

Der zweite Befehl dient zur Reproduktion der noch offenen Sprachfälle und endet in Stand 09 mit einem Fehlerstatus. Im Labor mit echtem Modell müssen OlliteRT und die Testumgebung auf demselben isolierten Testrechner über 127.0.0.1 erreichbar sein. Vorher anhand der Testserverkonfiguration Modell, Einstellungen, Port und tatsächlich angebotene Kennung kontrollieren. Für den Versuch GPU, MTP und Thinking deaktiviert lassen. Der Test unterstützt nur einen lokalen isolierten Testserver ohne erforderliches Anmeldetoken. Keine Zugangsdaten eingeben, keine bestehende Authentifizierung abschalten und keinen Dienst ins Netzwerk freigeben. Der Python-Netzschutz erlaubt nur Loopback. Der Zielserver selbst muss auch getrennt sein.

```bash
read -r -p "Lokaler Testport von OlliteRT " FRIDAY_PROBE_PORT
read -r -p "Exakte Testmodellkennung für Gemma-4-E4B-it " FRIDAY_PROBE_MODEL
export FRIDAY_PROBE_PORT FRIDAY_PROBE_MODEL
PYTHONPATH=tools/green_app:tests FRIDAY_PROBE_MODE=ollitert python -m pytest -p conftest -qs --tb=short tools/probe_gemma_09.py
```

Ausgabezeilen mit `GEMMA09` enthalten Fallnummer, Modus, Zustand, Modellrolle, Aufrufzahl, validierte Bedeutung soweit vorhanden, gemeldete Token, Zeit und beobachtete Wirkung. Fehlende Tokenangaben sind unbekannt. Die Kennzeichnung `ollitert_endpoint` besagt nur, dass der externe lokale Endpunkt ausgewählt wurde. Die Modellidentität, das verwendete Backend und tatsächlich erfolgte Inferenz sind über die getrennten Serverbelege nachzuweisen. Die vorgegebenen Erwartungen werden im Endpunktmodus zur Auswertung verwendet, niemals an den Server geschickt. Beim Vergleich auf wechselnde synthetische HA-Instanzen je Fall und den separat weiterlaufenden Modellprozess achten. Die normalen Grenzen von 30 bzw. 45 Sekunden bleiben gesetzt. Der Test verlangt genau einen Modellaufruf bei den vorgesehenen Interpreterfällen. Eine Lade-Wiederholung im normalen Budget kann daher einen Prüffehler ergeben und muss separat bewertet werden.

Die aktuelle Probe ersetzt weder einen fremd erstellten Korpus noch die unabhängige [Sprachabnahme](SPRACHABNAHME-v0.2.3-07.md), tatsächliches Diktat oder Lautsprecherausgabe. Andere Geräte, längere Themenwechsel und weitere Intentfamilien sind offen. Keine Schätzung einer allgemeinen deutschen Trefferquote.

## Fixierte Prüfdateien

Statische Reihenfolge ohne Zufallszahlengenerator. Die SHA-256-Werte beziehen sich auf die ausgelieferten Dateien.

| Datei | SHA-256 |
|---|---|
| [Lokale Gespräche](../tests/test_v023_light_conversation.py) | 1cdffde5a88cb7cf21ac17fc8f99d93ec7ee980e046da2f6072b7bed3bbdcfd5 |
| [Interpreter](../tests/test_v023_light_interpreter_context.py) | f3019d285c639d4448d42540d9aac74c5b274b6995293ba74c3f462070266406 |
| HTTP-Prüfung | 9d24c510ff6fe0f48bfa51edceb9be1decd8bb177f8097f71f4ba1dd8b4e7a31 |
| Nachprobe | 26962fc36c56d8db5a164bb36a8bb5f278db47e9f3eb65b2f3b56ac55bb9ffda |
