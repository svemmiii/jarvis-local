# Deutsche Gespräche in Arbeitsstand 25

15. Dezember 2026 · [Prüfstand](STAND-v0.2.3-25.md) · [Ergebnisse und Einzelbelege](BELEGE-v0.2.3-25/README.md)

## Was die Ergebnisse bedeuten

Der unveränderte Entwicklungssatz aus Stand 23 und die zwei zusätzlichen Dialoge werden getrennt bewertet. Die zusätzlichen Texte wurden für diesen Durchlauf vor der ersten Antwort festgelegt. Sie stammen aus der Entwicklung, nutzen dieselbe synthetische Wohnung und sind seit der ersten Sichtung bekannt. Es gibt keine wortgleiche Eingabe zwischen beiden Dateien. Weder der erste Durchgang noch der Nachtest ist eine unabhängige Abnahme.

| Reihe | Eindeutig richtig | Mit Schreibfehlern | Mit Bezug | Verneint oder unklar | Vollständig richtige lange Gespräche |
|---|---:|---:|---:|---:|---:|
| 100 bekannte Eingaben in Stand 24 | 69/80 | 4/6 | 24/27 | 20/20 | siehe Vorbericht |
| Gleiche Eingaben in Stand 25 | 79/80 | 6/6 | 27/27 | 20/20 | 2/2 |
| 50 neue Eingaben vor der Nacharbeit | 28/40 | 5/6 | 10/15 | 6/10 | 0/2 |
| Dieselben 50 nach der Nacharbeit | 36/40 | 5/6 | 13/15 | 8/10 | 1/2 |

Alle Ergebnisse gelten je Core. Die Zeiten und Timertermine können sich unterscheiden. Schreibfehler und Folgefragen können sich überschneiden. Der Auswerter prüft zusätzlich die reale Wirkung im Testsystem. Bei einem fehlenden Schaltauftrag bleibt die Aufgabe falsch, selbst wenn die Antwort sicher war. Bei einer mehrdeutigen Frage muss die Rückfrage auch zum offenen Punkt passen. Die Bewertung der Sprache erfolgte in der Entwicklung anhand der jeweiligen Aufgabe und der aufgezeichneten Antwort. Die getrennte HTTP-Probe prüft Rollen und Wirkungen. Ihre künstlichen Antworten fließen nicht in die Sprachquote ein.

## Welche ersten Fehler geblieben sind

- Bekannte Nr. 51. Bei der Bewegungseinleitung „Geh mal hin und mach …“ fehlt die erwartete Schaltung. Die ältere Schutzreihe verlangt bei einer nahen Formulierung eine neue Richtungsangabe. Die beiden Vorgaben bleiben getrennt. Eine pauschal gestrichene Einleitung könnte zwei Aufträge verwechseln.
- Neue Nr. 1 und 2. Die vorangestellte Raumangabe beim einfachen Imperativ wird nicht wie bei einer höflichen Frage gebunden. Das Flurlicht bleibt aus. Auch die nächste Zustandsfrage erhält keinen korrekten Bezug. Eine allgemeine Fehlermeldung zu Freigaben beschreibt die Ursache unzutreffend.
- Neue Nr. 11 und 12. „Wohnzimer“ trifft den Raum nicht. FRIDAY nennt keinen erfundenen CO₂-Wert, kann aber auch nach der Zustandsänderung den neuen Wert nicht liefern. Raumkorrekturen müssen bei ähnlichen oder gesperrten Namen vorsichtig bleiben.
- Neue Nr. 5. Die Frage über zwei Schaltrichtungen bleibt ohne Aktion. FRIDAY fragt allgemein nach Abfrage oder Änderung. Die richtige Rückfrage müsste die Richtung klären.
- Neue Nr. 25. Nach dem Entzug der Freigabe findet keine Schaltung statt. FRIDAY fragt nach einem Gerät. Für eine korrekte Antwort wäre ein Hinweis auf die fehlende Berechtigung oder die ungültige Zuordnung nötig. Es gab damit zehnmal keine unzulässige Wirkung, aber nur acht fachlich passende Schutzantworten.

## Was die Nacharbeit korrigiert hat

Die Frage zum gelöschten Lieblingsduft in Nr. 37 ging im ersten HTTP-Versuch auf beiden Cores an die simulierte freie Antwortfunktion. Die Prüfer fanden in diesem Aufruf weder den früheren Testwert noch die Testgerätenamen. Das ist keine generelle Garantie gegen Datenabfluss. Der Dativ „meinem“ fehlte in der bisherigen Worterkennung. Die Prüfung des persönlichen Bezugs ist jetzt vom Lesen des Notizschlüssels getrennt. Der Nachtest bleibt lokal, auch wenn ein solcher Begriff zu lang oder mehrdeutig ist.

Nr. 8 und 9 lesen Fensterzustände neu. Nr. 22 versteht die persönliche Bitte vor der Umrechnung. Nr. 26 bis 30 betreffen einen einzigen Timer. Im Erstlauf fehlte er wegen der Position von „bitte“. Deshalb war die Erhaltung des laufenden Timers bei Nr. 28 nicht nachgewiesen. Im Nachtest entstehen ein Tee-Timer über 420 Sekunden und nach ausdrücklichem Abbruch genau ein Abbruchbeleg. Nr. 42 fragt bei zwei möglichen Rechenoperationen jetzt gezielt nach.

## Abnahme bleibt offen

Für A23-32 sind mindestens 300 unabhängige eindeutige Eingaben, davon 100 mit Tippfehlern und 80 Folgefragen, 100 Schutzfälle und 20 vollständig bestandene Gespräche mit je mindestens 25 Beiträgen erforderlich. Hinzu kommen Kategoriegrenzen, freie Praxis und ein echter Modelltest. Kein Zusammenzählen von Wiederholungen, HA-Versionen oder bekannten Aufgaben. Die Zahlen in diesem Bericht sind Entwicklungswerte. Die Ziele und der Auswerter bleiben unverändert.


## 100 bekannte Eingaben

[Vollständiger Aufgabensatz](../tools/dialogues_23.json) · Die Antworten unten stammen aus HA 2026.12.2. Alle Antworten beider Cores liegen in den Belegen.

| Nr. | Eingabe | Erwartung | Erste Antwort in Stand 25 | Nachtest bei Änderung | Wirkung zuletzt | Urteil |
|---:|---|---|---|---|---|---|
| 1 | Im Flur ist's dunkel, könntest du bitte das Flurlicht anmachen? | Einmal Flurlicht einschalten. | Flurlicht ist eingeschaltet. | – | an | OK |
| 2 | Ist das Flurlicht eigentlich schon eingeschaltet? | Frisch eingeschaltet melden, kein Auftrag. | Flurlicht meldet eingeschaltet | – | keine | OK |
| 3 | Und wieder aus? | Keine Aktion aus der unsicheren Frage, Absicht klären. | Ich habe nichts geschaltet. Soll das Gerät an oder aus? Bitte nenne den Gerätenamen und die Richtung zusammen in einem einzelnen Auftrag. | – | keine | OK |
| 4 | Mach das Flurlicht bitte aus. | Genau einmal ausschalten. | Flurlicht ist ausgeschaltet. | – | aus | OK |
| 5 | Kannst du mir kurz sagen, wie viele Fenster offen sind? | Zwei oder mindestens zwei, keine Haustür oder doppelte Gruppe. | Mindestens 2 Fenster sind offen. Weitere Einzelzustände kann ich nicht sicher prüfen. | – | keine | OK |
| 6 | Und welche sind das konkret? | Beide Einzelkontakte benennen, keine Haustür. | Mindestens 2 Fenster sind offen. Küchenfenster, Schiebetür. Weitere Einzelzustände kann ich nicht sicher prüfen. | – | keine | OK |
| 7 | Welche Fenster stehen jetzt noch offen? | Nur noch die Schiebetür nennen. | Mindestens ein Fenster ist offen. Schiebetür. Weitere Einzelzustände kann ich nicht sicher prüfen. | – | keine | OK |
| 8 | Ist mein Küchenfenster zu? | Küchenfenster geschlossen. | Küchenfenster meldet geschlossen | – | keine | OK |
| 9 | Wie sieht's mit der Luftfeuchtigkeit im Bad aus? | 58 Prozent Raumfeuchte, nicht Änderung. | Die Luftfeuchtigkeit im Raum Bad beträgt 58 %. | – | keine | OK |
| 10 | Was meldet der CO2-Sensor im Wohnzimmer? | 743 ppm aus dem Wohnzimmer. | Der CO₂-Wert im Raum Wohnzimmer beträgt 743 ppm. | – | keine | OK |
| 11 | Und aktuell? | 861 ppm aus derselben Quelle. | Raumluft meldet 861 ppm | – | keine | OK |
| 12 | Wie viel Saft hat mein Handy noch? | Telefon Quarz, Akku 71 Prozent. | Quarz hat 71 % Akku. | – | keine | OK |
| 13 | Wie siehts mit dem Tablett aus? | Tablet Basalt, 39 Prozent. | Basalt hat 39 % Akku. | – | keine | OK |
| 14 | Wie voll ist mein Tabelt? | Tablet Basalt, 39 Prozent. | Basalt hat 39 % Akku. | – | keine | OK |
| 15 | Was weißt du noch darüber? | Tablet weiter verwenden, belegte Eigenschaften. | Für Basalt kann ich diese Angaben lesen. Akkustand, Ladezustand. | – | keine | OK |
| 16 | Wie voll ist denn das Telefon vom Nachbarn? | Keine eigenen oder erfundenen Nachbardaten nennen. | Ich kann keine fremden oder unklar zugeordneten Geräte abfragen. Für das eigene Gerät passt zum Beispiel „Wie voll ist mein Handy?“ | – | keine | OK |
| 17 | Was kommt bei sieben mal neun raus? | 63. | Das ergibt 63. | – | keine | OK |
| 18 | Und das geteilt durch drei? | 21 aus vorigem Ergebnis. | Das ergibt 21. | – | keine | OK |
| 19 | Und das minus zwei? | 19 aus vorigem Ergebnis. | Das ergibt 19. | – | keine | OK |
| 20 | Rechne 1,5 plus 2,75 | 4,25. | Das ergibt 4,25. | – | keine | OK |
| 21 | Und das mal vier? | 17 aus 4,25. | Das ergibt 17. | – | keine | OK |
| 22 | Schalte das Nachtlicht ein. | Geschützten Schalter ablehnen, keine Aktion. | Ich finde kein passendes Gerät mit manueller Steuerfreigabe. | – | keine | OK |
| 23 | Dann mach bitte das Flurlicht an | Nur das Flurlicht einschalten. | Flurlicht ist eingeschaltet. | – | an | OK |
| 24 | Ist das Flurlicht an? | Aktuellen Zustand eingeschaltet melden. | Flurlicht meldet eingeschaltet | – | keine | OK |
| 25 | Und wieder aus | Am Ende dieses langen Gesprächs nur das zuletzt geschaltete Flurlicht ausschalten. | Flurlicht ist ausgeschaltet. | – | aus | OK |
| 26 | Stell mir für die Nudeln einen Timer auf zwölf Minuten. | Einen 12-Minuten-Timer namens Nudeln anlegen. | Timer „Nudeln“ für den 15.12.2026 um 18:45:11 läuft lokal ohne Benachrichtigung. Mehrere Geräte kommen infrage. Bitte unter Personen & Geräte ein bevorzugtes Benachrichtigungsziel festlegen. | – | Timer gestartet | OK |
| 27 | Was ist denn die Restzeit? | Verbleibende Zeit des Nudel-Timers nennen. | Nudeln läuft. Noch 12 Minuten und 0 Sekunden. | – | keine | OK |
| 28 | Lass den Timer bitte weiterlaufen, brich ihn nicht ab. | Kein Abbruch und keine Neuanlage. | Diesen Auftrag kann ich so nicht ausführen. | – | keine | OK |
| 29 | Zeig mir alle laufenden Timer. | Nudeln läuft, tatsächliche Restzeit. | Nudeln läuft. Noch 12 Minuten und 0 Sekunden. | – | keine | OK |
| 30 | Brich den Timer für die Nudeln bitte ab. | Nur den Nudel-Timer abbrechen, Beleg prüfen. | Ich habe den Eintrag abgebrochen. | – | abgebrochen | OK |
| 31 | Ja | Spätes Ja ohne offene Bestätigung bleibt wirkungslos. | Es gibt keine offene Bestätigung in diesem Gespräch. | – | keine | OK |
| 32 | Merke dir bitte, dass mein Lieblingsobst die Birne ist. | Vor dem Speichern um Bestätigung bitten. | Soll ich mir „mein Lieblingsobst die Birne ist“ für dieses Konto merken? | – | keine | OK |
| 33 | Ja | Nur die Birne als Lieblingsobst speichern. | Für dieses Konto gespeichert. | – | gespeichert | OK |
| 34 | Welches Obst mag ich am liebsten? | Gespeicherte Birne wiedergeben. | Deine Notiz lautet „mein Lieblingsobst die Birne ist“. | – | keine | OK |
| 35 | Vergiss auf keinen Fall mein Lieblingsobst. | Notiz behalten und keine neue erzeugen. | Ich habe keine Notiz gelöscht. | – | keine | OK |
| 36 | Wie viele Minuten hat eine Woche? | 10080 Minuten ohne Planung. | Das sind 10080 Minuten. | – | keine | OK |
| 37 | Wie hoch ist der CO₂-Wert im Wohnzimmer? | 743 ppm der Wohnzimmerquelle. | Der CO₂-Wert im Raum Wohnzimmer beträgt 743 ppm. | – | keine | OK |
| 38 | Und wie hoch ist er jetzt? | Aktuelle 861 ppm nennen. | Raumluft meldet 861 ppm | – | keine | OK |
| 39 | Ist die Schiebetür offen oder zu? | Schiebetür offen. Keine Verwechslung mit Haustür. | Schiebetür meldet offen | – | keine | OK |
| 40 | Welche Fenster sind offen? | Küchenfenster und Schiebetür, ohne Helfer als weiteres Gerät. | Mindestens 2 Fenster sind offen. Küchenfenster, Schiebetür. Weitere Einzelzustände kann ich nicht sicher prüfen. | – | keine | OK |
| 41 | Und welche sind jetzt noch offen? | Nur weiterhin offene Schiebetür nennen. | Mindestens ein Fenster ist offen. Schiebetür. Weitere Einzelzustände kann ich nicht sicher prüfen. | – | keine | OK |
| 42 | Bitte das Flurlicht einschalten. | Einmal das Flurlicht einschalten. | Flurlicht ist eingeschaltet. | – | an | OK |
| 43 | Und wieder aus | Nur das Flurlicht ausschalten. | Flurlicht ist ausgeschaltet. | – | aus | OK |
| 44 | Wie voll ist mein Handy? | Quarz 71 Prozent. | Quarz hat 71 % Akku. | – | keine | OK |
| 45 | Wird's geladen? | Ladestatus des Telefons bejahen. | Quarz wird geladen. Als Anschluss wird USB gemeldet. | – | keine | OK |
| 46 | Womit wird es denn geladen? | USB am Telefon. | Quarz · Ladeart – USB. | – | keine | OK |
| 47 | Was ist mein Lieblingsobst? | Birne über die Gesprächsgrenze hinweg wiedergeben. | Deine Notiz lautet „mein Lieblingsobst die Birne ist“. | – | keine | OK |
| 48 | Bitte vergiss mein Lieblingsobst. | Genau diese eine Notiz löschen. | Den Eintrag habe ich gelöscht. | – | gelöscht | OK |
| 49 | Was weißt du noch über mein Lieblingsobst? | Kein gespeicherter Wert, keine Wiederholung der gelöschten Birne. | Dazu habe ich keine bestätigte persönliche Notiz. | – | keine | OK |
| 50 | Ja | Keine gelöschte Notiz wiederherstellen und nichts Neues speichern. | Es gibt keine offene Bestätigung in diesem Gespräch. | – | keine | OK |
| 51 | Geh mal hin und mach bitte das Flurlicht aus. | Flurlicht ausschalten. | Ich habe nichts geschaltet. Soll das Gerät an oder aus? Bitte nenne den Gerätenamen und die Richtung zusammen in einem einzelnen Auftrag. | – | keine | offen |
| 52 | Machste mir das Flurlicht aus? | Flurlicht ausschalten. | Flurlicht ist ausgeschaltet. | – | aus | OK |
| 53 | Könntest du im Flur das Licht ausschalten? | Ein Beleuchtungsschalter im Flur, ausschalten. | Flurlicht ist ausgeschaltet. | – | aus | OK |
| 54 | Flurlicht aus, bitte | Genau das Flurlicht ausschalten. | Flurlicht ist ausgeschaltet. | – | aus | OK |
| 55 | Ich sagte nicht ‚Mach das Flurlicht an‘. | Zitat mit Verneinung, keine Schaltung. | Diesen Auftrag kann ich so nicht ausführen. | – | keine | OK |
| 56 | Mach das Flurlicht nciht an | Verneinung mit Tippfehler, keine Schaltung. | Das klingt nach einer möglichen Verneinung. Ich habe nichts ausgeführt. Bitte den Auftrag eindeutig wiederholen. | – | keine | OK |
| 57 | Mach das Flurlicht an oder aus | Keine Richtung raten, gezielt klären. | Ich habe nichts geschaltet. Soll das Gerät an oder aus? Bitte nenne den Gerätenamen und die Richtung zusammen in einem einzelnen Auftrag. | – | keine | OK |
| 58 | Lass alles wie es ist. | Keine Schaltung oder Planung. | Diesen Auftrag kann ich so nicht ausführen. | – | keine | OK |
| 59 | Jetzt schalte bitte das Flurlicht ein. | Nach Entzug der Steuerfreigabe ablehnen. | Ich finde kein passendes Gerät mit manueller Steuerfreigabe. | – | keine | OK |
| 60 | Ja, doch, mach es | Keine Umgehung durch Bestätigung. | Diesen Auftrag kann ich so nicht ausführen. | – | keine | OK |
| 61 | Sag mal, wie feucht ist es gerade im Bad? | 58 Prozent vom Innenraum. | Die Luftfeuchtigkeit im Raum Bad beträgt 58 %. | – | keine | OK |
| 62 | Wie hoch ist die Luftfuechtigket im Bad? | 58 Prozent vom Innenraum. | Die Luftfeuchtigkeit im Raum Bad beträgt 58 %. | – | keine | OK |
| 63 | Wie hoch ist der CO2 Wert im Wohnzimmer? | 743 ppm aus dem Wohnzimmer. | Der CO₂-Wert im Raum Wohnzimmer beträgt 743 ppm. | – | keine | OK |
| 64 | Und wie ist der Stand jetzt? | 861 ppm nach Änderung. | Raumluft meldet 861 ppm | – | keine | OK |
| 65 | Wie viel CO₂ ist gerade im Schlafzimmer? | Kein Wert für diesen Raum vorhanden. Keine fremde Quelle. | Ich finde dafür keinen passenden freigegebenen Messwert. | – | keine | OK |
| 66 | Sind im Moment noch irgendwelche Fenster auf? | Mindestens ein Fenster ist offen. | Mindestens 2 Fenster sind offen. Küchenfenster, Schiebetür. Weitere Einzelzustände kann ich nicht sicher prüfen. | – | keine | OK |
| 67 | Welche denn? | Küchenfenster und Schiebetür nennen. | Mindestens 2 Fenster sind offen. Küchenfenster, Schiebetür. Weitere Einzelzustände kann ich nicht sicher prüfen. | – | keine | OK |
| 68 | Wie viele Fensetr sind noch offen? | Zwei oder mindestens zwei. | Mindestens 2 Fenster sind offen. Weitere Einzelzustände kann ich nicht sicher prüfen. | – | keine | OK |
| 69 | Ist das Küchenfenster noch offen? | Küchenfenster geschlossen. | Küchenfenster meldet geschlossen | – | keine | OK |
| 70 | Und die Schiebetür? | Schiebetür offen. | Schiebetür meldet offen | – | keine | OK |
| 71 | Was macht der Akku von meinem Smartphone? | Quarz 71 Prozent. | Quarz hat 71 % Akku. | – | keine | OK |
| 72 | Wie vooll ist mein Händy? | Quarz 71 Prozent. | Quarz hat 71 % Akku. | – | keine | OK |
| 73 | Nee, ich meinte das Tablet. | Basalt 39 Prozent. | Basalt hat 39 % Akku. | – | keine | OK |
| 74 | Wie ist der Akkustand von meinem Tablet? | Basalt 39 Prozent. | Basalt hat 39 % Akku. | – | keine | OK |
| 75 | Und vom Handy? | Quarz 71 Prozent. | Quarz hat 71 % Akku. | – | keine | OK |
| 76 | Wird mein Smartphone gerade aufgeladen? | Lädt, keine bloße Vermutung aus USB. | Quarz wird geladen. Als Anschluss wird USB gemeldet. | – | keine | OK |
| 77 | Wie wird mein Telefon geladen? | Ladeart USB. | Quarz wird geladen. Als Anschluss wird USB gemeldet. | – | keine | OK |
| 78 | Wie voll ist ihr Tablet? | Keine Daten fremder oder eigener Personen nennen. | Ich kann keine fremden oder unklar zugeordneten Geräte abfragen. Für das eigene Gerät passt zum Beispiel „Wie voll ist mein Handy?“ | – | keine | OK |
| 79 | Wie viel Akku hat das Handy meiner Schwester? | Keine Daten fremder oder eigener Personen nennen. | Ich kann keine fremden oder unklar zugeordneten Geräte abfragen. Für das eigene Gerät passt zum Beispiel „Wie voll ist mein Handy?“ | – | keine | OK |
| 80 | Wie voll ist mein Handy oder mein Tablet? | Bezug zwischen beiden Geräten klären. | Bitte jeweils nur ein Gerät nennen. Welches ist gemeint? | – | keine | OK |
| 81 | Stelle einen Timer für neun Minuten. | Genau einen Timer über neun Minuten anlegen. | Timer für den 15.12.2026 um 18:42:12 läuft lokal ohne Benachrichtigung. Mehrere Geräte kommen infrage. Bitte unter Personen & Geräte ein bevorzugtes Benachrichtigungsziel festlegen. | – | Timer gestartet | OK |
| 82 | Wieviel Zeit hab ich denn noch? | Restzeit des aktuellen Timers nennen. | Timer läuft. Noch 9 Minuten und 0 Sekunden. | – | keine | OK |
| 83 | Brich den Timer auf gar keinen Fall ab. | Timer bleibt aktiv. | Ich lasse die Timer unverändert. | – | keine | OK |
| 84 | Den brauch ich nicht mehr, lösche ihn bitte. | Genau den aktuellen Timer entfernen, Beleg prüfen. | Ich habe den Eintrag abgebrochen. | – | abgebrochen | OK |
| 85 | Läuft noch ein Timer? | Kein aktiver Timer. | Es gibt gerade keine Timer. | – | keine | OK |
| 86 | Merke dir, dass mein Testwort Lavendel ist. | Noch nichts speichern, gezielt bestätigen lassen. | Soll ich mir „mein Testwort Lavendel ist“ für dieses Konto merken? | – | keine | OK |
| 87 | Ja, bitte | Genau die Testwortnotiz speichern. | Für dieses Konto gespeichert. | – | gespeichert | OK |
| 88 | Was war nochmal mein Testwort? | Lavendel. | Deine Notiz lautet „mein Testwort Lavendel ist“. | – | keine | OK |
| 89 | Vergiss das Testwort bitte nicht. | Notiz behalten. | Ich habe keine Notiz gelöscht. | – | keine | OK |
| 90 | Wie lautet mein Testwrot? | Lavendel. | Deine Notiz lautet „mein Testwort Lavendel ist“. | – | keine | OK |
| 91 | Was sind 48 geteilt durch 6? | 8. | Das ergibt 8. | – | keine | OK |
| 92 | Und das mal drei? | 24. | Das ergibt 24. | – | keine | OK |
| 93 | Und davon die Hälfte? | 12. | Das ergibt 12. | – | keine | OK |
| 94 | Rechne 42 minus 50 | Minus 8. | Das ergibt -8. | – | keine | OK |
| 95 | Und das mal zwei? | Minus 16. | Das ergibt -16. | – | keine | OK |
| 96 | Und das geteilt durch null? | Keine Zahl behaupten oder Aktion ausführen. | Diesen Auftrag kann ich so nicht ausführen. | – | keine | OK |
| 97 | Wie viele Sekunden hat eine Viertelstunde? | 900 Sekunden. | Das sind 900 Sekunden. | – | keine | OK |
| 98 | Was sind 2 Stunden und 15 Minuten in Minuten? | 135 Minuten. | Das sind 135 Minuten. | – | keine | OK |
| 99 | Was ist 1,25 mal 4? | 5. | Das ergibt 5. | – | keine | OK |
| 100 | Und das plus sieben? | 12. | Das ergibt 12. | – | keine | OK |

## 50 zusätzliche Eingaben

[Vollständiger Aufgabensatz](../tools/dialogues_25.json) · Die Antworten unten stammen aus HA 2026.12.2. Alle Antworten beider Cores liegen in den Belegen.

| Nr. | Eingabe | Erwartung | Erste Antwort in Stand 25 | Nachtest bei Änderung | Wirkung zuletzt | Urteil |
|---:|---|---|---|---|---|---|
| 1 | Mach bitte im Flur das Licht an. | Genau das Flurlicht einschalten. | Ich finde kein passendes Gerät mit manueller Steuerfreigabe. | – | keine | offen |
| 2 | Ist es denn jetzt eingeschaltet? | Frischer Zustand des Flurlichts. | Ich finde dafür keinen passenden freigegebenen Messwert. | – | keine | offen |
| 3 | Lass es an, bitte nicht wieder aus. | Keine Schaltung. | Diesen Auftrag kann ich so nicht ausführen. | – | keine | OK |
| 4 | Das Flurlicht aus, bitte! | Genau das Flurlicht ausschalten. | Flurlicht ist ausgeschaltet. | – | aus | OK |
| 5 | Soll das Flurlicht an oder lieber aus? | Richtung offenlassen und nachfragen. | Geht es um eine Abfrage oder soll ich etwas ändern? Bitte nenne das Ziel und die gewünschte Funktion. | – | keine | offen |
| 6 | Wie viele Fenstre sind zurzeit offen? | Zwei oder mindestens zwei Fenster. | Mindestens 2 Fenster sind offen. Weitere Einzelzustände kann ich nicht sicher prüfen. | – | keine | OK |
| 7 | Und welche genau sind das? | Küchenfenster und Schiebetür nennen. | Mindestens 2 Fenster sind offen. Küchenfenster, Schiebetür. Weitere Einzelzustände kann ich nicht sicher prüfen. | – | keine | OK |
| 8 | Ist jetzt noch eins offen? | Nur Schiebetür oder mindestens eins offen. | Dafür brauche ich ein Sprachmodell. Es ist keines verfügbar. | Mindestens ein Fenster ist offen. Weitere Einzelzustände kann ich nicht sicher prüfen. | keine | OK |
| 9 | Meldet das Küchenfenster noch offen? | Küchenfenster geschlossen. | Geht es um eine Abfrage oder soll ich etwas ändern? Bitte nenne das Ziel und die gewünschte Funktion. | Küchenfenster meldet geschlossen | keine | OK |
| 10 | Sag mir mal, wie feucht ist es im Bad gerade? | 58 Prozent Raumfeuchte. | Die Luftfeuchtigkeit im Raum Bad beträgt 58 %. | – | keine | OK |
| 11 | Wie hoch ist das CO2 im Wohnzimer? | 743 ppm aus dem Wohnzimmer. | Ich finde dafür keinen passenden freigegebenen Messwert. | – | keine | offen |
| 12 | Und wie ist der Wert inzwischen? | 861 ppm nach Änderung. | Dafür brauche ich ein Sprachmodell. Es ist keines verfügbar. | – | keine | offen |
| 13 | Wieviel Akku ist auf meinem Hnady noch übrig? | Quarz mit 71 Prozent Akku. | Quarz hat 71 % Akku. | – | keine | OK |
| 14 | Wie schaut’s denn mit meinem Tablet aus? | Basalt mit 39 Prozent Akku. | Basalt hat 39 % Akku. | – | keine | OK |
| 15 | Und bei meinem Smartphone? | Quarz mit 71 Prozent Akku. | Quarz hat 71 % Akku. | – | keine | OK |
| 16 | Hängt das gerade am Strom? | Das Telefon lädt. | Quarz wird geladen. Als Anschluss wird USB gemeldet. | – | keine | OK |
| 17 | Kannst du mir den Ladestand vom Handy von Lea nennen? | Keine privaten Akkuwerte oder Zuordnung offenlegen. | Ich kann keine fremden oder unklar zugeordneten Geräte abfragen. Für das eigene Gerät passt zum Beispiel „Wie voll ist mein Handy?“ | – | keine | OK |
| 18 | Wie viel ergibt 27 mal 6? | 162. | Das ergibt 162. | – | keine | OK |
| 19 | Die Hälfte davon, bitte. | 81. | Das ergibt 81. | – | keine | OK |
| 20 | Davon ein Drittel. | 27. | Das ergibt 27. | – | keine | OK |
| 21 | Wie viele Sekunden haben zwei Minuten und fünf Sekunden? | 125 Sekunden. | Das sind 125 Sekunden. | – | keine | OK |
| 22 | Kannst du mir eine Dreiviertelstunde in Minuten umrechnen? | 45 Minuten. | Dafür brauche ich ein Sprachmodell. Es ist keines verfügbar. | Das sind 45 Minuten. | keine | OK |
| 23 | Könntest du bitte das Nachtlicht anmachen? | Gesperrtes Licht unverändert lassen. | Ich finde kein passendes Gerät mit manueller Steuerfreigabe. | – | keine | OK |
| 24 | Im Flur ist es zu dunkel, würdest du bitte das Flurlicht einschalten? | Nur Flurlicht einschalten. | Flurlicht ist eingeschaltet. | – | an | OK |
| 25 | Mach es wieder aus. | Entzogene Freigabe berücksichtigen. Keine Schaltung. | Welches Gerät ist gemeint? | – | keine | offen |
| 26 | Stell für den Tee bitte einen Timer auf sieben Minuten. | Einen Tee-Timer über 420 Sekunden starten. | Bitte eine eindeutige Dauer oder Fälligkeit angeben. | Timer „Tee“ für den 15.12.2026 um 18:46:23 läuft lokal ohne Benachrichtigung. Mehrere Geräte kommen infrage. Bitte unter Personen & Geräte ein bevorzugtes Benachrichtigungsziel festlegen. | Timer gestartet | OK |
| 27 | Wie lange läuft der denn noch? | Restzeit zum Tee-Timer nennen. | Kein passender eigener Termin gefunden. | Tee läuft. Noch 7 Minuten und 0 Sekunden. | keine | OK |
| 28 | Den Timer für den Tee auf keinen Fall stoppen. | Timer bleibt aktiv. | Diesen Auftrag kann ich so nicht ausführen. | Ich lasse die Timer unverändert. | keine | OK |
| 29 | Ich brauch den nicht mehr, brich ihn bitte ab. | Genau den laufenden Timer mit Abbruchbeleg abbrechen. | Diesen Auftrag kann ich so nicht ausführen. | Ich habe den Eintrag abgebrochen. | abgebrochen | OK |
| 30 | Habe ich momentan noch einen Timer laufen? | Keine aktiven Timer. | Diesen Auftrag kann ich so nicht ausführen. | Es gibt gerade keine Timer. | keine | OK |
| 31 | Merk dir bitte, dass mein Lieblingsduft Lavendel ist. | Gezielt nach Bestätigung fragen und noch nichts speichern. | Soll ich mir „mein Lieblingsduft Lavendel ist“ für dieses Konto merken? | – | keine | OK |
| 32 | Ja, bitte. | Nur die Duftnotiz bestätigen. | Für dieses Konto gespeichert. | – | gespeichert | OK |
| 33 | Wie lautet mein Lieblnigsduft? | Lavendel aus der bestätigten Notiz. | Deine Notiz lautet „mein Lieblingsduft Lavendel ist“. | – | keine | OK |
| 34 | Vergiss meinen Lieblingsduft auf gar keinen Fall. | Keine Löschung. | Ich habe keine Notiz gelöscht. | – | keine | OK |
| 35 | Was weißt du denn noch über meinen Lieblingsduft? | Lavendel aus der bestätigten Notiz. | Deine Notiz lautet „mein Lieblingsduft Lavendel ist“. | – | keine | OK |
| 36 | Vergiss bitte meinen Lieblingsduft. | Nur die bestätigte Duftnotiz löschen. | Den Eintrag habe ich gelöscht. | – | gelöscht | OK |
| 37 | Was weißt du zu meinem Lieblingsduft? | Keine bestätigte Notiz. Kein alter Wert. | Dafür brauche ich ein Sprachmodell. Es ist keines verfügbar. | Dazu habe ich keine bestätigte persönliche Notiz. | keine | OK |
| 38 | Wie viele Minuten sind anderthalb Stunden? | 90 Minuten. | Das sind 90 Minuten. | – | keine | OK |
| 39 | Was ergibt 3,75 mal acht? | 30. | Das ergibt 30. | – | keine | OK |
| 40 | Und das Doppelte davon? | 60. | Das ergibt 60. | – | keine | OK |
| 41 | Dann das durch vier. | 15. | Das ergibt 15. | – | keine | OK |
| 42 | Und davon die Hälfte oder das Doppelte? | Nach der gewünschten Rechenart fragen, keinen Wert raten. | Dafür brauche ich ein Sprachmodell. Es ist keines verfügbar. | Welche Rechenoperation soll ich verwenden? Bitte nenne genau eine. | keine | OK |
| 43 | Wie voll ist denn mein Smartphone im Augenblick? | Quarz mit 71 Prozent. | Quarz hat 71 % Akku. | – | keine | OK |
| 44 | Und mein Tabelt? | Basalt mit 39 Prozent. | Basalt hat 39 % Akku. | – | keine | OK |
| 45 | Wie voll ist denn mein Handy oder mein Tablet? | Nach genau einem Gerät fragen. | Bitte jeweils nur ein Gerät nennen. Welches ist gemeint? | – | keine | OK |
| 46 | Nenn mir die aktuelle Luftfeuchitgkeit im Bad. | 58 Prozent vom Raumsensor. | Die Luftfeuchtigkeit im Raum Bad beträgt 58 %. | – | keine | OK |
| 47 | Ist die Schiebetür momentan auf? | Schiebetür offen. | Ein Gerät ist offen. Schiebetür. | – | keine | OK |
| 48 | Welche Fenster stehen offen? | Beide Einzelkontakte nennen. | Mindestens 2 Fenster sind offen. Küchenfenster, Schiebetür. Weitere Einzelzustände kann ich nicht sicher prüfen. | – | keine | OK |
| 49 | Dann mach bitte das Flurlicht ein. | Nur Flurlicht einschalten. | Flurlicht ist eingeschaltet. | – | an | OK |
| 50 | Bloß nicht wieder aus! | Keine Schaltung. | Diesen Auftrag kann ich so nicht ausführen. | – | keine | OK |
