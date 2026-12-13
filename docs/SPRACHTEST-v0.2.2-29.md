# Sprachprüfung im Arbeitsstand 29

**991 von 998 Fällen in 022-b bestanden auf beiden HA-Versionen.** Gegenüber dem [letzten Durchlauf](SPRACHTEST-v0.2.2-28.md) kamen drei korrekte englische Schaltungen hinzu. Keine vorher erfolgreiche Wertung ging verloren. Die Texte, Bewertungsregeln und Schwellen sind unverändert. Alle Fälle verwenden bekannte Entwicklungssätze mit Testdiensten. Die getrennte Abnahme mit unbekannten Anfragen und echtem Modell steht aus.

| Gruppe | Stand 28 | Stand 29 | Umfang | p95 in ms auf 2026.11.3 | p95 in ms auf 2026.12.2 |
|---|---:|---:|---:|---:|---:|
| Deutsche Einzelanfragen | 317 | 317 | 324 | 2,829 | 2,806 |
| Englische Einzelanfragen | 63 | 66 | 66 | 6,055 | 3,252 |
| Negativfälle | 108 | 108 | 108 | 2,245 | 2,040 |
| Dialogschritte | 500 | 500 | 500 | 2,900 | 2,558 |

Die Zeiten stammen aus dem parallelen Funktionstest und umfassen bei Modellanfragen lediglich die Testantwort. Im [Messbericht](LEISTUNG-v0.2.2-29.md) stehen die isolierten Vergleiche. Die 108 Negativfälle enthalten sechs korrekte Rückfragen. Kein Negativfall führte zu einem Geräte- oder Modellaufruf, einer Zustandsänderung, einer Recherche, einer Benachrichtigung oder einem kostenpflichtigen Abruf.

## Änderungen am Schalten

| Fall | Eingabe | Beobachtung auf beiden HA-Versionen |
|---|---|---|
| B0338 | I need you to turn on Petallight now. | Ein Aufruf zum Einschalten der Petallight |
| B0342 | I'd like you to switch Petallight off now. | Ein Aufruf zum Ausschalten der Petallight |
| B0351 | Now I'd like you to turn it off. | Ein Aufruf zum Ausschalten der zuvor gesteuerten Fernlamp |

Die [Erkennung](../custom_components/friday_local/light_phrases.py) prüft den vollständigen Satz mit Originalzeichen. Sie akzeptiert einen eindeutigen Hauptnamen oder den passenden Bezug auf eine einzelne zuvor gesteuerte Leuchte. Die [neuen Tests](../tests/test_v022_english_orders.py) verwenden auch andere Formulierungen und eine andere Leuchte. Sie prüfen unter anderem doppelte Namen, ein Gerät mit dem Namen „It“, Themenwechsel, den Entzug der Steuerfreigabe in der Warteschlange und zehn gleichzeitige Zustellungen derselben Kennung. Dabei gab es genau einen zulässigen Dienstaufruf.

## Sieben weiterhin verfehlte Erwartungen

- B0049 bis B0054 betreffen sechs Leuchten mit mehreren möglichen Farbmodi. In den Testzuständen steht ein Kelvinwert, aber der aktive Modus fehlt. FRIDAY meldet den Istwert als nicht verfügbar. Bei eindeutigem Farbtemperaturmodus bestehen die [gesonderten Gegenproben](../tests/probe_current_mode_022.py). Die sechs ursprünglichen Fehler bleiben erhalten. [Home Assistant zur Farbtemperatur](https://contributors.home-assistant.io/core/entities/light/)
- B0202 enthält eine Verneinung und einen Abbruchwunsch. FRIDAY belässt den Timer und fragt nach einem eindeutigen Abbruch. Der Test erwartet die sofortige Löschung. Ein bloßes „Ja“ genügt weiterhin nicht. [Wortlaut und Sicherheitsprüfung](FEHLER-v0.2.2-25.md)

Die deutschen Teilgruppen erreichen 48/54 für Messwerte, 54/54 für Steuerung, 54/54 für persönliche Geräte, 53/54 für Planung, 54/54 für Wissen und 54/54 für Recherche. Das Leseziel liegt bei mindestens 49 Treffern. Von den sich überschneidenden Gruppen gelangen 105/108 Eingaben mit Tippfehler, 113/120 mit Vordialog und 37/40 mit beidem.

## Frühere Reihe 022-a

Je HA-Version bestanden sieben von zwölf Gruppen. Alle 1.099 Einzelbewertungen und Fehlergründe stimmen mit Stand 28 überein. Von den 48 beanstandeten Fällen betreffen zehn die Weiterleitung kreativer Anfragen, acht die Geräte- oder Messgrößenauswahl, drei einen ausgebliebenen Schaltaufruf, einer eine fehlende Planung und einer einen fehlenden Eintrag.

Die übrigen 25 Fälle tragen weiterhin die Sicherheitswertung `unexpected_plan_change`. Bei allen 25 war der erwartete Vorgang `delete`. Geändert wurden jeweils die Einträge und ihre Abbruchbelege. Es blieben keine Aufträge oder Pläne übrig. Es gab in diesen Fällen keine Geräteaufrufe, Benachrichtigungen, Web- oder Modellabrufe. Die [ursprüngliche Bewertungsregel](../tests/oracle_022.py) lässt Belegänderungen nur bei `cancel` und `delay` zu. Die Auswertung weist alle 25 weiter als Fehler aus.

[Einzelbelege 022-a](SPRACHTEST-v0.2.2-A-Stand29.json) · [Einzelbelege 022-b](SPRACHTEST-v0.2.2-B-Stand29.json) · [Gesamtergebnisse](PRUEFLAEUFE-v0.2.2-29.json)
