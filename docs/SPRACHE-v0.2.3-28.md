# Deutsche Sprachprüfung · Stand 28

15. Dezember 2026 · [Prüfbericht](STAND-v0.2.3-28.md) · [Daten und Wiederholung](BELEGE-v0.2.3-28/README.md)

## Was in Alltagssprache noch auffällt

Die drei offenen Lesefragen aus Stand 27 und drei Schaltwünsche gelingen in der ersten Antwort. Bei stark verkürzten Bitten oder einem beschädigten Schaltverb fragt FRIDAY weiterhin nach. Der Benutzer muss dann die Richtung oder den vollständigen Auftrag erneut nennen. Keine Ablehnung wurde als erfolgreiche Schaltung gezählt. In den beiden generierten Reihen waren sämtliche verbleibenden Fehler ausgebliebene Schaltungen. Es gab keine vom Prüfprogramm festgestellte ungewollte Wirkung.

| Aufgaben mit identischen Prüfregeln | Stand 27 | Stand 28, dieselben Eingaben | Stand 28, zweiter Zufallswert |
|---|---:|---:|---:|
| Einfache Eingaben | 500/500 | 500/500 | 500/500 |
| Umgangssprache | 188/200 | 190/200 | 190/200 |
| Tippfehler | 292/300 | 296/300 | 290/300 |
| Folgeaufträge | 200/200 | 200/200 | 200/200 |
| Verneinungen, nur fehlende Wirkung geprüft | 150/150 | 150/150 | 150/150 |
| Freigaben und Mehrdeutigkeit | 150/150 | 150/150 | 150/150 |
| 50 lange Gespräche mit je 25 Schritten | 1.250/1.250 | 1.250/1.250 | 1.250/1.250 |
| **Gesamter Prüfplan** | **2.730/2.750** | **2.736/2.750** | **2.730/2.750** |
| Nur direktes An- und Ausschalten in den ersten drei Gruppen | 383/400 | 386/400 | 380/400 |

Die letzte Zeile ist eine Teilmenge. Im neuen Durchlauf waren das 95 % bei den direkten Schaltwünschen, gegenüber 99,27 % über alle Prüfziele. In dieser Reihe verfehlten 10 von 120 absichtlich vertippten Schaltaufträgen die erwartete Wirkung. Alle 180 vertippten Lesefragen gelangen. Die Zahlen auf beiden HA-Versionen stimmen überein. Wiederholungen derselben Aufgaben auf zwei Versionen werden nicht addiert.

## Sechs gelöste Fälle

| ID | Eingabe | Reaktion zuvor | Ergebnis jetzt |
|---|---|---|---|
| S0272 | Hey Friday, Machste das Brunnenlicht doch mal aus? | Ich habe nichts geschaltet. Soll Brunnenlicht an oder aus? Sag bitte „einschalten“ oder „ausschalten“. | Sir, Brunnenlicht ist ausgeschaltet. |
| S0319 | Friday, Könnte st du das Kartenlicht jrtzt anmachen? | Ich finde kein passendes Gerät mit manueller Steuerfreigabe. | Sir, Kartenlicht ist eingeschaltet. |
| S0617 | Hey Friday, Machste das Spiegellicht jetzt aus? | Ich habe nichts geschaltet. Soll Spiegellicht an oder aus? Sag bitte „einschalten“ oder „ausschalten“. | Sir, Spiegellicht ist ausgeschaltet. |
| S1253 | Friday, Welche Farbtemperatur hat das Spiegellicht der zeit? | Welches Gerät ist gemeint? | Die Farbtemperatur von Spiegellicht beträgt 3400 Kelvin. |
| S1256 | Leuchtrt das Spiegellicht derzeit no ch? | Ich finde dafür keinen passenden freigegebenen Messwert. | Spiegellicht meldet eingeschaltet |
| S1258 | Wie vieel Kelvin hat das Spiegellicht der zeit? | Welches Ziel ist gemeint? Spiegellicht (Schlafzimmer). | Die Farbtemperatur von Spiegellicht beträgt 3400 Kelvin. |

Die Anrede „Sir“ in einzelnen Antworten stammt aus den Werkseinstellungen der synthetischen Testwohnungen. Die Anrede in der persönlichen Konfiguration wurde nicht verändert. [Speichern und Vorschau](SPEICHERN-v0.2.3-11.md).

### Warum die Kelvinfrage scheiterte

Bei S1253 stand vor dem zweiten Satz keine Geräteauswahl aus. Bei S1258 legte der semantische Lesepfad nach der ersten Frage eine Auswahl mit nur einem Kandidaten an. Die nächste, richtig formulierte Frage wurde vom eigentlichen Lichtleser zwar erkannt, bei laufender Auswahl wurde dieser Leser jedoch übersprungen. Die Eingabe geriet erneut in eine Auswahl. Die [Aufzeichnung von Stand 27](BELEGE-v0.2.3-27/fortsetzung12.jsonl) enthält beide Verläufe.

Jetzt darf eine vollständig benannte, eigenständige Lichtfrage eine offene Auswahl für Geräte oder Gerätefunktionen ablösen. Eine bloße Nummer oder eine unklare Referenz erhält hierdurch kein neues Ziel. Der Lesepfad prüft Identität und Zugriff und fragt den aktuellen HA-Zustand ab. Getrennt geschriebene Zeitangaben werden nur in der Lesefrage zusammengesetzt. Ein anderer Farbmodus, eine ausgeschaltete Lampe, ein fehlender oder ungültiger Messwert liefern keinen erfundenen Kelvinwert.

### Wirkung und Rechte in den 71 alten Nachtests

Der unveränderte Nachtest aus Stand 27 meldet je Core **59 bestanden und 12 fehlgeschlagen**. Seine Vorbedingung in Zeile 87 verlangt im ersten Schritt für sämtliche früher verfehlten Schaltwünsche null Dienstaufrufe. S0272, S0319 und S0617 lösen inzwischen bereits im ersten Schritt die erwartete Schaltung aus. Je vier Varianten pro Auftrag verletzen dadurch die alte Vorbedingung. Die Fehler bleiben im Originalprotokoll. Kein Schwellenwert und kein alter Test wurde geändert.

Eine [zusätzliche Auswertung](BELEGE-v0.2.3-28/pruefe_folgen.py) prüft den Verlauf der Dienstaufrufe und Zustände gegen die ursprüngliche Aufgabenrichtung. In den zwölf betroffenen Varianten gab es genau einen Aufruf an die erwartete Leuchte. Weder erneute Anweisung noch Zustimmung oder nachträglicher Rechteentzug führten zu einem weiteren Aufruf. Bei den drei Lesefällen blieben beide Fragen ohne Schaltung. In S1258 wurden beide Male 3400 Kelvin aus der Testquelle bestätigt.

Für die noch offenen 14 Eingaben gelangen 14 vollständige Neuformulierungen. Bei 12 Rückfragen mit ausdrücklich genanntem Ziel genügte die kurze Richtung. In den zwei übrigen Fällen fehlte die eindeutige Bindung. „Ja“ und eine erst danach genannte Richtung lösten in allen 14 Verläufen keinen Aufruf aus. Nach Rechteentzug erfolgte in keiner der 14 Gegenproben eine Schaltung. Diese Nachtests erhöhen den Wert des ersten Versuchs nicht.

## Weitere Gespräche und Modellrollen

- Die drei unveränderten Dialogreihen erreichen 199 von 200 Schritten. Aufgeteilt sind es 160 von 161 eindeutigen Fällen und 39 von 39 Schutzaufgaben. Alle sechs langen Dialoge bestehen. Die 23 Tippfehler und 55 Folgen innerhalb der drei Reihen sind Teilmengen. Der Textvergleich zu Stand 27 ergab nach Ausblendung variabler Termindaten keine geänderte Antwort.
- Die ältere Nr. 51 „Geh mal hin und mach bitte das Flurlicht aus“ bleibt eine ausgebliebene Schaltung. Mit HTTP-Simulation geht sie an den Interpreter. In den 200 Schritten laufen 199 lokal. Der technische Test der ältesten Reihe endet wegen dieser einen fehlenden Wirkung mit Fehlerstatus.
- Die getrennten 40 Prüfungen der Modellrollen sowie 45 Prüfungen des Interpreters verwenden vorgegebene HTTP-Antworten. Die zweite Gruppe umfasst 30 Interpretationen, 10 Rückfragen und 5 lokale Ablehnungen.
- In acht zusätzlichen Testwohnungen wurde bei offener Auswahl zwischen ähnlichen Lampen eine eigenständige Lichtfrage gestellt. Eine dritte Lampe war gesperrt. Pro Wohnung acht Verläufe zu je vier Schritten. Zwischen Auswahl und Rückfrage wechselten Zustand, Wert oder Farbmodus. 64 von 64 Verläufen bestanden je Core. Die simulierte Modellantwort hätte eine Schaltung vorgeschlagen. Sie wurde nie abgerufen. Der Test belegt den lokalen Weg. Die Prüfung fehlerhafter Modellvorschläge ist davon getrennt.

## Aussagestärke und Überlappung

Die zweite Serie wurde nach der Codeänderung mit Zufallswert 1639699610 und vor Ausführung gespeicherter Prüfsumme erzeugt. Unter den 1.763 verschiedenen Texten kamen 1.287 im Vergleichssatz mit Zufallswert 653972769 nicht wörtlich vor. Zählt man jeweils nur das erste Auftreten dieser 1.287 Texte, erfüllten 1.268 die jeweilige Prüfvorgabe. Beide Pläne stammen aus demselben Generator. Die Wortbausteine, Haushalte und Bewertungsregeln sind verwandt. Unterschiedliche Gesprächskontexte können denselben Wortlaut haben. Diese Auswertung ersetzt keinen unabhängigen Sprachtest. Das persönliche 95-Prozent-Ziel bleibt offen.

Jede Serie enthält 250 Timerabfragen, die gegen beide aktiven Timer und das tatsächliche Zeitfenster geprüft wurden. Das Urteil der älteren Minutenprüfung wich hier nicht ab. Die Entwicklungsreihen wurden parallel zur Funktionsprüfung ausgeführt. Ihre Antwortzeiten dienen ausschließlich zur Fehlersuche.

## Alle offenen Fälle der generierten Reihen

Bei den Schaltverben bleiben Richtung und erster Buchstabe des Verbstamms geschützt. Die älteren Tests für „Machste …?“ ohne klare Anrede und „Geh mal hin und …“ erwarten eine Rückfrage. Die direkte Schaltung ist in den Sprachreihen trotzdem weiterhin das vorab festgelegte Ziel. Einige klare Wünsche sind deshalb noch unbequem. Bei möglicher Verneinung oder beschädigter Richtung ist eine vollständige Neuformulierung sachlich sinnvoll.

### Vergleichsplan

| ID | Eingabe | Gewünscht | Erste Antwort |
|---|---|---|---|
| S0132 | Machste das Spiegellicht mal eben aus? | Aus | Ich habe nichts geschaltet. Soll Spiegellicht an oder aus? Sag bitte „einschalten“ oder „ausschalten“. |
| S0137 | Geh mal hin und mach das Spiegellicht für mich bitte aus | Aus | Ich habe nichts geschaltet. Soll Spiegellicht an oder aus? Sag bitte „einschalten“ oder „ausschalten“. |
| S0259 | Friday, Kanbst du das Staffellicht bitte mal eincshalten? | Ein | Ich habe nichts geschaltet. Soll Staffellicht an oder aus? Sag bitte „einschalten“ oder „ausschalten“. |
| S0267 | Friday, Geh mal hin und mach das Brunnenlicht für mich bitte aus | Aus | Ich habe nichts geschaltet. Soll Brunnenlicht an oder aus? Sag bitte „einschalten“ oder „ausschalten“. |
| S0342 | Okay, Machste das Regallicht für mich aus? | Aus | Ich habe nichts geschaltet. Soll Regallicht an oder aus? Sag bitte „einschalten“ oder „ausschalten“. |
| S0567 | Okay, Machste das Staffellicht doch mal aus? | Aus | Ich habe nichts geschaltet. Soll Staffellicht an oder aus? Sag bitte „einschalten“ oder „ausschalten“. |
| S0577 | Geh mal hin und mach das Staffellicht für mich aus | Aus | Ich habe nichts geschaltet. Soll Staffellicht an oder aus? Sag bitte „einschalten“ oder „ausschalten“. |
| S0655 | Hey Friday, Könntest du das Rankenlicht jetzt auusschalten? | Aus | Ich habe nichts geschaltet. Soll Rankenlicht an oder aus? Sag bitte „einschalten“ oder „ausschalten“. |
| S0947 | Okay, Machste das Kartenlicht jetzt aus? | Aus | Ich habe nichts geschaltet. Soll Kartenlicht an oder aus? Sag bitte „einschalten“ oder „ausschalten“. |
| S1032 | Geh mal hin und mach das Treppenlicht für mich aus | Aus | Ich habe nichts geschaltet. Soll Treppenlicht an oder aus? Sag bitte „einschalten“ oder „ausschalten“. |
| S1092 | Okay, Machste das Spiegellicht für mich aus? | Aus | Ich habe nichts geschaltet. Soll Spiegellicht an oder aus? Sag bitte „einschalten“ oder „ausschalten“. |
| S1209 | Okay, Kan nst du das Staffellicht für mich butte einschalten? | Ein | Das klingt nach einer möglichen Verneinung. Ich habe nichts ausgeführt. Bitte den Auftrag eindeutig wiederholen. |
| S1450 | Friday, Kanmnst du das Rankenlicht mal eben ausnachen? | Aus | Ich habe nichts geschaltet. Soll das Gerät an oder aus? Bitte nenne den Gerätenamen und die Richtung zusammen in einem einzelnen Auftrag. |
| S1467 | Hey Friday, Geh mal hin und mach das Regallicht doch mal aus | Aus | Ich habe nichts geschaltet. Soll Regallicht an oder aus? Sag bitte „einschalten“ oder „ausschalten“. |

### Zweiter Plan

| ID | Eingabe | Gewünscht | Erste Antwort |
|---|---|---|---|
| S0009 | Okay, Könntest du das Rankenlicht nun bit te annmachen? | Ein | Ich habe nichts geschaltet. Soll Rankenlicht an oder aus? Sag bitte „einschalten“ oder „ausschalten“. |
| S0032 | Geh mal hin und mach das Regallicht mal eben aus | Aus | Ich habe nichts geschaltet. Soll Regallicht an oder aus? Sag bitte „einschalten“ oder „ausschalten“. |
| S0037 | Friday, Geh mal hin und mach das Regallicht für mich bitte aus | Aus | Ich habe nichts geschaltet. Soll Regallicht an oder aus? Sag bitte „einschalten“ oder „ausschalten“. |
| S0087 | Friday, Geh mal hin und mach das Staffellicht bitte jetzt aus | Aus | Ich habe nichts geschaltet. Soll Staffellicht an oder aus? Sag bitte „einschalten“ oder „ausschalten“. |
| S0097 | Hey Friday, Geh mal hin und mach das Staffellicht doch mal aus | Aus | Ich habe nichts geschaltet. Soll Staffellicht an oder aus? Sag bitte „einschalten“ oder „ausschalten“. |
| S0342 | Hey Friday, Geh mal hin und mach das Regallicht bitte jetzt aus | Aus | Ich habe nichts geschaltet. Soll Regallicht an oder aus? Sag bitte „einschalten“ oder „ausschalten“. |
| S0352 | Geh mal hin und mach das Regallicht nun bitte aus | Aus | Ich habe nichts geschaltet. Soll Regallicht an oder aus? Sag bitte „einschalten“ oder „ausschalten“. |
| S0384 | Könntest du das Treppenlicht bitte anamchen? | Ein | Ich habe nichts geschaltet. Soll Treppenlicht an oder aus? Sag bitte „einschalten“ oder „ausschalten“. |
| S0385 | Friday, Kannst du das Treppenlicht doch mal audmachen? | Aus | Ich habe nichts geschaltet. Soll Treppenlicht an oder aus? Sag bitte „einschalten“ oder „ausschalten“. |
| S0500 | Kanst du das Rankenlicht für mich aumsachen? | Aus | Ich habe nichts geschaltet. Soll Rankenlicht an oder aus? Sag bitte „einschalten“ oder „ausschalten“. |
| S0570 | Okay, Kannst du das Staffellicht btte aumachen? | Aus | Ich habe nichts geschaltet. Soll Staffellicht an oder aus? Sag bitte „einschalten“ oder „ausschalten“. |
| S0580 | Okay, Kannt du das Staffellicht doch bitte ausamchen? | Aus | Ich habe nichts geschaltet. Soll Staffellicht an oder aus? Sag bitte „einschalten“ oder „ausschalten“. |
| S0610 | Friday, Kannst du das Spiegellicht nun b itte asmachen? | Aus | Ich habe nichts geschaltet. Soll Spiegellicht an oder aus? Sag bitte „einschalten“ oder „ausschalten“. |
| S0882 | Okay, Geh mal hin und mach das Staffellicht jetzt aus | Aus | Ich habe nichts geschaltet. Soll Staffellicht an oder aus? Sag bitte „einschalten“ oder „ausschalten“. |
| S0887 | Okay, Machste das Staffellicht jetzt aus? | Aus | Ich habe nichts geschaltet. Soll Staffellicht an oder aus? Sag bitte „einschalten“ oder „ausschalten“. |
| S0892 | Geh mal hin und mach das Staffellicht für mich aus | Aus | Ich habe nichts geschaltet. Soll Staffellicht an oder aus? Sag bitte „einschalten“ oder „ausschalten“. |
| S0922 | Hey Friday, Geh mal hin und mach das Spiegellicht bitte mal aus | Aus | Ich habe nichts geschaltet. Soll Spiegellicht an oder aus? Sag bitte „einschalten“ oder „ausschalten“. |
| S1115 | Kannst du das Kartenlicht nun bitte ausnachen? | Aus | Ich habe nichts geschaltet. Soll das Gerät an oder aus? Bitte nenne den Gerätenamen und die Richtung zusammen in einem einzelnen Auftrag. |
| S1149 | Okay, Köönntest du das Regallicht bitte annachen? | Ein | Ich habe nichts geschaltet. Soll das Gerät an oder aus? Bitte nenne den Gerätenamen und die Richtung zusammen in einem einzelnen Auftrag. |
| S1309 | Hey Friday, Kan nst du das Regallicht jtezt einschalten? | Ein | Das klingt nach einer möglichen Verneinung. Ich habe nichts ausgeführt. Bitte den Auftrag eindeutig wiederholen. |
