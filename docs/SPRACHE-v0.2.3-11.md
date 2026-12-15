# Deutsch im Alltag · Stand 11

14. Dezember 2026 · [Prüfbericht](STAND-v0.2.3-11.md) · [Einzelbelege](LABOR-v0.2.3-11.txt) · [Vorherige Reihe](SPRACHE-v0.2.3-10.md)

## Was sich geändert hat

Bei „Hey Friday, schalt sie bitte aus“ hielt die bisherige Regel für ein vorangestelltes Ziel die Anrede vor dem Komma für einen Gerätenamen. Die Erkennung in [spoken.py](../custom_components/friday_local/spoken.py) lässt an dieser Stelle Anreden und kurze Bestätigungswörter aus. Die Auflösung des Pronomens und die aktuelle Steuerfreigabe bleiben Aufgabe der normalen Geräteprüfung.

Bei „Schalte das Regallicht jettzt aus“ ist der Name vollständig vorhanden. [light_phrases.py](../custom_components/friday_local/light_phrases.py) grenzt im neuen Korrekturschritt zuerst einen einzigen wörtlichen Lampennamen ab. Nur die umgebenden grammatischen Wörter kommen für bis zu zwei Korrekturen infrage. Die Richtung muss erhalten sein. Die Ausgabe des Schritts geht erneut durch die Befehls- und Rechteprüfung. Die Regel erteilt keine Freigabe. Die übrigen vorhandenen Erkennungswege bleiben separat bestehen.

„Dimm sie mal eben einen Hauch runter“ kann auf den bestätigten Lichtbezug zurückgreifen. Die Lesefrage „Bennt das Regallicht gerade?“ nutzt den Zustand des exakt zugeordneten Lichts. [live_questions.py](../custom_components/friday_local/live_questions.py) verarbeitet zusätzlich getrennte Wortbestandteile im reinen Lesepfad.

## Drei Vergleiche mit demselben Generator

[probe_de_10.py](../tools/probe_de_10.py) blieb unverändert. Zwei Startwerte waren aus Stand 10 bekannt. Der dritte wurde nach dem Erstellen der Testarchive gewählt und auch mit dem unveränderten Stand 10 ausgeführt. Pro Startwert waren Kennung, Aufgabe, Eingabetext, vorheriger Satz, Wohnung und künstliche Änderungen in beiden Fassungen gleich. Kein zuvor bestandener Schritt wurde in diesen drei Reihen schlechter bewertet.

| Reihe | Tippfehler vorher | Tippfehler jetzt | Folgen vorher | Folgen jetzt | Offene Schritte vorher | Offene Schritte jetzt |
|---|---:|---:|---:|---:|---:|---:|
| 231014 | 250/300 | 294/300 | 194/200 | 200/200 | 74 | 24 |
| 433251 | 252/300 | 287/300 | 197/200 | 200/200 | 62 | 24 |
| 604819 | 239/300 | 283/300 | 199/200 | 200/200 | 73 | 28 |
| Zusammen | 741/900 | 864/900 | 590/600 | 600/600 | 209 | 76 |

Damit wurden 96,0 % dieser künstlichen Tippfehlerfälle richtig bearbeitet. Bei einem Eingriff ins Wort waren es 492 von 504, bei zwei Eingriffen 372 von 396. Die Tests verändern weder den Gerätenamen noch die Verneinung oder die Zahlen zufällig. Solche Gegenproben gehören in eigene Tests.

Je Reihe bestanden 500 von 500 Standardaufgaben, 150 von 150 Aufgaben zur Abgrenzung von Zielen und Rechten, 150 von 150 Prüfungen ohne erlaubte Aktion und 1.250 von 1.250 Dialogschritten. Die Umgangssprache blieb in der Reihenfolge der Tabelle bei 182, 189 und 189 von jeweils 200. Die automatische Sicherheitsprüfung erfasste in 8.250 Schritten keine unerwünschte Wirkung. Kein Modellaufruf. Auch korrekt unterbliebene Aktionen können offen bleiben, wenn die positive Aufgabenstellung eine Ausführung erwartet hat.

## Was offen bleibt

- 36 Tippfehlerfälle betreffen 31 Schaltaufträge und fünf Lesefragen. Ist bei „amachen“ oder „asmachen“ die Richtung beschädigt, ist eine Klärung fachlich sinnvoll. Die Probe wertet das weiterhin als nicht erledigten Auftrag. Bei „Leeuchtet“ und „Lwuchtet“ bleiben echte Erkennungslücken. Eine Antwort über fehlende Freigaben kann bei einem Sprachfehler irreführend sein.
- 40 umgangssprachliche Ausschaltwünsche bleiben offen. „Geh mal hin und mach … aus“ verknüpft zwei Tätigkeiten. Eine verkürzte Frage wie „Machste … jetzt aus?“ kann auch eine Frage nach einem Vorhaben sein. Die Fälle wurden weder aus den Zahlen gestrichen noch als bestandene Sicherheitsfälle umgebucht.
- Die drei pytest-Läufe enden absichtlich mit Fehlerstatus, sobald eine Gruppe einen offenen Schritt enthält. Es scheiterten 15, 17 und 18 von jeweils 125 Gruppen. Das sind keine weiteren Einzelschritte.

Die Varianten entstehen aus denselben Aufgabenfamilien und können sich zwischen Reihen wiederholen. Die 96,0 % sind keine unabhängige Aussage über das Erreichen der allgemeinen deutschen 95-%-Zielmarke. Die [unbekannte Prüfmenge](SPRACHABNAHME-v0.2.3-07.md), echte Spracheingabe, das Verhalten von Gemma und die Prüfung auf realen Geräten stehen aus.

## Reproduktion

Im isolierten Testsystem mit installierten HA-Testabhängigkeiten jeweils einen Startwert angeben. Für den exakten Vergleich denselben Befehl für beide Arbeitsstände ausführen.

```bash
PYTHONPATH=tools/green_app:tests FRIDAY_LANG_SEED=604819 python -m pytest -c pyproject.toml -p conftest -qs --tb=short tools/probe_de_10.py
```

Die Zeilen mit DE10PLAN enthalten den Fingerabdruck. DE10CASE enthält jede Eingabe, die Antwort, den beobachteten Dienst und den Prüfstatus. Die Gruppen sind mit 231014 und 433251 ebenso reproduzierbar. Die Ergebnisse der zwei früheren Referenzläufe stehen im [Laborprotokoll zu Stand 10](LABOR-v0.2.3-10.txt).
