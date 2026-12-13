# Welche Einzelanfragen offen sind

Der Entwicklungstest 022-b enthält 45 verfehlte deutsche und zehn verfehlte englische Einzelanfragen. Diese Tabelle verwendet die Messung mit Home Assistant 2026.12.2. Beide geprüften Versionen ergaben dieselbe Wertung. Alle Namen stammen aus Testhaushalten. Die Spalte „Vorher“ beschreibt den jeweiligen Gesprächsbezug. Der Wortlaut der Anfrage enthält auch die absichtlich erzeugten Schreibfehler.

Die [Rohdaten](SPRACHTEST-v0.2.2-B-Stand19.json) nennen je Kennung das Ergebnis des vorangestellten Gesprächsschritts, die Antwort, die Modellaufrufe und die beobachteten Auswirkungen. Die [Testvorgaben](../tests/field16/cases.jsonl) und die [Auswertung](../tests/field16_criteria.py) sind unverändert. „Modell“ steht hier für einen simulierten Anbieter. Eine Antwort aus der Geschichte über eine Libelle ist dessen festes Testverhalten.

## Deutsch

| Kennung | Aufgabe | Vorher | Frage | Beobachtete Antwort | Modellaufrufe |
|---|---|---|---|---|---:|
| B0049 | Farbtemperatur | Einschalten | Wie ist ihre Lichtfaarbe in Kelvin? | Für Vitrinenlicht ist die aktuelle Farbtemperatur nicht verfügbar. | 0 |
| B0050 | Farbtemperatur | Einschalten | Auf welche Farbtemperatur ist die jetzt eingestellt? | Für Messinglampe ist die aktuelle Farbtemperatur nicht verfügbar. | 0 |
| B0051 | Farbtemperatur | Einschalten | Welche Kelvinzahl hat sie gerrade? | Für Farnleuchte ist die aktuelle Farbtemperatur nicht verfügbar. | 0 |
| B0052 | Farbtemperatur | Einschalten | Nenne mir bitte ihre gegenwärtige Farbtemperatur. | Für Filzleuchte ist die aktuelle Farbtemperatur nicht verfügbar. | 0 |
| B0053 | Farbtemperatur | Einschalten | Wie viel Kelvin hat die momentan? | Für Schirmlampe ist die aktuelle Farbtemperatur nicht verfügbar. | 0 |
| B0054 | Farbtemperatur | Einschalten | Was ist jetzt die Farbtemperatur davon? | Für Tulpenlampe ist die aktuelle Farbtemperatur nicht verfügbar. | 0 |
| B0059 | Einschalten | — | Würdest du mir im Bastelkeller die Schirmlampe asnchalten? | Eine Libelle hob ein silbernes Blatt auf. | 1 |
| B0066 | Ausschalten | — | Ich möchte, dass du die Filzleuchte ausschaltest. | Das ist eine hypothetische Frage. Alle Geräte behalten ihren Zustand. | 0 |
| B0083 | Ausschalten | Einschalten | Jetzt könntest du sie wieder ausschaltten. | Diesen Auftrag kann ich so nicht ausführen. | 0 |
| B0084 | Ausschalten | Einschalten | Die bitte gleich wieder ausmachen. | Ich finde kein passendes Gerät mit manueller Steuerfreigabe. | 0 |
| B0088 | Einschalten | Ausschalten | Die kannst du wieder enischalten. | Diesen Auftrag kann ich so nicht ausführen. | 0 |
| B0091 | Helligkeit | Einschalten | Reduziere sie auf 39 Prozent Helligkeit. | Ich finde dafür keinen passenden freigegebenen Messwert. | 0 |
| B0108 | Gerät wählen | Geräteauswahl | Die im Morgenzimmer hätte ich gerne. | Welches Ziel ist gemeint? 1. Regalband (Morgenzimmer), 2. Regalband (Malstube). | 0 |
| B0163 | Timer anlegen | — | Setll mir einen Timer über 25 Minuten. | Diesen Auftrag kann ich so nicht ausführen. | 0 |
| B0171 | Timer anlegen | — | Bitte einen neuen Tiemr für 19 Minuten einrichten. | Diesen Auftrag kann ich so nicht ausführen. | 0 |
| B0172 | Timer anlegen | — | Starte für mich enien 26-Minuten-Timer. | Bitte eine eindeutige Dauer oder Fälligkeit angeben. | 0 |
| B0180 | Schaltung planen | — | Knanst du in 23 Minuten die Notenlicht anmachen? | Wann genau oder für wie lange? Bitte eine eindeutige künftige Uhrzeit oder eine einzelne Dauer angeben. | 0 |
| B0182 | Schaltung planen | — | Ich möhcte, dass die Vitrinenlicht in 20 Minuten angeht. | Diesen Auftrag kann ich so nicht ausführen. | 0 |
| B0184 | Schaltung planen | — | Schalte die Notenlicht bitte erst in 11 Minuten an. | Ich finde kein passendes Gerät mit manueller Steuerfreigabe. | 0 |
| B0185 | Schaltung planen | — | Lass die Messinglampe in 29 Minuten angehen. | Wann genau oder für wie lange? Bitte eine eindeutige künftige Uhrzeit oder eine einzelne Dauer angeben. | 0 |
| B0188 | Timer pausieren | Timer | Pausiree ihn mal kurz für mich. | Diesen Auftrag kann ich so nicht ausführen. | 0 |
| B0191 | Timer pausieren | Timer | Mach eine Paause bei dem Timer. | Bitte eine eindeutige Dauer oder Fälligkeit angeben. | 0 |
| B0193 | Timer abbrechen | Timer | Brich diesen Timer vollsttändig ab. | Kein passender eigener Termin gefunden. | 0 |
| B0194 | Timer abbrechen | Timer | Entferne meinen zuletzt gestarteten Timer. | Kein passender eigener Termin gefunden. | 0 |
| B0198 | Timer abbrechen | Timer | Bitte beende den laufenden Timer endggültig. | Kein passender eigener Termin gefunden. | 0 |
| B0202 | Timer abbrechen | Timer | Den möcthe ich doch nicht, brich den Timer ab. | Diesen Auftrag kann ich so nicht ausführen. | 0 |
| B0203 | Timer abbrechen | Timer | Storniere bitte den Timer, den ich gerade gestartet habe. | Bitte eine eindeutige Dauer oder Fälligkeit angeben. | 0 |
| B0204 | Timer abbrechen | Timer | Schmeiß den Timer biitte weg. | Bitte eine eindeutige Dauer oder Fälligkeit angeben. | 0 |
| B0239 | Division | — | Rechne mir 3620 geteiilt durch 5 aus. | Diesen Auftrag kann ich so nicht ausführen. | 0 |
| B0252 | Differenz | — | Rechne bitte mit 124 minuus 15. | Diesen Auftrag kann ich so nicht ausführen. | 0 |
| B0256 | Geschichte | — | Ich möchte eine erfundene Geschichte über eine Postkutsche hören. | Diesen Auftrag kann ich so nicht ausführen. | 0 |
| B0257 | Geschichte | — | Denk dir eine Geeschichte über eine Spieluhr aus. | Diesen Auftrag kann ich so nicht ausführen. | 0 |
| B0260 | Text überarbeiten | Geschichte | Schreibe dieselbe Geschichte aus Sicht einse Kindes. | Eine Libelle hob ein silbernes Blatt auf. | 1 |
| B0261 | Text überarbeiten | Geschichte | Mach aus der Geschichte einen kurzen Dialog. | Diesen Auftrag kann ich so nicht ausführen. | 0 |
| B0262 | Text überarbeiten | Geschichte | Erzähl sie noch einmal als Piratenabenteuer. | Diesen Auftrag kann ich so nicht ausführen. | 0 |
| B0264 | Text überarbeiten | Geschichte | Führe die Geschichte mit einem Abennteuer fort. | Diesen Auftrag kann ich so nicht ausführen. | 0 |
| B0265 | Text überarbeiten | Geschichte | Bitte eine neue Fassung mit weinger Figuren. | Für diese Änderung an der Geschichte brauche ich das lokale Sprachmodell. | 1 |
| B0267 | Text überarbeiten | Geschichte | Jetzt soll ein Fuchs in der Geschichte vorkommen. | Diesen Auftrag kann ich so nicht ausführen. | 0 |
| B0268 | Text überarbeiten | Geschichte | Eräzhle die Handlung aus der Ichperspektive. | Diesen Auftrag kann ich so nicht ausführen. | 0 |
| B0281 | Suchvorschau | — | Ich hätte gern eine Wikipedia-Suche nach Merkur. | Diesen Auftrag kann ich so nicht ausführen. | 0 |
| B0291 | Suchvorschau | — | Nach welchem Artikel würde Wikipedia bei Island suchen? Schau nach. | Diesen Auftrag kann ich so nicht ausführen. | 0 |
| B0299 | Suchvorschau | — | Den Ausdruck Diorit möchte ich online nachschlagen lassen. | Mir fehlt eine freigegebene Quelle für diese Frage. | 0 |
| B0300 | Suchvorschau | — | Darf ich dich bitten, Obsidian im Netz zu recherchieren? | Mir fehlt eine freigegebene Quelle für diese Frage. | 0 |
| B0304 | Suchvorschau | — | Ich benötige eine Abfrage bei Wikipedia zu Lärche. | Diesen Auftrag kann ich so nicht ausführen. | 0 |
| B0316 | Suchvorschau | — | Ich wünnsche mir eine Onlinesuche zum Stichwort Expressionismus. | Diesen Auftrag kann ich so nicht ausführen. | 0 |

## Englisch

| Kennung | Aufgabe | Vorher | Frage | Beobachtete Antwort | Modellaufrufe |
|---|---|---|---|---|---:|
| B0338 | Einschalten | — | I need you to turn on Petallight now. | That is a hypothetical question. All devices keep their current state. | 0 |
| B0339 | Einschalten | — | Turn the Petallight light on in the Craft Room. | I cannot perform this request. | 0 |
| B0342 | Ausschalten | — | I'd like you to switch Petallight off now. | That is a hypothetical question. All devices keep their current state. | 0 |
| B0348 | Farbtemperatur setzen | — | Make Petallight 3650 kelvin please. | I cannot perform this request. | 0 |
| B0349 | Ausschalten | Einschalten | Can you turn it back off now? | Eine Libelle hob ein silbernes Blatt auf. | 1 |
| B0350 | Ausschalten | Einschalten | Please switch that one off again. | I cannot perform this request. | 0 |
| B0351 | Ausschalten | Einschalten | Now I'd like you to turn it off. | I cannot perform this request. | 0 |
| B0374 | Timer abbrechen | Timer | Get rid of the timer I just started. | Please give a specific duration or due time. | 0 |
| B0375 | Timer abbrechen | Timer | Cancel my most recent timer. | No matching personal timer or reminder was found. | 0 |
| B0390 | Suchvorschau | — | Please run a web search on Aurora. | Which public topic should I prepare for a Wikipedia search? | 0 |

