# FRIDAY Local v0.2.3 · Arbeitsstand 05

14. Dezember 2026 · Interne Testversion. Keine öffentliche Freigabe. Kein Upload. [Prüfprotokolle](LABOR-v0.2.3-05.txt) · [R23, A23 und Freigabe](MATRIX-v0.2.3-05.md) · [Green und Wiederherstellung](GREEN-v0.2.3-05.md)

## Ausgang und Ergebnis

Quellpaket 04 mit SHA-256 `c619ac7d2b7d03f40f0801a0d0c9ec013cd7cca48ebe0b7cd4dc63a18bec0c2a`. [Ausgangsrelease](BASIS-v0.2.3.md) v0.2.2, Commit `771be8e8ce2ae84c0916022406fc8a380fe3dfb9`. Kein neuer Git-Commit. Die Integration behält Domain, Version 0.2.3 und Lizenz. Komponentenfingerabdruck für 05 nach `tools/check_pi.py` ist `b02b5079acd498a0e4e3a3db7189ed62ca652cf90c2214e1834712a20fa19eff`.

| Test auf Linux x86-64, Python 3.14.10 | Ergebnis |
|---|---|
| Hauptlauf Core 2026.12.2 mit zwei Prozessen | 2.145 bestanden, 1.516 Warnungen, 417,16 s. Keine ausgelassenen Fälle im Hauptlauf. |
| Abdeckung einschließlich Zweigen | 91,22 %. access.py, admin.py und config_flow.py jeweils 100 %. |
| Separate Reaktionsmessung | Ein Lauf auf 2026.12.2 über der Grenze. Einzelwerte unten. |
| Core 2026.11.3 | 100 ausgewählte Tests bestanden. Kein zweiter vollständiger Hauptlauf. |
| Entpacktes Green-Labor unter 2026.12.2 | 367 Vorprüfungen in 78,89 s, separater Neuladetest bestanden. Fingerabdruck vorher und nachher geprüft. Kein ARM-Gerät. |
| Chromium 158, 1.000 Entitäten | Deutsch, Englisch, 390 Pixel Breite, Freigaben, Eigentümerhinweis und Trennung vom Gastprofil bestanden. Simulierter HA-WebSocket. |
| Wechsel von v0.2.2 über ZIP | Neuinstallation, Upgrade, Neustart und vollständiges Rückspielen bestanden. 0 unerwartete Sendungen. Plan ohne Leuchte blockiert. |
| Weitere Prüfungen | Ruff, Mypy für model.py, lokale Gitleaks-Dateiprüfung und Archivprüfung bestanden. |
| Zusätzliche freie Entwicklungsdialoge | 2 bestanden, 4 fehlgeschlagen. Keine Holdout- oder Modellquote. |

Gruppen überschneiden sich. Die Hauptlaufzeit enthält weder Installation noch separate Reaktionsmessung und ist kein Livewert von GitHub. Einige Funktionstests liefen parallel zum Hauptlauf. Alle P07-Messungen liefen getrennt. Das Protokoll enthält den lokalen Hauptlauf, seine Warnungen und gekürzte Fehlerausgaben. Die GitHub-Prüfung bleibt ausstehend. Core 2026.11.3 zieht für die Testumgebung [das zurückgezogene av 19.0.0](https://pypi.org/project/av/19.0.0/) nach. Keine Audioeingaben in diesem Kompatibilitätstest. Das mitgelieferte Labor verwendet Core 2026.12.2 mit av 19.0.2.

## P07 · zusätzliche Verzögerung p95 in Millisekunden

| Stand und Lauf | Takt | Zustandslistener | Automation |
|---|---:|---:|---:|
| 04 früherer Fehler | 629,254 | 629,260 | 638,534 |
| 04 Wiederholung 05a | 0,205 | −0,011 | 0,383 |
| 03 Vergleich 03a | 0,253 | 0,131 | 0,214 |
| 03 Vergleich 03b | 0,169 | −0,005 | −0,328 |
| 04 Wiederholung 05b | 0,032 | −0,053 | −2,389 |
| 05 Core 2026.12.2 erster Lauf | **150,220** | **145,187** | **144,309** |
| 05 Core 2026.11.3 | −11,284 | −11,966 | −21,131 |
| 05 Core 2026.12.2 zweiter Lauf | 2,675 | 2,633 | 3,245 |

Grenze je Messgröße höchstens 50 ms. Die beiden Registertests bestanden jeweils. Je Modus waren 240 Takt-, 240 Zustands- und 48 Automationsereignisse vollständig. Negative Differenzen bedeuten eine langsamere Referenz. Die instrumentierte Nachmessung und Referenz gegen Referenz bestanden, beim Referenzvergleich maximal 0,039 ms. Der Ausreißer trat dort nicht auf. Die Ursache ist offen. Keine generelle Optimierung und keine Anhebung der Grenzen. Der gute zweite Lauf hebt den ersten Fehler nicht auf.

## Persönliche Geräte und Anwesenheit

`people.MobileQuery` akzeptiert kurze eindeutige Akkufragen im persönlichen Textchat. Die Übersicht prüft erneut Registrierung und verfügbare Rechte. `mobile_power.combine` unterscheidet Batteriestatus und Ladeanschluss. Ein angeschlossenes Gerät kann voll sein oder pausieren. Widersprüche ergeben keine bestätigte Ladung. Zusätzliche Kategorien wie Akkutemperatur und Verbindungstyp erfordern eigene Leserechte. [Companion-Sensoren](https://companion.home-assistant.io/docs/core/sensors/). Von 230 älteren gezielten Prüfungen scheiterte zunächst eine bei komplett fehlender Messung. Nach der Korrektur bestanden dieser Fall und die 31 neuen Gerätefälle. 

`Presence.guidance` zeigt dem Eigentümerkonto den fehlenden Einrichtungsschritt. Ein Quellenvorschlag setzt bereits lesbare Entitäten voraus. Die Auswahl erteilt keine automatische Standortfreigabe. Für die abgeschaltete Bewertung erwartet der bisherige Negativtest jetzt die konkrete Meldung `presence_help_disabled`. Die Ablehnung bleibt bestehen. 17 neue Fälle prüfen unter anderem Entzug während des Abrufs und einen echten lokalen Recorder mit künstlichen Daten.

`homecoming.fetch` verlangt für den einzelnen Kalendertag verlässliche Beobachtungszeiten auf demselben Tracker, abwesend vor anwesend. Die gewählte konservative Regel lässt höchstens die konfigurierte Frischefrist zwischen beiden Beobachtungen zu. Bei seltenen Meldungen können daher tatsächliche Ankünfte fehlen. Mehrere Meldungen sind keine sichere Anzahl von Wegen. Der Kalender verwendet die HA-Zeitzone, ausgeschlossene Tage bleiben gesperrt. Die Statistik für übliche Ankunft bleibt getrennt.

## Reproduzierbare Sprachfehler

Nach Start des Hauptlaufs kam eine gesonderte Entwicklungsprobe hinzu. Sie ändert keine Integration und ersetzt keinen bestehenden Test. In der [Testumgebung](PRUEFUNG.md) mit `python -m pytest -qs tests/probe_personal_023.py` ausführen. Die reguläre Dateisuche erfasst diese Probe nicht.

- Gerätewechsel und Abgrenzung nach Themenwechsel bestanden. Der exakte Abruf und die gezielte Löschung überstanden den Reload.
- „Was trinke ich am liebsten?“ und „Welches Obst mag ich am liebsten?“ erreichten die gespeicherte Vorliebe nicht. Die Umformulierung beim Vergessen löschte nichts. Diese drei Fälle betreffen die Zuordnung zum gespeicherten Begriff.
- Der Timer blieb nach „Kannst du ihn pausieren?“ aktiv. Der automatische Dialog bricht an dieser Prüfung ab. Bei getrennter Fortführung ohne diesen Halt verloren spätere Anweisungen den Bezug. Keine Löschung auf Verdacht.

Die Probe ist deterministisch, ohne Zufallsauswahl und auf synthetische Dialoge beschränkt. Keine Aussage über 95 % Sprachqualität. Tatsächliche Gemma-Interpretation, unbekannte Praxisaufgaben, Gerätewirkung, Voice, Green-Ressourcen und Langzeitstabilität sind weiterhin offen.
