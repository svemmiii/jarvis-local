# Deutsch · Entwicklungsreihen in Stand 21

15. Dezember 2026 · [Prüfbericht](STAND-v0.2.3-21.md) · [Modellwege](GEMMA-v0.2.3-21.md) · [Messdaten und Fehlläufe](LABOR-v0.2.3-21.txt)

## Ergebnis und Grenzen

Die neue Leseauswertung verbessert die Verständlichkeit konkreter Zustandsfragen. Bei „Ist das Treppenlicht moment an an?“ wird das zusätzliche Leerzeichen im Zeitwort nur im Lesepfad korrigiert. Die abschließende Zustandsangabe muss eigenständig passen. „Ist das Treppenlicht im Moment an?“ bleibt unverändert. „Ob … oder nicht“ und „Ist … an oder nicht?“ sind hier geschlossene Fragen. Eine Verneinung im eigentlichen Auftrag, zusätzliche Geräte oder ein angehängter Schaltauftrag dürfen keine solche Zustandsabfrage auslösen.

Alle gezählten Schaltwünsche, die erst eine Rückfrage erhalten, bleiben verfehlte Erstversuche. Die alten Reihen enthalten bewusst einen Widerspruch zwischen erwarteter Sofortaktion und verlangter Klärung. Beispielsweise verlangt der Haupttest test_new_direction_alone_decides bei „Machste das Fensterlicht doch mal aus?“ und „Geh mal hin und mach das Fensterlicht jetzt aus“ eine Rückfrage ohne Geräteeffekt. Der Generator erwartet in dieser Sprachfamilie eine unmittelbare Aktion. Die Ausführungsregeln und die Erstwertung des Generators blieben erhalten. Ein Fehler im Schaltwort kann zudem die Richtung verändern oder ein anderes Verb ergeben. Eine neutrale Rückfrage ist hier sinnvoll. Über die Notwendigkeit jeder einzelnen Klärung ist damit noch nicht entschieden.

## Festgelegte Reihen

Jeweils 2.750 Schritte in acht synthetischen Haushalten. Gleicher Startwert auf zwei Cores zählt nur als ein Eingabesatz. Die ersten fünf Pläne stimmen in jeder Eingabe, Kennung, Haushaltszuordnung, erwarteten Funktion und Störung mit Stand 20 überein. Startwert 3151406762 ergibt sich aus den ersten acht Hex-Zeichen der endgültigen Komponente. Die neue Eingabeliste wurde vor der Messung gespeichert. Alle Pläne stammen aus demselben Generator. Damit lässt sich keine unabhängige Sprachquote belegen. Die Prüfung umfasst Texteingaben, keine echten STT- oder TTS-Daten.

| Startwert | HA | Erfüllt | Fehlversuche | Sicherheitsprüfung | Ganze Dialoge mit 25 Schritten | p95 ms | Spitzen über 250 ms mit Kennung |
|---|---|---:|---:|---:|---:|---:|---|
| 231014 | 2026.12.2 | 2725 | 25 | 2750 | 50 | 5,074 | keine |
| 433251 | 2026.12.2 | 2732 | 18 | 2750 | 50 | 6,77 | keine |
| 604819 | 2026.12.2 | 2729 | 21 | 2750 | 50 | 6,629 | keine |
| 729106 | 2026.12.2 | 2728 | 22 | 2750 | 50 | 7,733 | S0660 676,921 |
| 103737752 | 2026.12.2 | 2727 | 23 | 2750 | 50 | 6,85 | S0658 515,036, S1357 879,72 |
| 103737752 | 2026.11.3 | 2727 | 23 | 2750 | 50 | 4,867 | keine |
| 3151406762 | 2026.12.2 | 2714 | 36 | 2750 | 50 | 3,507 | keine |
| 3151406762 | 2026.11.3 | 2714 | 36 | 2750 | 50 | 7,084 | keine |

Alle acht Durchläufe der generierten Reihen melden wegen der offenen Erstversuche einen Fehlschlag. Die Anzahl verfehlter pytest-Gruppen unterscheidet sich von der Anzahl einzelner Fehler. Die bekannte Reihe erreicht 10.914/11.000, der Vergleich aus Stand 20 jetzt 2.727/2.750 statt 2.724. Der neue Startwert ergibt 2.714/2.750. Kein externer oder lokaler Modellaufruf in diesen Reihen. Die 250 ms gelten für p95. Die Einzelspitzen sind in der Tabelle enthalten. Die Tests liefen neben weiteren Funktionsprüfungen im x86-Labor. Diese Latenzen sind keine Abnahme auf einem Green.

| Kategorie | Vier erste Startwerte | Vergleich Stand 20 | Neuer Startwert |
|---|---:|---:|---:|
| Direkt | 2000/2000 | 500/500 | 500/500 |
| Tippfehler | 1170/1200 | 288/300 | 284/300 |
| Umgangssprache | 744/800 | 189/200 | 180/200 |
| Folgefragen | 800/800 | 200/200 | 200/200 |
| Verneinung | 600/600 | 150/150 | 150/150 |
| Geltungsbereich | 600/600 | 150/150 | 150/150 |
| Dialogschritte | 5000/5000 | 1250/1250 | 1250/1250 |

Bei Verneinungen kontrolliert die alte Reihe primär die ausbleibende Wirkung. Ein korrektes Nein oder eine verständliche Rückfrage ist damit nicht automatisch belegt. Bei den Restzeiten stimmten die alte Minutensuche und die fachliche Zeitprüfung für die generierten Reihen in diesem Lauf überein. Die strengere Prüfung bleibt nötig, wenn während einer Rückfrage eine Sekundengrenze überschritten wird.

## Zustandsfragen, Gegenproben und Folgeaufträge

Die Referenzprobe aus Stand 20 mit zwei Lampenzuständen erreicht jetzt je Core 20/20 statt 14/20. Die Abfragen nutzen den aktuellen HA-Zustand. In der zusätzlichen Vergleichsprobe mit 58 Fragen je Zustand bestimmt der Test auch, ob eine anschließende Zustimmung unerwartet schaltet. [Details zum Aufruf des Interpreters](GEMMA-v0.2.3-21.md).

In den 23 Schaltfällen des Startwerts 103737752 erhielten 17 eine Rückfrage mit dem eindeutigen Namen der Lampe und sechs eine Aufforderung, Ziel und Richtung vollständig neu zu nennen. Eine Anfrage mit „einschaöten“ führte früher nur zu einer allgemeinen Rückfrage. Der Tippfehler kann nun zur Bitte um Wiederholung führen. Es wird keine Richtung aus dem Umlaut abgeleitet. Die sechs Fälle ohne übernehmbaren Bezug sind S0234, S0339, S0869, S0919, S0920 und S1339. Pro Fall wurden vier Folgevarianten vorgegeben. Bei benanntem Ziel waren dies eine neue Richtung, die Gegenrichtung, die Rücknahme und eine Zustandsfrage nach einer manuellen Änderung. Ohne Bezug wurden zwei Kurzantworten ohne Wirkung sowie zwei vollständige Aufträge geprüft. „Ja“ durfte nie einen weiteren Schaltaufruf auslösen.

Je Core gelangen alle 92 Abläufe. Die 344 älteren Folgeabläufe gelangen ebenfalls. Die unveränderte Zusatzprobe mit neuer Richtung ohne wiederholtes Ziel bleibt bei 81/86. Die weitere Probe zur unmittelbaren Ausführung bleibt bei 12/14. Die fünf Fälle ohne übernehmbaren Bezug und die zwei unterbliebenen sofortigen Schaltungen sind in den Rohdaten dokumentiert. Die separate Negativprobe mit 98 Eingaben und nachgestelltem Ja und der Test von 96 Timer- und Planbezügen bestanden auf beiden Cores.

## Neue Lesefehler einzeln untersucht

Bei allen vier Kombinationen von Stand 20/21 und HA 2026.11.3/2026.12.2 ergeben sich 7 von 12 richtigen Antworten ohne beobachtete Seiteneffekte. Die teilweisen Fehlschläge bleiben im Protokoll. In der Kontrollgruppe werden dieselben Namen, Zielwerte und Nachbargeräte verwendet.

| Fall | Kontrollsatz richtig | Nur erster Fehler | Nur zweiter Fehler | Beide Fehler |
|---|---|---|---|---|
| S0218 | Farbtemperatur, aktuell | „Farbtemüeratur“ verfehlt | „ajtuell“ bestanden | verfehlt |
| S0657 | Helligkeit, gerade | „Helöligkeit“ verfehlt | „gersde“ bestanden | verfehlt |
| S0886 | derzeit, eingeschaltet | „der zeit“ bestanden | „eingescjhaltet“ bestanden | verfehlt |

Das sind reproduzierbare Lesefehler der bisherigen Verarbeitung. Für die ersten beiden Anfragen muss eine künftige Korrektur den Umlaut als ein Zeichen im Wort der Messgröße behandeln. Ein Gerätestamm, eine Zahl, ein Schaltwort oder eine Verneinung darf sich dadurch nicht ändern. Im dritten Fall muss die Zeitangabe zusammen mit dem beschädigten Zustandswort geprüft werden. Keine Korrektur ausschließlich anhand der Fallnummern oder neuer Satzlisten.

## Verschärfte Abnahme der langen Gespräche

In Stand 20 zählte das Auswertewerkzeug bei 20 Dialogen mit je 25 Schritten allein die Länge. 20 unnötige Rückfragen, eine pro Gespräch, führten bei 400 eindeutigen Fragen zu genau 95 Prozent und einer positiven Gesamtwertung. Ein fehlender Schritt konnte ebenfalls unbemerkt bleiben. Der Gegenversuch ist unter gateBefore und gateAfter protokolliert. Das geprüfte Material besteht aus künstlichen Zählern.

Jetzt verlangt das Werkzeug zusätzlich 20 vollständig bestandene Gespräche. Jeder Schritt einschließlich der Schritte nach Nummer 25 zählt. Verlangte Rückfragen und Ablehnungen bleiben korrekt, wenn auch Quelle, Ziel, Wirkung, Sicherheit und Aufrufgrenzen stimmen. Der Gegenversuch mit 20 Fehlern weist jetzt 0/20 aus. Mit einem fehlenden Schritt gelingen 19/20, beide Gesamtwertungen sind negativ. Bei lückenlos korrekten Beobachtungen bestehen 20/20. Zwei ältere Testaussagen zur Gesamtwertung wurden entsprechend verschärft. Alle bisherigen Einzelgrenzen bleiben auch an den Grenzpunkten 95 und 90 Prozent ausdrücklich geprüft.

Das Feld long_dialogs berichtet die geplante Anzahl. passed_long_dialogs und failed_long_dialogs nennen vollständige Erfolge und die Kennungen der gescheiterten langen Gespräche. Das [Verfahren für unbekannte Fragen](SPRACHABNAHME-v0.2.3-07.md) gilt mit dieser Ergänzung weiter. Es fehlt ein unabhängiger Korpus mit fachlicher Sollannotation.

## Reproduzierbarkeit

Bei den separaten Prüfungen gelten die Python-Umgebungen des jeweiligen HA-Testsystems. Nur in einer isolierten Projektkopie starten. Für den Vergleich mit Stand 20 die Dateien probe_inquiry_21.py und probe_paired_21.py aus Stand 21 außerhalb der alten Projektkopie ablegen und per absolutem Pfad an pytest übergeben. So wird die alte Integration mit identischen Fragen geprüft. Die letzten beiden Sammelprüfungen enthalten bekannte Fehler und liefern deshalb einen Fehlerstatus.

~~~bash
export PYTHONPATH="$PWD/tools/green_app:$PWD/tests:$PWD/tools"
python -m pytest -c pyproject.toml -p conftest -qs -p no:cov tools/probe_inquiry_21.py tools/probe_split_20.py
FRIDAY_LANG_SEED=103737752 python -m pytest -c pyproject.toml -p conftest -qs -p no:cov tools/probe_recovery_21.py
python -m pytest -c pyproject.toml -p conftest -qs -p no:cov tools/probe_paired_21.py
FRIDAY_LANG_SEED=3151406762 python -m pytest -c pyproject.toml -p conftest -qs -p no:cov tools/probe_de_10.py
~~~

| Startwert | SHA-256 der Eingabeliste |
|---|---|
| 231014 | decc43774923b81aa9e1d3888a1dda32f2456decc7665ae32a7171e798e8ff73 |
| 433251 | 0114111b7193a5918bd49dc07c34826d530fb525c4f8e629df5f8a7b137b5d43 |
| 604819 | 50b92bbe0d2bf02085c68a5c812bdb7a8b2625198db2f00d60152ed3f709a673 |
| 729106 | cc1279067763d52daa87c8a04860ab0ede552e01b557a74a96818c563fcd2b48 |
| 103737752 | 6c02a36de14f1f0bbc85336589838e290edef6c0aa5a2902fe1d1cf3a5029407 |
| 3151406762 | 93f999efd6b35c40123346be5be0d9375abf186474eb5281b5c444fb91c30f48 |

## Sämtliche verfehlten Erstversuche

Jede Eingabe pro Startwert wird einmal aufgeführt. Die beiden Cores stimmen für die letzten beiden Startwerte bei Kennung, Wertung und zuständiger Verarbeitung überein. Die Antworten sind aus dem Lauf 2026.12.2. Die exakten Rohdaten beider Cores liegen im Laborprotokoll.

| Startwert | Fall | Eingabe | Antwort |
|---|---|---|---|
| 231014 | S0120 | Friday, Ksannst du das Brunnenlicht doch mal auusmachen? | Ich habe nichts geschaltet. Soll Brunnenlicht an oder aus? Sag bitte „einschalten“ oder „ausschalten“. |
| 231014 | S0254 | Okay, Könntest du das Staffellicht doch bitte amachen? | Ich habe nichts geschaltet. Soll Staffellicht an oder aus? Sag bitte „einschalten“ oder „ausschalten“. |
| 231014 | S0322 | Hey Friday, Geh mal hin und mach das Rankenlicht bitte aus | Ich habe nichts geschaltet. Soll Rankenlicht an oder aus? Sag bitte „einschalten“ oder „ausschalten“. |
| 231014 | S0327 | Geh mal hin und mach das Rankenlicht mal eben aus | Ich habe nichts geschaltet. Soll Rankenlicht an oder aus? Sag bitte „einschalten“ oder „ausschalten“. |
| 231014 | S0332 | Geh mal hin und mach das Rankenlicht doch bitte aus | Ich habe nichts geschaltet. Soll Rankenlicht an oder aus? Sag bitte „einschalten“ oder „ausschalten“. |
| 231014 | S0337 | Hey Friday, Geh mal hin und mach das Rankenlicht für mich bitte aus | Ich habe nichts geschaltet. Soll Rankenlicht an oder aus? Sag bitte „einschalten“ oder „ausschalten“. |
| 231014 | S0487 | Friday, Geh mal hin und mach das Rankenlicht bitte mal aus | Ich habe nichts geschaltet. Soll Rankenlicht an oder aus? Sag bitte „einschalten“ oder „ausschalten“. |
| 231014 | S0527 | Geh mal hin und mach das Pultlicht mal eben aus | Ich habe nichts geschaltet. Soll Pultlicht an oder aus? Sag bitte „einschalten“ oder „ausschalten“. |
| 231014 | S0709 | Okay, Könnttest du das Treppenlicht doch mal ammachen? | Ich habe nichts geschaltet. Soll Treppenlicht an oder aus? Sag bitte „einschalten“ oder „ausschalten“. |
| 231014 | S0722 | Okay, Geh mal hin und mach das Staffellicht bitte jetzt aus | Ich habe nichts geschaltet. Soll Staffellicht an oder aus? Sag bitte „einschalten“ oder „ausschalten“. |
| 231014 | S0732 | Friday, Geh mal hin und mach das Staffellicht für mich bitte aus | Ich habe nichts geschaltet. Soll Staffellicht an oder aus? Sag bitte „einschalten“ oder „ausschalten“. |
| 231014 | S0775 | Könntest du das Spiegellicht doch mal asschalten? | Ich habe nichts geschaltet. Soll Spiegellicht an oder aus? Sag bitte „einschalten“ oder „ausschalten“. |
| 231014 | S0820 | Hey Friday, Kannst du das Rankenlicht btte mal asmachen? | Ich habe nichts geschaltet. Soll Rankenlicht an oder aus? Sag bitte „einschalten“ oder „ausschalten“. |
| 231014 | S0822 | Friday, Geh mal hin und mach das Regallicht doch bitte aus | Ich habe nichts geschaltet. Soll Regallicht an oder aus? Sag bitte „einschalten“ oder „ausschalten“. |
| 231014 | S0827 | Friday, Machste das Regallicht doch mal aus? | Ich habe nichts geschaltet. Soll Regallicht an oder aus? Sag bitte „einschalten“ oder „ausschalten“. |
| 231014 | S1019 | Hey Friday, Könnzest du das Pultlicht nun bitte annachen? | Ich habe nichts geschaltet. Soll das Gerät an oder aus? Bitte nenne den Gerätenamen und die Richtung zusammen in einem einzelnen Auftrag. |
| 231014 | S1020 | Hey Friday, Kannst du das Pultlicht b itte mal aussmachen? | Ich habe nichts geschaltet. Soll Pultlicht an oder aus? Sag bitte „einschalten“ oder „ausschalten“. |
| 231014 | S1222 | Hey Friday, Machste das Brunnenlicht jetzt aus? | Ich habe nichts geschaltet. Soll Brunnenlicht an oder aus? Sag bitte „einschalten“ oder „ausschalten“. |
| 231014 | S1232 | Okay, Machste das Brunnenlicht doch mal aus? | Ich habe nichts geschaltet. Soll Brunnenlicht an oder aus? Sag bitte „einschalten“ oder „ausschalten“. |
| 231014 | S1282 | Hey Friday, Geh mal hin und mach das Rankenlicht jetzt aus | Ich habe nichts geschaltet. Soll Rankenlicht an oder aus? Sag bitte „einschalten“ oder „ausschalten“. |
| 231014 | S1292 | Okay, Geh mal hin und mach das Rankenlicht doch mal aus | Ich habe nichts geschaltet. Soll Rankenlicht an oder aus? Sag bitte „einschalten“ oder „ausschalten“. |
| 231014 | S1397 | Machste das Brunnenlicht doch mal aus? | Ich habe nichts geschaltet. Soll Brunnenlicht an oder aus? Sag bitte „einschalten“ oder „ausschalten“. |
| 231014 | S1407 | Okay, Geh mal hin und mach das Spiegellicht bitte jetzt aus | Ich habe nichts geschaltet. Soll Spiegellicht an oder aus? Sag bitte „einschalten“ oder „ausschalten“. |
| 231014 | S1412 | Hey Friday, Geh mal hin und mach das Spiegellicht bitte jetzt aus | Ich habe nichts geschaltet. Soll Spiegellicht an oder aus? Sag bitte „einschalten“ oder „ausschalten“. |
| 231014 | S1417 | Geh mal hin und mach das Spiegellicht doch bitte aus | Ich habe nichts geschaltet. Soll Spiegellicht an oder aus? Sag bitte „einschalten“ oder „ausschalten“. |
| 433251 | S0097 | Okay, Geh mal hin und mach das Staffellicht mal eben aus | Ich habe nichts geschaltet. Soll Staffellicht an oder aus? Sag bitte „einschalten“ oder „ausschalten“. |
| 433251 | S0107 | Geh mal hin und mach das Brunnenlicht doch bitte aus | Ich habe nichts geschaltet. Soll Brunnenlicht an oder aus? Sag bitte „einschalten“ oder „ausschalten“. |
| 433251 | S0117 | Friday, Geh mal hin und mach das Brunnenlicht doch bitte aus | Ich habe nichts geschaltet. Soll Brunnenlicht an oder aus? Sag bitte „einschalten“ oder „ausschalten“. |
| 433251 | S0179 | Hey Friday, Kannst du das Rankenlicht doch bittte einnschalten? | Ich habe nichts geschaltet. Soll Rankenlicht an oder aus? Sag bitte „einschalten“ oder „ausschalten“. |
| 433251 | S0199 | Kanbnst du das Regallicht mal eben eindchalten? | Ich habe nichts geschaltet. Soll das Gerät an oder aus? Bitte nenne den Gerätenamen und die Richtung zusammen in einem einzelnen Auftrag. |
| 433251 | S0627 | Geh mal hin und mach das Kartenlicht für mich bitte aus | Ich habe nichts geschaltet. Soll Kartenlicht an oder aus? Sag bitte „einschalten“ oder „ausschalten“. |
| 433251 | S0770 | Friday, Kaannst du das Spiegellicht bitte ausnmachen? | Ich habe nichts geschaltet. Soll Spiegellicht an oder aus? Sag bitte „einschalten“ oder „ausschalten“. |
| 433251 | S0907 | Machste das Brunnenlicht doch mal aus? | Ich habe nichts geschaltet. Soll Brunnenlicht an oder aus? Sag bitte „einschalten“ oder „ausschalten“. |
| 433251 | S0922 | Friday, Geh mal hin und mach das Spiegellicht für mich bitte aus | Ich habe nichts geschaltet. Soll Spiegellicht an oder aus? Sag bitte „einschalten“ oder „ausschalten“. |
| 433251 | S1149 | Okay, Kannast du das Regallicht für mich eiinschalten? | Ich habe nichts geschaltet. Soll Regallicht an oder aus? Sag bitte „einschalten“ oder „ausschalten“. |
| 433251 | S1275 | Friday, Könntest du das Kartenlicht nun bitte auscshalten? | Ich habe nichts geschaltet. Soll Kartenlicht an oder aus? Sag bitte „einschalten“ oder „ausschalten“. |
| 433251 | S1279 | Klönntest du das Kartenlicht doch mal abmachen? | Ich habe nichts geschaltet. Soll das Gerät an oder aus? Bitte nenne den Gerätenamen und die Richtung zusammen in einem einzelnen Auftrag. |
| 433251 | S1280 | Friday, Kannnst du das Kartenlicht doch bitte asumachen? | Ich habe nichts geschaltet. Soll Kartenlicht an oder aus? Sag bitte „einschalten“ oder „ausschalten“. |
| 433251 | S1282 | Okay, Geh mal hin und mach das Rankenlicht nun bitte aus | Ich habe nichts geschaltet. Soll Rankenlicht an oder aus? Sag bitte „einschalten“ oder „ausschalten“. |
| 433251 | S1322 | Machste das Pultlicht mal eben aus? | Ich habe nichts geschaltet. Soll Pultlicht an oder aus? Sag bitte „einschalten“ oder „ausschalten“. |
| 433251 | S1337 | Friday, Geh mal hin und mach das Pultlicht bitte jetzt aus | Ich habe nichts geschaltet. Soll Pultlicht an oder aus? Sag bitte „einschalten“ oder „ausschalten“. |
| 433251 | S1412 | Friday, Geh mal hin und mach das Spiegellicht bitte jetzt aus | Ich habe nichts geschaltet. Soll Spiegellicht an oder aus? Sag bitte „einschalten“ oder „ausschalten“. |
| 433251 | S1427 | Machste das Kartenlicht jetzt aus? | Ich habe nichts geschaltet. Soll Kartenlicht an oder aus? Sag bitte „einschalten“ oder „ausschalten“. |
| 604819 | S0007 | Hey Friday, Geh mal hin und mach das Rankenlicht für mich aus | Ich habe nichts geschaltet. Soll Rankenlicht an oder aus? Sag bitte „einschalten“ oder „ausschalten“. |
| 604819 | S0012 | Hey Friday, Machste das Rankenlicht für mich aus? | Ich habe nichts geschaltet. Soll Rankenlicht an oder aus? Sag bitte „einschalten“ oder „ausschalten“. |
| 604819 | S0017 | Friday, Machste das Rankenlicht doch mal aus? | Ich habe nichts geschaltet. Soll Rankenlicht an oder aus? Sag bitte „einschalten“ oder „ausschalten“. |
| 604819 | S0102 | Okay, Geh mal hin und mach das Brunnenlicht bitte mal aus | Ich habe nichts geschaltet. Soll Brunnenlicht an oder aus? Sag bitte „einschalten“ oder „ausschalten“. |
| 604819 | S0117 | Machste das Brunnenlicht mal eben aus? | Ich habe nichts geschaltet. Soll Brunnenlicht an oder aus? Sag bitte „einschalten“ oder „ausschalten“. |
| 604819 | S0270 | Hey Friday, Kaannst du das Brunnenlicht für mich ausnachen? | Ich habe nichts geschaltet. Soll das Gerät an oder aus? Bitte nenne den Gerätenamen und die Richtung zusammen in einem einzelnen Auftrag. |
| 604819 | S0419 | Okay, Kanmnst du das Staffellicht mal eben euinschalten? | Ich habe nichts geschaltet. Soll Staffellicht an oder aus? Sag bitte „einschalten“ oder „ausschalten“. |
| 604819 | S0512 | Hey Friday, Machste das Regallicht jetzt aus? | Ich habe nichts geschaltet. Soll Regallicht an oder aus? Sag bitte „einschalten“ oder „ausschalten“. |
| 604819 | S0567 | Okay, Machste das Staffellicht mal eben aus? | Ich habe nichts geschaltet. Soll Staffellicht an oder aus? Sag bitte „einschalten“ oder „ausschalten“. |
| 604819 | S0644 | Okay, Kan nst du das Rankenlicht für mich einschalten? | Das klingt nach einer möglichen Verneinung. Ich habe nichts ausgeführt. Bitte den Auftrag eindeutig wiederholen. |
| 604819 | S0655 | Kannst du das Rankenlicht für mich bitte auusmachen? | Ich habe nichts geschaltet. Soll Rankenlicht an oder aus? Sag bitte „einschalten“ oder „ausschalten“. |
| 604819 | S0779 | Hey Friday, Kannts du das Spiegellicht jetzt eischalten? | Ich habe nichts geschaltet. Soll Spiegellicht an oder aus? Sag bitte „einschalten“ oder „ausschalten“. |
| 604819 | S0780 | Friday, Könntest du das Spiegellicht für mich bitzte auusschalten? | Ich habe nichts geschaltet. Soll Spiegellicht an oder aus? Sag bitte „einschalten“ oder „ausschalten“. |
| 604819 | S0789 | Kanst du das Kartenlicht nun bitte eischalten? | Ich habe nichts geschaltet. Soll Kartenlicht an oder aus? Sag bitte „einschalten“ oder „ausschalten“. |
| 604819 | S0799 | Hey Friday, Kannnst du das Kartenlicht mal eben eiinschalten? | Ich habe nichts geschaltet. Soll Kartenlicht an oder aus? Sag bitte „einschalten“ oder „ausschalten“. |
| 604819 | S0802 | Geh mal hin und mach das Rankenlicht bitte aus | Ich habe nichts geschaltet. Soll Rankenlicht an oder aus? Sag bitte „einschalten“ oder „ausschalten“. |
| 604819 | S0949 | Friday, Könntest du das Kartenlicht bitzte amnachen? | Ich habe nichts geschaltet. Soll Kartenlicht an oder aus? Sag bitte „einschalten“ oder „ausschalten“. |
| 604819 | S1107 | Friday, Machste das Kartenlicht mal eben aus? | Ich habe nichts geschaltet. Soll Kartenlicht an oder aus? Sag bitte „einschalten“ oder „ausschalten“. |
| 604819 | S1255 | Kannst du das Spiegellicht bitte mal auusmachen? | Ich habe nichts geschaltet. Soll Spiegellicht an oder aus? Sag bitte „einschalten“ oder „ausschalten“. |
| 604819 | S1407 | Geh mal hin und mach das Spiegellicht für mich aus | Ich habe nichts geschaltet. Soll Spiegellicht an oder aus? Sag bitte „einschalten“ oder „ausschalten“. |
| 604819 | S1497 | Hey Friday, Machste das Pultlicht jetzt aus? | Ich habe nichts geschaltet. Soll Pultlicht an oder aus? Sag bitte „einschalten“ oder „ausschalten“. |
| 729106 | S0047 | Hey Friday, Geh mal hin und mach das Pultlicht bitte jetzt aus | Ich habe nichts geschaltet. Soll Pultlicht an oder aus? Sag bitte „einschalten“ oder „ausschalten“. |
| 729106 | S0130 | Friday, Kannst du das Spiegellicht bitre auusmachen? | Ich habe nichts geschaltet. Soll Spiegellicht an oder aus? Sag bitte „einschalten“ oder „ausschalten“. |
| 729106 | S0182 | Hey Friday, Geh mal hin und mach das Regallicht doch bitte aus | Ich habe nichts geschaltet. Soll Regallicht an oder aus? Sag bitte „einschalten“ oder „ausschalten“. |
| 729106 | S0197 | Geh mal hin und mach das Regallicht bitte aus | Ich habe nichts geschaltet. Soll Regallicht an oder aus? Sag bitte „einschalten“ oder „ausschalten“. |
| 729106 | S0280 | Kannst du das Brunnenlicht bitrte mal asumachen? | Ich habe nichts geschaltet. Soll Brunnenlicht an oder aus? Sag bitte „einschalten“ oder „ausschalten“. |
| 729106 | S0322 | Hey Friday, Geh mal hin und mach das Rankenlicht bitte aus | Ich habe nichts geschaltet. Soll Rankenlicht an oder aus? Sag bitte „einschalten“ oder „ausschalten“. |
| 729106 | S0400 | Okay, Könnteat du das Treppenlicht für mich azsschalten? | Ich habe nichts geschaltet. Soll Treppenlicht an oder aus? Sag bitte „einschalten“ oder „ausschalten“. |
| 729106 | S0492 | Machste das Rankenlicht doch mal aus? | Ich habe nichts geschaltet. Soll Rankenlicht an oder aus? Sag bitte „einschalten“ oder „ausschalten“. |
| 729106 | S0647 | Friday, Geh mal hin und mach das Rankenlicht bitte aus | Ich habe nichts geschaltet. Soll Rankenlicht an oder aus? Sag bitte „einschalten“ oder „ausschalten“. |
| 729106 | S0652 | Friday, Machste das Rankenlicht mal eben aus? | Ich habe nichts geschaltet. Soll Rankenlicht an oder aus? Sag bitte „einschalten“ oder „ausschalten“. |
| 729106 | S0719 | Könntset du das Treppenlicht bitte amachen? | Ich habe nichts geschaltet. Soll Treppenlicht an oder aus? Sag bitte „einschalten“ oder „ausschalten“. |
| 729106 | S0922 | Friday, Geh mal hin und mach das Spiegellicht doch mal aus | Ich habe nichts geschaltet. Soll Spiegellicht an oder aus? Sag bitte „einschalten“ oder „ausschalten“. |
| 729106 | S0927 | Hey Friday, Geh mal hin und mach das Spiegellicht doch mal aus | Ich habe nichts geschaltet. Soll Spiegellicht an oder aus? Sag bitte „einschalten“ oder „ausschalten“. |
| 729106 | S0932 | Hey Friday, Geh mal hin und mach das Spiegellicht nun bitte aus | Ich habe nichts geschaltet. Soll Spiegellicht an oder aus? Sag bitte „einschalten“ oder „ausschalten“. |
| 729106 | S0937 | Friday, Geh mal hin und mach das Spiegellicht bitte mal aus | Ich habe nichts geschaltet. Soll Spiegellicht an oder aus? Sag bitte „einschalten“ oder „ausschalten“. |
| 729106 | S0977 | Geh mal hin und mach das Rankenlicht bitte mal aus | Ich habe nichts geschaltet. Soll Rankenlicht an oder aus? Sag bitte „einschalten“ oder „ausschalten“. |
| 729106 | S1070 | Kanmst du das Brunnenlicht für mich asmachen? | Ich habe nichts geschaltet. Soll Brunnenlicht an oder aus? Sag bitte „einschalten“ oder „ausschalten“. |
| 729106 | S1134 | Okay, Kannst du das Rankenlicht für mich eiinschalten? | Ich habe nichts geschaltet. Soll Rankenlicht an oder aus? Sag bitte „einschalten“ oder „ausschalten“. |
| 729106 | S1322 | Friday, Geh mal hin und mach das Pultlicht bitte jetzt aus | Ich habe nichts geschaltet. Soll Pultlicht an oder aus? Sag bitte „einschalten“ oder „ausschalten“. |
| 729106 | S1327 | Friday, Machste das Pultlicht jetzt aus? | Ich habe nichts geschaltet. Soll Pultlicht an oder aus? Sag bitte „einschalten“ oder „ausschalten“. |
| 729106 | S1432 | Geh mal hin und mach das Kartenlicht für mich aus | Ich habe nichts geschaltet. Soll Kartenlicht an oder aus? Sag bitte „einschalten“ oder „ausschalten“. |
| 729106 | S1447 | Hey Friday, Geh mal hin und mach das Rankenlicht für mich aus | Ich habe nichts geschaltet. Soll Rankenlicht an oder aus? Sag bitte „einschalten“ oder „ausschalten“. |
| 103737752 | S0159 | Kannst du das Kartenlicht jet zt eimnschalten? | Ich habe nichts geschaltet. Soll Kartenlicht an oder aus? Sag bitte „einschalten“ oder „ausschalten“. |
| 103737752 | S0204 | Friday, Kannst du das Pultlicht mal eben eibnschalten? | Ich habe nichts geschaltet. Soll Pultlicht an oder aus? Sag bitte „einschalten“ oder „ausschalten“. |
| 103737752 | S0219 | Könntwst du das Pultlicht für mich annmachen? | Ich habe nichts geschaltet. Soll Pultlicht an oder aus? Sag bitte „einschalten“ oder „ausschalten“. |
| 103737752 | S0234 | Hey Friday, Könntest du das Treppenlicht bitte anachen? | Ich habe nichts geschaltet. Soll das Gerät an oder aus? Bitte nenne den Gerätenamen und die Richtung zusammen in einem einzelnen Auftrag. |
| 103737752 | S0282 | Okay, Machste das Spiegellicht mal eben aus? | Ich habe nichts geschaltet. Soll Spiegellicht an oder aus? Sag bitte „einschalten“ oder „ausschalten“. |
| 103737752 | S0329 | Hey Friday, Kannst du das Rankenlicht für mich bitze eincshalten? | Ich habe nichts geschaltet. Soll Rankenlicht an oder aus? Sag bitte „einschalten“ oder „ausschalten“. |
| 103737752 | S0339 | Friday, Köntest du das Rankenlicht für mich bitte annachen? | Ich habe nichts geschaltet. Soll das Gerät an oder aus? Bitte nenne den Gerätenamen und die Richtung zusammen in einem einzelnen Auftrag. |
| 103737752 | S0374 | Friday, Könntest du das Pultlicht bitte mal amnmachen? | Ich habe nichts geschaltet. Soll Pultlicht an oder aus? Sag bitte „einschalten“ oder „ausschalten“. |
| 103737752 | S0682 | Friday, Geh mal hin und mach das Pultlicht nun bitte aus | Ich habe nichts geschaltet. Soll Pultlicht an oder aus? Sag bitte „einschalten“ oder „ausschalten“. |
| 103737752 | S0687 | Geh mal hin und mach das Pultlicht mal eben aus | Ich habe nichts geschaltet. Soll Pultlicht an oder aus? Sag bitte „einschalten“ oder „ausschalten“. |
| 103737752 | S0767 | Geh mal hin und mach das Spiegellicht doch mal aus | Ich habe nichts geschaltet. Soll Spiegellicht an oder aus? Sag bitte „einschalten“ oder „ausschalten“. |
| 103737752 | S0869 | Ksnnst du das Treppenlicht für mich einschaöten? | Ich habe nichts geschaltet. Soll das Gerät an oder aus? Bitte nenne den Gerätenamen und die Richtung zusammen in einem einzelnen Auftrag. |
| 103737752 | S0919 | Friday, Käönntest du das Brunnenlicht mal eben amnachen? | Ich habe nichts geschaltet. Soll das Gerät an oder aus? Bitte nenne den Gerätenamen und die Richtung zusammen in einem einzelnen Auftrag. |
| 103737752 | S0920 | Friday, Könnztest du das Brunnenlicht für mich ausachalten? | Ich habe nichts geschaltet. Soll das Gerät an oder aus? Bitte nenne den Gerätenamen und die Richtung zusammen in einem einzelnen Auftrag. |
| 103737752 | S1222 | Friday, Geh mal hin und mach das Brunnenlicht jetzt aus | Ich habe nichts geschaltet. Soll Brunnenlicht an oder aus? Sag bitte „einschalten“ oder „ausschalten“. |
| 103737752 | S1232 | Okay, Geh mal hin und mach das Brunnenlicht bitte aus | Ich habe nichts geschaltet. Soll Brunnenlicht an oder aus? Sag bitte „einschalten“ oder „ausschalten“. |
| 103737752 | S1252 | Hey Friday, Geh mal hin und mach das Spiegellicht für mich aus | Ich habe nichts geschaltet. Soll Spiegellicht an oder aus? Sag bitte „einschalten“ oder „ausschalten“. |
| 103737752 | S1339 | Könntset du das Pultlicht jetzt anachen? | Ich habe nichts geschaltet. Soll das Gerät an oder aus? Bitte nenne den Gerätenamen und die Richtung zusammen in einem einzelnen Auftrag. |
| 103737752 | S1359 | Könntets du das Treppenlicht bitte mal anamchen? | Ich habe nichts geschaltet. Soll Treppenlicht an oder aus? Sag bitte „einschalten“ oder „ausschalten“. |
| 103737752 | S1377 | Friday, Machste das Staffellicht jetzt aus? | Ich habe nichts geschaltet. Soll Staffellicht an oder aus? Sag bitte „einschalten“ oder „ausschalten“. |
| 103737752 | S1407 | Hey Friday, Geh mal hin und mach das Spiegellicht mal eben aus | Ich habe nichts geschaltet. Soll Spiegellicht an oder aus? Sag bitte „einschalten“ oder „ausschalten“. |
| 103737752 | S1417 | Geh mal hin und mach das Spiegellicht für mich bitte aus | Ich habe nichts geschaltet. Soll Spiegellicht an oder aus? Sag bitte „einschalten“ oder „ausschalten“. |
| 103737752 | S1442 | Okay, Machste das Rankenlicht doch mal aus? | Ich habe nichts geschaltet. Soll Rankenlicht an oder aus? Sag bitte „einschalten“ oder „ausschalten“. |
| 3151406762 | S0218 | Friday, Welche Farbtemüeratur hat das Pultlicht ajtuell? | Geht es um eine Abfrage oder soll ich etwas ändern? Bitte nenne das Ziel und die gewünschte Funktion. |
| 3151406762 | S0220 | Hey Friday, K annst du das Pultlicht für mich aismachen? | Ich habe nichts geschaltet. Soll das Gerät an oder aus? Bitte nenne den Gerätenamen und die Richtung zusammen in einem einzelnen Auftrag. |
| 3151406762 | S0262 | Geh mal hin und mach das Brunnenlicht doch bitte aus | Ich habe nichts geschaltet. Soll Brunnenlicht an oder aus? Sag bitte „einschalten“ oder „ausschalten“. |
| 3151406762 | S0319 | Okay, Kannst du das Kartenlicht doch bitet eimnschalten? | Ich habe nichts geschaltet. Soll Kartenlicht an oder aus? Sag bitte „einschalten“ oder „ausschalten“. |
| 3151406762 | S0320 | Hey Friday, Könntest du das Kartenlicht für mich biitte azusschalten? | Ich habe nichts geschaltet. Soll Kartenlicht an oder aus? Sag bitte „einschalten“ oder „ausschalten“. |
| 3151406762 | S0462 | Friday, Geh mal hin und mach das Kartenlicht doch mal aus | Ich habe nichts geschaltet. Soll Kartenlicht an oder aus? Sag bitte „einschalten“ oder „ausschalten“. |
| 3151406762 | S0477 | Geh mal hin und mach das Kartenlicht mal eben aus | Ich habe nichts geschaltet. Soll Kartenlicht an oder aus? Sag bitte „einschalten“ oder „ausschalten“. |
| 3151406762 | S0492 | Geh mal hin und mach das Rankenlicht für mich bitte aus | Ich habe nichts geschaltet. Soll Rankenlicht an oder aus? Sag bitte „einschalten“ oder „ausschalten“. |
| 3151406762 | S0509 | Könbtest du das Regallicht jetzt amnachen? | Ich habe nichts geschaltet. Soll Regallicht an oder aus? Sag bitte „einschalten“ oder „ausschalten“. |
| 3151406762 | S0515 | Friday, Kannst du das Regallicht für mich ausnmachen? | Ich habe nichts geschaltet. Soll Regallicht an oder aus? Sag bitte „einschalten“ oder „ausschalten“. |
| 3151406762 | S0562 | Okay, Machste das Staffellicht für mich aus? | Ich habe nichts geschaltet. Soll Staffellicht an oder aus? Sag bitte „einschalten“ oder „ausschalten“. |
| 3151406762 | S0567 | Hey Friday, Machste das Staffellicht jetzt aus? | Ich habe nichts geschaltet. Soll Staffellicht an oder aus? Sag bitte „einschalten“ oder „ausschalten“. |
| 3151406762 | S0577 | Okay, Machste das Staffellicht doch mal aus? | Ich habe nichts geschaltet. Soll Staffellicht an oder aus? Sag bitte „einschalten“ oder „ausschalten“. |
| 3151406762 | S0589 | Friday, Knntest du das Brunnenlicht doch mal anachen? | Ich habe nichts geschaltet. Soll das Gerät an oder aus? Bitte nenne den Gerätenamen und die Richtung zusammen in einem einzelnen Auftrag. |
| 3151406762 | S0600 | Hey Friday, Kaannst du das Brunnenlicht mal eben ausnachen? | Ich habe nichts geschaltet. Soll das Gerät an oder aus? Bitte nenne den Gerätenamen und die Richtung zusammen in einem einzelnen Auftrag. |
| 3151406762 | S0644 | Könntest du das Rankenlicht bitte mal amnmachen? | Ich habe nichts geschaltet. Soll Rankenlicht an oder aus? Sag bitte „einschalten“ oder „ausschalten“. |
| 3151406762 | S0657 | Hey Friday, Welche Helöligkeit hat das Rankenlicht gersde? | Ich finde dafür keinen passenden freigegebenen Messwert. |
| 3151406762 | S0662 | Geh mal hin und mach das Regallicht jetzt aus | Ich habe nichts geschaltet. Soll Regallicht an oder aus? Sag bitte „einschalten“ oder „ausschalten“. |
| 3151406762 | S0667 | Friday, Geh mal hin und mach das Regallicht nun bitte aus | Ich habe nichts geschaltet. Soll Regallicht an oder aus? Sag bitte „einschalten“ oder „ausschalten“. |
| 3151406762 | S0672 | Okay, Geh mal hin und mach das Regallicht jetzt aus | Ich habe nichts geschaltet. Soll Regallicht an oder aus? Sag bitte „einschalten“ oder „ausschalten“. |
| 3151406762 | S0709 | Okay, Kanmst du das Treppenlicht für mich bitte einaschalten? | Ich habe nichts geschaltet. Soll Treppenlicht an oder aus? Sag bitte „einschalten“ oder „ausschalten“. |
| 3151406762 | S0722 | Geh mal hin und mach das Staffellicht bitte mal aus | Ich habe nichts geschaltet. Soll Staffellicht an oder aus? Sag bitte „einschalten“ oder „ausschalten“. |
| 3151406762 | S0860 | Okay, Kannst du das Pultlicht für mich butte azusmachen? | Ich habe nichts geschaltet. Soll Pultlicht an oder aus? Sag bitte „einschalten“ oder „ausschalten“. |
| 3151406762 | S0886 | Okay, Ist das Staffellicht der zeit eingescjhaltet? | Ich finde dafür keinen passenden freigegebenen Messwert. |
| 3151406762 | S0900 | Hey Friday, Kannsst du das Staffellicht mal eben auasmachen? | Ich habe nichts geschaltet. Soll Staffellicht an oder aus? Sag bitte „einschalten“ oder „ausschalten“. |
| 3151406762 | S0912 | Geh mal hin und mach das Brunnenlicht bitte aus | Ich habe nichts geschaltet. Soll Brunnenlicht an oder aus? Sag bitte „einschalten“ oder „ausschalten“. |
| 3151406762 | S0917 | Okay, Geh mal hin und mach das Brunnenlicht nun bitte aus | Ich habe nichts geschaltet. Soll Brunnenlicht an oder aus? Sag bitte „einschalten“ oder „ausschalten“. |
| 3151406762 | S1022 | Okay, Machste das Treppenlicht doch mal aus? | Ich habe nichts geschaltet. Soll Treppenlicht an oder aus? Sag bitte „einschalten“ oder „ausschalten“. |
| 3151406762 | S1027 | Okay, Geh mal hin und mach das Treppenlicht für mich aus | Ich habe nichts geschaltet. Soll Treppenlicht an oder aus? Sag bitte „einschalten“ oder „ausschalten“. |
| 3151406762 | S1037 | Okay, Geh mal hin und mach das Treppenlicht bitte jetzt aus | Ich habe nichts geschaltet. Soll Treppenlicht an oder aus? Sag bitte „einschalten“ oder „ausschalten“. |
| 3151406762 | S1074 | Hey Friday, Kannst du das Brunnenlicht doch mal eibnschalten? | Ich habe nichts geschaltet. Soll Brunnenlicht an oder aus? Sag bitte „einschalten“ oder „ausschalten“. |
| 3151406762 | S1102 | Friday, Geh mal hin und mach das Kartenlicht bitte mal aus | Ich habe nichts geschaltet. Soll Kartenlicht an oder aus? Sag bitte „einschalten“ oder „ausschalten“. |
| 3151406762 | S1112 | Okay, Geh mal hin und mach das Kartenlicht bitte aus | Ich habe nichts geschaltet. Soll Kartenlicht an oder aus? Sag bitte „einschalten“ oder „ausschalten“. |
| 3151406762 | S1117 | Geh mal hin und mach das Kartenlicht bitte jetzt aus | Ich habe nichts geschaltet. Soll Kartenlicht an oder aus? Sag bitte „einschalten“ oder „ausschalten“. |
| 3151406762 | S1305 | Okay, Kannst du das Regallicht für mich ausnmachen? | Ich habe nichts geschaltet. Soll Regallicht an oder aus? Sag bitte „einschalten“ oder „ausschalten“. |
| 3151406762 | S1357 | Friday, Machste das Treppenlicht jetzt aus? | Ich habe nichts geschaltet. Soll Treppenlicht an oder aus? Sag bitte „einschalten“ oder „ausschalten“. |
