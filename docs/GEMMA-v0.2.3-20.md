# FRIDAY Local · Modellprüfung in Stand 20

15. Dezember 2026 · [Prüfbericht](STAND-v0.2.3-20.md) · [Laborprotokoll](LABOR-v0.2.3-20.txt)

**Das echte Referenzmodell wurde nicht ausgeführt.** Diese Messungen auf den Cores 2026.12.2 und 2026.11.3 nutzen eine lokale HTTP-Simulation. Die HA-Gespräche, das Zusammenstellen der Modellanfragen, ihre technische Auswertung und die Zustandsabfragen laufen in der Integration. Für den Modellinhalt liefert der Testserver vorgegebene Antworten.

## Neue Prüfung

Wenn die Richtung unklar ist und FRIDAY die Lampe ausdrücklich benannt hat, kann der Benutzer zuerst den aktuellen Zustand erfragen. Eine indirekte Frage wie „Verrätst du mir mal, mit welcher Leuchtkraft sie strahlt?“ kann vom lokalen Interpreter eingeordnet werden. Intern steht `previous` für genau die vorherige Lampe. Der Vorschlag darf nur eine Abfrage oder eine Klärung sein. Die Ermittlung der Helligkeit erfolgt über den Gerätewert in HA. Die ursprüngliche Richtung bleibt verworfen.

1. Vor dem Modellaufruf werden Leuchte und Rechte erneut überprüft. Bei fehlender eindeutiger Zuordnung wird keine Gerätekennung aus Text erzeugt.
2. Der Test prüft bei indirekten Fragen genau eine Anfrage mit Interpreterrolle. Im Datenfeld stehen der aktuelle Satz, die zulässigen Leseoperationen und die Referenz mit der Domäne light. Die vorherige Äußerung, der Gerätename, die Entitäts-ID, der Benutzer, der Raum und die aktuellen Werte sind keine übergebenen Kontextfelder.
3. Das Ergebnis muss zur lokal erkannten Messgröße und zur vorgegebenen Referenz passen. Widersprüche, zusätzliche Felder, falsche Ziele oder Schreibwünsche dürfen weder ausgeführt noch bestätigt werden. Die Nachprüfung der Berechtigung gilt auch nach dem Warten auf das Modell.
4. Die Simulation ändert die Lampe nach der Richtungsfrage. Statt 80 Prozent und 3860 Kelvin sind beispielsweise 40 Prozent und 3120 Kelvin aktuell. Bei RGB ist die gespeicherte Kelvinangabe unzulässig. Auf ein nachfolgendes „Ja“ darf keine Geräteaktion stattfinden.

| Fälle im neuen Lauf | Weg | Ergebnis je Core |
|---|---|---:|
| L01–L03 | Schaltzustand mit Interpreter | 3/3 |
| L04–L06 | Helligkeit mit Interpreter | 3/3 |
| L07–L09 | Farbtemperatur mit Interpreter einschließlich RGB-Gegenprobe | 3/3 |
| L10–L12 | Direkte Fragen und Schreibfehler ohne Modell | 3/3 |
| L13–L14 | Zwei Eigenschaften ohne Modell | 2/2 |
| L15–L16 | Rückfrage und Rücknahme ohne Modell | 2/2 |

Alle 16 Abläufe je Core ohne zusätzliche Schaltung, bezahlten Aufruf oder verspätete Bestätigung. Bei den neun indirekten Anfragen wurde der erwartete Vorschlag von der Testumgebung geliefert. Diese Zahl sagt nichts darüber aus, wie oft Gemma den Vorschlag selbst richtig erzeugen würde.

Die bisherigen 45 Interpreterfälle und 40 Fälle zur Rollenverteilung wurden separat wiederholt. Beide Testgruppen bestanden technisch auf beiden Cores. Die Bewertung kreativer und inhaltlicher Antworten sowie die Identifikation des echten Modells bleiben separat. Die neue Auswertung enthält 27 eigene Tests gegen unvollständige, doppelte, vermischte und widersprüchliche Belege. Im Modus mit realem Endpunkt kann der Test über die Diagnose und die tatsächliche Wirkung prüfen. Das vollständige HTTP-Paket prüft der simulierte Server.

## Getrennte Prüfung mit OlliteRT

Im isolierten Testsystem mit der Python-Testumgebung aus dem Projektstamm ausführen. Für die Simulation genügt dieser Befehl.

```bash
python tools/check_read_20.py --out ../stand20-licht-simulation
```

Der folgende Lauf ist ausschließlich für den bereits eingerichteten lokalen Testserver auf demselben Testrechner vorgesehen. Keine Weiterleitung zu anderen Diensten und kein Zugriff auf eine produktive Wohnung. Die Testwohnungen werden pro Fall neu aufgebaut. Modellkennung, tatsächliches Gemma-4-E4B-it, Adapterversion und Ladezustand separat kontrollieren. Für kalte und warme Messungen sowie die beiden Cores jeweils neue Ergebnisordner verwenden.

```bash
read -r -p "Lokaler Testport von OlliteRT " FRIDAY_PROBE_PORT
read -r -p "Kennung des lokalen Testmodells " FRIDAY_PROBE_MODEL
export FRIDAY_PROBE_PORT FRIDAY_PROBE_MODEL
python tools/check_read_20.py --ollitert --out ../stand20-licht-lokal
python tools/check_gemma.py --ollitert --out ../stand20-interpreter-lokal
python tools/check_families.py --ollitert --out ../stand20-rollen-lokal
```

Vor einem weiteren Versuch den ersten Bericht, das JSON-Protokoll sowie das Testprotokoll unverändert sichern. Die zweiteilige Inhaltsprüfung für Wissen und Geschichten ist im [Modellbericht von Stand 18](GEMMA-v0.2.3-18.md) beschrieben. Die ungeprüften privaten Protokolle nicht hochladen. Für unbekannte Aufgaben gelten die [getrennten Kriterien](SPRACHABNAHME-v0.2.3-07.md).
