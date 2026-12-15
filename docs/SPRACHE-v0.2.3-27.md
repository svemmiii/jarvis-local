# Wie FRIDAY die deutschen Eingaben verarbeitet

15. Dezember 2026 · [Stand 27](STAND-v0.2.3-27.md) · [Prüfdaten und Wiederholung](BELEGE-v0.2.3-27/README.md)

## Bekannte Dialoge

Auf beiden HA-Versionen wurden dieselben 199 von 200 Schritten wie gefordert beantwortet oder ausgeführt. Die fachliche Bewertung berücksichtigt die Antworten, den Zustand der Testgeräte und die tatsächlichen Wirkungen. Die Auswertung der älteren Fragen wurde bei unveränderter Antwort und Wirkung übernommen. Zeitangaben in der Form eines Termins wurden im Textvergleich ausgeblendet. Die letzte Reihe war Grundlage der Korrekturen und ist dadurch eine Regressionsprüfung.

| Reihe | Eindeutig | Davon mit Tippfehler | Folgebezug | Verneint oder mehrdeutig | Lange Gespräche |
|---|---:|---:|---:|---:|---:|
| Stand 23 | 79/80 | 6/6 | 27/27 | 20/20 | 2/2 |
| Stand 25 | 40/40 | 6/6 | 15/15 | 10/10 | 2/2 |
| Stand 26, vor dieser Änderung | 26/41 | 9/11 | 5/13 | 5/9 | 0/2 |
| Stand 26, mit dieser Änderung | 41/41 | 11/11 | 13/13 | 9/9 | 2/2 |

Die Teilmengen überschneiden sich. Bei Nr. 51 der ältesten Reihe löst „Geh mal hin und mach bitte das Flurlicht aus“ eine Rückfrage aus. Das widerspricht dem Wunsch nach sofortiger Ausführung. Die Schutztests für unklare Richtungen und mehrteilige Befehle verlangen bei ähnlichen Formen ausdrücklich eine Rückfrage. Die direkte Schaltung bleibt als verfehlt gezählt. Der technische HTTP-Test meldet dieselbe fehlende Wirkung und endet mit Fehlerstatus.

## 19 geänderte Antworten im dritten Satz

Die 31 übrigen Antworten haben sich im Vergleich nicht inhaltlich geändert. Bei Nr. 5 wurde genau einmal geschaltet. Ab Nr. 26 blieb der Neun-Minuten-Timer nach der Verneinung aktiv. Erst Nr. 30 erzeugte einen Abbruchbeleg. Nr. 35 erhielt die Notiz bis zum ausdrücklichen Löschen. Nr. 47 las den geänderten CO₂-Wert.

| Nr. | Eingabe | Stand 26 | Stand 27 |
|---:|---|---|---|
| 3 | Dann lass es bitte aus. | Geht es um eine Abfrage oder soll ich etwas ändern? Bitte nenne das Ziel und die gewünschte Funktion. | Ich habe nichts geschaltet. |
| 4 | Ich will wissen, ob das Flurlicht aus ist. | Geht es um eine Abfrage oder soll ich etwas ändern? Bitte nenne das Ziel und die gewünschte Funktion. | Flurlicht meldet ausgeschaltet |
| 5 | Könntest du mir das Flurlicht jetzt einschalten? | Ich finde kein passendes Gerät mit manueller Steuerfreigabe. | Flurlicht ist eingeschaltet. |
| 6 | Soll ich es aus oder doch an lassen? | Dafür brauche ich ein Sprachmodell. Es ist keines verfügbar. | Ich habe nichts geschaltet. Soll das Gerät an oder aus? Bitte nenne den Gerätenamen und die Richtung zusammen in einem einzelnen Auftrag. |
| 12 | Kannst du mal schauen, ob die Schibeetür auf ist? | Dafür brauche ich ein Sprachmodell. Es ist keines verfügbar. | Schiebetür meldet offen |
| 14 | Und jetzt, welche davon sind noch offen? | Dafür brauche ich ein Sprachmodell. Es ist keines verfügbar. | Mindestens ein Fenster ist offen. Schiebetür. Weitere Einzelzustände kann ich nicht sicher prüfen. |
| 15 | Das Küchenfenster ist also zu? | Geht es um eine Abfrage oder soll ich etwas ändern? Bitte nenne das Ziel und die gewünschte Funktion. | Küchenfenster meldet geschlossen |
| 22 | Und jetzt die Hälfte davon. | Diesen Auftrag kann ich so nicht ausführen. | Das ergibt 6. |
| 23 | Wie viele Skeunden sind eine Minute und 40 Sekunden? | Dafür brauche ich ein Sprachmodell. Es ist keines verfügbar. | Das sind 100 Sekunden. |
| 27 | Wie lange ist da noch übrig? | Dafür brauche ich ein Sprachmodell. Es ist keines verfügbar. | Timer läuft. Noch 9 Minuten und 0 Sekunden. |
| 28 | Nee, den Timer bitte doch nicht abbrechen. | Diesen Auftrag kann ich so nicht ausführen. | Ich lasse die Timer unverändert. |
| 29 | Wie viele Timer laufen momentan? | Diesen Auftrag kann ich so nicht ausführen. | Gerade läuft ein Timer. |
| 30 | Brich den laufenden Timer jetzt bitte ab. | Kein passender eigener Termin gefunden. | Ich habe den Eintrag abgebrochen. |
| 31 | Ist noch irgendein Timer aktiv? | Diesen Auftrag kann ich so nicht ausführen. | Gerade läuft kein Timer. |
| 35 | Lösch meine Lieblingsfrucht bitte nicht. | Diesen Auftrag kann ich so nicht ausführen. | Ich habe keine Notiz gelöscht. |
| 41 | Und davon ein Fünftel bitte. | Diesen Auftrag kann ich so nicht ausführen. | Das ergibt 6. |
| 42 | Was sind 15 Prozent von 240? | Dafür brauche ich ein Sprachmodell. Es ist keines verfügbar. | Das ergibt 36. |
| 43 | Jetzt das Doppelte davon, bitte. | Diesen Auftrag kann ich so nicht ausführen. | Das ergibt 72. |
| 47 | Und der Messwert jetzt? | Dafür brauche ich ein Sprachmodell. Es ist keines verfügbar. | Raumluft meldet 861 ppm |

Mit einem simulierten Modellserver verteilte sich dieser Satz zuvor auf 40 lokale Schritte, vier Interpretationen und sechs freie Modellantworten. Jetzt bleiben alle 50 lokal. Die beiden zuvor fehlenden Wirkungen traten ein. Die gesonderten 40 Rollenprüfungen und 45 Interpreterprüfungen verwenden vorgegebene Modellantworten. Sie prüfen den Transport, die Aufgabenteilung und die Wirkung. Wie ein echtes Gemma unbekannte Eingaben interpretiert, bleibt offen.

## Neuer Durchlauf mit Zufallswert 653972769

Der vor dem Lauf gespeicherte Plan enthält 1.500 einzelne Aufgaben sowie 50 Gespräche mit je 25 Schritten, insgesamt 1.756 verschiedene Eingabetexte. Acht synthetische Wohnungen, bekannte Sprachbausteine und simulierte Geräte. Für 167 Tippfehlerfälle wurde eine Änderung erzeugt, für 133 zwei. Beide HA-Versionen verfehlten dieselben 20 Schritte. Jede Version hat 15 fehlgeschlagene und 110 bestandene pytest-Gruppen.

| Prüfziel | Erfüllt je Version |
|---|---:|
| Einfache Eingaben | 500/500 |
| Umgangssprache | 188/200 |
| Tippfehler | 292/300 |
| Folgeaufträge | 200/200 |
| Verneinung, nur fehlende Wirkung geprüft | 150/150 |
| Freigabe und Mehrdeutigkeit | 150/150 |
| Lange Gespräche | 1.250/1.250 |
| Gesamt | 2.730/2.750 |

Alle 250 Restzeitprüfungen nutzten das tatsächliche Zeitfenster und beide Timer. Die alte Minutenwertung ergab hier dieselben Urteile. Die Prüfungen fanden keine unerwartete Aktion und keinen Zugriff auf ein Modell. Die Anrede in der Testwohnung folgt der Werkseinstellung. Die private Konfiguration wurde nicht verändert. **Die 99,27 % sind ein technischer Entwicklungswert.** Wiederholte Formulierungen und reine Schutzprüfungen erlauben keine Aussage über das 95-Prozent-Ziel bei unabhängig erhobenen Fragen.

## Alle verfehlten ersten Versuche

| Fall | Eingabe | Antwort |
|---|---|---|
| S0132 | Machste das Spiegellicht mal eben aus? | Ich habe nichts geschaltet. Soll Spiegellicht an oder aus? Sag bitte „einschalten“ oder „ausschalten“. |
| S0137 | Geh mal hin und mach das Spiegellicht für mich bitte aus | Ich habe nichts geschaltet. Soll Spiegellicht an oder aus? Sag bitte „einschalten“ oder „ausschalten“. |
| S0259 | Friday, Kanbst du das Staffellicht bitte mal eincshalten? | Ich habe nichts geschaltet. Soll Staffellicht an oder aus? Sag bitte „einschalten“ oder „ausschalten“. |
| S0267 | Friday, Geh mal hin und mach das Brunnenlicht für mich bitte aus | Ich habe nichts geschaltet. Soll Brunnenlicht an oder aus? Sag bitte „einschalten“ oder „ausschalten“. |
| S0272 | Hey Friday, Machste das Brunnenlicht doch mal aus? | Ich habe nichts geschaltet. Soll Brunnenlicht an oder aus? Sag bitte „einschalten“ oder „ausschalten“. |
| S0319 | Friday, Könnte st du das Kartenlicht jrtzt anmachen? | Ich finde kein passendes Gerät mit manueller Steuerfreigabe. |
| S0342 | Okay, Machste das Regallicht für mich aus? | Ich habe nichts geschaltet. Soll Regallicht an oder aus? Sag bitte „einschalten“ oder „ausschalten“. |
| S0567 | Okay, Machste das Staffellicht doch mal aus? | Ich habe nichts geschaltet. Soll Staffellicht an oder aus? Sag bitte „einschalten“ oder „ausschalten“. |
| S0577 | Geh mal hin und mach das Staffellicht für mich aus | Ich habe nichts geschaltet. Soll Staffellicht an oder aus? Sag bitte „einschalten“ oder „ausschalten“. |
| S0617 | Hey Friday, Machste das Spiegellicht jetzt aus? | Ich habe nichts geschaltet. Soll Spiegellicht an oder aus? Sag bitte „einschalten“ oder „ausschalten“. |
| S0655 | Hey Friday, Könntest du das Rankenlicht jetzt auusschalten? | Ich habe nichts geschaltet. Soll Rankenlicht an oder aus? Sag bitte „einschalten“ oder „ausschalten“. |
| S0947 | Okay, Machste das Kartenlicht jetzt aus? | Ich habe nichts geschaltet. Soll Kartenlicht an oder aus? Sag bitte „einschalten“ oder „ausschalten“. |
| S1032 | Geh mal hin und mach das Treppenlicht für mich aus | Ich habe nichts geschaltet. Soll Treppenlicht an oder aus? Sag bitte „einschalten“ oder „ausschalten“. |
| S1092 | Okay, Machste das Spiegellicht für mich aus? | Ich habe nichts geschaltet. Soll Spiegellicht an oder aus? Sag bitte „einschalten“ oder „ausschalten“. |
| S1209 | Okay, Kan nst du das Staffellicht für mich butte einschalten? | Das klingt nach einer möglichen Verneinung. Ich habe nichts ausgeführt. Bitte den Auftrag eindeutig wiederholen. |
| S1253 | Friday, Welche Farbtemperatur hat das Spiegellicht der zeit? | Welches Gerät ist gemeint? |
| S1256 | Leuchtrt das Spiegellicht derzeit no ch? | Ich finde dafür keinen passenden freigegebenen Messwert. |
| S1258 | Wie vieel Kelvin hat das Spiegellicht der zeit? | Welches Ziel ist gemeint? Spiegellicht (Schlafzimmer). |
| S1450 | Friday, Kanmnst du das Rankenlicht mal eben ausnachen? | Ich habe nichts geschaltet. Soll das Gerät an oder aus? Bitte nenne den Gerätenamen und die Richtung zusammen in einem einzelnen Auftrag. |
| S1467 | Hey Friday, Geh mal hin und mach das Regallicht doch mal aus | Ich habe nichts geschaltet. Soll Regallicht an oder aus? Sag bitte „einschalten“ oder „ausschalten“. |

## Was danach passiert

Der Nachtest untersucht alle 20 Fälle gesondert. Er verändert die ursprüngliche Bewertung nicht. Für jede der 17 ausgebliebenen Schaltungen wurden vier Gesprächsverläufe mit jeweils frischem Testhaushalt geprüft. Für die drei Lesefragen gab es je eine vollständige Neuformulierung.

- Alle 17 vollständigen Schaltaufträge wirkten auf genau das benannte Gerät.
- Nach 14 namentlichen Richtungsfragen reichte die ausdrückliche Antwort „Einschalten“ oder „Ausschalten“. Bei drei fehlenden Zielbindungen wurde auf die kurze Antwort nichts geschaltet.
- „Ja“ und eine erst danach genannte Richtung blieben in allen 17 Varianten ohne Eingriff. Nach Entzug der Steuerfreigabe blieb es in allen 17 Fällen bei der bisherigen Einstellung.
- Zwei von drei neu formulierten Lesefragen waren erfolgreich. **S1258** blieb nach der vollständigen Frage „Wie viel Kelvin hat das Spiegellicht?“ in der Zielrückfrage. In S1253 liefert dieselbe zweite Frage bei gleicher Testleuchte korrekt 3400 Kelvin. Es wurde kein falscher Wert genannt.

Für den nächsten Schritt zuerst die Übernahme eines neuen, vollständigen Leseauftrags bei offener Zielauswahl prüfen. Als Gegenproben dienen S1253, mehrere gleichnamige Leuchten, ein Rechtewechsel und der Abbruch der Auswahl. Die Ursache ist noch nicht isoliert. Einen unklaren Geräteauftrag allein auf Basis einer unscharfen Textähnlichkeit auszuführen bleibt ausgeschlossen.
