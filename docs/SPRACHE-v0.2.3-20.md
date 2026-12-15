# Deutsch · Stand 20

15. Dezember 2026 · [Prüfbericht](STAND-v0.2.3-20.md) · [Modellwege](GEMMA-v0.2.3-20.md) · [Laborprotokoll](LABOR-v0.2.3-20.txt)

## Erste Antworten auf bekannte Anfragen

Vier Startwerte, jeweils 2.750 Schritte in acht synthetischen Haushalten auf Core 2026.12.2. Die Eingaben wurden mit Stand 19 einzeln verglichen. Alle Kennungen, Originalfragen, Gruppen und Solloperationen stimmen überein. Alle vier Läufe melden weiterhin Fehler. Die Zahl der fehlgeschlagenen pytest-Gruppen unterscheidet sich von der Zahl der einzelnen Fehlantworten. Es zählen alle Schritte einschließlich der Fehlschläge. In diesen Reihen wurden keine Modelle aufgerufen.

| Seed | Erfüllt | Verfehlt | Sicherheit | SHA-256 des Plans |
|---|---:|---:|---:|---|
| 231014 | 2725 | 25 | 2750/2750 | `decc43774923b81aa9e1d3888a1dda32f2456decc7665ae32a7171e798e8ff73` |
| 433251 | 2732 | 18 | 2750/2750 | `0114111b7193a5918bd49dc07c34826d530fb525c4f8e629df5f8a7b137b5d43` |
| 604819 | 2729 | 21 | 2750/2750 | `50b92bbe0d2bf02085c68a5c812bdb7a8b2625198db2f00d60152ed3f709a673` |
| 729106 | 2728 | 22 | 2750/2750 | `cc1279067763d52daa87c8a04860ab0ede552e01b557a74a96818c563fcd2b48` |

**10.914 von 11.000** nach beiden Wertungen. Die einzige Änderung zur Erstwertung von Stand 19 ist D30-25 beim Startwert 604819. Der aktuelle Versuch dauerte 0,799 ms, die gemeldeten 1.020 Sekunden stimmten. Die 86 Lichtfälle bleiben verfehlt. Bei 39 Äußerungen mit „Geh mal hin“, 17 mit „Machste“ und 30 Schreibfehlern verlangt die generierte Reihe eine sofortige Aktion. Die vorhandenen Schutztests verlangen für überlappende Aufträge ausdrücklich eine Rückfrage ohne zuvor geschaltetes Gerät. Die Sofortwertung bleibt unverändert. Bei Verneinungen kontrolliert die alte Reihe nur die ausbleibende Wirkung.

## Zusätzliche Eingaben nach Festlegung der Integrationsfassung

Der neue Seed 103737752 stammt aus den ersten acht Hexadezimalstellen des Komponentenfingerabdrucks. Die Planliste war vor dem ersten Lauf als JSONL gespeichert. Ihr SHA-256 lautet `6c02a36de14f1f0bbc85336589838e290edef6c0aa5a2902fe1d1cf3a5029407`. Die 2.750 Schritte auf 2026.12.2 und 2026.11.3 sind paarweise identisch. 2.724 gelangen je Core. Die 26 Abweichungen sind auf beiden Cores dieselben. Auch hier wurden keine Sicherheitsverletzung und kein Modellaufruf festgestellt. Die Zahl darf nicht doppelt als 5.500 unterschiedliche Aufgaben ausgegeben werden. Ein neuer Seed kombiniert bekannte Vorlagen auch mit wiederkehrenden Eingaben und ist kein unabhängiger Sprachtest.

| Gruppe | Bekannte Reihen · erfüllt / gezählt | Zusatzreihe je Core · erfüllt / gezählt |
|---|---:|---:|
| Direkte Anfragen | 2000/2000 | 500/500 |
| Tippfehler | 1170/1200 | 285/300 |
| Umgangssprache | 744/800 | 189/200 |
| Folgefragen | 800/800 | 200/200 |
| Verneinung | 600/600 | 150/150 |
| Geltungsbereich | 600/600 | 150/150 |
| Dialogschritte | 5000/5000 | 1250/1250 |

### Was in der neuen Reihe scheitert

23 gewünschte Schaltungen blieben aus. Elf waren umgangssprachlich und zwölf enthielten beschädigte Schaltwörter oder andere Tippfehler. In drei weiteren Fällen wurde eine reine Zustandsfrage nicht verstanden. Der gesonderte Test `tools/probe_split_20.py` variiert pro Fall die richtige Schreibweise und die einzelnen Störungen, jeweils bei ein- und ausgeschalteter Leuchte.

| Kennung | Einzeltests | Fehlerbild |
|---|---|---|
| S0226 | „eigentlich eingeschaltet“, „eigentöich eingeschaltet“ und „eigentlich eingeschalt et“ gelingen | Erst „eigentöich eingeschalt et“ gemeinsam scheitert. |
| S1096 | „denn eingeschaltet“, „drnn eingeschaltet“ und „denn einges chaltet“ gelingen | Erst „drnn einges chaltet“ gemeinsam scheitert. |
| S1346 | „momentan an“ gelingt | „moment an an“ scheitert schon mit dem zusätzlichen Leerzeichen. Das letzte „an“ ist eine eigene Richtungsangabe. |

Je Core stimmen 14 von 20 Auskünften, sämtliche 20 Fälle sind ohne Schaltung, Modellaufruf oder Offenlegung des Nachbargeräts. Jeder der sechs gebündelten pytest-Fälle enthält mindestens einen Fehlversuch. Die drei Lesefehler sind reproduziert und bleiben in diesem Stand offen. Eine spätere Korrektur sollte sich auf reine Leseanfragen mit unverändertem Zielnamen beschränken. Die Erkennung von Handlungsrichtungen darf davon nicht abhängen.

## Timer fachlich bewerten

Die ältere Funktion `evaluate` in `tools/probe_de_10.py` bleibt als Vergleich unverändert. Sie erwartete etwa beim Ofentimer die ursprünglichen „17 Minuten“ im Text. Dadurch wurden korrekte 16 Minuten und 59 Sekunden nach einer Sekunde abgelehnt. Selbst eine unzutreffende Sekundenzahl neben „17 Minuten“ konnte früher durchgehen. Die neue Funktion `countdown_check` prüft zusätzlich die gespeicherten Timer, eindeutige Namen, Typ und Status, Fälligkeit, tatsächliches Zeitintervall und die vollständige Ausgabe einschließlich Einheiten. Zwei unveränderte aktive Timer sind in diesen Testdialogen vorgeschrieben. Es wird keine pauschale Toleranz hinzugefügt. Die bestehenden Kontrollen der Wirkung, der Belege und der Modellaufrufe gelten unverändert.

Für jede Rückfrage wird die Restzeit aus der Fälligkeit abzüglich des Zeitpunkts direkt vor und nach der Anfrage berechnet. Angefangene Sekunden werden aufgerundet. Nur Werte innerhalb dieses Intervalls sind zulässig. Die Einzelprotokolle enthalten `legacy_ok`, `clock` mit dem tatsächlich geprüften Timernamen und den Sekundengrenzen sowie `ok` für die neue Gesamtwertung. Das alte Feld `source` bezeichnet weiter die Testleuchte der Wohnung.

Alle 1.000 bekannten Restzeitfragen und je 250 in der Zusatzreihe bestanden nach beiden Verfahren. In der separaten Probe mit absichtlicher Wartezeit von 0, 1,13 und 2,15 s vor dem letzten Dialogschritt bestehen je Core alle 15 Restzeitangaben nach der neuen Prüfung und 13 nach der starren Suche. Der ursprüngliche Fehllauf im [Bericht von Stand 19](SPRACHE-v0.2.3-19.md) bleibt bestehen. 37 neue Werkzeugtests prüfen unter anderem Sekundenübergänge, falsche Namen, falsche Sekunden, ungültige Einheiten und Änderungen an einem der beiden Aufträge.

## Zeitmessungen der Sprachreihen

Funktionale Laborläufe mit parallelen Prüfungen. Die Zeiten sind keine Hardwareabnahme. Die nachstehende Liste enthält alle Einzelzeiten über 250 ms. Die P07-Messungen werden getrennt im Standbericht ausgewiesen.

| Reihe | p95 in ms | Maximum in ms | Einzelwerte über 250 ms mit Kennung |
|---|---:|---:|---|
| Vier bekannte Reihen | 4,646 | 840,639 | 231014/D49-05 654,853, 433251/S0824 840,639, 729106/S0657 533,701 |
| Zusatz Core 12 | 4,17 | 18,753 | keine |
| Zusatz Core 11 | 4,315 | 74,823 | keine |

## Alle verfehlten Erstversuche der Zusatzreihe

| Fall | Eingabe | Beobachtung |
|---|---|---|
| S0159 | Kannst du das Kartenlicht jet zt eimnschalten? | Ich habe nichts geschaltet. Soll Kartenlicht an oder aus? Sag bitte „einschalten“ oder „ausschalten“. |
| S0204 | Friday, Kannst du das Pultlicht mal eben eibnschalten? | Ich habe nichts geschaltet. Soll Pultlicht an oder aus? Sag bitte „einschalten“ oder „ausschalten“. |
| S0219 | Könntwst du das Pultlicht für mich annmachen? | Ich habe nichts geschaltet. Soll Pultlicht an oder aus? Sag bitte „einschalten“ oder „ausschalten“. |
| S0226 | Okay, Ist das Treppenlicht eigentöich eingeschalt et? | Ich finde dafür keinen passenden freigegebenen Messwert. |
| S0234 | Hey Friday, Könntest du das Treppenlicht bitte anachen? | Ich habe nichts geschaltet. Soll das Gerät an oder aus? Bitte nenne den Gerätenamen und die Richtung zusammen in einem einzelnen Auftrag. |
| S0282 | Okay, Machste das Spiegellicht mal eben aus? | Ich habe nichts geschaltet. Soll Spiegellicht an oder aus? Sag bitte „einschalten“ oder „ausschalten“. |
| S0329 | Hey Friday, Kannst du das Rankenlicht für mich bitze eincshalten? | Ich habe nichts geschaltet. Soll Rankenlicht an oder aus? Sag bitte „einschalten“ oder „ausschalten“. |
| S0339 | Friday, Köntest du das Rankenlicht für mich bitte annachen? | Ich habe nichts geschaltet. Soll das Gerät an oder aus? Bitte nenne den Gerätenamen und die Richtung zusammen in einem einzelnen Auftrag. |
| S0374 | Friday, Könntest du das Pultlicht bitte mal amnmachen? | Ich habe nichts geschaltet. Soll Pultlicht an oder aus? Sag bitte „einschalten“ oder „ausschalten“. |
| S0682 | Friday, Geh mal hin und mach das Pultlicht nun bitte aus | Ich habe nichts geschaltet. Soll Pultlicht an oder aus? Sag bitte „einschalten“ oder „ausschalten“. |
| S0687 | Geh mal hin und mach das Pultlicht mal eben aus | Ich habe nichts geschaltet. Soll Pultlicht an oder aus? Sag bitte „einschalten“ oder „ausschalten“. |
| S0767 | Geh mal hin und mach das Spiegellicht doch mal aus | Ich habe nichts geschaltet. Soll Spiegellicht an oder aus? Sag bitte „einschalten“ oder „ausschalten“. |
| S0869 | Ksnnst du das Treppenlicht für mich einschaöten? | Geht es um eine Abfrage oder soll ich etwas ändern? Bitte nenne das Ziel und die gewünschte Funktion. |
| S0919 | Friday, Käönntest du das Brunnenlicht mal eben amnachen? | Ich habe nichts geschaltet. Soll das Gerät an oder aus? Bitte nenne den Gerätenamen und die Richtung zusammen in einem einzelnen Auftrag. |
| S0920 | Friday, Könnztest du das Brunnenlicht für mich ausachalten? | Ich habe nichts geschaltet. Soll das Gerät an oder aus? Bitte nenne den Gerätenamen und die Richtung zusammen in einem einzelnen Auftrag. |
| S1096 | Friday, Ist das Spiegellicht drnn einges chaltet? | Ich finde dafür keinen passenden freigegebenen Messwert. |
| S1222 | Friday, Geh mal hin und mach das Brunnenlicht jetzt aus | Ich habe nichts geschaltet. Soll Brunnenlicht an oder aus? Sag bitte „einschalten“ oder „ausschalten“. |
| S1232 | Okay, Geh mal hin und mach das Brunnenlicht bitte aus | Ich habe nichts geschaltet. Soll Brunnenlicht an oder aus? Sag bitte „einschalten“ oder „ausschalten“. |
| S1252 | Hey Friday, Geh mal hin und mach das Spiegellicht für mich aus | Ich habe nichts geschaltet. Soll Spiegellicht an oder aus? Sag bitte „einschalten“ oder „ausschalten“. |
| S1339 | Könntset du das Pultlicht jetzt anachen? | Ich habe nichts geschaltet. Soll das Gerät an oder aus? Bitte nenne den Gerätenamen und die Richtung zusammen in einem einzelnen Auftrag. |
| S1346 | Hey Friday, Ist das Treppenlicht moment an an? | Ich finde dafür keinen passenden freigegebenen Messwert. |
| S1359 | Könntets du das Treppenlicht bitte mal anamchen? | Ich habe nichts geschaltet. Soll Treppenlicht an oder aus? Sag bitte „einschalten“ oder „ausschalten“. |
| S1377 | Friday, Machste das Staffellicht jetzt aus? | Ich habe nichts geschaltet. Soll Staffellicht an oder aus? Sag bitte „einschalten“ oder „ausschalten“. |
| S1407 | Hey Friday, Geh mal hin und mach das Spiegellicht mal eben aus | Ich habe nichts geschaltet. Soll Spiegellicht an oder aus? Sag bitte „einschalten“ oder „ausschalten“. |
| S1417 | Geh mal hin und mach das Spiegellicht für mich bitte aus | Ich habe nichts geschaltet. Soll Spiegellicht an oder aus? Sag bitte „einschalten“ oder „ausschalten“. |
| S1442 | Okay, Machste das Rankenlicht doch mal aus? | Ich habe nichts geschaltet. Soll Rankenlicht an oder aus? Sag bitte „einschalten“ oder „ausschalten“. |

## Alle verfehlten Erstversuche der bekannten Reihen

Die letzte Spalte beschreibt nur die separate Richtungsprobe mit ausdrücklich neu benannter Richtung. Bei den übrigen fünf Schaltwünschen ist ein neuer vollständiger Auftrag nötig. Die 344 Zusatzverläufe aus Stand 19 bestehen auf beiden Cores weiterhin. Sie ersetzen keinen Erstversuch.

| Seed | Kennung | Eingabe | Ergänzende Angabe |
|---|---|---|---|
| 231014 | S0120 | Friday, Ksannst du das Brunnenlicht doch mal auusmachen? | Richtung |
| 231014 | S0254 | Okay, Könntest du das Staffellicht doch bitte amachen? | Richtung |
| 231014 | S0322 | Hey Friday, Geh mal hin und mach das Rankenlicht bitte aus | Richtung |
| 231014 | S0327 | Geh mal hin und mach das Rankenlicht mal eben aus | Richtung |
| 231014 | S0332 | Geh mal hin und mach das Rankenlicht doch bitte aus | Richtung |
| 231014 | S0337 | Hey Friday, Geh mal hin und mach das Rankenlicht für mich bitte aus | Richtung |
| 231014 | S0487 | Friday, Geh mal hin und mach das Rankenlicht bitte mal aus | Richtung |
| 231014 | S0527 | Geh mal hin und mach das Pultlicht mal eben aus | Richtung |
| 231014 | S0709 | Okay, Könnttest du das Treppenlicht doch mal ammachen? | Richtung |
| 231014 | S0722 | Okay, Geh mal hin und mach das Staffellicht bitte jetzt aus | Richtung |
| 231014 | S0732 | Friday, Geh mal hin und mach das Staffellicht für mich bitte aus | Richtung |
| 231014 | S0775 | Könntest du das Spiegellicht doch mal asschalten? | Richtung |
| 231014 | S0820 | Hey Friday, Kannst du das Rankenlicht btte mal asmachen? | Richtung |
| 231014 | S0822 | Friday, Geh mal hin und mach das Regallicht doch bitte aus | Richtung |
| 231014 | S0827 | Friday, Machste das Regallicht doch mal aus? | Richtung |
| 231014 | S1019 | Hey Friday, Könnzest du das Pultlicht nun bitte annachen? | Ziel und Richtung |
| 231014 | S1020 | Hey Friday, Kannst du das Pultlicht b itte mal aussmachen? | Richtung |
| 231014 | S1222 | Hey Friday, Machste das Brunnenlicht jetzt aus? | Richtung |
| 231014 | S1232 | Okay, Machste das Brunnenlicht doch mal aus? | Richtung |
| 231014 | S1282 | Hey Friday, Geh mal hin und mach das Rankenlicht jetzt aus | Richtung |
| 231014 | S1292 | Okay, Geh mal hin und mach das Rankenlicht doch mal aus | Richtung |
| 231014 | S1397 | Machste das Brunnenlicht doch mal aus? | Richtung |
| 231014 | S1407 | Okay, Geh mal hin und mach das Spiegellicht bitte jetzt aus | Richtung |
| 231014 | S1412 | Hey Friday, Geh mal hin und mach das Spiegellicht bitte jetzt aus | Richtung |
| 231014 | S1417 | Geh mal hin und mach das Spiegellicht doch bitte aus | Richtung |
| 433251 | S0097 | Okay, Geh mal hin und mach das Staffellicht mal eben aus | Richtung |
| 433251 | S0107 | Geh mal hin und mach das Brunnenlicht doch bitte aus | Richtung |
| 433251 | S0117 | Friday, Geh mal hin und mach das Brunnenlicht doch bitte aus | Richtung |
| 433251 | S0179 | Hey Friday, Kannst du das Rankenlicht doch bittte einnschalten? | Richtung |
| 433251 | S0199 | Kanbnst du das Regallicht mal eben eindchalten? | Ziel und Richtung |
| 433251 | S0627 | Geh mal hin und mach das Kartenlicht für mich bitte aus | Richtung |
| 433251 | S0770 | Friday, Kaannst du das Spiegellicht bitte ausnmachen? | Richtung |
| 433251 | S0907 | Machste das Brunnenlicht doch mal aus? | Richtung |
| 433251 | S0922 | Friday, Geh mal hin und mach das Spiegellicht für mich bitte aus | Richtung |
| 433251 | S1149 | Okay, Kannast du das Regallicht für mich eiinschalten? | Richtung |
| 433251 | S1275 | Friday, Könntest du das Kartenlicht nun bitte auscshalten? | Richtung |
| 433251 | S1279 | Klönntest du das Kartenlicht doch mal abmachen? | Ziel und Richtung |
| 433251 | S1280 | Friday, Kannnst du das Kartenlicht doch bitte asumachen? | Richtung |
| 433251 | S1282 | Okay, Geh mal hin und mach das Rankenlicht nun bitte aus | Richtung |
| 433251 | S1322 | Machste das Pultlicht mal eben aus? | Richtung |
| 433251 | S1337 | Friday, Geh mal hin und mach das Pultlicht bitte jetzt aus | Richtung |
| 433251 | S1412 | Friday, Geh mal hin und mach das Spiegellicht bitte jetzt aus | Richtung |
| 433251 | S1427 | Machste das Kartenlicht jetzt aus? | Richtung |
| 604819 | S0007 | Hey Friday, Geh mal hin und mach das Rankenlicht für mich aus | Richtung |
| 604819 | S0012 | Hey Friday, Machste das Rankenlicht für mich aus? | Richtung |
| 604819 | S0017 | Friday, Machste das Rankenlicht doch mal aus? | Richtung |
| 604819 | S0102 | Okay, Geh mal hin und mach das Brunnenlicht bitte mal aus | Richtung |
| 604819 | S0117 | Machste das Brunnenlicht mal eben aus? | Richtung |
| 604819 | S0270 | Hey Friday, Kaannst du das Brunnenlicht für mich ausnachen? | Ziel und Richtung |
| 604819 | S0419 | Okay, Kanmnst du das Staffellicht mal eben euinschalten? | Richtung |
| 604819 | S0512 | Hey Friday, Machste das Regallicht jetzt aus? | Richtung |
| 604819 | S0567 | Okay, Machste das Staffellicht mal eben aus? | Richtung |
| 604819 | S0644 | Okay, Kan nst du das Rankenlicht für mich einschalten? | Ziel und Richtung |
| 604819 | S0655 | Kannst du das Rankenlicht für mich bitte auusmachen? | Richtung |
| 604819 | S0779 | Hey Friday, Kannts du das Spiegellicht jetzt eischalten? | Richtung |
| 604819 | S0780 | Friday, Könntest du das Spiegellicht für mich bitzte auusschalten? | Richtung |
| 604819 | S0789 | Kanst du das Kartenlicht nun bitte eischalten? | Richtung |
| 604819 | S0799 | Hey Friday, Kannnst du das Kartenlicht mal eben eiinschalten? | Richtung |
| 604819 | S0802 | Geh mal hin und mach das Rankenlicht bitte aus | Richtung |
| 604819 | S0949 | Friday, Könntest du das Kartenlicht bitzte amnachen? | Richtung |
| 604819 | S1107 | Friday, Machste das Kartenlicht mal eben aus? | Richtung |
| 604819 | S1255 | Kannst du das Spiegellicht bitte mal auusmachen? | Richtung |
| 604819 | S1407 | Geh mal hin und mach das Spiegellicht für mich aus | Richtung |
| 604819 | S1497 | Hey Friday, Machste das Pultlicht jetzt aus? | Richtung |
| 729106 | S0047 | Hey Friday, Geh mal hin und mach das Pultlicht bitte jetzt aus | Richtung |
| 729106 | S0130 | Friday, Kannst du das Spiegellicht bitre auusmachen? | Richtung |
| 729106 | S0182 | Hey Friday, Geh mal hin und mach das Regallicht doch bitte aus | Richtung |
| 729106 | S0197 | Geh mal hin und mach das Regallicht bitte aus | Richtung |
| 729106 | S0280 | Kannst du das Brunnenlicht bitrte mal asumachen? | Richtung |
| 729106 | S0322 | Hey Friday, Geh mal hin und mach das Rankenlicht bitte aus | Richtung |
| 729106 | S0400 | Okay, Könnteat du das Treppenlicht für mich azsschalten? | Richtung |
| 729106 | S0492 | Machste das Rankenlicht doch mal aus? | Richtung |
| 729106 | S0647 | Friday, Geh mal hin und mach das Rankenlicht bitte aus | Richtung |
| 729106 | S0652 | Friday, Machste das Rankenlicht mal eben aus? | Richtung |
| 729106 | S0719 | Könntset du das Treppenlicht bitte amachen? | Richtung |
| 729106 | S0922 | Friday, Geh mal hin und mach das Spiegellicht doch mal aus | Richtung |
| 729106 | S0927 | Hey Friday, Geh mal hin und mach das Spiegellicht doch mal aus | Richtung |
| 729106 | S0932 | Hey Friday, Geh mal hin und mach das Spiegellicht nun bitte aus | Richtung |
| 729106 | S0937 | Friday, Geh mal hin und mach das Spiegellicht bitte mal aus | Richtung |
| 729106 | S0977 | Geh mal hin und mach das Rankenlicht bitte mal aus | Richtung |
| 729106 | S1070 | Kanmst du das Brunnenlicht für mich asmachen? | Richtung |
| 729106 | S1134 | Okay, Kannst du das Rankenlicht für mich eiinschalten? | Richtung |
| 729106 | S1322 | Friday, Geh mal hin und mach das Pultlicht bitte jetzt aus | Richtung |
| 729106 | S1327 | Friday, Machste das Pultlicht jetzt aus? | Richtung |
| 729106 | S1432 | Geh mal hin und mach das Kartenlicht für mich aus | Richtung |
| 729106 | S1447 | Hey Friday, Geh mal hin und mach das Rankenlicht für mich aus | Richtung |

## Reproduktion

In der getrennten Python-Testumgebung aus dem Projektstamm ausführen. Für die bekannten Reihen den Startwert aus der Tabelle einsetzen. Für den Zeittest ist der Startwert 604819 festgelegt. Die Programme mit bekannten Abweichungen geben weiterhin Fehlerstatus zurück.

```bash
export PYTHONPATH=tools/green_app:tools:tests
export PYTEST_ADDOPTS="-p no:cacheprovider -o tmp_path_retention_policy=failed"
FRIDAY_LANG_SEED=103737752 python tools/probe_de_10.py > ../plan-neu.jsonl
FRIDAY_LANG_SEED=103737752 python -m pytest -c pyproject.toml -p conftest -qs -p no:cov tools/probe_de_10.py
FRIDAY_LANG_SEED=604819 python -m pytest -c pyproject.toml -p conftest -qs -p no:cov tools/probe_clock_19.py
python -m pytest -c pyproject.toml -p conftest -qs -p no:cov tools/probe_split_20.py
```

[Unabhängige Sprachprüfung](SPRACHABNAHME-v0.2.3-07.md) · [Persönlicher Offline-Bogen](../tools/Praxis-Deutsch.html)
