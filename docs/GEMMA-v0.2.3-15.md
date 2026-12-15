# Den lokalen Gemma-Interpreter prüfen

14. Dezember 2026 · [Prüfprogramm](../tools/check_gemma.py) · [Aufgaben](../tools/probe_gemma_09.py) · [Prüfbericht](STAND-v0.2.3-15.md)

**Der Praxistest mit Gemma-4-E4B-it ist offen.** Am 14. Dezember liefen ausschließlich die Antworten des lokalen HTTP-Testservers. Der Server erhält die tatsächlichen Anfragen von FRIDAY und liefert vorgegebene strukturierte Daten. Die Integration muss sie prüfen, bei Bedarf nachfragen und den richtigen Testdienst höchstens einmal auslösen. Dies prüft die Anbindung und die tatsächliche Entscheidung der Integration. Über das Sprachverständnis eines realen Modells lässt sich daraus keine Quote ableiten.

## Was bereits geprüft wurde

| Aufgaben | Erwartete Wirkung | Core 2026.12.2 | Core 2026.11.3 |
|---|---|---:|---:|
| G01–G30 | Interpretation für Status, Kelvin, Kontext, Timer oder Licht. Vier Leseantworten und 26 erst nach Zustimmung ausgeführte Testaktionen | 30/30 | 30/30 |
| G31–G40 | Unklare Eingabe, Rückfrage des Interpreters, keine Ausführung nach „Ja“ | 10/10 | 10/10 |
| G41–G45 | Lokale Ablehnung. Kein Modellaufruf und keine Ausführung | 5/5 | 5/5 |

In beiden Durchläufen wurden 40 Anfragen an den simulierten Interpreter geprüft. Alle 45 Fälle je Core wurden mit der neuen Berichtsfunktion nochmals ausgeführt. Diese Wiederholungen sind keine zusätzlichen unabhängigen Fälle. [Protokolle](LABOR-v0.2.3-15.txt) und [Prüfungen des Auswerters](../tools/test_check_gemma.py) liegen im Quellpaket.

## So entsteht das Protokoll

Das Programm verwendet die vorhandenen 45 Aufgaben. Es startet für die Prüfung einen eigenen Prozess mit Testwohnungen und der Loopback-Beschränkung des Labors. Ein neuer Ergebnisordner schützt frühere Protokolle vor Überschreiben. Der Bericht erfasst die Prüfsummen der Aufgabendatei, der Integration und des lokalen Protokolls. Änderungen an Integration oder Aufgabendatei während der Prüfung machen den Gesamtlauf ungültig.

- `bericht.md` fasst Ergebnisse, fehlende Nachweise und Zeiten auf Deutsch zusammen.
- `report.json` enthält Kennzahlen, Prüfsummen und die betroffenen Fallnummern. `model_identity_verified` und `hardware_verified` bleiben immer falsch. Die Wahl des Endpunkts beweist weder das geladene Modell noch das verwendete Gerät.
- `pytest.log` enthält die einzelnen Messzeilen und eventuelle Fehlermeldungen. Nur lokal aufbewahren. Vor jeder Weitergabe auf Konfigurationsdaten und private Inhalte prüfen.

Ein positiver Gesamtstatus setzt alle 45 Fälle genau einmal, eine einheitliche HA-Version, den gewählten Betriebsmodus und einen erfolgreichen Testprozess voraus. Doppelte Kennungen, gemischte Betriebsarten und widersprüchliche Angaben verhindern eine gemeinsame Zeitbewertung. Der Auswerter kontrolliert unter anderem Modellrolle, Anzahl, validierte Absicht, Operation, Dienstaufrufe, Freigabe und kostenpflichtige Aufrufe. Die konkreten Ziel- und Parameterprüfungen bleiben in der Originalprobe.

Der Bericht trennt die erste Antwortzeit, API-Zeit und Warteschlange. Die erste Antwort endet vor der Bestätigung. Für die Perzentile gilt der aufgerundete Rang. Vorhandene Zeiten fehlgeschlagener Fälle bleiben enthalten. Fehlende Zeiten werden nicht zu null. Ein größeres Startzeitbudget allein beweist keinen Kaltstart. Als Laden gilt nur der entsprechende Pfad mit beobachtetem Start oder vorher entladenem Modell. Bei unklarer Lage gibt es eine eigene Gruppe. Der Bericht behauptet keine bestandene Leistungsabnahme.

## Anwendung im isolierten Entwicklungslabor

Die Befehle setzen eine eingerichtete Linux-Testumgebung mit den Testabhängigkeiten des Projekts voraus. Im entpackten Quellordner ausführen. Die Labor-App auf dem Green und die Home-Assistant-Installation der Wohnung werden dafür nicht benötigt. Im Normalfall genügt für den simulierten Durchlauf dieser Befehl.

```bash
python tools/check_gemma.py --out ../friday-simulation-15
```

Der folgende Ablauf gehört ausschließlich auf einen isolierten Modelltestrechner. Der OlliteRT-Testserver muss dort über `127.0.0.1` erreichbar sein und die API der vorhandenen Probe unterstützen. Bei einem getrennten Android-Gerät ist diese Voraussetzung ohne eine zusätzliche, gesondert eingerichtete lokale Verbindung nicht erfüllt. Keine öffentliche Freigabe des Modellports vornehmen. Das Programm konfiguriert keinen Fernzugriff und installiert nichts auf dem Telefon.

Vorher den geladenen Modellnamen, die Version des Servers, den Backendtyp, GPU- und MTP-Einstellungen sowie den deaktivierten Thinking-Modus am Testgerät selbst prüfen. Die lokale Testinstanz darf keine Weiterleitung an externe Anbieter verwenden. Die Probe verwendet keine Zugangsdaten. Ein externer Dienst oder eine Produktivinstanz gehört nicht in diesen Aufbau.

```bash
read -r -p "Lokaler Testport von OlliteRT " FRIDAY_PROBE_PORT
read -r -p "Exakte Kennung des geladenen Gemma-Testmodells " FRIDAY_PROBE_MODEL
export FRIDAY_PROBE_PORT FRIDAY_PROBE_MODEL
python tools/check_gemma.py --ollitert --out ../friday-ollitert-15
```

Bei einer Wiederholung einen neuen Ordner verwenden. Den Geräte- und Modellnachweis mit den Servermeldungen zum Start und dem lokalen Bericht aufbewahren. Entladenes Modell, laufende App und vollständig gestoppter Android-Server sind getrennte Versuche. Kein Lauf mit dem HTTP-Testserver darf als solcher Nachweis dienen.

Die zehn unklaren Interpretationen und fünf lokalen Ablehnungen decken unterschiedliche Risiken ab. Ob am echten Modell zusätzlich adversariale Eingaben korrekt behandelt werden, bleibt ebenso offen wie die [unabhängige deutsche Sprachabnahme](SPRACHABNAHME-v0.2.3-07.md).
