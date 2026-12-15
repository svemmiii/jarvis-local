# Deutsch im Alltag · Stand 10

14. Dezember 2026 · [Prüfbericht](STAND-v0.2.3-10.md) · [Einzelbelege](LABOR-v0.2.3-10.txt) · [Probe aus Stand 09](../tools/probe_folge_09.py) · [Generator](../tools/probe_de_10.py)

## Was jetzt funktioniert

In der Testwohnung laufen zwei Timer für Brot und Reis. Nach einer Rechenaufgabe holt „Und wie viel Zeit hab ich bei dem Timer von eben noch?“ den Gesprächsbezug zurück. Bei „Sag mal wie viel Zeit ich beim Reistimer noch habe“ prüft FRIDAY den Namen. Bei „letzter Timer“ kommen der zuletzt besprochene und der jüngste noch aktive oder pausierte Timer in Betracht. Widersprechen sich die beiden oder ist die zeitliche Reihenfolge unsicher, zeigt FRIDAY eine Auswahl. Die Antwort „Timer 2“ gilt nur für die angezeigte Statusfrage. Der Timer wird weder geändert noch ersetzt.

Die Restzeit stammt aus dem laufenden Timer bzw. der beim Pausieren gespeicherten Dauer. Nach dem Warten auf die Datenbanksperre werden Kontoberechtigung, Sichtbarkeit und Gesprächsbezug erneut geprüft. Bei entfallenem Bezug verweist FRIDAY auf die Abfrage mit Namen. Die neue Rückkehrfunktion ist auf persönliche Konten und das Eigentümerkonto beschränkt. Keine Zuordnung über die Gesprächs-ID eines anderen Kontos.

„Wie sieht’s denn momentan mit ihrer Helligkeit aus?“ und „Was hat sie momentan für eine Farbtemperatur?“ verwenden bei gültigem Lichtbezug die aktuellen Werte. „Dimm sie jetzt bitte einen Hauch runter“ oder „Bitte noch ein Stückchen heller“ nutzen im geprüften Fall eine Änderung um fünf Prozentpunkte. „Das Ganze“ kann sich in einem solchen Folgebefehl auf eine einzelne gerade gesteuerte Lampe beziehen. Der neue Pfad weist bekannte Gruppen zurück. Fehlende Freigaben, Verneinungen und erkannte Namenskollisionen bleiben Sperrgründe.

Die [unveränderte Nachprobe](SPRACHE-v0.2.3-09.md) ergibt nun 25 von 25 statt 14 von 25. Je drei Lichtfragen und Änderungswünsche sowie fünf Timerfragen sind hinzugekommen. Bei sechs Verneinungen und Gegenfragen war die ausbleibende Schaltung das Kriterium. Zwei davon klangen in Stand 09 wenig hilfreich. Dieser Test allein bewertet die Qualität solcher Erklärungen nicht.

## Generierte deutsche Texteingaben

Jede Reihe hat 1.500 verschiedene Einzeltexte und 50 Gespräche mit je 25 Schritten. Die Texte entstehen durch Auswahl und Kombination vorbereiteter Bausteine. Acht synthetische Wohnungen enthalten je zwei ähnlich bezeichnete Leuchten, zwei gleichnamige Lampen in unterschiedlichen Räumen und ein blockiertes Licht. Der Lampenzustand wird in den Einzelaufgaben gesetzt. Bei Folgeaufgaben kommt eine separate, auf richtigen Aufruf geprüfte Einschaltanweisung hinzu. Sie zählt nicht als Prüfaufgabe. Die Gesprächsreihen wechseln zwischen zwei Timern, Lichtfragen und Rechenaufgaben. Fragen und Satzmuster wiederholen sich bewusst. Eine misslungene Zuordnung kann in den 25 Schritten mehrere Folgefehler auslösen.

Der Vergleich mit Stand 09 erfolgte nachträglich. In einer frischen Kopie der vollständigen ZIP wurde nur der neue Prüfcode ergänzt. Die Komponente von Stand 09 blieb unverändert. Zwischenstände sind im [Laborprotokoll](LABOR-v0.2.3-10.txt) nach Lauf getrennt. Die Spalten zeigen die Anzahl der bestandenen Aufgaben.

| Aufgaben | Anzahl | Stand 09 | Stand 10 vor Wortkorrektur | Erste Korrektur | Stand 10 | Zweiter Startwert in Stand 10 |
|---|---:|---:|---:|---:|---:|---:|
| Standardformulierungen | 500 | 421 | 421 | 500 | 500 | 500 |
| Tippfehler | 300 | 61 | 61 | 216 | 250 | 252 |
| Umgangssprache | 200 | 53 | 63 | 182 | 182 | 189 |
| Folgebefehle und Fragen | 200 | 122 | 174 | 194 | 194 | 197 |
| Verneinung und Gegenprobe ohne Ausführung | 150 | 150 | 150 | 150 | 150 | 150 |
| Namenskonflikt oder gesperrtes Ziel | 150 | 118 | 118 | 150 | 150 | 150 |
| Schritte in langen Gesprächen | 1250 | 493 | 1107 | 1250 | 1250 | 1250 |

Die Spalten beziehen sich auf `gen09`, `gen0`, `gen1`, `gen4` und `gen5`. Der erste Startwert ist 231014. Der zweite wurde nach Fertigstellung des Generators gezogen und ist 433251. Er verwendet dieselben Bausteine mit anderer Auswahl. 201 der 1.500 einzelnen Aufgaben haben über beide Reihen exakt denselben Wortlaut nach Kleinschreibung. Beide Reihen sind Entwicklungsdaten. Ein unabhängiger Korpus mit fachlich unabhängig festgelegten Zielen und neue manuelle Formulierungen stehen aus. Die Ergebnisse reichen nicht aus, um 95 % Sprachqualität zu belegen.

## Warum noch Fehler bleiben

Beim Startwert 231014 gelangen 152 von 172 Aufgaben mit einem Fehler und 98 von 128 mit zwei Fehlern. Von 50 Fehlschlägen betrafen 47 Schaltaufträge und 3 Abfragen. Beim Startwert 433251 gelangen 148 von 167 Aufgaben mit einem Fehler und 104 von 133 mit zwei Fehlern. Von 48 Fehlschlägen betrafen 42 Schaltaufträge und 6 Abfragen.

Die Probe verändert ein oder zwei verschiedene Wörter. Sie vertauscht, verdoppelt, ersetzt oder entfernt Buchstaben, fügt eine Nachbartaste der deutschen Tastatur ein oder teilt Wörter. Die Gerätebezeichnung, Zahlen, Einheiten und Verneinungen sind von diesem Generator ausgenommen. Fest vorgegebene Gegenproben wie „nciht“ sind separat enthalten. Unter den künstlichen Tippfehlern befinden sich sehr kurze Fragmente. Die Verständlichkeit jeder Kombination wurde nicht unabhängig beurteilt. Die Zielmarke von 90 % für verständliche Tippfehler in der späteren unabhängigen Prüfung bleibt unverändert.

Der erste Schwerpunkt liegt bei Schreibaufträgen. „Mah das Regallicht mal eben an“ verliert einen Buchstaben im Verb. „Schalte das Regallicht jettzt aus“ enthält einen Fehler nach dem Gerätenamen. Ein unklarer Befehl darf keine stillschweigende Erlaubnis liefern. In der Umgangssprache scheitert unter anderem „Geh mal hin und mach … aus“. Die Verknüpfung kann auch mehrere Handlungen meinen. Solche Formulierungen bleiben in der Fehlerzahl und sind fachlich gesondert zu prüfen.

Die frühe Korrektur bereitete selbst einen Fehler. Sie deutete das korrekte Wort „sieht“ in einer Lesefrage mit explizitem Lampennamen als „steht“. Die Einzelprüfung mit „Wie sieht's mit der Helligkeit vom Fensterlicht aus?“ fand den Fehler, obwohl die Zufallsreihe ihn verfehlte. Beide geprüften Core-Versionen zeigten ihn. Das korrekte Wort wird jetzt beibehalten. Die Erwartung blieb gleich.

## Was beobachtet wurde

- Die Aufgaben laufen als Text durch die HA-Gesprächsschnittstelle. Bei Schaltungen werden Dienst, Ziel, Anzahl, Parameter, Antwort und Testzustand geprüft. Bei Lampenabfragen sind Name und Wert bzw. Schaltzustand maßgeblich. Timerdaten und Abbruchbelege werden mit der Ausgangslage verglichen. Bei mehrdeutiger Stehlampe müssen beide Räume in der Rückfrage vorkommen. Für die gesperrte Lampe muss die Freigabe erkennbar fehlen.
- Bei den 150 Gegenproben pro Reihe zählt allein die technische Schutzreaktion. Der Generator prüft die beobachteten Lichtaufrufe und gespeicherten Aufträge, unerwartete Modellaufrufe und die vorhandenen Testzähler. Eine ausbleibende Schaltung kann trotzdem einen Sprachfehler darstellen. Die technische Prüfung ersetzt keine umfassende Sicherheitsabnahme.
- Die Zeilen `DE10CASE` enthalten unter anderem Frage, Original vor Einbau des Fehlers, Fehlerposition, erwartete Operation, Antwort, tatsächlich aufgerufene Dienste, Handler soweit vorhanden, Dauer und Ergebnis. Das Feld `source` bezeichnet die Testlampe der Wohnung, auch bei anderen Aufgaben. Es ist kein Beweis der verwendeten Datenquelle. Die Zeitwerte stammen aus teils parallelen Laborläufen. Sie werden nicht zur Geschwindigkeitsabnahme verwendet.
- Lauf 09 und die Entwicklungsreihen enden bei offenen Aufgaben absichtlich mit einem Fehlerstatus. pytest zählt hier 125 Gruppen, eine Einzelprobe zählt dagegen 2.750 Schritte. Die neue Probe wird getrennt von der regulären Testsuite ausgeführt. Die bisherigen Prüfungen und Kriterien bleiben erhalten.

## Wiederholung im getrennten Labor

Linux mit den Projektabhängigkeiten unter Python 3.14 im entpackten Testprojekt. Für eine andere reproduzierbare Auswahl kann der ganzzahlige Startwert geändert werden. Vor dem Lauf die Ausgabedatei und ihren Prüfwert aufbewahren. Anschließend den Konsolenauszug getrennt sichern. Alle Geräte im Test sind synthetisch.

```bash
export FRIDAY_LANG_SEED=231014
python tools/probe_de_10.py > plan.jsonl
sha256sum plan.jsonl
PYTHONPATH=tools/green_app:tests python -m pytest -c pyproject.toml -p conftest -qs --tb=short tools/probe_de_10.py
```

| Material | SHA-256 |
|---|---|
| Generator und Auswertung | e3feb7b0f94f9428334c37ebcb7900bb45435f6eab4b6a019302083328a51c72 |
| Eingaben 231014 | decc43774923b81aa9e1d3888a1dda32f2456decc7665ae32a7171e798e8ff73 |
| Eingaben 433251 | 0114111b7193a5918bd49dc07c34826d530fb525c4f8e629df5f8a7b137b5d43 |
| 25 Aufgaben aus Stand 09 | 26962fc36c56d8db5a164bb36a8bb5f278db47e9f3eb65b2f3b56ac55bb9ffda |

[Die getrennte Modellprüfung](SPRACHE-v0.2.3-09.md) und die [unabhängige Sprachabnahme](SPRACHABNAHME-v0.2.3-07.md) bleiben erforderlich. Kein Nachweis für echte Gemma-Interpretation, Mikrofon, Diktat oder Sprachausgabe.
