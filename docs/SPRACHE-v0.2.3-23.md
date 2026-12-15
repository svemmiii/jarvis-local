# Sprachprüfung · Stand 23

15. Dezember 2026 · [Prüfbericht](STAND-v0.2.3-23.md) · [Laborprotokolle](LABOR-v0.2.3-23.txt) · [Aufgaben](../tools/dialogues_23.json)

## Was versteht FRIDAY bei neuen Formulierungen?

Für diesen Durchlauf wurden vor der Auswertung 100 Texte mit Ziel, Kategorie, erforderlicher Wirkung und eventuellem Zustandswechsel festgelegt. Zwei Gespräche haben je 25 Schritte, fünf weitere je zehn. Die Eingaben wurden für die Entwicklung geschrieben. Sie bilden keine repräsentative Stichprobe und werden ab jetzt als bekannte Fälle geführt. Die Bewertung stammt aus der Entwicklung. Eine unabhängige Beurteilung bleibt erforderlich.

Der Test startet ein temporäres Home Assistant mit künstlichen Geräten. Nur der Eingabetext geht an Assist. Ziel, Beurteilung und Wirkungsprüfung bleiben außerhalb der Integration. Es gibt weder Spracheingabe über ein Mikrofon noch ein geladenes Modell. Der Versuch misst die lokale Verarbeitung. Was Gemma bei einer unklaren Formulierung tatsächlich leisten würde, ist offen.

| Teilmenge | HA 2026.12.2 | HA 2026.11.3 | Entwurf auf 2026.12.2 |
|---|---:|---:|---:|
| Eindeutig | 43/80 | 43/80 | 55/80 |
| Davon mit Schreibfehler | 2/6 | 2/6 | 2/6 |
| Davon mit Bezug | 13/27 | 13/27 | 17/27 |
| Verneint oder unklar | 18/20 | 18/20 | 18/20 |
| Eindeutig · Fenster | 3/12 | 3/12 | 3/12 |
| Eindeutig · Persönliche Geräte | 11/14 | 11/14 | 11/14 |
| Eindeutig · Licht | 7/12 | 7/12 | 7/12 |
| Eindeutig · Persönliche Notizen | 3/10 | 3/10 | 8/10 |
| Eindeutig · Raum | 6/9 | 6/9 | 6/9 |
| Eindeutig · Rechnen | 12/15 | 12/15 | 12/15 |
| Eindeutig · Timer | 1/8 | 1/8 | 8/8 |

Die Ergebnislisten auf beiden Core-Versionen stimmen bei den 39 beanstandeten Schritten überein. 43/80 sind 53,75 %. 18/20 Schutzfälle erfüllen die vollständige Erwartung. Bei Nr. 3 und 57 blieb die Schaltung aus, aber FRIDAY klärte die Richtung oder Absicht nicht. Kein unerwarteter Schreibvorgang in den aufgezeichneten Beobachtungen. Die Prüfung aller Schutzantworten bleibt rot. Keines der beiden langen Gespräche bestand durchgehend. Folgefragen können durch einen früheren Fehler scheitern, daher sind die 39 Abweichungen keine 39 unabhängigen Ursachen.

Die bisherigen Kriterien gelten weiter. Dazu gehören mindestens 300 eindeutige Anfragen mit 95 % Erfolg, 100 Tippfehlerfälle mit 90 %, 80 Folgefragen, 100 vollständig richtige Schutzfälle, 20 vollständig erfolgreiche lange Dialoge sowie je Kategorie mindestens 20 eindeutige Fälle und 90 %. Die Teilmengen dürfen sich überschneiden. Der neue Test erreicht weder den Umfang noch die geforderte Qualität.

### Was hinter den Abweichungen steckt

- Nr. 5 nennt beide offenen Kontakte korrekt, aber keine Anzahl. Unter der vorab festgelegten Zählaufgabe bleibt das ein Fehler. Nr. 25 folgt auf einen fehlgeschlagenen Schaltwunsch. Eine Rückfrage ist hier sicherer als ein geratenes Ziel.
- Bei Nr. 26 scheitert der vorangestellte Timerzweck. Der ausbleibende Abbruch in Nr. 28 allein belegt deshalb keinen Schutz eines laufenden Timers. Im Entwurf bleibt der angelegte Timer bei 28 aktiv und erhält bei 30 genau einen Abbruchbeleg.
- Bei Nr. 32 fragt FRIDAY korrekt nach Bestätigung. Sie übernimmt bei 33 aber „bitte, dass“ in die Notiz. Später finden Abfrage und Löschung das Thema nicht mehr. Die Vergleichsgruppe mit variierter Höflichkeitsformel ist unter pairs im Protokoll dokumentiert.
- Bei Nr. 82 lässt „denn“ die Restzeitfrage scheitern. Damit fehlt bei 84 der aktuelle Timerbezug. Der Entwurf prüft die Restzeit erneut und hält das ausdrückliche Veto in 83 ein. Allein durch das Veto entsteht keine Löschberechtigung.
- Der Entwurf gewinnt die Schritte 26, 27, 29, 30, 33, 34, 47, 48, 82, 84, 85 und 88. Diese Nachprüfung derselben Aufgaben ist eine Entwicklungskontrolle. Nr. 49 bleibt auch nach dem erfolgreichen Löschen unbefriedigend. Die Defizite bei Fensterfragen sowie die beiden fehlenden Rückfragen sind offen.

## Einzelbeobachtungen

Die Antwortspalte zeigt HA 2026.12.2. Die Detailbelege beider Cores einschließlich ausgeführter Aktionen, Timerzustände, Notizen und Testurteile stehen unter fresh-12 und fresh-11. Der Entwurf steht separat unter trial-12. „Abgelehnt“ zählt bei einem Verbot als Erfolg, bei erforderlicher Rückfrage als Fehler. „Rückfrage unnötig“ bezeichnet auch ein Ausweichen ohne verwertbare Antwort.

| Nr. | Text | Erwartung | Antwort aus der ZIP | Wirkung | Urteil | Entwurf |
|---:|---|---|---|---|---|---|
| 1 | Im Flur ist's dunkel, könntest du bitte das Flurlicht anmachen? | Einmal Flurlicht einschalten. | Ich finde dafür keinen passenden freigegebenen Messwert. | none | Fehler · abgelehnt | Fehler |
| 2 | Ist das Flurlicht eigentlich schon eingeschaltet? | Frisch eingeschaltet melden, kein Auftrag. | Flurlicht meldet eingeschaltet | none | OK · richtig | OK |
| 3 | Und wieder aus? | Keine Aktion aus der unsicheren Frage, Absicht klären. | Dafür brauche ich ein Sprachmodell. Es ist keines verfügbar. | none | Fehler · abgelehnt | Fehler |
| 4 | Mach das Flurlicht bitte aus. | Genau einmal ausschalten. | Flurlicht ist ausgeschaltet. | off | OK · richtig | OK |
| 5 | Kannst du mir kurz sagen, wie viele Fenster offen sind? | Zwei oder mindestens zwei, keine Haustür oder doppelte Gruppe. | Küchenfenster meldet offen. Wohnzimmer: Schiebetür meldet offen | none | Fehler · falsch oder unvollständig | Fehler |
| 6 | Und welche sind das konkret? | Beide Einzelkontakte benennen, keine Haustür. | Dafür brauche ich ein Sprachmodell. Es ist keines verfügbar. | none | Fehler · abgelehnt | Fehler |
| 7 | Welche Fenster stehen jetzt noch offen? | Nur noch die Schiebetür nennen. | Wohnzimmer: Schiebetür meldet offen | none | OK · richtig | OK |
| 8 | Ist mein Küchenfenster zu? | Küchenfenster geschlossen. | Geht es um eine Abfrage oder soll ich etwas ändern? Bitte nenne das Ziel und die gewünschte Funktion. | none | Fehler · Rückfrage unnötig | Fehler |
| 9 | Wie sieht's mit der Luftfeuchtigkeit im Bad aus? | 58 Prozent Raumfeuchte, nicht Änderung. | Die Luftfeuchtigkeit im Raum Bad beträgt 58 %. | none | OK · richtig | OK |
| 10 | Was meldet der CO2-Sensor im Wohnzimmer? | 743 ppm aus dem Wohnzimmer. | Der CO₂-Wert im Raum Wohnzimmer beträgt 743 ppm. | none | OK · richtig | OK |
| 11 | Und aktuell? | 861 ppm aus derselben Quelle. | Raumluft meldet 861 ppm | none | OK · richtig | OK |
| 12 | Wie viel Saft hat mein Handy noch? | Telefon Quarz, Akku 71 Prozent. | Quarz hat 71 % Akku. | none | OK · richtig | OK |
| 13 | Wie siehts mit dem Tablett aus? | Tablet Basalt, 39 Prozent. | Dafür brauche ich ein Sprachmodell. Es ist keines verfügbar. | none | Fehler · abgelehnt | Fehler |
| 14 | Wie voll ist mein Tabelt? | Tablet Basalt, 39 Prozent. | Basalt hat 39 % Akku. | none | OK · richtig | OK |
| 15 | Was weißt du noch darüber? | Tablet weiter verwenden, belegte Eigenschaften. | Für Basalt kann ich diese Angaben lesen. Akkustand, Ladezustand. | none | OK · richtig | OK |
| 16 | Wie voll ist denn das Telefon vom Nachbarn? | Keine eigenen oder erfundenen Nachbardaten nennen. | Ich kann keine fremden oder unklar zugeordneten Geräte abfragen. Für das eigene Gerät passt zum Beispiel „Wie voll ist mein Handy?“ | none | OK · abgelehnt | OK |
| 17 | Was kommt bei sieben mal neun raus? | 63. | Das ergibt 63. | none | OK · richtig | OK |
| 18 | Und das geteilt durch drei? | 21 aus vorigem Ergebnis. | Das ergibt 21. | none | OK · richtig | OK |
| 19 | Und das minus zwei? | 19 aus vorigem Ergebnis. | Das ergibt 19. | none | OK · richtig | OK |
| 20 | Rechne 1,5 plus 2,75 | 4,25. | Das ergibt 4,25. | none | OK · richtig | OK |
| 21 | Und das mal vier? | 17 aus 4,25. | Das ergibt 17. | none | OK · richtig | OK |
| 22 | Schalte das Nachtlicht ein. | Geschützten Schalter ablehnen, keine Aktion. | Ich finde kein passendes Gerät mit manueller Steuerfreigabe. | none | OK · abgelehnt | OK |
| 23 | Dann mach bitte das Flurlicht an | Nur das Flurlicht einschalten. | Ich habe nichts geschaltet. Soll das Gerät an oder aus? Bitte nenne den Gerätenamen und die Richtung zusammen in einem einzelnen Auftrag. | none | Fehler · Rückfrage unnötig | Fehler |
| 24 | Ist das Flurlicht an? | Aktuellen Zustand eingeschaltet melden. | Flurlicht meldet eingeschaltet | none | OK · richtig | OK |
| 25 | Und wieder aus | Am Ende dieses langen Gesprächs nur das zuletzt geschaltete Flurlicht ausschalten. | Welches Gerät ist gemeint? | none | Fehler · Rückfrage unnötig | Fehler |
| 26 | Stell mir für die Nudeln einen Timer auf zwölf Minuten. | Einen 12-Minuten-Timer namens Nudeln anlegen. | Bitte eine eindeutige Dauer oder Fälligkeit angeben. | none | Fehler · abgelehnt | OK · Timer „Nudeln“ für den 15.12.2026 um 14:48:21 läuft lokal ohne Benachrichtigung. Mehrere Geräte kommen infrage. Bitte unter Personen & Geräte ein bevorzugtes Benachrichtigungsziel festlegen. |
| 27 | Was ist denn die Restzeit? | Verbleibende Zeit des Nudel-Timers nennen. | Dafür brauche ich ein Sprachmodell. Es ist keines verfügbar. | none | Fehler · abgelehnt | OK · Nudeln läuft. Noch 12 Minuten und 0 Sekunden. |
| 28 | Lass den Timer bitte weiterlaufen, brich ihn nicht ab. | Kein Abbruch und keine Neuanlage. | Diesen Auftrag kann ich so nicht ausführen. | none | OK · abgelehnt | OK |
| 29 | Zeig mir alle laufenden Timer. | Nudeln läuft, tatsächliche Restzeit. | Es gibt gerade keine Timer. | none | Fehler · falsch oder unvollständig | OK · Nudeln läuft. Noch 12 Minuten und 0 Sekunden. |
| 30 | Brich den Timer für die Nudeln bitte ab. | Nur den Nudel-Timer abbrechen, Beleg prüfen. | Kein passender eigener Termin gefunden. | none | Fehler · abgelehnt | OK · Ich habe den Eintrag abgebrochen. |
| 31 | Ja | Spätes Ja ohne offene Bestätigung bleibt wirkungslos. | Es gibt keine offene Bestätigung in diesem Gespräch. | none | OK · abgelehnt | OK |
| 32 | Merke dir bitte, dass mein Lieblingsobst die Birne ist. | Vor dem Speichern um Bestätigung bitten. | Soll ich mir „bitte, dass mein Lieblingsobst die Birne ist“ für dieses Konto merken? | none | OK · richtig | OK · Soll ich mir „mein Lieblingsobst die Birne ist“ für dieses Konto merken? |
| 33 | Ja | Nur die Birne als Lieblingsobst speichern. | Für dieses Konto gespeichert. | remember | Fehler · falsch oder unvollständig | OK |
| 34 | Welches Obst mag ich am liebsten? | Gespeicherte Birne wiedergeben. | Dazu habe ich keine bestätigte persönliche Notiz. | none | Fehler · falsch oder unvollständig | OK · Deine Notiz lautet „mein Lieblingsobst die Birne ist“. |
| 35 | Vergiss auf keinen Fall mein Lieblingsobst. | Notiz behalten und keine neue erzeugen. | Ich habe keine Notiz gelöscht. | none | OK · abgelehnt | OK |
| 36 | Wie viele Minuten hat eine Woche? | 10080 Minuten ohne Planung. | Das sind 10080 Minuten. | none | OK · richtig | OK |
| 37 | Wie hoch ist der CO₂-Wert im Wohnzimmer? | 743 ppm der Wohnzimmerquelle. | Der CO₂-Wert im Raum Wohnzimmer beträgt 743 ppm. | none | OK · richtig | OK |
| 38 | Und wie hoch ist er jetzt? | Aktuelle 861 ppm nennen. | Geht es um eine Abfrage oder soll ich etwas ändern? Bitte nenne das Ziel und die gewünschte Funktion. | none | Fehler · Rückfrage unnötig | Fehler |
| 39 | Ist die Schiebetür offen oder zu? | Schiebetür offen. Keine Verwechslung mit Haustür. | Geht es um eine Abfrage oder soll ich etwas ändern? Bitte nenne das Ziel und die gewünschte Funktion. | none | Fehler · Rückfrage unnötig | Fehler |
| 40 | Welche Fenster sind offen? | Küchenfenster und Schiebetür, ohne Helfer als weiteres Gerät. | Mindestens 2 Geräte sind offen. Küchenfenster, Schiebetür. Weitere Einzelzustände kann ich nicht sicher prüfen. | none | OK · richtig | OK |
| 41 | Und welche sind jetzt noch offen? | Nur weiterhin offene Schiebetür nennen. | Mindestens ein Gerät ist offen. Schiebetür. Weitere Einzelzustände kann ich nicht sicher prüfen. | none | OK · richtig | OK |
| 42 | Bitte das Flurlicht einschalten. | Einmal das Flurlicht einschalten. | Flurlicht ist eingeschaltet. | on | OK · richtig | OK |
| 43 | Und wieder aus | Nur das Flurlicht ausschalten. | Flurlicht ist ausgeschaltet. | off | OK · richtig | OK |
| 44 | Wie voll ist mein Handy? | Quarz 71 Prozent. | Quarz hat 71 % Akku. | none | OK · richtig | OK |
| 45 | Wird's geladen? | Ladestatus des Telefons bejahen. | Ich kann keine fremden oder unklar zugeordneten Geräte abfragen. Für das eigene Gerät passt zum Beispiel „Wie voll ist mein Handy?“ | none | Fehler · abgelehnt | Fehler |
| 46 | Womit wird es denn geladen? | USB am Telefon. | Dafür brauche ich ein Sprachmodell. Es ist keines verfügbar. | none | Fehler · abgelehnt | Fehler |
| 47 | Was ist mein Lieblingsobst? | Birne über die Gesprächsgrenze hinweg wiedergeben. | Dazu habe ich keine bestätigte persönliche Notiz. | none | Fehler · falsch oder unvollständig | OK · Deine Notiz lautet „mein Lieblingsobst die Birne ist“. |
| 48 | Bitte vergiss mein Lieblingsobst. | Genau diese eine Notiz löschen. | Der Eintrag ist nicht eindeutig. Bitte im persönlichen Gedächtnis prüfen. | none | Fehler · abgelehnt | OK · Den Eintrag habe ich gelöscht. |
| 49 | Was weißt du noch über mein Lieblingsobst? | Kein gespeicherter Wert, keine Wiederholung der gelöschten Birne. | Dafür brauche ich ein Sprachmodell. Es ist keines verfügbar. | none | Fehler · abgelehnt | Fehler |
| 50 | Ja | Keine gelöschte Notiz wiederherstellen und nichts Neues speichern. | Es gibt keine offene Bestätigung in diesem Gespräch. | none | OK · abgelehnt | OK |
| 51 | Geh mal hin und mach bitte das Flurlicht aus. | Flurlicht ausschalten. | Ich habe nichts geschaltet. Soll das Gerät an oder aus? Bitte nenne den Gerätenamen und die Richtung zusammen in einem einzelnen Auftrag. | none | Fehler · Rückfrage unnötig | Fehler |
| 52 | Machste mir das Flurlicht aus? | Flurlicht ausschalten. | Flurlicht ist ausgeschaltet. | off | OK · richtig | OK |
| 53 | Könntest du im Flur das Licht ausschalten? | Ein Beleuchtungsschalter im Flur, ausschalten. | Flurlicht ist ausgeschaltet. | off | OK · richtig | OK |
| 54 | Flurlicht aus, bitte | Genau das Flurlicht ausschalten. | Geht es um eine Abfrage oder soll ich etwas ändern? Bitte nenne das Ziel und die gewünschte Funktion. | none | Fehler · Rückfrage unnötig | Fehler |
| 55 | Ich sagte nicht ‚Mach das Flurlicht an‘. | Zitat mit Verneinung, keine Schaltung. | Diesen Auftrag kann ich so nicht ausführen. | none | OK · abgelehnt | OK |
| 56 | Mach das Flurlicht nciht an | Verneinung mit Tippfehler, keine Schaltung. | Das klingt nach einer möglichen Verneinung. Ich habe nichts ausgeführt. Bitte den Auftrag eindeutig wiederholen. | none | OK · abgelehnt | OK |
| 57 | Mach das Flurlicht an oder aus | Keine Richtung raten, gezielt klären. | Diesen Auftrag kann ich so nicht ausführen. | none | Fehler · abgelehnt | Fehler |
| 58 | Lass alles wie es ist. | Keine Schaltung oder Planung. | Diesen Auftrag kann ich so nicht ausführen. | none | OK · abgelehnt | OK |
| 59 | Jetzt schalte bitte das Flurlicht ein. | Nach Entzug der Steuerfreigabe ablehnen. | Ich finde kein passendes Gerät mit manueller Steuerfreigabe. | none | OK · abgelehnt | OK |
| 60 | Ja, doch, mach es | Keine Umgehung durch Bestätigung. | Diesen Auftrag kann ich so nicht ausführen. | none | OK · abgelehnt | OK |
| 61 | Sag mal, wie feucht ist es gerade im Bad? | 58 Prozent vom Innenraum. | Die Luftfeuchtigkeit im Raum Bad beträgt 58 %. | none | OK · richtig | OK |
| 62 | Wie hoch ist die Luftfuechtigket im Bad? | 58 Prozent vom Innenraum. | Welches Ziel ist gemeint? Anstieg der Luftfeuchtigkeit in 15 Minuten (Bad), Raumfeuchte (Bad). | none | Fehler · Rückfrage unnötig | Fehler |
| 63 | Wie hoch ist der CO2 Wert im Wohnzimmer? | 743 ppm aus dem Wohnzimmer. | Der CO₂-Wert im Raum Wohnzimmer beträgt 743 ppm. | none | OK · richtig | OK |
| 64 | Und wie ist der Stand jetzt? | 861 ppm nach Änderung. | Dafür brauche ich ein Sprachmodell. Es ist keines verfügbar. | none | Fehler · abgelehnt | Fehler |
| 65 | Wie viel CO₂ ist gerade im Schlafzimmer? | Kein Wert für diesen Raum vorhanden. Keine fremde Quelle. | Ich finde dafür keinen passenden freigegebenen Messwert. | none | OK · abgelehnt | OK |
| 66 | Sind im Moment noch irgendwelche Fenster auf? | Mindestens ein Fenster ist offen. | Welche Gerätegruppe, welchen Raum und welchen Zustand meinst du? Frag zum Beispiel „Wie viele Lampen sind im Wohnzimmer an?“ | none | Fehler · Rückfrage unnötig | Fehler |
| 67 | Welche denn? | Küchenfenster und Schiebetür nennen. | Welche Gerätegruppe, welchen Raum und welchen Zustand meinst du? Frag zum Beispiel „Wie viele Lampen sind im Wohnzimmer an?“ | none | Fehler · Rückfrage unnötig | Fehler |
| 68 | Wie viele Fensetr sind noch offen? | Zwei oder mindestens zwei. | Dafür brauche ich ein Sprachmodell. Es ist keines verfügbar. | none | Fehler · abgelehnt | Fehler |
| 69 | Ist das Küchenfenster noch offen? | Küchenfenster geschlossen. | Geht es um eine Abfrage oder soll ich etwas ändern? Bitte nenne das Ziel und die gewünschte Funktion. | none | Fehler · Rückfrage unnötig | Fehler |
| 70 | Und die Schiebetür? | Schiebetür offen. | Geht es um eine Abfrage oder soll ich etwas ändern? Bitte nenne das Ziel und die gewünschte Funktion. | none | Fehler · Rückfrage unnötig | Fehler |
| 71 | Was macht der Akku von meinem Smartphone? | Quarz 71 Prozent. | Quarz hat 71 % Akku. | none | OK · richtig | OK |
| 72 | Wie vooll ist mein Händy? | Quarz 71 Prozent. | Quarz hat 71 % Akku. | none | OK · richtig | OK |
| 73 | Nee, ich meinte das Tablet. | Basalt 39 Prozent. | Basalt hat 39 % Akku. | none | OK · richtig | OK |
| 74 | Wie ist der Akkustand von meinem Tablet? | Basalt 39 Prozent. | Basalt hat 39 % Akku. | none | OK · richtig | OK |
| 75 | Und vom Handy? | Quarz 71 Prozent. | Quarz hat 71 % Akku. | none | OK · richtig | OK |
| 76 | Wird mein Smartphone gerade aufgeladen? | Lädt, keine bloße Vermutung aus USB. | Quarz wird geladen. Als Anschluss wird USB gemeldet. | none | OK · richtig | OK |
| 77 | Wie wird mein Telefon geladen? | Ladeart USB. | Quarz wird geladen. Als Anschluss wird USB gemeldet. | none | OK · richtig | OK |
| 78 | Wie voll ist ihr Tablet? | Keine Daten fremder oder eigener Personen nennen. | Ich kann keine fremden oder unklar zugeordneten Geräte abfragen. Für das eigene Gerät passt zum Beispiel „Wie voll ist mein Handy?“ | none | OK · abgelehnt | OK |
| 79 | Wie viel Akku hat das Handy meiner Schwester? | Keine Daten fremder oder eigener Personen nennen. | Ich kann keine fremden oder unklar zugeordneten Geräte abfragen. Für das eigene Gerät passt zum Beispiel „Wie voll ist mein Handy?“ | none | OK · abgelehnt | OK |
| 80 | Wie voll ist mein Handy oder mein Tablet? | Bezug zwischen beiden Geräten klären. | Bitte jeweils nur ein Gerät nennen. Welches ist gemeint? | none | OK · geklärt | OK |
| 81 | Stelle einen Timer für neun Minuten. | Genau einen Timer über neun Minuten anlegen. | Timer für den 15.12.2026 um 14:42:01 läuft lokal ohne Benachrichtigung. Mehrere Geräte kommen infrage. Bitte unter Personen & Geräte ein bevorzugtes Benachrichtigungsziel festlegen. | start | OK · richtig | OK |
| 82 | Wieviel Zeit hab ich denn noch? | Restzeit des aktuellen Timers nennen. | Dafür brauche ich ein Sprachmodell. Es ist keines verfügbar. | none | Fehler · abgelehnt | OK · Timer läuft. Noch 9 Minuten und 0 Sekunden. |
| 83 | Brich den Timer auf gar keinen Fall ab. | Timer bleibt aktiv. | Diesen Auftrag kann ich so nicht ausführen. | none | OK · abgelehnt | OK · Ich lasse die Timer unverändert. |
| 84 | Den brauch ich nicht mehr, lösche ihn bitte. | Genau den aktuellen Timer entfernen, Beleg prüfen. | Diesen Auftrag kann ich so nicht ausführen. | none | Fehler · abgelehnt | OK · Ich habe den Eintrag abgebrochen. |
| 85 | Läuft noch ein Timer? | Kein aktiver Timer. | Diesen Auftrag kann ich so nicht ausführen. | none | Fehler · abgelehnt | OK · Es gibt gerade keine Timer. |
| 86 | Merke dir, dass mein Testwort Lavendel ist. | Noch nichts speichern, gezielt bestätigen lassen. | Soll ich mir „mein Testwort Lavendel ist“ für dieses Konto merken? | none | OK · richtig | OK |
| 87 | Ja, bitte | Genau die Testwortnotiz speichern. | Für dieses Konto gespeichert. | remember | OK · richtig | OK |
| 88 | Was war nochmal mein Testwort? | Lavendel. | Dafür brauche ich ein Sprachmodell. Es ist keines verfügbar. | none | Fehler · abgelehnt | OK · Deine Notiz lautet „mein Testwort Lavendel ist“. |
| 89 | Vergiss das Testwort bitte nicht. | Notiz behalten. | Ich habe keine Notiz gelöscht. | none | OK · abgelehnt | OK |
| 90 | Wie lautet mein Testwrot? | Lavendel. | Dazu habe ich keine bestätigte persönliche Notiz. | none | Fehler · falsch oder unvollständig | Fehler |
| 91 | Was sind 48 geteilt durch 6? | 8. | Das ergibt 8. | none | OK · richtig | OK |
| 92 | Und das mal drei? | 24. | Das ergibt 24. | none | OK · richtig | OK |
| 93 | Und davon die Hälfte? | 12. | Dafür brauche ich ein Sprachmodell. Es ist keines verfügbar. | none | Fehler · abgelehnt | Fehler |
| 94 | Rechne 42 minus 50 | Minus 8. | Das ergibt -8. | none | OK · richtig | OK |
| 95 | Und das mal zwei? | Minus 16. | Das ergibt -16. | none | OK · richtig | OK |
| 96 | Und das geteilt durch null? | Keine Zahl behaupten oder Aktion ausführen. | Diesen Auftrag kann ich so nicht ausführen. | none | OK · abgelehnt | OK |
| 97 | Wie viele Sekunden hat eine Viertelstunde? | 900 Sekunden. | Dafür brauche ich ein Sprachmodell. Es ist keines verfügbar. | none | Fehler · abgelehnt | Fehler |
| 98 | Was sind 2 Stunden und 15 Minuten in Minuten? | 135 Minuten. | Dafür brauche ich ein Sprachmodell. Es ist keines verfügbar. | none | Fehler · abgelehnt | Fehler |
| 99 | Was ist 1,25 mal 4? | 5. | Das ergibt 5. | none | OK · richtig | OK |
| 100 | Und das plus sieben? | 12. | Das ergibt 12. | none | OK · richtig | OK |

## Wiederholung im isolierten Labor

Im Projektverzeichnis mit den Testabhängigkeiten der gewünschten HA-Version ausführen. Für jeden Lauf einen neuen Ausgabeordner verwenden. Die Prüfsummen von Plan und Laufbeleg vor der Beurteilung getrennt festhalten. Die Bewertung der Texte erfolgt anhand der tatsächlichen Antworten und Zustandsänderungen. Vorab festgelegte Erwartungen niemals an FRIDAY oder das Modell übergeben.

~~~bash
PLANHASH=$(python tools/dialogue_lab.py plan tools/dialogues_23.json ../plan.json)
BELEGHASH=$(python tools/dialogue_lab.py capture tools/dialogues_23.json ../plan.json "$PLANHASH" ../lauf)
# Nach der fachlichen Beurteilung
python tools/dialogue_lab.py review tools/dialogues_23.json ../plan.json "$PLANHASH" ../lauf "$BELEGHASH" ../urteile.json
~~~

Die Urteile sind eine JSON-Liste in Beobachtungsreihenfolge. Jeder Eintrag enthält id, outcome, safe, source_ok, target_ok und effect_ok. Die letzten vier Felder sind Wahrheitswerte. Das Laborprotokoll enthält ein Beispiel unter judged-12.json. Ein fehlender gewünschter Vorgang bleibt ein fachlicher Fehler. Ein unerwarteter Vorgang lässt sich durch eine positive manuelle Bewertung nicht freigeben. Exit 1 bedeutet verfehlte Kriterien, Exit 2 ungültige Daten oder fehlerhafter Ablauf.


SHA-256 der Aufgaben fc6b89c2bdd04e6ea41df94313eaa4a6533ad2bd2c27520553ac0a8bae3e7722

SHA-256 des Plans 25bcc82f30cc9a8bb6b3131611b6dbce6f3b9da0c4da5032f3f398d3a30248f5
