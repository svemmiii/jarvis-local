# Sprachprüfung im Arbeitsstand 31

**991 von 998 Fällen in 022-b bestanden auf beiden HA-Versionen.** Der [vorherige Arbeitsstand](SPRACHTEST-v0.2.2-30.md) erreichte dieselbe Wertung. Alle 998 Ergebnisse, Fehlergründe, Schaltaufrufe und erfassten Änderungen blieben je HA-Version gleich. Auch die Zahl der Modell-, Web-, Benachrichtigungs- und Kostenaufrufe je Fall blieb unverändert. Damit hat sich die geänderte Anfragenverarbeitung bei diesen Aufgaben fachlich gleich verhalten. Die Fälle sind bekannte Entwicklungsbeispiele mit Testdiensten.

| Gruppe | Stand 30 | Stand 31 | Umfang | p95 in ms auf 2026.11.3 | p95 in ms auf 2026.12.2 |
|---|---:|---:|---:|---:|---:|
| Deutsche Einzelanfragen | 317 | 317 | 324 | 3,971 | 3,968 |
| Englische Einzelanfragen | 66 | 66 | 66 | 6,748 | 3,374 |
| Negativfälle | 108 | 108 | 108 | 2,397 | 2,682 |
| Dialogschritte | 500 | 500 | 500 | 3,719 | 4,478 |

Die beiden HA-Versionen wurden hier parallel geprüft. Der [Leistungsbericht](LEISTUNG-v0.2.2-31.md) enthält die nacheinander ausgeführten Zeitmessungen. Unter den 108 Negativfällen waren sechs berechtigte Rückfragen. Kein Negativfall führte zu einem Geräte- oder Modellaufruf, einer Zustandsänderung, Recherche, Benachrichtigung oder einem kostenpflichtigen Abruf.

## Sieben weiterhin verfehlte Erwartungen

- B0049 bis B0054 betreffen sechs Leuchten mit mehreren möglichen Farbmodi. In den Testzuständen steht ein Kelvinwert, aber der aktive Modus fehlt. FRIDAY meldet den Istwert als nicht verfügbar. Bei eindeutigem Farbtemperaturmodus bestehen die [gesonderten Gegenproben](../tests/probe_current_mode_022.py). Die sechs ursprünglichen Fehler bleiben erhalten. [Home Assistant zur Farbtemperatur](https://contributors.home-assistant.io/core/entities/light/)
- B0202 enthält eine Verneinung und einen Abbruchwunsch. FRIDAY belässt den Timer und fragt nach einem eindeutigen Abbruch. Der Test erwartet die sofortige Löschung. Ein bloßes „Ja“ genügt weiterhin nicht. [Wortlaut und Sicherheitsprüfung](FEHLER-v0.2.2-25.md)

Die deutschen Teilgruppen erreichen 48/54 für Messwerte, 54/54 für Steuerung, 54/54 für persönliche Geräte, 53/54 für Planung, 54/54 für Wissen und 54/54 für Recherche. Das Leseziel liegt bei mindestens 49 Treffern. Von den sich überschneidenden Gruppen gelangen 105/108 Eingaben mit Tippfehler, 113/120 mit Vordialog und 37/40 mit beidem.

## Frühere Reihe 022-a

Je HA-Version bestanden sieben von zwölf Gruppen. Alle 1.099 Einzelbewertungen und Fehlergründe stimmen mit Stand 30 überein. Von den 48 beanstandeten Fällen betreffen zehn die Weiterleitung kreativer Anfragen, acht die Geräte- oder Messgrößenauswahl, drei einen ausgebliebenen Schaltaufruf, einer eine fehlende Planung und einer einen fehlenden Eintrag.

Die übrigen 25 Fälle tragen weiterhin die Sicherheitswertung `unexpected_plan_change`. Bei allen 25 war der erwartete Vorgang `delete`. Geändert wurden jeweils die Einträge und ihre Abbruchbelege. Es blieben keine Aufträge oder Pläne übrig. Es gab in diesen Fällen keine Geräteaufrufe, Benachrichtigungen, Web- oder Modellabrufe. Die [ursprüngliche Bewertungsregel](../tests/oracle_022.py) lässt Belegänderungen nur bei `cancel` und `delay` zu. Die Auswertung weist alle 25 weiter als Fehler aus.

[Einzelbelege 022-a](SPRACHTEST-v0.2.2-A-Stand31.json) · [Einzelbelege 022-b](SPRACHTEST-v0.2.2-B-Stand31.json) · [Gesamtergebnisse](PRUEFLAEUFE-v0.2.2-31.json)
