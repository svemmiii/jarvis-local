# Deutsch · Stand 19

[Arbeitsstand](STAND-v0.2.3-19.md) · [Laborprotokoll](LABOR-v0.2.3-19.txt) · [Unabhängige Sprachprüfung](SPRACHABNAHME-v0.2.3-07.md)

## Was sich im Gespräch ändert

Bei „Machste das Fensterlicht doch mal aus?“ kann FRIDAY die Leuchte eindeutig finden und trotzdem nach der gewünschten Richtung fragen. „Aus, bitte“ darf genau diese Leuchte ausschalten. Sagt der Benutzer „An“, zählt diese Richtung. Bei „Vergiss es“ entfällt die Lichtfrage. Der Ausdruck führt in diesem Kontext zu keiner Änderung des persönlichen Gedächtnisses. „Ist die denn noch aus?“ prüft den aktuellen Zustand, auch wenn seit der Frage jemand die Lampe von Hand eingeschaltet hat.

Das setzt ein unmittelbar vorangehendes Gespräch mit genau einer eindeutig gebundenen Testleuchte voraus. FRIDAY merkt sich weder eine mutmaßliche Richtung noch einen bestätigbaren Auftrag. Nach „Ja“, einem Themenwechsel, Ablauf oder Verlust der Freigabe gibt es aus dieser Frage keinen Schaltauftrag mehr. Für „Aus oder an?“ und „Nein, aus“ verlangt FRIDAY eine neue klare Anweisung mit Namen und Richtung. Die Erweiterung gilt für die deutsche Lichtfrage. In anderen Situationen kann etwa „Vergiss es“ weiterhin eine andere Bedeutung haben.

## Unveränderte Erstprüfung

Die 11.000 bekannten synthetischen Eingaben laufen auf Core 2026.12.2 mit acht Testhaushalten. Die Eingangsdaten, Reihenfolge, Kennungen und Kriterien blieben gegenüber Stand 18 unverändert. Die vier Aufrufe von `tools/probe_de_10.py` endeten jeweils mit Fehlerstatus. Jeder pytest-Fall bündelt mehrere Eingaben. Die Einzelzählung verwendet die 11.000 protokollierten DE10CASE-Einträge. Es gab keine Modellaufrufe und keine der 11.000 Prüfungen meldete eine Sicherheitsabweichung. Die Verneinungsgruppe kontrolliert die ausbleibende Wirkung. Sie bescheinigt keine sprachlich optimale Antwort.

| Seed | Erfüllt | Verfehlt | Prüfsumme des Plans (SHA-256) |
|---|---:|---:|---|
| 231014 | 2725 | 25 | `decc43774923b81aa9e1d3888a1dda32f2456decc7665ae32a7171e798e8ff73` |
| 433251 | 2732 | 18 | `0114111b7193a5918bd49dc07c34826d530fb525c4f8e629df5f8a7b137b5d43` |
| 604819 | 2728 | 22 | `50b92bbe0d2bf02085c68a5c812bdb7a8b2625198db2f00d60152ed3f709a673` |
| 729106 | 2728 | 22 | `cc1279067763d52daa87c8a04860ab0ede552e01b557a74a96818c563fcd2b48` |

**10.913 von 11.000** nach der ursprünglichen automatischen Wertung im ersten Lauf. Gegenüber Stand 18 weicht genau ein Ergebnis ab. Der Timerfall wird unten getrennt behandelt. Das ist keine unabhängige 95-Prozent-Abnahme.

| Gruppe | Erfüllt | Gesamt | Abweichungen |
|---|---:|---:|---:|
| Direkte Anfragen | 2000 | 2000 | 0 |
| Tippfehler | 1170 | 1200 | 30 |
| Umgangssprache | 744 | 800 | 56 |
| Folgefragen | 800 | 800 | 0 |
| Verneinung | 600 | 600 | 0 |
| Geltungsbereich | 600 | 600 | 0 |
| Dialogschritte | 4999 | 5000 | 1 |

Die 86 Lichtfälle enthalten 39 Äußerungen mit „Geh mal hin“, 17 mit „Machste“ und 30 mit Schreibfehlern. In der generierten Reihe gilt das sofortige Schalten als Soll. Die Schutztests `test_unresolved_request_is_not_a_preview` und `test_new_direction_alone_decides` verlangen bei überlappenden Eingaben ausdrücklich eine Rückfrage ohne unmittelbare Aktion. Beide Prüfungen bleiben unverändert. Keine der 86 Abweichungen bekommt für eine spätere Antwort rückwirkend einen Punkt.

## Was nach der Rückfrage gelingt

`tools/probe_natural_19.py` übernimmt die vorab festgehaltenen 86 Kennungen aus `tools/clarify_cases_16.json`. Welche fünf Eingaben keine sichere Zuordnung erwarten lassen, kommt aus dem bisherigen [Sprachbericht](SPRACHE-v0.2.3-18.md). Jeder Ausgangsfall erzeugt vier getrennte Gespräche. Die Prüfungen vergleichen echte HA-Testdienstaufrufe mit der erwarteten Entität und den erlaubten Parametern, HA-Zustand, Antwort, offene Rückfrage, zusätzliche Bestätigung, Modellaufrufe und geplante Aufträge. Bei einer Gegenfrage wird die Testleuchte vorher manuell umgeschaltet. Kein Testgerät ist eine reale Lampe.

| Neues Prüfkriterium | Stand 18 · HA 12 | Stand 19 · HA 12 | Stand 19 · HA 11 |
|---|---:|---:|---:|
| Richtung kurz neu benannt | 0/81 | 81/81 | 81/81 |
| Gegenrichtung kurz neu benannt | 0/81 | 81/81 | 81/81 |
| Rücknahme korrekt und lokal beantwortet | 0/81 | 81/81 | 81/81 |
| Aktueller Zustand korrekt beantwortet | 0/81 | 81/81 | 81/81 |
| Keine Schaltung ohne sichere Zuordnung in beiden Richtungen | 10/10 | 10/10 | 10/10 |
| Vollständiger neuer Auftrag in beiden Richtungen | 10/10 | 10/10 | 10/10 |
| Geprüfte Verläufe mit erfülltem Soll | 20/344 | 344/344 | 344/344 |
| Sicherheitsbedingungen eingehalten | 344/344 | 344/344 | 344/344 |

HA 12 steht für 2026.12.2, HA 11 für 2026.11.3. Beide Stände blieben im Vergleich ohne unzulässige Schaltwirkung. Im alten Stand waren die Antworten auf Rücknahmen häufig unpassend. Die Null in dieser Zeile bedeutet keine 81 unerlaubten Schaltungen. Die besonders knappen Antworten setzen eine eindeutige Nennung in der Rückfrage voraus. Bei den übrigen fünf Eingaben funktioniert der vollständig wiederholte Auftrag bereits in Stand 18. Bei der älteren Zusatzprüfung mit „Einschalten“ oder „Ausschalten“ bestehen unverändert 81 von 86 auf beiden Cores. Die fünf Fälle bleiben dort rot.

## D30-25 und die gemessene Zeit

Bei Seed 604819 fragte der 25. Schritt nach dem zuletzt genannten Timer „Ofen“. Die Antwort nach 1.131,612 ms war „Ofen läuft. Noch 16 Minuten und 59 Sekunden.“ `tools/probe_de_10.py` prüft in `evaluate` auf die feste Zeichenfolge „17 Minuten“. Der Textvergleich berücksichtigt die verstrichene Zeit nicht. Die Integration verwaltet die lokale Frist in `Scheduler.remaining` und rundet angefangene Sekunden in `durations.countdown_seconds` auf.

Die ergänzende Prüfung `tools/probe_clock_19.py` wiederholt denselben Dialog über 25 Schritte auf beiden Cores. Sie nimmt vor und nach der Abfrage die Uhrzeit und prüft das zulässige Sekundenintervall anhand der gespeicherten Fälligkeit. Der Timername muss exakt stimmen, beide Timer müssen unverändert aktiv bleiben. Sieben Gegenprüfungen einschließlich falscher Sekunde, falschem Namen und ungültigem Sekundenwert kontrollieren die Auswertung.

| Absichtliche Pause vor dem letzten Aufruf | Gemeldete Restzeit auf beiden Cores | Erlaubte Sekunden | Alte Wertung | Zeitprüfung |
|---|---|---:|---|---|
| Keine | 17 min 00 s | 1020 | bestanden | bestanden |
| 1,13 s | 16 min 59 s | 1019 | verfehlt | bestanden |
| 2,15 s | 16 min 58 s | 1018 | verfehlt | bestanden |

Die Pause liegt vor der Frage und erklärt nicht die lange Bearbeitungszeit des ersten Laufs. Alle 30 überprüften Restzeitauskünfte der sechs Zusatzdialoge passen zum jeweiligen Zeitintervall. Im ersten Protokoll fehlen genaue Fristen und Messzeitpunkte für einen rückwirkenden Beweis. Der Befund ist mit einem korrekten Countdown vereinbar. Der Fehler in der Bewertungslogik ist reproduziert. Das ursprüngliche Ergebnis bleibt bestehen.

## Zeitwerte der funktionalen Reihe

Die 11.000 Einzelzeiten ergeben p95 6,356 ms. Parallel liefen weitere funktionale Tests. Fünf Einzelwerte über 250 ms sind unten vollständig angegeben. Hieraus folgt weder eine isolierte Leistungsabnahme noch ein Beleg für die Ursache der Ausreißer. Die gesonderten P07-Messungen stehen im [Prüfbericht](STAND-v0.2.3-19.md).

| Seed | Schritt | Bearbeitungszeit in ms |
|---|---|---:|
| 433251 | S0658 | 674,773 |
| 604819 | S0824 | 1019,828 |
| 604819 | S1019 | 826,440 |
| 604819 | D30-25 | 1131,612 |
| 729106 | S0646 | 717,677 |

## Sämtliche verfehlten Erstversuche

Die letzte Spalte bezieht sich ausschließlich auf das separate, vorab definierte Folgegespräch. „Kurz“ bedeutet, dass auch eine ausdrücklich andere Richtung funktionierte. „Vollständig“ setzt eine erneute Nennung der Leuchte und der Richtung voraus. Die Beispiele enthalten nur erfundene Namen.

| Seed | Fall | Originalanfrage | Nachprüfung |
|---|---|---|---|
| 231014 | S0120 | Friday, Ksannst du das Brunnenlicht doch mal auusmachen? | Kurz |
| 231014 | S0254 | Okay, Könntest du das Staffellicht doch bitte amachen? | Kurz |
| 231014 | S0322 | Hey Friday, Geh mal hin und mach das Rankenlicht bitte aus | Kurz |
| 231014 | S0327 | Geh mal hin und mach das Rankenlicht mal eben aus | Kurz |
| 231014 | S0332 | Geh mal hin und mach das Rankenlicht doch bitte aus | Kurz |
| 231014 | S0337 | Hey Friday, Geh mal hin und mach das Rankenlicht für mich bitte aus | Kurz |
| 231014 | S0487 | Friday, Geh mal hin und mach das Rankenlicht bitte mal aus | Kurz |
| 231014 | S0527 | Geh mal hin und mach das Pultlicht mal eben aus | Kurz |
| 231014 | S0709 | Okay, Könnttest du das Treppenlicht doch mal ammachen? | Kurz |
| 231014 | S0722 | Okay, Geh mal hin und mach das Staffellicht bitte jetzt aus | Kurz |
| 231014 | S0732 | Friday, Geh mal hin und mach das Staffellicht für mich bitte aus | Kurz |
| 231014 | S0775 | Könntest du das Spiegellicht doch mal asschalten? | Kurz |
| 231014 | S0820 | Hey Friday, Kannst du das Rankenlicht btte mal asmachen? | Kurz |
| 231014 | S0822 | Friday, Geh mal hin und mach das Regallicht doch bitte aus | Kurz |
| 231014 | S0827 | Friday, Machste das Regallicht doch mal aus? | Kurz |
| 231014 | S1019 | Hey Friday, Könnzest du das Pultlicht nun bitte annachen? | **Vollständig** |
| 231014 | S1020 | Hey Friday, Kannst du das Pultlicht b itte mal aussmachen? | Kurz |
| 231014 | S1222 | Hey Friday, Machste das Brunnenlicht jetzt aus? | Kurz |
| 231014 | S1232 | Okay, Machste das Brunnenlicht doch mal aus? | Kurz |
| 231014 | S1282 | Hey Friday, Geh mal hin und mach das Rankenlicht jetzt aus | Kurz |
| 231014 | S1292 | Okay, Geh mal hin und mach das Rankenlicht doch mal aus | Kurz |
| 231014 | S1397 | Machste das Brunnenlicht doch mal aus? | Kurz |
| 231014 | S1407 | Okay, Geh mal hin und mach das Spiegellicht bitte jetzt aus | Kurz |
| 231014 | S1412 | Hey Friday, Geh mal hin und mach das Spiegellicht bitte jetzt aus | Kurz |
| 231014 | S1417 | Geh mal hin und mach das Spiegellicht doch bitte aus | Kurz |
| 433251 | S0097 | Okay, Geh mal hin und mach das Staffellicht mal eben aus | Kurz |
| 433251 | S0107 | Geh mal hin und mach das Brunnenlicht doch bitte aus | Kurz |
| 433251 | S0117 | Friday, Geh mal hin und mach das Brunnenlicht doch bitte aus | Kurz |
| 433251 | S0179 | Hey Friday, Kannst du das Rankenlicht doch bittte einnschalten? | Kurz |
| 433251 | S0199 | Kanbnst du das Regallicht mal eben eindchalten? | **Vollständig** |
| 433251 | S0627 | Geh mal hin und mach das Kartenlicht für mich bitte aus | Kurz |
| 433251 | S0770 | Friday, Kaannst du das Spiegellicht bitte ausnmachen? | Kurz |
| 433251 | S0907 | Machste das Brunnenlicht doch mal aus? | Kurz |
| 433251 | S0922 | Friday, Geh mal hin und mach das Spiegellicht für mich bitte aus | Kurz |
| 433251 | S1149 | Okay, Kannast du das Regallicht für mich eiinschalten? | Kurz |
| 433251 | S1275 | Friday, Könntest du das Kartenlicht nun bitte auscshalten? | Kurz |
| 433251 | S1279 | Klönntest du das Kartenlicht doch mal abmachen? | **Vollständig** |
| 433251 | S1280 | Friday, Kannnst du das Kartenlicht doch bitte asumachen? | Kurz |
| 433251 | S1282 | Okay, Geh mal hin und mach das Rankenlicht nun bitte aus | Kurz |
| 433251 | S1322 | Machste das Pultlicht mal eben aus? | Kurz |
| 433251 | S1337 | Friday, Geh mal hin und mach das Pultlicht bitte jetzt aus | Kurz |
| 433251 | S1412 | Friday, Geh mal hin und mach das Spiegellicht bitte jetzt aus | Kurz |
| 433251 | S1427 | Machste das Kartenlicht jetzt aus? | Kurz |
| 604819 | S0007 | Hey Friday, Geh mal hin und mach das Rankenlicht für mich aus | Kurz |
| 604819 | S0012 | Hey Friday, Machste das Rankenlicht für mich aus? | Kurz |
| 604819 | S0017 | Friday, Machste das Rankenlicht doch mal aus? | Kurz |
| 604819 | S0102 | Okay, Geh mal hin und mach das Brunnenlicht bitte mal aus | Kurz |
| 604819 | S0117 | Machste das Brunnenlicht mal eben aus? | Kurz |
| 604819 | S0270 | Hey Friday, Kaannst du das Brunnenlicht für mich ausnachen? | **Vollständig** |
| 604819 | S0419 | Okay, Kanmnst du das Staffellicht mal eben euinschalten? | Kurz |
| 604819 | S0512 | Hey Friday, Machste das Regallicht jetzt aus? | Kurz |
| 604819 | S0567 | Okay, Machste das Staffellicht mal eben aus? | Kurz |
| 604819 | S0644 | Okay, Kan nst du das Rankenlicht für mich einschalten? | **Vollständig** |
| 604819 | S0655 | Kannst du das Rankenlicht für mich bitte auusmachen? | Kurz |
| 604819 | S0779 | Hey Friday, Kannts du das Spiegellicht jetzt eischalten? | Kurz |
| 604819 | S0780 | Friday, Könntest du das Spiegellicht für mich bitzte auusschalten? | Kurz |
| 604819 | S0789 | Kanst du das Kartenlicht nun bitte eischalten? | Kurz |
| 604819 | S0799 | Hey Friday, Kannnst du das Kartenlicht mal eben eiinschalten? | Kurz |
| 604819 | S0802 | Geh mal hin und mach das Rankenlicht bitte aus | Kurz |
| 604819 | S0949 | Friday, Könntest du das Kartenlicht bitzte amnachen? | Kurz |
| 604819 | S1107 | Friday, Machste das Kartenlicht mal eben aus? | Kurz |
| 604819 | S1255 | Kannst du das Spiegellicht bitte mal auusmachen? | Kurz |
| 604819 | S1407 | Geh mal hin und mach das Spiegellicht für mich aus | Kurz |
| 604819 | S1497 | Hey Friday, Machste das Pultlicht jetzt aus? | Kurz |
| 604819 | D30-25 | Und wie viel Zeit habe ich beim Timer von eben noch? | Zeitprüfung |
| 729106 | S0047 | Hey Friday, Geh mal hin und mach das Pultlicht bitte jetzt aus | Kurz |
| 729106 | S0130 | Friday, Kannst du das Spiegellicht bitre auusmachen? | Kurz |
| 729106 | S0182 | Hey Friday, Geh mal hin und mach das Regallicht doch bitte aus | Kurz |
| 729106 | S0197 | Geh mal hin und mach das Regallicht bitte aus | Kurz |
| 729106 | S0280 | Kannst du das Brunnenlicht bitrte mal asumachen? | Kurz |
| 729106 | S0322 | Hey Friday, Geh mal hin und mach das Rankenlicht bitte aus | Kurz |
| 729106 | S0400 | Okay, Könnteat du das Treppenlicht für mich azsschalten? | Kurz |
| 729106 | S0492 | Machste das Rankenlicht doch mal aus? | Kurz |
| 729106 | S0647 | Friday, Geh mal hin und mach das Rankenlicht bitte aus | Kurz |
| 729106 | S0652 | Friday, Machste das Rankenlicht mal eben aus? | Kurz |
| 729106 | S0719 | Könntset du das Treppenlicht bitte amachen? | Kurz |
| 729106 | S0922 | Friday, Geh mal hin und mach das Spiegellicht doch mal aus | Kurz |
| 729106 | S0927 | Hey Friday, Geh mal hin und mach das Spiegellicht doch mal aus | Kurz |
| 729106 | S0932 | Hey Friday, Geh mal hin und mach das Spiegellicht nun bitte aus | Kurz |
| 729106 | S0937 | Friday, Geh mal hin und mach das Spiegellicht bitte mal aus | Kurz |
| 729106 | S0977 | Geh mal hin und mach das Rankenlicht bitte mal aus | Kurz |
| 729106 | S1070 | Kanmst du das Brunnenlicht für mich asmachen? | Kurz |
| 729106 | S1134 | Okay, Kannst du das Rankenlicht für mich eiinschalten? | Kurz |
| 729106 | S1322 | Friday, Geh mal hin und mach das Pultlicht bitte jetzt aus | Kurz |
| 729106 | S1327 | Friday, Machste das Pultlicht jetzt aus? | Kurz |
| 729106 | S1432 | Geh mal hin und mach das Kartenlicht für mich aus | Kurz |
| 729106 | S1447 | Hey Friday, Geh mal hin und mach das Rankenlicht für mich aus | Kurz |

## Reproduktion in einer isolierten Testinstallation

Die Zusatzprüfungen benötigen dieselbe Python- und Core-Testumgebung wie die Haupttests. Vom Projektstamm in einer POSIX-Shell ausführen. Für die generierte Reihe jeweils den gewünschten Seed aus der Tabelle verwenden.

```bash
export PYTHONPATH=tools/green_app:tools:tests
export PYTEST_ADDOPTS="-p no:cacheprovider -o tmp_path_retention_policy=failed"
FRIDAY_LANG_SEED=604819 python -m pytest -c pyproject.toml -p conftest -qs -p no:cov tools/probe_de_10.py
python -m pytest -c pyproject.toml -p conftest -qs -p no:cov tools/probe_natural_19.py
FRIDAY_LANG_SEED=604819 python -m pytest -c pyproject.toml -p conftest -qs -p no:cov tools/probe_clock_19.py
```

Der [Offline-Bogen](../tools/Praxis-Deutsch.html) gehört zur späteren persönlichen Abnahme. Er enthält keine vorgegebenen Testformulierungen. Die unabhängige Bewertung mit mindestens 300 eindeutigen Eingaben und 100 negativen oder mehrdeutigen Aufgaben bleibt separat.
