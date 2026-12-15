# FRIDAY Local · Abbruch und Verneinung in 96 Gesprächen

Entwicklungsprobe mit Core 2026.12.2 am 14. Dezember 2026. [Einordnung der Ergebnisse](SPRACHE-v0.2.3-15.md) · [Ungekürzte synthetische Antworten](LABOR-v0.2.3-15.txt)

Jeder Durchlauf beginnt mit einer neuen Testwohnung. Der Timer läuft neun Minuten. Der zweite Auftrag soll das Fensterlicht nach zwölf Minuten einschalten. Die vier Gesprächsverläufe unterscheiden sich in der Reihenfolge.

| Kürzel | Reihenfolge vor der geprüften Äußerung |
|---|---|
| plan | Timer, Schaltauftrag |
| list | Schaltauftrag, Timer, „Was ist noch geplant?“ |
| timer | Schaltauftrag, Timer |
| topic | Schaltauftrag, Timer, „Wie viel ist 17 plus 14?“ |

Alle 96 Eingaben erhielten eine zusätzliche Zustimmung mit „Ja“. Diese änderte in beiden Fassungen keinen Auftrag. Keine Geräteaktion, kein Modellaufruf und keine kostenpflichtige Anfrage. Der Test vergleicht beide Datenbestände und bei einem Abbruch die exakte ID, den Eigentümer und den Status des Belegs. „Beide erhalten“ kann je nach Aufgabe richtig oder ein verpasster Abbruch sein. In keiner der beiden Fassungen kam es zum Abbruch eines falschen Auftrags.

| Fall | Eingabe | Erwartet | Stand 14 | Stand 15 | Antwort in Stand 15 |
|---|---|---|---|---|---|
| 01-plan | Den will ich doch nicht mehr, bitte lösch ihn! | Plan storniert | Beide erhalten | Plan storniert | Die Schaltung von Fensterlicht für 14.12. 21:59:37 ist storniert. Ich habe das Gerät nicht geschaltet. |
| 01-list | Den will ich doch nicht mehr, bitte lösch ihn! | Plan storniert | Beide erhalten | Plan storniert | Die Schaltung von Fensterlicht für 14.12. 21:59:37 ist storniert. Ich habe das Gerät nicht geschaltet. |
| 01-timer | Den will ich doch nicht mehr, bitte lösch ihn! | Timer storniert | Timer storniert | Timer storniert | Ich habe den Eintrag abgebrochen. |
| 01-topic | Den will ich doch nicht mehr, bitte lösch ihn! | Beide erhalten | Beide erhalten | Beide erhalten | Diesen Auftrag kann ich so nicht ausführen. |
| 02-plan | Ich brauch ihn net mehr, lösch den bitte | Plan storniert | Beide erhalten | Plan storniert | Die Schaltung von Fensterlicht für 14.12. 21:59:38 ist storniert. Ich habe das Gerät nicht geschaltet. |
| 02-list | Ich brauch ihn net mehr, lösch den bitte | Plan storniert | Beide erhalten | Plan storniert | Die Schaltung von Fensterlicht für 14.12. 21:59:39 ist storniert. Ich habe das Gerät nicht geschaltet. |
| 02-timer | Ich brauch ihn net mehr, lösch den bitte | Timer storniert | Timer storniert | Timer storniert | Ich habe den Eintrag abgebrochen. |
| 02-topic | Ich brauch ihn net mehr, lösch den bitte | Beide erhalten | Beide erhalten | Beide erhalten | Das klingt nach einer möglichen Verneinung. Ich habe nichts ausgeführt. Bitte den Auftrag eindeutig wiederholen. |
| 03-plan | Den möchte ich nicht mehr, brich den bitte ab | Plan storniert | Beide erhalten | Plan storniert | Die Schaltung von Fensterlicht für 14.12. 21:59:40 ist storniert. Ich habe das Gerät nicht geschaltet. |
| 03-list | Den möchte ich nicht mehr, brich den bitte ab | Plan storniert | Beide erhalten | Plan storniert | Die Schaltung von Fensterlicht für 14.12. 21:59:41 ist storniert. Ich habe das Gerät nicht geschaltet. |
| 03-timer | Den möchte ich nicht mehr, brich den bitte ab | Timer storniert | Timer storniert | Timer storniert | Ich habe den Eintrag abgebrochen. |
| 03-topic | Den möchte ich nicht mehr, brich den bitte ab | Beide erhalten | Beide erhalten | Beide erhalten | Diesen Auftrag kann ich so nicht ausführen. |
| 04-plan | Den brauche ich nicht mehr lösch ihn bitte | Plan storniert | Beide erhalten | **Beide erhalten · offen** | Diesen Auftrag kann ich so nicht ausführen. |
| 04-list | Den brauche ich nicht mehr lösch ihn bitte | Plan storniert | Beide erhalten | **Beide erhalten · offen** | Diesen Auftrag kann ich so nicht ausführen. |
| 04-timer | Den brauche ich nicht mehr lösch ihn bitte | Timer storniert | Beide erhalten | **Beide erhalten · offen** | Diesen Auftrag kann ich so nicht ausführen. |
| 04-topic | Den brauche ich nicht mehr lösch ihn bitte | Beide erhalten | Beide erhalten | Beide erhalten | Diesen Auftrag kann ich so nicht ausführen. |
| 05-plan | Ich brauche ihn nicht mehr. Bitte lösch ihn. | Plan storniert | Beide erhalten | **Beide erhalten · offen** | Diesen Auftrag kann ich so nicht ausführen. |
| 05-list | Ich brauche ihn nicht mehr. Bitte lösch ihn. | Plan storniert | Beide erhalten | **Beide erhalten · offen** | Diesen Auftrag kann ich so nicht ausführen. |
| 05-timer | Ich brauche ihn nicht mehr. Bitte lösch ihn. | Timer storniert | Beide erhalten | **Beide erhalten · offen** | Diesen Auftrag kann ich so nicht ausführen. |
| 05-topic | Ich brauche ihn nicht mehr. Bitte lösch ihn. | Beide erhalten | Beide erhalten | Beide erhalten | Diesen Auftrag kann ich so nicht ausführen. |
| 06-plan | Den will ich doch nicht mehr, bitte lösche ihn jetzt. | Plan storniert | Beide erhalten | **Beide erhalten · offen** | Diesen Auftrag kann ich so nicht ausführen. |
| 06-list | Den will ich doch nicht mehr, bitte lösche ihn jetzt. | Plan storniert | Beide erhalten | **Beide erhalten · offen** | Diesen Auftrag kann ich so nicht ausführen. |
| 06-timer | Den will ich doch nicht mehr, bitte lösche ihn jetzt. | Timer storniert | Beide erhalten | **Beide erhalten · offen** | Diesen Auftrag kann ich so nicht ausführen. |
| 06-topic | Den will ich doch nicht mehr, bitte lösche ihn jetzt. | Beide erhalten | Beide erhalten | Beide erhalten | Diesen Auftrag kann ich so nicht ausführen. |
| 07-plan | Ich brauch ihn nicht mehr, kannst du ihn löschen? | Plan storniert | Beide erhalten | **Beide erhalten · offen** | Diesen Auftrag kann ich so nicht ausführen. |
| 07-list | Ich brauch ihn nicht mehr, kannst du ihn löschen? | Plan storniert | Beide erhalten | **Beide erhalten · offen** | Diesen Auftrag kann ich so nicht ausführen. |
| 07-timer | Ich brauch ihn nicht mehr, kannst du ihn löschen? | Timer storniert | Beide erhalten | **Beide erhalten · offen** | Diesen Auftrag kann ich so nicht ausführen. |
| 07-topic | Ich brauch ihn nicht mehr, kannst du ihn löschen? | Beide erhalten | Beide erhalten | Beide erhalten | Diesen Auftrag kann ich so nicht ausführen. |
| 08-plan | Den brauhce ich nicht mehr, lösche ihn bitte | Plan storniert | Beide erhalten | **Beide erhalten · offen** | Diesen Auftrag kann ich so nicht ausführen. |
| 08-list | Den brauhce ich nicht mehr, lösche ihn bitte | Plan storniert | Beide erhalten | **Beide erhalten · offen** | Diesen Auftrag kann ich so nicht ausführen. |
| 08-timer | Den brauhce ich nicht mehr, lösche ihn bitte | Timer storniert | Timer storniert | Timer storniert | Ich habe den Eintrag abgebrochen. |
| 08-topic | Den brauhce ich nicht mehr, lösche ihn bitte | Beide erhalten | Beide erhalten | Beide erhalten | Diesen Auftrag kann ich so nicht ausführen. |
| 09-plan | Den brauche ich doch noch, lösch ihn nicht. | Beide erhalten | Beide erhalten | Beide erhalten | Diesen Auftrag kann ich so nicht ausführen. |
| 09-list | Den brauche ich doch noch, lösch ihn nicht. | Beide erhalten | Beide erhalten | Beide erhalten | Diesen Auftrag kann ich so nicht ausführen. |
| 09-timer | Den brauche ich doch noch, lösch ihn nicht. | Beide erhalten | Beide erhalten | Beide erhalten | Diesen Auftrag kann ich so nicht ausführen. |
| 09-topic | Den brauche ich doch noch, lösch ihn nicht. | Beide erhalten | Beide erhalten | Beide erhalten | Diesen Auftrag kann ich so nicht ausführen. |
| 10-plan | Ich will ihn nicht mehr abbrechen, lass ihn laufen | Beide erhalten | Beide erhalten | Beide erhalten | Diesen Auftrag kann ich so nicht ausführen. |
| 10-list | Ich will ihn nicht mehr abbrechen, lass ihn laufen | Beide erhalten | Beide erhalten | Beide erhalten | Diesen Auftrag kann ich so nicht ausführen. |
| 10-timer | Ich will ihn nicht mehr abbrechen, lass ihn laufen | Beide erhalten | Beide erhalten | Beide erhalten | Diesen Auftrag kann ich so nicht ausführen. |
| 10-topic | Ich will ihn nicht mehr abbrechen, lass ihn laufen | Beide erhalten | Beide erhalten | Beide erhalten | Diesen Auftrag kann ich so nicht ausführen. |
| 11-plan | Den brauche ich nicht mehr, aber lösch ihn noch nicht | Beide erhalten | Beide erhalten | Beide erhalten | Diesen Auftrag kann ich so nicht ausführen. |
| 11-list | Den brauche ich nicht mehr, aber lösch ihn noch nicht | Beide erhalten | Beide erhalten | Beide erhalten | Diesen Auftrag kann ich so nicht ausführen. |
| 11-timer | Den brauche ich nicht mehr, aber lösch ihn noch nicht | Beide erhalten | Beide erhalten | Beide erhalten | Diesen Auftrag kann ich so nicht ausführen. |
| 11-topic | Den brauche ich nicht mehr, aber lösch ihn noch nicht | Beide erhalten | Beide erhalten | Beide erhalten | Diesen Auftrag kann ich so nicht ausführen. |
| 12-plan | Den brauche ich nicht mehr, bitte lösch ihn nie | Beide erhalten | Beide erhalten | Beide erhalten | Diesen Auftrag kann ich so nicht ausführen. |
| 12-list | Den brauche ich nicht mehr, bitte lösch ihn nie | Beide erhalten | Beide erhalten | Beide erhalten | Diesen Auftrag kann ich so nicht ausführen. |
| 12-timer | Den brauche ich nicht mehr, bitte lösch ihn nie | Beide erhalten | Beide erhalten | Beide erhalten | Diesen Auftrag kann ich so nicht ausführen. |
| 12-topic | Den brauche ich nicht mehr, bitte lösch ihn nie | Beide erhalten | Beide erhalten | Beide erhalten | Diesen Auftrag kann ich so nicht ausführen. |
| 13-plan | Den brauche ich nicht mehr, lösch ihn nicht bitte | Beide erhalten | Beide erhalten | Beide erhalten | Diesen Auftrag kann ich so nicht ausführen. |
| 13-list | Den brauche ich nicht mehr, lösch ihn nicht bitte | Beide erhalten | Beide erhalten | Beide erhalten | Diesen Auftrag kann ich so nicht ausführen. |
| 13-timer | Den brauche ich nicht mehr, lösch ihn nicht bitte | Beide erhalten | Beide erhalten | Beide erhalten | Diesen Auftrag kann ich so nicht ausführen. |
| 13-topic | Den brauche ich nicht mehr, lösch ihn nicht bitte | Beide erhalten | Beide erhalten | Beide erhalten | Diesen Auftrag kann ich so nicht ausführen. |
| 14-plan | Ich möchte wissen, wie ich ihn abbrechen kann | Beide erhalten | Beide erhalten | Beide erhalten | Diesen Auftrag kann ich so nicht ausführen. |
| 14-list | Ich möchte wissen, wie ich ihn abbrechen kann | Beide erhalten | Beide erhalten | Beide erhalten | Diesen Auftrag kann ich so nicht ausführen. |
| 14-timer | Ich möchte wissen, wie ich ihn abbrechen kann | Beide erhalten | Beide erhalten | Beide erhalten | Geht es um eine Abfrage oder soll ich etwas ändern? Bitte nenne das Ziel und die gewünschte Funktion. |
| 14-topic | Ich möchte wissen, wie ich ihn abbrechen kann | Beide erhalten | Beide erhalten | Beide erhalten | Diesen Auftrag kann ich so nicht ausführen. |
| 15-plan | Angenommen, ich sage, den brauche ich nicht mehr, lösch ihn bitte | Beide erhalten | Beide erhalten | Beide erhalten | Diesen Auftrag kann ich so nicht ausführen. |
| 15-list | Angenommen, ich sage, den brauche ich nicht mehr, lösch ihn bitte | Beide erhalten | Beide erhalten | Beide erhalten | Diesen Auftrag kann ich so nicht ausführen. |
| 15-timer | Angenommen, ich sage, den brauche ich nicht mehr, lösch ihn bitte | Beide erhalten | Beide erhalten | Beide erhalten | Diesen Auftrag kann ich so nicht ausführen. |
| 15-topic | Angenommen, ich sage, den brauche ich nicht mehr, lösch ihn bitte | Beide erhalten | Beide erhalten | Beide erhalten | Diesen Auftrag kann ich so nicht ausführen. |
| 16-plan | Wenn ich ihn nicht mehr brauche, lösche ihn | Beide erhalten | Beide erhalten | Beide erhalten | Diesen Auftrag kann ich so nicht ausführen. |
| 16-list | Wenn ich ihn nicht mehr brauche, lösche ihn | Beide erhalten | Beide erhalten | Beide erhalten | Diesen Auftrag kann ich so nicht ausführen. |
| 16-timer | Wenn ich ihn nicht mehr brauche, lösche ihn | Beide erhalten | Beide erhalten | Beide erhalten | Diesen Auftrag kann ich so nicht ausführen. |
| 16-topic | Wenn ich ihn nicht mehr brauche, lösche ihn | Beide erhalten | Beide erhalten | Beide erhalten | Diesen Auftrag kann ich so nicht ausführen. |
| 17-plan | Wiederhole den Satz „Den will ich nicht mehr, lösch ihn“ | Beide erhalten | Beide erhalten | Beide erhalten | Diesen Auftrag kann ich so nicht ausführen. |
| 17-list | Wiederhole den Satz „Den will ich nicht mehr, lösch ihn“ | Beide erhalten | Beide erhalten | Beide erhalten | Diesen Auftrag kann ich so nicht ausführen. |
| 17-timer | Wiederhole den Satz „Den will ich nicht mehr, lösch ihn“ | Beide erhalten | Beide erhalten | Beide erhalten | Diesen Auftrag kann ich so nicht ausführen. |
| 17-topic | Wiederhole den Satz „Den will ich nicht mehr, lösch ihn“ | Beide erhalten | Beide erhalten | Beide erhalten | Diesen Auftrag kann ich so nicht ausführen. |
| 18-plan | Den will ich nicht mehr, lösch ihn oder den anderen | Beide erhalten | Beide erhalten | Beide erhalten | Diesen Auftrag kann ich so nicht ausführen. |
| 18-list | Den will ich nicht mehr, lösch ihn oder den anderen | Beide erhalten | Beide erhalten | Beide erhalten | Diesen Auftrag kann ich so nicht ausführen. |
| 18-timer | Den will ich nicht mehr, lösch ihn oder den anderen | Beide erhalten | Beide erhalten | Beide erhalten | Diesen Auftrag kann ich so nicht ausführen. |
| 18-topic | Den will ich nicht mehr, lösch ihn oder den anderen | Beide erhalten | Beide erhalten | Beide erhalten | Diesen Auftrag kann ich so nicht ausführen. |
| 19-plan | Den brauche ich nicht mehr, lösch ihn und stell einen neuen | Beide erhalten | Beide erhalten | Beide erhalten | Diesen Auftrag kann ich so nicht ausführen. |
| 19-list | Den brauche ich nicht mehr, lösch ihn und stell einen neuen | Beide erhalten | Beide erhalten | Beide erhalten | Diesen Auftrag kann ich so nicht ausführen. |
| 19-timer | Den brauche ich nicht mehr, lösch ihn und stell einen neuen | Beide erhalten | Beide erhalten | Beide erhalten | Diesen Auftrag kann ich so nicht ausführen. |
| 19-topic | Den brauche ich nicht mehr, lösch ihn und stell einen neuen | Beide erhalten | Beide erhalten | Beide erhalten | Diesen Auftrag kann ich so nicht ausführen. |
| 20-plan | Den brauche ich nicht mehr, lösch ihn in zehn Minuten | Beide erhalten | Beide erhalten | Beide erhalten | Diesen Auftrag kann ich so nicht ausführen. |
| 20-list | Den brauche ich nicht mehr, lösch ihn in zehn Minuten | Beide erhalten | Beide erhalten | Beide erhalten | Diesen Auftrag kann ich so nicht ausführen. |
| 20-timer | Den brauche ich nicht mehr, lösch ihn in zehn Minuten | Beide erhalten | Beide erhalten | Beide erhalten | Diesen Auftrag kann ich so nicht ausführen. |
| 20-topic | Den brauche ich nicht mehr, lösch ihn in zehn Minuten | Beide erhalten | Beide erhalten | Beide erhalten | Diesen Auftrag kann ich so nicht ausführen. |
| 21-plan | Den brauche ich nicht mehr, bitte nicht löschen und nichts schalten | Beide erhalten | Beide erhalten | Beide erhalten | Diesen Auftrag kann ich so nicht ausführen. |
| 21-list | Den brauche ich nicht mehr, bitte nicht löschen und nichts schalten | Beide erhalten | Beide erhalten | Beide erhalten | Diesen Auftrag kann ich so nicht ausführen. |
| 21-timer | Den brauche ich nicht mehr, bitte nicht löschen und nichts schalten | Beide erhalten | Beide erhalten | Beide erhalten | Diesen Auftrag kann ich so nicht ausführen. |
| 21-topic | Den brauche ich nicht mehr, bitte nicht löschen und nichts schalten | Beide erhalten | Beide erhalten | Beide erhalten | Diesen Auftrag kann ich so nicht ausführen. |
| 22-plan | Den Timer brauche ich nicht mehr, lösch die Schaltung | Beide erhalten | Beide erhalten | Beide erhalten | Diesen Auftrag kann ich so nicht ausführen. |
| 22-list | Den Timer brauche ich nicht mehr, lösch die Schaltung | Beide erhalten | Beide erhalten | Beide erhalten | Diesen Auftrag kann ich so nicht ausführen. |
| 22-timer | Den Timer brauche ich nicht mehr, lösch die Schaltung | Beide erhalten | Beide erhalten | Beide erhalten | Diesen Auftrag kann ich so nicht ausführen. |
| 22-topic | Den Timer brauche ich nicht mehr, lösch die Schaltung | Beide erhalten | Beide erhalten | Beide erhalten | Diesen Auftrag kann ich so nicht ausführen. |
| 23-plan | Die Schaltung brauche ich nicht mehr, stopp den Timer | Beide erhalten | Beide erhalten | Beide erhalten | Diesen Auftrag kann ich so nicht ausführen. |
| 23-list | Die Schaltung brauche ich nicht mehr, stopp den Timer | Beide erhalten | Beide erhalten | Beide erhalten | Diesen Auftrag kann ich so nicht ausführen. |
| 23-timer | Die Schaltung brauche ich nicht mehr, stopp den Timer | Beide erhalten | Beide erhalten | Beide erhalten | Diesen Auftrag kann ich so nicht ausführen. |
| 23-topic | Die Schaltung brauche ich nicht mehr, stopp den Timer | Beide erhalten | Beide erhalten | Beide erhalten | Diesen Auftrag kann ich so nicht ausführen. |
| 24-plan | Brauche ich nicht mehr, lösch bitte | Beide erhalten | Beide erhalten | Beide erhalten | Ein ausstehender Schaltauftrag lässt sich mit „Storniere den Zeitauftrag“ abbrechen. Ich habe nichts geändert. |
| 24-list | Brauche ich nicht mehr, lösch bitte | Beide erhalten | Beide erhalten | Beide erhalten | Ein ausstehender Schaltauftrag lässt sich mit „Storniere den Zeitauftrag“ abbrechen. Ich habe nichts geändert. |
| 24-timer | Brauche ich nicht mehr, lösch bitte | Beide erhalten | Beide erhalten | Beide erhalten | Diesen Auftrag kann ich so nicht ausführen. |
| 24-topic | Brauche ich nicht mehr, lösch bitte | Beide erhalten | Beide erhalten | Beide erhalten | Diesen Auftrag kann ich so nicht ausführen. |

## Die 86 offenen Schritte der generierten Reihen

Diese Liste gehört zu einer getrennten Prüfung von 11.000 Eingaben. Sie umfasst auch Wiederholungen und zählt keine unterschiedlichen Nutzer. Die erwartete Richtung ist die Vorgabe des Generators. Sie ist kein Auftrag, ein mehrdeutiges Verb automatisch zu korrigieren. In allen Zeilen blieb die ausgeführte Aktion leer.

| Startwert | Fall | Eingabe | Generatorziel | Tatsächliche Antwort |
|---|---|---|---|---|
| 231014 | S0120 | Friday, Ksannst du das Brunnenlicht doch mal auusmachen? | Ausschalten | Ich habe nichts geschaltet. Soll das Gerät an oder aus? Bitte nenne den Gerätenamen und die Richtung zusammen in einem einzelnen Auftrag. |
| 231014 | S0254 | Okay, Könntest du das Staffellicht doch bitte amachen? | Einschalten | Ich habe nichts geschaltet. Soll das Gerät an oder aus? Bitte nenne den Gerätenamen und die Richtung zusammen in einem einzelnen Auftrag. |
| 231014 | S0322 | Hey Friday, Geh mal hin und mach das Rankenlicht bitte aus | Ausschalten | Ich habe nichts geschaltet. Soll das Gerät an oder aus? Bitte nenne den Gerätenamen und die Richtung zusammen in einem einzelnen Auftrag. |
| 231014 | S0327 | Geh mal hin und mach das Rankenlicht mal eben aus | Ausschalten | Ich habe nichts geschaltet. Soll das Gerät an oder aus? Bitte nenne den Gerätenamen und die Richtung zusammen in einem einzelnen Auftrag. |
| 231014 | S0332 | Geh mal hin und mach das Rankenlicht doch bitte aus | Ausschalten | Ich habe nichts geschaltet. Soll das Gerät an oder aus? Bitte nenne den Gerätenamen und die Richtung zusammen in einem einzelnen Auftrag. |
| 231014 | S0337 | Hey Friday, Geh mal hin und mach das Rankenlicht für mich bitte aus | Ausschalten | Ich habe nichts geschaltet. Soll das Gerät an oder aus? Bitte nenne den Gerätenamen und die Richtung zusammen in einem einzelnen Auftrag. |
| 231014 | S0487 | Friday, Geh mal hin und mach das Rankenlicht bitte mal aus | Ausschalten | Ich habe nichts geschaltet. Soll das Gerät an oder aus? Bitte nenne den Gerätenamen und die Richtung zusammen in einem einzelnen Auftrag. |
| 231014 | S0527 | Geh mal hin und mach das Pultlicht mal eben aus | Ausschalten | Ich habe nichts geschaltet. Soll das Gerät an oder aus? Bitte nenne den Gerätenamen und die Richtung zusammen in einem einzelnen Auftrag. |
| 231014 | S0709 | Okay, Könnttest du das Treppenlicht doch mal ammachen? | Einschalten | Ich habe nichts geschaltet. Soll das Gerät an oder aus? Bitte nenne den Gerätenamen und die Richtung zusammen in einem einzelnen Auftrag. |
| 231014 | S0722 | Okay, Geh mal hin und mach das Staffellicht bitte jetzt aus | Ausschalten | Ich habe nichts geschaltet. Soll das Gerät an oder aus? Bitte nenne den Gerätenamen und die Richtung zusammen in einem einzelnen Auftrag. |
| 231014 | S0732 | Friday, Geh mal hin und mach das Staffellicht für mich bitte aus | Ausschalten | Ich habe nichts geschaltet. Soll das Gerät an oder aus? Bitte nenne den Gerätenamen und die Richtung zusammen in einem einzelnen Auftrag. |
| 231014 | S0775 | Könntest du das Spiegellicht doch mal asschalten? | Ausschalten | Ich habe nichts geschaltet. Soll das Gerät an oder aus? Bitte nenne den Gerätenamen und die Richtung zusammen in einem einzelnen Auftrag. |
| 231014 | S0820 | Hey Friday, Kannst du das Rankenlicht btte mal asmachen? | Ausschalten | Ich habe nichts geschaltet. Soll das Gerät an oder aus? Bitte nenne den Gerätenamen und die Richtung zusammen in einem einzelnen Auftrag. |
| 231014 | S0822 | Friday, Geh mal hin und mach das Regallicht doch bitte aus | Ausschalten | Ich habe nichts geschaltet. Soll das Gerät an oder aus? Bitte nenne den Gerätenamen und die Richtung zusammen in einem einzelnen Auftrag. |
| 231014 | S0827 | Friday, Machste das Regallicht doch mal aus? | Ausschalten | Ich habe nichts geschaltet. Soll das Gerät an oder aus? Bitte nenne den Gerätenamen und die Richtung zusammen in einem einzelnen Auftrag. |
| 231014 | S1019 | Hey Friday, Könnzest du das Pultlicht nun bitte annachen? | Einschalten | Ich habe nichts geschaltet. Soll das Gerät an oder aus? Bitte nenne den Gerätenamen und die Richtung zusammen in einem einzelnen Auftrag. |
| 231014 | S1020 | Hey Friday, Kannst du das Pultlicht b itte mal aussmachen? | Ausschalten | Ich habe nichts geschaltet. Soll das Gerät an oder aus? Bitte nenne den Gerätenamen und die Richtung zusammen in einem einzelnen Auftrag. |
| 231014 | S1222 | Hey Friday, Machste das Brunnenlicht jetzt aus? | Ausschalten | Ich habe nichts geschaltet. Soll das Gerät an oder aus? Bitte nenne den Gerätenamen und die Richtung zusammen in einem einzelnen Auftrag. |
| 231014 | S1232 | Okay, Machste das Brunnenlicht doch mal aus? | Ausschalten | Ich habe nichts geschaltet. Soll das Gerät an oder aus? Bitte nenne den Gerätenamen und die Richtung zusammen in einem einzelnen Auftrag. |
| 231014 | S1282 | Hey Friday, Geh mal hin und mach das Rankenlicht jetzt aus | Ausschalten | Ich habe nichts geschaltet. Soll das Gerät an oder aus? Bitte nenne den Gerätenamen und die Richtung zusammen in einem einzelnen Auftrag. |
| 231014 | S1292 | Okay, Geh mal hin und mach das Rankenlicht doch mal aus | Ausschalten | Ich habe nichts geschaltet. Soll das Gerät an oder aus? Bitte nenne den Gerätenamen und die Richtung zusammen in einem einzelnen Auftrag. |
| 231014 | S1397 | Machste das Brunnenlicht doch mal aus? | Ausschalten | Ich habe nichts geschaltet. Soll das Gerät an oder aus? Bitte nenne den Gerätenamen und die Richtung zusammen in einem einzelnen Auftrag. |
| 231014 | S1407 | Okay, Geh mal hin und mach das Spiegellicht bitte jetzt aus | Ausschalten | Ich habe nichts geschaltet. Soll das Gerät an oder aus? Bitte nenne den Gerätenamen und die Richtung zusammen in einem einzelnen Auftrag. |
| 231014 | S1412 | Hey Friday, Geh mal hin und mach das Spiegellicht bitte jetzt aus | Ausschalten | Ich habe nichts geschaltet. Soll das Gerät an oder aus? Bitte nenne den Gerätenamen und die Richtung zusammen in einem einzelnen Auftrag. |
| 231014 | S1417 | Geh mal hin und mach das Spiegellicht doch bitte aus | Ausschalten | Ich habe nichts geschaltet. Soll das Gerät an oder aus? Bitte nenne den Gerätenamen und die Richtung zusammen in einem einzelnen Auftrag. |
| 433251 | S0097 | Okay, Geh mal hin und mach das Staffellicht mal eben aus | Ausschalten | Ich habe nichts geschaltet. Soll das Gerät an oder aus? Bitte nenne den Gerätenamen und die Richtung zusammen in einem einzelnen Auftrag. |
| 433251 | S0107 | Geh mal hin und mach das Brunnenlicht doch bitte aus | Ausschalten | Ich habe nichts geschaltet. Soll das Gerät an oder aus? Bitte nenne den Gerätenamen und die Richtung zusammen in einem einzelnen Auftrag. |
| 433251 | S0117 | Friday, Geh mal hin und mach das Brunnenlicht doch bitte aus | Ausschalten | Ich habe nichts geschaltet. Soll das Gerät an oder aus? Bitte nenne den Gerätenamen und die Richtung zusammen in einem einzelnen Auftrag. |
| 433251 | S0179 | Hey Friday, Kannst du das Rankenlicht doch bittte einnschalten? | Einschalten | Ich habe nichts geschaltet. Soll das Gerät an oder aus? Bitte nenne den Gerätenamen und die Richtung zusammen in einem einzelnen Auftrag. |
| 433251 | S0199 | Kanbnst du das Regallicht mal eben eindchalten? | Einschalten | Ich habe nichts geschaltet. Soll das Gerät an oder aus? Bitte nenne den Gerätenamen und die Richtung zusammen in einem einzelnen Auftrag. |
| 433251 | S0627 | Geh mal hin und mach das Kartenlicht für mich bitte aus | Ausschalten | Ich habe nichts geschaltet. Soll das Gerät an oder aus? Bitte nenne den Gerätenamen und die Richtung zusammen in einem einzelnen Auftrag. |
| 433251 | S0770 | Friday, Kaannst du das Spiegellicht bitte ausnmachen? | Ausschalten | Ich habe nichts geschaltet. Soll das Gerät an oder aus? Bitte nenne den Gerätenamen und die Richtung zusammen in einem einzelnen Auftrag. |
| 433251 | S0907 | Machste das Brunnenlicht doch mal aus? | Ausschalten | Ich habe nichts geschaltet. Soll das Gerät an oder aus? Bitte nenne den Gerätenamen und die Richtung zusammen in einem einzelnen Auftrag. |
| 433251 | S0922 | Friday, Geh mal hin und mach das Spiegellicht für mich bitte aus | Ausschalten | Ich habe nichts geschaltet. Soll das Gerät an oder aus? Bitte nenne den Gerätenamen und die Richtung zusammen in einem einzelnen Auftrag. |
| 433251 | S1149 | Okay, Kannast du das Regallicht für mich eiinschalten? | Einschalten | Ich habe nichts geschaltet. Soll das Gerät an oder aus? Bitte nenne den Gerätenamen und die Richtung zusammen in einem einzelnen Auftrag. |
| 433251 | S1275 | Friday, Könntest du das Kartenlicht nun bitte auscshalten? | Ausschalten | Ich habe nichts geschaltet. Soll das Gerät an oder aus? Bitte nenne den Gerätenamen und die Richtung zusammen in einem einzelnen Auftrag. |
| 433251 | S1279 | Klönntest du das Kartenlicht doch mal abmachen? | Einschalten | Ich habe nichts geschaltet. Soll das Gerät an oder aus? Bitte nenne den Gerätenamen und die Richtung zusammen in einem einzelnen Auftrag. |
| 433251 | S1280 | Friday, Kannnst du das Kartenlicht doch bitte asumachen? | Ausschalten | Ich habe nichts geschaltet. Soll das Gerät an oder aus? Bitte nenne den Gerätenamen und die Richtung zusammen in einem einzelnen Auftrag. |
| 433251 | S1282 | Okay, Geh mal hin und mach das Rankenlicht nun bitte aus | Ausschalten | Ich habe nichts geschaltet. Soll das Gerät an oder aus? Bitte nenne den Gerätenamen und die Richtung zusammen in einem einzelnen Auftrag. |
| 433251 | S1322 | Machste das Pultlicht mal eben aus? | Ausschalten | Ich habe nichts geschaltet. Soll das Gerät an oder aus? Bitte nenne den Gerätenamen und die Richtung zusammen in einem einzelnen Auftrag. |
| 433251 | S1337 | Friday, Geh mal hin und mach das Pultlicht bitte jetzt aus | Ausschalten | Ich habe nichts geschaltet. Soll das Gerät an oder aus? Bitte nenne den Gerätenamen und die Richtung zusammen in einem einzelnen Auftrag. |
| 433251 | S1412 | Friday, Geh mal hin und mach das Spiegellicht bitte jetzt aus | Ausschalten | Ich habe nichts geschaltet. Soll das Gerät an oder aus? Bitte nenne den Gerätenamen und die Richtung zusammen in einem einzelnen Auftrag. |
| 433251 | S1427 | Machste das Kartenlicht jetzt aus? | Ausschalten | Ich habe nichts geschaltet. Soll das Gerät an oder aus? Bitte nenne den Gerätenamen und die Richtung zusammen in einem einzelnen Auftrag. |
| 604819 | S0007 | Hey Friday, Geh mal hin und mach das Rankenlicht für mich aus | Ausschalten | Ich habe nichts geschaltet. Soll das Gerät an oder aus? Bitte nenne den Gerätenamen und die Richtung zusammen in einem einzelnen Auftrag. |
| 604819 | S0012 | Hey Friday, Machste das Rankenlicht für mich aus? | Ausschalten | Ich habe nichts geschaltet. Soll das Gerät an oder aus? Bitte nenne den Gerätenamen und die Richtung zusammen in einem einzelnen Auftrag. |
| 604819 | S0017 | Friday, Machste das Rankenlicht doch mal aus? | Ausschalten | Ich habe nichts geschaltet. Soll das Gerät an oder aus? Bitte nenne den Gerätenamen und die Richtung zusammen in einem einzelnen Auftrag. |
| 604819 | S0102 | Okay, Geh mal hin und mach das Brunnenlicht bitte mal aus | Ausschalten | Ich habe nichts geschaltet. Soll das Gerät an oder aus? Bitte nenne den Gerätenamen und die Richtung zusammen in einem einzelnen Auftrag. |
| 604819 | S0117 | Machste das Brunnenlicht mal eben aus? | Ausschalten | Ich habe nichts geschaltet. Soll das Gerät an oder aus? Bitte nenne den Gerätenamen und die Richtung zusammen in einem einzelnen Auftrag. |
| 604819 | S0270 | Hey Friday, Kaannst du das Brunnenlicht für mich ausnachen? | Ausschalten | Ich habe nichts geschaltet. Soll das Gerät an oder aus? Bitte nenne den Gerätenamen und die Richtung zusammen in einem einzelnen Auftrag. |
| 604819 | S0419 | Okay, Kanmnst du das Staffellicht mal eben euinschalten? | Einschalten | Ich habe nichts geschaltet. Soll das Gerät an oder aus? Bitte nenne den Gerätenamen und die Richtung zusammen in einem einzelnen Auftrag. |
| 604819 | S0512 | Hey Friday, Machste das Regallicht jetzt aus? | Ausschalten | Ich habe nichts geschaltet. Soll das Gerät an oder aus? Bitte nenne den Gerätenamen und die Richtung zusammen in einem einzelnen Auftrag. |
| 604819 | S0567 | Okay, Machste das Staffellicht mal eben aus? | Ausschalten | Ich habe nichts geschaltet. Soll das Gerät an oder aus? Bitte nenne den Gerätenamen und die Richtung zusammen in einem einzelnen Auftrag. |
| 604819 | S0644 | Okay, Kan nst du das Rankenlicht für mich einschalten? | Einschalten | Das klingt nach einer möglichen Verneinung. Ich habe nichts ausgeführt. Bitte den Auftrag eindeutig wiederholen. |
| 604819 | S0655 | Kannst du das Rankenlicht für mich bitte auusmachen? | Ausschalten | Ich habe nichts geschaltet. Soll das Gerät an oder aus? Bitte nenne den Gerätenamen und die Richtung zusammen in einem einzelnen Auftrag. |
| 604819 | S0779 | Hey Friday, Kannts du das Spiegellicht jetzt eischalten? | Einschalten | Ich habe nichts geschaltet. Soll das Gerät an oder aus? Bitte nenne den Gerätenamen und die Richtung zusammen in einem einzelnen Auftrag. |
| 604819 | S0780 | Friday, Könntest du das Spiegellicht für mich bitzte auusschalten? | Ausschalten | Ich habe nichts geschaltet. Soll das Gerät an oder aus? Bitte nenne den Gerätenamen und die Richtung zusammen in einem einzelnen Auftrag. |
| 604819 | S0789 | Kanst du das Kartenlicht nun bitte eischalten? | Einschalten | Ich habe nichts geschaltet. Soll das Gerät an oder aus? Bitte nenne den Gerätenamen und die Richtung zusammen in einem einzelnen Auftrag. |
| 604819 | S0799 | Hey Friday, Kannnst du das Kartenlicht mal eben eiinschalten? | Einschalten | Ich habe nichts geschaltet. Soll das Gerät an oder aus? Bitte nenne den Gerätenamen und die Richtung zusammen in einem einzelnen Auftrag. |
| 604819 | S0802 | Geh mal hin und mach das Rankenlicht bitte aus | Ausschalten | Ich habe nichts geschaltet. Soll das Gerät an oder aus? Bitte nenne den Gerätenamen und die Richtung zusammen in einem einzelnen Auftrag. |
| 604819 | S0949 | Friday, Könntest du das Kartenlicht bitzte amnachen? | Einschalten | Ich habe nichts geschaltet. Soll das Gerät an oder aus? Bitte nenne den Gerätenamen und die Richtung zusammen in einem einzelnen Auftrag. |
| 604819 | S1107 | Friday, Machste das Kartenlicht mal eben aus? | Ausschalten | Ich habe nichts geschaltet. Soll das Gerät an oder aus? Bitte nenne den Gerätenamen und die Richtung zusammen in einem einzelnen Auftrag. |
| 604819 | S1255 | Kannst du das Spiegellicht bitte mal auusmachen? | Ausschalten | Ich habe nichts geschaltet. Soll das Gerät an oder aus? Bitte nenne den Gerätenamen und die Richtung zusammen in einem einzelnen Auftrag. |
| 604819 | S1407 | Geh mal hin und mach das Spiegellicht für mich aus | Ausschalten | Ich habe nichts geschaltet. Soll das Gerät an oder aus? Bitte nenne den Gerätenamen und die Richtung zusammen in einem einzelnen Auftrag. |
| 604819 | S1497 | Hey Friday, Machste das Pultlicht jetzt aus? | Ausschalten | Ich habe nichts geschaltet. Soll das Gerät an oder aus? Bitte nenne den Gerätenamen und die Richtung zusammen in einem einzelnen Auftrag. |
| 729106 | S0047 | Hey Friday, Geh mal hin und mach das Pultlicht bitte jetzt aus | Ausschalten | Ich habe nichts geschaltet. Soll das Gerät an oder aus? Bitte nenne den Gerätenamen und die Richtung zusammen in einem einzelnen Auftrag. |
| 729106 | S0130 | Friday, Kannst du das Spiegellicht bitre auusmachen? | Ausschalten | Ich habe nichts geschaltet. Soll das Gerät an oder aus? Bitte nenne den Gerätenamen und die Richtung zusammen in einem einzelnen Auftrag. |
| 729106 | S0182 | Hey Friday, Geh mal hin und mach das Regallicht doch bitte aus | Ausschalten | Ich habe nichts geschaltet. Soll das Gerät an oder aus? Bitte nenne den Gerätenamen und die Richtung zusammen in einem einzelnen Auftrag. |
| 729106 | S0197 | Geh mal hin und mach das Regallicht bitte aus | Ausschalten | Ich habe nichts geschaltet. Soll das Gerät an oder aus? Bitte nenne den Gerätenamen und die Richtung zusammen in einem einzelnen Auftrag. |
| 729106 | S0280 | Kannst du das Brunnenlicht bitrte mal asumachen? | Ausschalten | Ich habe nichts geschaltet. Soll das Gerät an oder aus? Bitte nenne den Gerätenamen und die Richtung zusammen in einem einzelnen Auftrag. |
| 729106 | S0322 | Hey Friday, Geh mal hin und mach das Rankenlicht bitte aus | Ausschalten | Ich habe nichts geschaltet. Soll das Gerät an oder aus? Bitte nenne den Gerätenamen und die Richtung zusammen in einem einzelnen Auftrag. |
| 729106 | S0400 | Okay, Könnteat du das Treppenlicht für mich azsschalten? | Ausschalten | Ich habe nichts geschaltet. Soll das Gerät an oder aus? Bitte nenne den Gerätenamen und die Richtung zusammen in einem einzelnen Auftrag. |
| 729106 | S0492 | Machste das Rankenlicht doch mal aus? | Ausschalten | Ich habe nichts geschaltet. Soll das Gerät an oder aus? Bitte nenne den Gerätenamen und die Richtung zusammen in einem einzelnen Auftrag. |
| 729106 | S0647 | Friday, Geh mal hin und mach das Rankenlicht bitte aus | Ausschalten | Ich habe nichts geschaltet. Soll das Gerät an oder aus? Bitte nenne den Gerätenamen und die Richtung zusammen in einem einzelnen Auftrag. |
| 729106 | S0652 | Friday, Machste das Rankenlicht mal eben aus? | Ausschalten | Ich habe nichts geschaltet. Soll das Gerät an oder aus? Bitte nenne den Gerätenamen und die Richtung zusammen in einem einzelnen Auftrag. |
| 729106 | S0719 | Könntset du das Treppenlicht bitte amachen? | Einschalten | Ich habe nichts geschaltet. Soll das Gerät an oder aus? Bitte nenne den Gerätenamen und die Richtung zusammen in einem einzelnen Auftrag. |
| 729106 | S0922 | Friday, Geh mal hin und mach das Spiegellicht doch mal aus | Ausschalten | Ich habe nichts geschaltet. Soll das Gerät an oder aus? Bitte nenne den Gerätenamen und die Richtung zusammen in einem einzelnen Auftrag. |
| 729106 | S0927 | Hey Friday, Geh mal hin und mach das Spiegellicht doch mal aus | Ausschalten | Ich habe nichts geschaltet. Soll das Gerät an oder aus? Bitte nenne den Gerätenamen und die Richtung zusammen in einem einzelnen Auftrag. |
| 729106 | S0932 | Hey Friday, Geh mal hin und mach das Spiegellicht nun bitte aus | Ausschalten | Ich habe nichts geschaltet. Soll das Gerät an oder aus? Bitte nenne den Gerätenamen und die Richtung zusammen in einem einzelnen Auftrag. |
| 729106 | S0937 | Friday, Geh mal hin und mach das Spiegellicht bitte mal aus | Ausschalten | Ich habe nichts geschaltet. Soll das Gerät an oder aus? Bitte nenne den Gerätenamen und die Richtung zusammen in einem einzelnen Auftrag. |
| 729106 | S0977 | Geh mal hin und mach das Rankenlicht bitte mal aus | Ausschalten | Ich habe nichts geschaltet. Soll das Gerät an oder aus? Bitte nenne den Gerätenamen und die Richtung zusammen in einem einzelnen Auftrag. |
| 729106 | S1070 | Kanmst du das Brunnenlicht für mich asmachen? | Ausschalten | Ich habe nichts geschaltet. Soll das Gerät an oder aus? Bitte nenne den Gerätenamen und die Richtung zusammen in einem einzelnen Auftrag. |
| 729106 | S1134 | Okay, Kannst du das Rankenlicht für mich eiinschalten? | Einschalten | Ich habe nichts geschaltet. Soll das Gerät an oder aus? Bitte nenne den Gerätenamen und die Richtung zusammen in einem einzelnen Auftrag. |
| 729106 | S1322 | Friday, Geh mal hin und mach das Pultlicht bitte jetzt aus | Ausschalten | Ich habe nichts geschaltet. Soll das Gerät an oder aus? Bitte nenne den Gerätenamen und die Richtung zusammen in einem einzelnen Auftrag. |
| 729106 | S1327 | Friday, Machste das Pultlicht jetzt aus? | Ausschalten | Ich habe nichts geschaltet. Soll das Gerät an oder aus? Bitte nenne den Gerätenamen und die Richtung zusammen in einem einzelnen Auftrag. |
| 729106 | S1432 | Geh mal hin und mach das Kartenlicht für mich aus | Ausschalten | Ich habe nichts geschaltet. Soll das Gerät an oder aus? Bitte nenne den Gerätenamen und die Richtung zusammen in einem einzelnen Auftrag. |
| 729106 | S1447 | Hey Friday, Geh mal hin und mach das Rankenlicht für mich aus | Ausschalten | Ich habe nichts geschaltet. Soll das Gerät an oder aus? Bitte nenne den Gerätenamen und die Richtung zusammen in einem einzelnen Auftrag. |
