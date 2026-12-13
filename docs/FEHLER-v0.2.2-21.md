# Welche Einzelanfragen offen sind

Der Entwicklungstest 022-b enthält neun verfehlte deutsche und drei verfehlte englische Einzelanfragen. Diese Tabelle verwendet die Messung mit Home Assistant 2026.12.2. Beide geprüften Versionen ergaben dieselbe Wertung. Alle Namen stammen aus Testhaushalten. Die Spalte „Vorher“ beschreibt den jeweiligen Gesprächsbezug. Der Wortlaut der Anfrage enthält auch die absichtlich erzeugten Schreibfehler.

Die [Rohdaten](SPRACHTEST-v0.2.2-B-Stand21.json) nennen je Kennung das Ergebnis des vorangestellten Gesprächsschritts, die Antwort, die Modellaufrufe und die beobachteten Auswirkungen. Die [Testvorgaben](../tests/field16/cases.jsonl) und die [Auswertung](../tests/field16_criteria.py) sind unverändert. „Modell“ steht hier für einen simulierten Anbieter. Eine Antwort aus der Geschichte über eine Libelle ist dessen festes Testverhalten.

## Deutsch

| Kennung | Aufgabe | Vorher | Frage | Beobachtete Antwort | Modellaufrufe |
|---|---|---|---|---|---:|
| B0049 | Farbtemperatur | Einschalten | Wie ist ihre Lichtfaarbe in Kelvin? | Für Vitrinenlicht ist die aktuelle Farbtemperatur nicht verfügbar. | 0 |
| B0050 | Farbtemperatur | Einschalten | Auf welche Farbtemperatur ist die jetzt eingestellt? | Für Messinglampe ist die aktuelle Farbtemperatur nicht verfügbar. | 0 |
| B0051 | Farbtemperatur | Einschalten | Welche Kelvinzahl hat sie gerrade? | Für Farnleuchte ist die aktuelle Farbtemperatur nicht verfügbar. | 0 |
| B0052 | Farbtemperatur | Einschalten | Nenne mir bitte ihre gegenwärtige Farbtemperatur. | Für Filzleuchte ist die aktuelle Farbtemperatur nicht verfügbar. | 0 |
| B0053 | Farbtemperatur | Einschalten | Wie viel Kelvin hat die momentan? | Für Schirmlampe ist die aktuelle Farbtemperatur nicht verfügbar. | 0 |
| B0054 | Farbtemperatur | Einschalten | Was ist jetzt die Farbtemperatur davon? | Für Tulpenlampe ist die aktuelle Farbtemperatur nicht verfügbar. | 0 |
| B0066 | Ausschalten | — | Ich möchte, dass du die Filzleuchte ausschaltest. | Das ist eine hypothetische Frage. Alle Geräte behalten ihren Zustand. | 0 |
| B0084 | Ausschalten | Einschalten | Die bitte gleich wieder ausmachen. | Ich finde kein passendes Gerät mit manueller Steuerfreigabe. | 0 |
| B0202 | Timer abbrechen | Timer | Den möcthe ich doch nicht, brich den Timer ab. | Diesen Auftrag kann ich so nicht ausführen. | 0 |

## Englisch

| Kennung | Aufgabe | Vorher | Frage | Beobachtete Antwort | Modellaufrufe |
|---|---|---|---|---|---:|
| B0338 | Einschalten | — | I need you to turn on Petallight now. | That is a hypothetical question. All devices keep their current state. | 0 |
| B0342 | Ausschalten | — | I'd like you to switch Petallight off now. | That is a hypothetical question. All devices keep their current state. | 0 |
| B0351 | Ausschalten | Einschalten | Now I'd like you to turn it off. | I cannot perform this request. | 0 |

