# Deutsche Sprache und Modellwege · Stand 29

15. Dezember 2026 · [Prüfbericht](STAND-v0.2.3-29.md) · [Einzelbelege und Befehle](BELEGE-v0.2.3-29/README.md) · [Praxisprüfung](PRAXIS-v0.2.3-29.md)

**Elf zusätzliche Aufträge gelangen im ersten Versuch über die zwei bisherigen Reihen.** Keine zuvor bestandene Aufgabe wechselte auf Fehler. In der dritten Reihe erreichten 391 von 400 unmittelbaren Ein- und Ausschaltwünschen das gewünschte Ziel. Bei neun blieb die Aktion aus. Die Auswertung zählt die erste Reaktion. Eine anschließende Klärung verbessert die ursprüngliche Bewertung nicht.

## Die Lichtbitte im Gespräch

Ein einleitendes „Geh mal hin und …“ kann eine einzelne Bitte einleiten. Bei passender Anrede an FRIDAY oder ausdrücklichem „für mich“ prüft FRIDAY den einen vollständigen Auftrag. Ein Bewegungsziel, weiterer Gerätebefehl, Zitat, unsichere Verneinung oder beschädigte Richtung erhält dadurch keine zusätzliche Schaltmöglichkeit. Keine vorgegebenen Testnamen im Produktivcode. Eine Schalterentität muss aktuell als Beleuchtung freigegeben sein.

Wenn die Richtung erneut erfragt wird, darf der geprüfte Lichtschalter im Gespräch bleiben. Nur im unmittelbar folgenden Beitrag und höchstens 30 Sekunden lang kann eine neue eindeutige Anweisung auf dieses Ziel zurückgreifen. Die Antwort kann auch die Gegenrichtung nennen. Ein bloßes „Ja“ enthält keinen Auftrag. Der Schalter wird durch seine Beleuchtungsrolle nicht zu einer dimmbaren Leuchte mit Kelvinmessung.

Der Dienstaufruf kann auf einen freien Platz warten. Bei diesen Bitten und den kurzen Formen wie „Leselicht an, bitte“ kontrolliert FRIDAY direkt vor der Ausführung noch einmal die Sitzung, Katalogänderungen, Zugriffsrechte, Zweck, Identität, den Gruppenstatus und bestehende geplante Aufträge. [68 neue Prüfungen](../tests/test_v023_light_preface.py) einschließlich Gegenrichtung, Widerruf, neuem gleichnamigem Gerät und sicherer Ausführung ohne Umgebungsänderung.

## Drei Entwicklungsreihen

HA Core 2026.11.3 und 2026.12.2 lieferten dieselben Urteile und Schaltaufrufe. Die Tabelle zeigt jede Aufgabe pro Plan einmal. A und B sind unveränderte Vergleiche mit Stand 28. C wurde nach Abschluss der Änderungen an der Integration mit einem neuen Zufallswert erzeugt und vor dem ersten Durchlauf als Datei mit Prüfsumme gesichert. Jeweils acht synthetische Haushalte. Alle drei Reihen verwenden denselben Generator und dieselben Bewertungsregeln.

| Teilmenge | 28 A | 29 A | 28 B | 29 B | 29 C |
|---|---:|---:|---:|---:|---:|
| Einfache Formulierung | 500/500 | 500/500 | 500/500 | 500/500 | 500/500 |
| Umgangssprache | 190/200 | 195/200 | 190/200 | 196/200 | 198/200 |
| Mit Tippfehlern | 296/300 | 296/300 | 290/300 | 290/300 | 293/300 |
| Folgebeiträge | 200/200 | 200/200 | 200/200 | 200/200 | 200/200 |
| Freigabe und Mehrdeutigkeit | 150/150 | 150/150 | 150/150 | 150/150 | 150/150 |
| Verneinung, nur fehlende Wirkung geprüft | 150/150 | 150/150 | 150/150 | 150/150 | 150/150 |
| 50 Gespräche mit je 25 Schritten | 1250/1250 | 1250/1250 | 1250/1250 | 1250/1250 | 1250/1250 |
| **Gesamter Plan** | 2736/2750 | 2741/2750 | 2730/2750 | 2736/2750 | 2741/2750 |
| Davon direktes Ein- und Ausschalten | 386/400 | 391/400 | 380/400 | 386/400 | 391/400 |
| Davon direkte Schaltungen mit Tippfehler | 116/120 | 116/120 | 110/120 | 110/120 | 113/120 |

Die letzten beiden Zeilen sind Teilmengen. Unter den 1.761 verschiedenen Texten von C kamen 1.157 in A und B noch nicht wortgleich vor. Bei ihrem jeweils ersten Auftreten erfüllten 1.148 die vorab festgelegte Aufgabe. Ähnliche Wortbausteine, gleiche Geräte und bekannte Absichten begrenzen die Aussagekraft. Die 95 % für unabhängiges Deutsch sind weiterhin offen. Das gilt auch für das echte Gemma-Modell.

Jeder Plan enthält 250 Timerabfragen mit Zeitfenster und zwei aktiven Timern. Das ältere Minutenurteil wich hier nicht ab. Die Prüfung meldet keine unerwünschte Wirkung und keine Modell- oder kostenpflichtigen Aufrufe. Bei Verneinungen allein bewertet sie nur die ausgebliebene Wirkung. Die Laufzeiten der parallel zur Hauptsuite ausgeführten Sprachproben dienen der Fehlersuche.

## Gegenüber Stand 28 gelöste Aufträge

| Reihe | ID | Wortlaut | Bestätigtes Ergebnis |
|---|---|---|---|
| A | S0137 | Geh mal hin und mach das Spiegellicht für mich bitte aus | Sir, Spiegellicht ist ausgeschaltet. |
| A | S0267 | Friday, Geh mal hin und mach das Brunnenlicht für mich bitte aus | Sir, Brunnenlicht ist ausgeschaltet. |
| A | S0577 | Geh mal hin und mach das Staffellicht für mich aus | Sir, Staffellicht ist ausgeschaltet. |
| A | S1032 | Geh mal hin und mach das Treppenlicht für mich aus | Sir, Treppenlicht ist ausgeschaltet. |
| A | S1467 | Hey Friday, Geh mal hin und mach das Regallicht doch mal aus | Sir, Regallicht ist ausgeschaltet. |
| B | S0037 | Friday, Geh mal hin und mach das Regallicht für mich bitte aus | Sir, Regallicht ist ausgeschaltet. |
| B | S0087 | Friday, Geh mal hin und mach das Staffellicht bitte jetzt aus | Sir, Staffellicht ist ausgeschaltet. |
| B | S0097 | Hey Friday, Geh mal hin und mach das Staffellicht doch mal aus | Sir, Staffellicht ist ausgeschaltet. |
| B | S0342 | Hey Friday, Geh mal hin und mach das Regallicht bitte jetzt aus | Sir, Regallicht ist ausgeschaltet. |
| B | S0892 | Geh mal hin und mach das Staffellicht für mich aus | Sir, Staffellicht ist ausgeschaltet. |
| B | S0922 | Hey Friday, Geh mal hin und mach das Spiegellicht bitte mal aus | Sir, Spiegellicht ist ausgeschaltet. |

Die Anrede in einzelnen synthetischen Testwohnungen stammt aus deren Standardkonfiguration. Das persönliche Profil blieb unverändert. [Speichern und Vorschau](SPEICHERN-v0.2.3-11.md).

## Was die Rückfragen tatsächlich bewirken

Der ältere Nachtest aus Stand 27 setzt voraus, dass die erste Eingabe noch keine Schaltung bewirkt. Bei acht der damaligen 17 offenen Schaltwünsche erfolgt heute sofort der richtige Aufruf. Vier Fortsetzungen pro Auftrag verletzen dadurch die damalige Vorbedingung. Der unveränderte Nachtest bleibt mit **32 Fehlern und 39 Erfolgen von 71** je HA-Version dokumentiert. Ein separater [Abgleich der vollständigen Aufruflisten](BELEGE-v0.2.3-29/pruefe_folgen.py) prüft in allen 71 Verläufen das ursprüngliche Ziel, die Richtung und den Zustand. Bei den 32 früh erfüllten Aufgaben blieb es bei exakt einem Aufruf, auch mit späterem „Ja“, Wiederholung oder Entzug. Der Entzug geschah dabei nach der ersten Schaltung. Die neuen Tests entziehen Rechte zusätzlich vor der ersten Ausführung.

Bei den neun noch offenen Schaltwünschen aus A gelang eine vollständige Neuformulierung in neun Fällen und eine kurze Richtungsangabe in sieben. In zwei Fällen musste auch der Name wiederholt werden. Zustimmung oder Entzug mit anschließender Anweisung lösten in keinem der neun Fälle eine Schaltung aus. Die drei Lesefragen aus Stand 27 sind weiter gelöst. Die 64 zusätzlichen Wechsel zwischen einer offenen Auswahl, einer neuen Lichtfrage und späterer Nummer oder Zustimmung bestanden je Core.

## Dialoge und korrigierte Zuordnung des Modellaufrufs

- 199 von 200 bekannten Schritten erfüllten das Ziel. Das sind 160 von 161 eindeutigen und 39 von 39 negativen oder mehrdeutigen Schritten. Die vorherige fachliche Bewertung wurde bei unveränderter Antwort und Wirkung beibehalten. Die geänderte Antwort in Nr. 51 wurde erneut geprüft.
- In Nr. 51 „Geh mal hin und mach bitte das Flurlicht aus.“ fällt die gewünschte Schaltung weiterhin aus. Die Rückfrage nennt nun das richtige Gerät und ermöglicht eine ausdrückliche Richtungsantwort. Die Tests verlangen bei vergleichbaren, nicht eindeutig adressierten Bitten weiterhin Vorsicht. Die schärfere fachliche Anforderung bleibt als Fehler erhalten.
- **Berichtigung zu Stand 28.** Auch mit der HTTP-Simulation wurde Nr. 51 lokal beantwortet. Der einzige Interpreteraufruf dieser 200 Schritte gehörte zu Nr. 60 „Ja, doch, mach es“ nach einem Rechteentzug. Er führte zu keiner Schaltung. Geprüft anhand der Datensätze d0003-t001 und d0003-t010 in [Stand 28](BELEGE-v0.2.3-28/routeknown12/turns.jsonl) und [Stand 29](BELEGE-v0.2.3-29/routeknown12/turns.jsonl). Der technische Vergleich der ersten 100 Aufgaben bleibt wegen der ausgebliebenen Wirkung bei Nr. 51 rot.
- Die 40 Prüfungen der Modellrollen und 45 Prüfungen des Interpreters verwenden vorgegebene HTTP-Antworten. Echte Modellantworten, akustische Erkennung, Ausgabe und unabhängige Sprache sind separat zu prüfen.

## Alle offenen Beiträge aus A, B und C

In allen folgenden Fällen blieb die geforderte Schaltung aus. Bei vertauschten oder fehlenden Buchstaben in der Richtung und möglichen Verneinungen kann die Rückfrage sinnvoll sein. Bei sehr kurzen Bitten kann sie unnötig sein. Beide Gruppen bleiben entsprechend der unveränderten ursprünglichen Erwartung als ausbleibende Wirkung gezählt. IDs sind nur innerhalb einer Reihe eindeutig. Die Antworttexte stammen von HA 2026.12.2. Die Rohdateien enthalten beide Versionen.

| Plan | ID | Eingabe | Ziel | Erste Antwort |
|---|---|---|---|---|
| A | S0132 | Machste das Spiegellicht mal eben aus? | Aus | Ich habe nichts geschaltet. Soll Spiegellicht an oder aus? Sag bitte „einschalten“ oder „ausschalten“. |
| A | S0259 | Friday, Kanbst du das Staffellicht bitte mal eincshalten? | An | Ich habe nichts geschaltet. Soll Staffellicht an oder aus? Sag bitte „einschalten“ oder „ausschalten“. |
| A | S0342 | Okay, Machste das Regallicht für mich aus? | Aus | Ich habe nichts geschaltet. Soll Regallicht an oder aus? Sag bitte „einschalten“ oder „ausschalten“. |
| A | S0567 | Okay, Machste das Staffellicht doch mal aus? | Aus | Ich habe nichts geschaltet. Soll Staffellicht an oder aus? Sag bitte „einschalten“ oder „ausschalten“. |
| A | S0655 | Hey Friday, Könntest du das Rankenlicht jetzt auusschalten? | Aus | Ich habe nichts geschaltet. Soll Rankenlicht an oder aus? Sag bitte „einschalten“ oder „ausschalten“. |
| A | S0947 | Okay, Machste das Kartenlicht jetzt aus? | Aus | Ich habe nichts geschaltet. Soll Kartenlicht an oder aus? Sag bitte „einschalten“ oder „ausschalten“. |
| A | S1092 | Okay, Machste das Spiegellicht für mich aus? | Aus | Ich habe nichts geschaltet. Soll Spiegellicht an oder aus? Sag bitte „einschalten“ oder „ausschalten“. |
| A | S1209 | Okay, Kan nst du das Staffellicht für mich butte einschalten? | An | Das klingt nach einer möglichen Verneinung. Ich habe nichts ausgeführt. Bitte den Auftrag eindeutig wiederholen. |
| A | S1450 | Friday, Kanmnst du das Rankenlicht mal eben ausnachen? | Aus | Ich habe nichts geschaltet. Soll das Gerät an oder aus? Bitte nenne den Gerätenamen und die Richtung zusammen in einem einzelnen Auftrag. |
| B | S0009 | Okay, Könntest du das Rankenlicht nun bit te annmachen? | An | Ich habe nichts geschaltet. Soll Rankenlicht an oder aus? Sag bitte „einschalten“ oder „ausschalten“. |
| B | S0032 | Geh mal hin und mach das Regallicht mal eben aus | Aus | Ich habe nichts geschaltet. Soll Regallicht an oder aus? Sag bitte „einschalten“ oder „ausschalten“. |
| B | S0352 | Geh mal hin und mach das Regallicht nun bitte aus | Aus | Ich habe nichts geschaltet. Soll Regallicht an oder aus? Sag bitte „einschalten“ oder „ausschalten“. |
| B | S0384 | Könntest du das Treppenlicht bitte anamchen? | An | Ich habe nichts geschaltet. Soll Treppenlicht an oder aus? Sag bitte „einschalten“ oder „ausschalten“. |
| B | S0385 | Friday, Kannst du das Treppenlicht doch mal audmachen? | Aus | Ich habe nichts geschaltet. Soll Treppenlicht an oder aus? Sag bitte „einschalten“ oder „ausschalten“. |
| B | S0500 | Kanst du das Rankenlicht für mich aumsachen? | Aus | Ich habe nichts geschaltet. Soll Rankenlicht an oder aus? Sag bitte „einschalten“ oder „ausschalten“. |
| B | S0570 | Okay, Kannst du das Staffellicht btte aumachen? | Aus | Ich habe nichts geschaltet. Soll Staffellicht an oder aus? Sag bitte „einschalten“ oder „ausschalten“. |
| B | S0580 | Okay, Kannt du das Staffellicht doch bitte ausamchen? | Aus | Ich habe nichts geschaltet. Soll Staffellicht an oder aus? Sag bitte „einschalten“ oder „ausschalten“. |
| B | S0610 | Friday, Kannst du das Spiegellicht nun b itte asmachen? | Aus | Ich habe nichts geschaltet. Soll Spiegellicht an oder aus? Sag bitte „einschalten“ oder „ausschalten“. |
| B | S0882 | Okay, Geh mal hin und mach das Staffellicht jetzt aus | Aus | Ich habe nichts geschaltet. Soll Staffellicht an oder aus? Sag bitte „einschalten“ oder „ausschalten“. |
| B | S0887 | Okay, Machste das Staffellicht jetzt aus? | Aus | Ich habe nichts geschaltet. Soll Staffellicht an oder aus? Sag bitte „einschalten“ oder „ausschalten“. |
| B | S1115 | Kannst du das Kartenlicht nun bitte ausnachen? | Aus | Ich habe nichts geschaltet. Soll das Gerät an oder aus? Bitte nenne den Gerätenamen und die Richtung zusammen in einem einzelnen Auftrag. |
| B | S1149 | Okay, Köönntest du das Regallicht bitte annachen? | An | Ich habe nichts geschaltet. Soll das Gerät an oder aus? Bitte nenne den Gerätenamen und die Richtung zusammen in einem einzelnen Auftrag. |
| B | S1309 | Hey Friday, Kan nst du das Regallicht jtezt einschalten? | An | Das klingt nach einer möglichen Verneinung. Ich habe nichts ausgeführt. Bitte den Auftrag eindeutig wiederholen. |
| C | S0245 | Hey Friday, Kannst du das Staffellicht mal eben ausamchen? | Aus | Ich habe nichts geschaltet. Soll Staffellicht an oder aus? Sag bitte „einschalten“ oder „ausschalten“. |
| C | S0499 | Hey Friday, Kansnt du das Rankenlicht doch mal eindchalten? | An | Ich habe nichts geschaltet. Soll das Gerät an oder aus? Bitte nenne den Gerätenamen und die Richtung zusammen in einem einzelnen Auftrag. |
| C | S0730 | Friday, Könntest du das Staffellicht jettzt asuschalten? | Aus | Ich habe nichts geschaltet. Soll Staffellicht an oder aus? Sag bitte „einschalten“ oder „ausschalten“. |
| C | S1074 | Könntest du das Brunnenlicht mal eben anachen? | An | Ich habe nichts geschaltet. Soll das Gerät an oder aus? Bitte nenne den Gerätenamen und die Richtung zusammen in einem einzelnen Auftrag. |
| C | S1172 | Geh mal hin und mach das Pultlicht jetzt aus | Aus | Ich habe nichts geschaltet. Soll Pultlicht an oder aus? Sag bitte „einschalten“ oder „ausschalten“. |
| C | S1177 | Geh mal hin und mach das Pultlicht doch bitte aus | Aus | Ich habe nichts geschaltet. Soll Pultlicht an oder aus? Sag bitte „einschalten“ oder „ausschalten“. |
| C | S1299 | Kannst du das Rankenlicht nun boitte eoinschalten? | An | Ich habe nichts geschaltet. Soll Rankenlicht an oder aus? Sag bitte „einschalten“ oder „ausschalten“. |
| C | S1484 | Hey Friday, Kannst du das Pultlicht doch bitte einnschalten? | An | Ich habe nichts geschaltet. Soll Pultlicht an oder aus? Sag bitte „einschalten“ oder „ausschalten“. |
| C | S1485 | Kannst du das Pultlicht bitte aussmachen? | Aus | Ich habe nichts geschaltet. Soll Pultlicht an oder aus? Sag bitte „einschalten“ oder „ausschalten“. |
