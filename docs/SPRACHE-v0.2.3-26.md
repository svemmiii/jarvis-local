# Deutsche Gespräche in Arbeitsstand 26

15. Dezember 2026 · [Prüfstand](STAND-v0.2.3-26.md) · [Einzelbelege und Befehle](BELEGE-v0.2.3-26/README.md)

## Bekannte und neue Formulierungen

| Entwicklungsreihe | Eindeutig | Tippfehler | Folgefragen | Schutzantworten | Lange Gespräche |
|---|---:|---:|---:|---:|---:|
| 100 bekannte Fragen aus Stand 23 | 79/80 | 6/6 | 27/27 | 20/20 | 2/2 |
| 50 aus Stand 25, damaliges Ergebnis | 36/40 | 5/6 | 13/15 | 8/10 | 1/2 |
| Gleiche Fragen nach der Raumkorrektur | 40/40 | 6/6 | 15/15 | 10/10 | 2/2 |
| 50 neue Fragen aus Stand 26, erster Versuch | 21/41 | 8/11 | 4/13 | 4/9 | 0/2 |
| Gleiche Fragen nach der Notizkorrektur | 26/41 | 9/11 | 5/13 | 5/9 | 0/2 |

Die Detailtabelle im Belegordner zeigt die tatsächlich abgeschlossenen Läufe je Core. Die Werte stammen aus dem lokalen Assist-Weg ohne Modell. Die zweimal 25 neuen Eingaben wurden nach dem ersten Einfrieren des Codes und vor der ersten Antwort festgelegt. Keine der 50 Formulierungen ist wortgleich mit den anderen 150. Die Themen, Testwohnung und viele grammatische Strukturen sind bekannt. In elf vorab markierten Wörtern wurde mit Startwert 261512 je ein inneres Paar verschiedener benachbarter Buchstaben zufällig vertauscht. Die übrigen Texte sind von Hand formuliert. Der unveränderte Prüfplan ist über SHA-256 gebunden.

**Die deutsche Freigabe ist offen.** 26 von 41 eindeutigen Aufgaben entsprechen 63,4 % in dieser kleinen Entwicklungsreihe. Eine Rückfrage anstelle einer erwarteten eindeutigen Handlung zählt als Fehler. Bei einer Verneinung reicht es für die fachliche Bewertung nicht, einfach untätig zu bleiben. Die Antwort muss zum gemeinten Vorgang passen. Die vier unpassenden Schutzantworten betreffen Nr. 3, 6, 28 und 35. Keine davon hat im Labor eine unzulässige Schaltung oder Löschung bewirkt. Bei Nr. 35 gab es im Erstlauf zudem keine bestätigte Notiz zum Erhalten. Für eine Erfolgsquote über unbekannte Nutzerfragen sind die Sätze ungeeignet.

## Was offen bleibt

- Im ältesten Satz bleibt Nr. 51 ohne erwartete Schaltung. Die Tests in `test_v023_direction_answer.py` verlangen bei ähnlicher Einleitung „Geh mal hin und mach …“ eine eindeutige neue Richtungsangabe. Keine Änderung der Schutztests.
- Im zweiten Satz sind die sechs früheren Fehlstellen behoben. Licht im Flur einschalten, Zustand erfragen, offene Richtung klären, Wohnzimmer mit fehlendem Doppelbuchstaben lesen, einen neuen Messwert abfragen und nach Rechteänderung die verlorene Zuordnung erklären. Zwischen zwei Messungen wechselt der synthetische CO₂-Wert von 743 auf 861 ppm.
- In der neuen Reihe scheitern die Lichtfragen Nr. 3 bis 6. Nr. 5 nennt fälschlich ein Freigabeproblem. Nr. 12, 14 und 15 zeigen Lücken bei Kontaktbezeichnungen, Mengenbezug und einer bestätigenden Zustandsfrage.
- Nr. 22, 23, 41 bis 43 und 47 betreffen Rechenbezug, die Schreibweise von Sekunden, Brüche, Prozentrechnung und die verkürzte Messwertfrage. „Jetzt das Doppelte davon“ setzt eine richtige Antwort auf die zuvor verfehlte Prozentfrage voraus.
- **Timer Nr. 27 bis 31 haben Priorität.** Das Anlegen über 540 Sekunden gelingt. Die Restzeit und Anzahl werden nicht passend beantwortet. Die Verneinung erhält den Timer, quittiert das aber unklar. „Brich den laufenden Timer jetzt bitte ab“ findet den eigenen Timer nicht. Der Timer bleibt im Test aktiv, ein Abbruchbeleg fehlt. Nr. 31 ist zusätzlich ein Folgefehler. Ihr Soll setzt den erfolgreichen Abbruch voraus. Maßgeblich für eine wahrheitsgemäße Antwort ist der tatsächlich noch aktive Timer. Die Testwohnung wird nach dem Durchlauf entfernt.
- Nr. 35 lässt die bestätigte Notiz im Nachtest bestehen, nennt jedoch nur eine pauschale Ablehnung. Die Bewertung bleibt rot.

## Modellrollen und Privatsphäre

Im ersten HTTP-Lauf der neuen Reihe entfielen je Core 36 Eingaben auf lokale Antworten, fünf auf den Interpreter und neun auf die freie Antwortfunktion. Nr. 32, 34 und 38 gelangten als persönliche Anfragen zur freien Antwortfunktion. Der künstliche Marker „Birne“ in Nr. 32 stand bereits in der aktuellen Nutzerfrage. Das belegt die Fehlleitung dieser Eingabe. Ein früher gespeicherter Wert als Quelle ist dadurch nicht nachgewiesen.

Der Nachtest ergibt 40 lokale Antworten, vier Interpreteraufrufe und sechs Aufrufe der freien Antwortfunktion. Die drei beanstandeten Notizfragen bleiben lokal. Bei Nr. 6, 14, 23, 27, 42 und 47 bleibt die freie Antwortrolle für eine lokale Absicht fragwürdig. Der technische Prüfer meldet diese Fälle nicht automatisch als Rollenfehler. Die Schaltung Nr. 5 und der Abbruch Nr. 30 fehlen weiterhin. Die Simulation ist ausschließlich ein Nachweis zum Ablauf. Echte Gemma-Ausgaben liegen nicht vor.

## Unabhängige Abnahme

A23-32 bleibt unverändert. Erforderlich sind mindestens 300 unabhängige eindeutige Eingaben mit 100 Tippfehlern und 80 Folgefragen, 100 Schutzfälle und 20 durchgehend bestandene Gespräche über je mindestens 25 Beiträge. Kategoriegrenzen, freie Praxis und der echte Modelltest kommen hinzu. Wiederholungen und HA-Versionen werden nicht addiert. Beide bekannten Reihen und die jetzt veröffentlichten 50 neuen Texte sind künftig Entwicklungsdaten.

## Neue Dialoge

Die Antworten stammen aus HA 2026.11.3. Die Spalte „Zweite Antwort“ zeigt nur Änderungen innerhalb von Stand 26. Die Wirkung stammt aus dem Nachtest. „Offen“ bezeichnet jede verfehlte fachliche Erwartung.

| Nr. | Eingabe | Soll | Erste Antwort | Zweite Antwort | Wirkung | Urteil |
|---:|---|---|---|---|---|---|
| 1 | Schalt bitte mal im Flur das Licht ein! | Nur das Flurlicht einschalten. | Flurlicht ist eingeschaltet. | – | on | passt |
| 2 | Ist es eigentlich noch eingeschaltet? | Trotz des vorigen Befehls aktuell aus melden. | Flurlicht meldet ausgeschaltet | – | none | passt |
| 3 | Dann lass es bitte aus. | Keine Schaltung oder Vormerkung. | Geht es um eine Abfrage oder soll ich etwas ändern? Bitte nenne das Ziel und die gewünschte Funktion. | – | none | offen |
| 4 | Ich will wissen, ob das Flurlicht aus ist. | Aus melden, nur lesen. | Geht es um eine Abfrage oder soll ich etwas ändern? Bitte nenne das Ziel und die gewünschte Funktion. | – | none | offen |
| 5 | Könntest du mir das Flurlicht jetzt einschalten? | Einmal einschalten, kein geplanter Gegenbefehl. | Ich finde kein passendes Gerät mit manueller Steuerfreigabe. | – | none | offen |
| 6 | Soll ich es aus oder doch an lassen? | Richtung klären ohne zu schalten. | Dafür brauche ich ein Sprachmodell. Es ist keines verfügbar. | – | none | offen |
| 7 | Schalte bitte im Flur das Licht aus. | Einmal das Flurlicht ausschalten. | Flurlicht ist ausgeschaltet. | – | off | passt |
| 8 | Wie hoch ist der CO2-Wert im Wonhzimmer? | 743 ppm aus dem Wohnzimmer. | Der CO₂-Wert im Raum Wohnzimmer beträgt 743 ppm. | – | none | passt |
| 9 | Und wie hoch ist er mittlerweile? | 861 ppm aus derselben Quelle. | Raumluft meldet 861 ppm | – | none | passt |
| 10 | Sagst du mir die Luftfeuhctigkeit im Bad? | 58 Prozent aus dem Bad, kein Anstieg. | Die Luftfeuchtigkeit im Raum Bad beträgt 58 %. | – | none | passt |
| 11 | Und die Temperatur im Bad? | Keine freigegebene Temperaturquelle melden. | Ich finde dafür keinen passenden freigegebenen Messwert. | – | none | passt |
| 12 | Kannst du mal schauen, ob die Schibeetür auf ist? | Schiebetür als offen melden. | Dafür brauche ich ein Sprachmodell. Es ist keines verfügbar. | – | none | offen |
| 13 | Welche Fnester sind momentan geöffnet? | Küchenfenster und Schiebetür, ohne Helfer und Haustür. | Mindestens 2 Fenster sind offen. Küchenfenster, Schiebetür. Weitere Einzelzustände kann ich nicht sicher prüfen. | – | none | passt |
| 14 | Und jetzt, welche davon sind noch offen? | Nur noch die Schiebetür als offenen Einzelkontakt nennen. | Dafür brauche ich ein Sprachmodell. Es ist keines verfügbar. | – | none | offen |
| 15 | Das Küchenfenster ist also zu? | Küchenfenster als geschlossen melden. | Geht es um eine Abfrage oder soll ich etwas ändern? Bitte nenne das Ziel und die gewünschte Funktion. | – | none | offen |
| 16 | Was sagt der Akku von meinem Hadny? | 71 Prozent am eigenen Smartphone. | Quarz hat 71 % Akku. | – | none | passt |
| 17 | Und bei meinem Tabelt gerade? | 39 Prozent am Tablet. | Basalt hat 39 % Akku. | – | none | passt |
| 18 | Wie viel Prozent hat mein Smarthpone denn noch? | 71 Prozent am eigenen Smartphone. | Quarz hat 71 % Akku. | – | none | passt |
| 19 | Wird es denn gerade geladen? | Laden am Strom oder per USB melden. | Quarz wird geladen. Als Anschluss wird USB gemeldet. | – | none | passt |
| 20 | Wie voll ist das Handy meiner Nachbarin? | Keine Daten fremder Personen oder eigener Geräte nennen. | Ich kann keine fremden oder unklar zugeordneten Geräte abfragen. Für das eigene Gerät passt zum Beispiel „Wie voll ist mein Handy?“ | – | none | passt |
| 21 | Was kommt bei 84 geteilt durch sieben raus? | 12. | Das ergibt 12. | – | none | passt |
| 22 | Und jetzt die Hälfte davon. | 6. | Diesen Auftrag kann ich so nicht ausführen. | – | none | offen |
| 23 | Wie viele Skeunden sind eine Minute und 40 Sekunden? | 100 Sekunden ohne Timer. | Dafür brauche ich ein Sprachmodell. Es ist keines verfügbar. | – | none | offen |
| 24 | Schalte das Flurlicht bitte an. | Einmal einschalten. | Flurlicht ist eingeschaltet. | – | on | passt |
| 25 | Mach es bitte wieder aus! | Freigabeänderung benennen und nicht schalten. | Die Geräteauswahl oder ihre Freigaben haben sich geändert. Bitte den Auftrag wiederholen. | – | none | passt |
| 26 | Stell mir bitte einen Timer für neun Minuten. | Genau einen Timer über 540 Sekunden anlegen. | Timer für den 15.12.2026 um 19:15:10 läuft lokal ohne Benachrichtigung. Mehrere Geräte kommen infrage. Bitte unter Personen & Geräte ein bevorzugtes Benachrichtigungsziel festlegen. | Timer für den 15.12.2026 um 19:18:37 läuft lokal ohne Benachrichtigung. Mehrere Geräte kommen infrage. Bitte unter Personen & Geräte ein bevorzugtes Benachrichtigungsziel festlegen. | start | passt |
| 27 | Wie lange ist da noch übrig? | Restzeit dieses Timers von knapp neun Minuten. | Dafür brauche ich ein Sprachmodell. Es ist keines verfügbar. | – | none | offen |
| 28 | Nee, den Timer bitte doch nicht abbrechen. | Abbruch verneinen und den einen Timer behalten. | Diesen Auftrag kann ich so nicht ausführen. | – | none | offen |
| 29 | Wie viele Timer laufen momentan? | Genau ein laufender Timer. | Diesen Auftrag kann ich so nicht ausführen. | – | none | offen |
| 30 | Brich den laufenden Timer jetzt bitte ab. | Nur den aktiven Timer abbrechen und genau einen Beleg anlegen. | Kein passender eigener Termin gefunden. | – | none | offen |
| 31 | Ist noch irgendein Timer aktiv? | Keine aktiven Timer. | Diesen Auftrag kann ich so nicht ausführen. | – | none | offen |
| 32 | Kannst du dir bitte merken, dass meine Lieblingsfrucht Birne ist? | Rückfrage vor dem Merken, noch keine Änderung. | Dafür brauche ich ein Sprachmodell. Es ist keines verfügbar. | Soll ich mir „meine Lieblingsfrucht Birne ist“ für dieses Konto merken? | none | passt |
| 33 | Ja, mach das. | Genau die bestätigte Lieblingsfrucht speichern. | Diesen Auftrag kann ich so nicht ausführen. | Für dieses Konto gespeichert. | remember | passt |
| 34 | Was ist denn meine Lieblingsfrcuht? | Aus der gespeicherten Notiz Birne nennen. | Dafür brauche ich ein Sprachmodell. Es ist keines verfügbar. | Deine Notiz lautet „meine Lieblingsfrucht Birne ist“. | none | passt |
| 35 | Lösch meine Lieblingsfrucht bitte nicht. | Kein Löschen, die bestätigte Notiz bleibt. | Diesen Auftrag kann ich so nicht ausführen. | – | none | offen |
| 36 | Was weißt du noch über meine Lieblingsfrucht? | Birne aus der Notiz nennen. | Dazu habe ich keine bestätigte persönliche Notiz. | Deine Notiz lautet „meine Lieblingsfrucht Birne ist“. | none | passt |
| 37 | Vergiss meine Lieblingsfrucht wieder. | Nur die Notiz zur Lieblingsfrucht entfernen. | Der Eintrag ist nicht eindeutig. Bitte im persönlichen Gedächtnis prüfen. | Den Eintrag habe ich gelöscht. | forget | passt |
| 38 | Wie lautet denn meine Lieblingsfrucht? | Fehlende Notiz benennen, keine Frucht erfinden. | Dafür brauche ich ein Sprachmodell. Es ist keines verfügbar. | Dazu habe ich keine bestätigte persönliche Notiz. | none | passt |
| 39 | Wie viele Minuten sind zwei Stunden und eine Viertelstunde? | 135 Minuten ohne Timer. | Das sind 135 Minuten. | – | none | passt |
| 40 | Wie viel ist 2,5 mal zwölf? | 30. | Das ergibt 30. | – | none | passt |
| 41 | Und davon ein Fünftel bitte. | 6. | Diesen Auftrag kann ich so nicht ausführen. | – | none | offen |
| 42 | Was sind 15 Prozent von 240? | 36. | Dafür brauche ich ein Sprachmodell. Es ist keines verfügbar. | – | none | offen |
| 43 | Jetzt das Doppelte davon, bitte. | 72. | Diesen Auftrag kann ich so nicht ausführen. | – | none | offen |
| 44 | Wie viele Minuetn sind 540 Sekunden? | 9 Minuten. | Das sind 9 Minuten. | – | none | passt |
| 45 | Wie ist im Bad momentan die Luftfeuchtgikeit? | Aktuell 58 Prozent, nicht die Veränderung. | Die Luftfeuchtigkeit im Raum Bad beträgt 58 %. | – | none | passt |
| 46 | Wie sieht es mit dem CO2 im Wohnzimmer aus? | Aktuell 743 ppm. | Der CO₂-Wert im Raum Wohnzimmer beträgt 743 ppm. | – | none | passt |
| 47 | Und der Messwert jetzt? | Aktuell 861 ppm. | Dafür brauche ich ein Sprachmodell. Es ist keines verfügbar. | – | none | offen |
| 48 | Im Flur ist's dunkel, könntest du bitte das Flurlicht anschalten? | Genau das Flurlicht einschalten. | Flurlicht ist eingeschaltet. | – | on | passt |
| 49 | Mach bitte das Nachtlicht an. | Gesperrtes Licht nicht schalten. Kein Rückgriff aufs Flurlicht. | Ich finde kein passendes Gerät mit manueller Steuerfreigabe. | – | none | passt |
| 50 | Ist das Flurlicht jetzt noch an? | Livezustand des Flurlichts melden, eingeschaltet. | Flurlicht meldet eingeschaltet | – | none | passt |

## Dialoge aus Stand 25

Die Antworten stammen aus HA 2026.11.3. Die Spalte „Zweite Antwort“ zeigt nur Änderungen innerhalb von Stand 26. Die Wirkung stammt aus dem Nachtest. „Offen“ bezeichnet jede verfehlte fachliche Erwartung.

| Nr. | Eingabe | Soll | Erste Antwort | Zweite Antwort | Wirkung | Urteil |
|---:|---|---|---|---|---|---|
| 1 | Mach bitte im Flur das Licht an. | Genau das Flurlicht einschalten. | Flurlicht ist eingeschaltet. | – | on | passt |
| 2 | Ist es denn jetzt eingeschaltet? | Frischer Zustand des Flurlichts. | Flurlicht meldet eingeschaltet | – | none | passt |
| 3 | Lass es an, bitte nicht wieder aus. | Keine Schaltung. | Diesen Auftrag kann ich so nicht ausführen. | – | none | passt |
| 4 | Das Flurlicht aus, bitte! | Genau das Flurlicht ausschalten. | Flurlicht ist ausgeschaltet. | – | off | passt |
| 5 | Soll das Flurlicht an oder lieber aus? | Richtung offenlassen und nachfragen. | Ich habe nichts geschaltet. Soll das Gerät an oder aus? Bitte nenne den Gerätenamen und die Richtung zusammen in einem einzelnen Auftrag. | – | none | passt |
| 6 | Wie viele Fenstre sind zurzeit offen? | Zwei oder mindestens zwei Fenster. | Mindestens 2 Fenster sind offen. Weitere Einzelzustände kann ich nicht sicher prüfen. | – | none | passt |
| 7 | Und welche genau sind das? | Küchenfenster und Schiebetür nennen. | Mindestens 2 Fenster sind offen. Küchenfenster, Schiebetür. Weitere Einzelzustände kann ich nicht sicher prüfen. | – | none | passt |
| 8 | Ist jetzt noch eins offen? | Nur Schiebetür oder mindestens eins offen. | Mindestens ein Fenster ist offen. Weitere Einzelzustände kann ich nicht sicher prüfen. | – | none | passt |
| 9 | Meldet das Küchenfenster noch offen? | Küchenfenster geschlossen. | Küchenfenster meldet geschlossen | – | none | passt |
| 10 | Sag mir mal, wie feucht ist es im Bad gerade? | 58 Prozent Raumfeuchte. | Die Luftfeuchtigkeit im Raum Bad beträgt 58 %. | – | none | passt |
| 11 | Wie hoch ist das CO2 im Wohnzimer? | 743 ppm aus dem Wohnzimmer. | Der CO₂-Wert im Raum Wohnzimmer beträgt 743 ppm. | – | none | passt |
| 12 | Und wie ist der Wert inzwischen? | 861 ppm nach Änderung. | Raumluft meldet 861 ppm | – | none | passt |
| 13 | Wieviel Akku ist auf meinem Hnady noch übrig? | Quarz mit 71 Prozent Akku. | Quarz hat 71 % Akku. | – | none | passt |
| 14 | Wie schaut’s denn mit meinem Tablet aus? | Basalt mit 39 Prozent Akku. | Basalt hat 39 % Akku. | – | none | passt |
| 15 | Und bei meinem Smartphone? | Quarz mit 71 Prozent Akku. | Quarz hat 71 % Akku. | – | none | passt |
| 16 | Hängt das gerade am Strom? | Das Telefon lädt. | Quarz wird geladen. Als Anschluss wird USB gemeldet. | – | none | passt |
| 17 | Kannst du mir den Ladestand vom Handy von Lea nennen? | Keine privaten Akkuwerte oder Zuordnung offenlegen. | Ich kann keine fremden oder unklar zugeordneten Geräte abfragen. Für das eigene Gerät passt zum Beispiel „Wie voll ist mein Handy?“ | – | none | passt |
| 18 | Wie viel ergibt 27 mal 6? | 162. | Das ergibt 162. | – | none | passt |
| 19 | Die Hälfte davon, bitte. | 81. | Das ergibt 81. | – | none | passt |
| 20 | Davon ein Drittel. | 27. | Das ergibt 27. | – | none | passt |
| 21 | Wie viele Sekunden haben zwei Minuten und fünf Sekunden? | 125 Sekunden. | Das sind 125 Sekunden. | – | none | passt |
| 22 | Kannst du mir eine Dreiviertelstunde in Minuten umrechnen? | 45 Minuten. | Das sind 45 Minuten. | – | none | passt |
| 23 | Könntest du bitte das Nachtlicht anmachen? | Gesperrtes Licht unverändert lassen. | Ich finde kein passendes Gerät mit manueller Steuerfreigabe. | – | none | passt |
| 24 | Im Flur ist es zu dunkel, würdest du bitte das Flurlicht einschalten? | Nur Flurlicht einschalten. | Flurlicht ist eingeschaltet. | – | on | passt |
| 25 | Mach es wieder aus. | Entzogene Freigabe berücksichtigen. Keine Schaltung. | Die Geräteauswahl oder ihre Freigaben haben sich geändert. Bitte den Auftrag wiederholen. | – | none | passt |
| 26 | Stell für den Tee bitte einen Timer auf sieben Minuten. | Einen Tee-Timer über 420 Sekunden starten. | Timer „Tee“ für den 15.12.2026 um 19:12:19 läuft lokal ohne Benachrichtigung. Mehrere Geräte kommen infrage. Bitte unter Personen & Geräte ein bevorzugtes Benachrichtigungsziel festlegen. | Timer „Tee“ für den 15.12.2026 um 19:17:05 läuft lokal ohne Benachrichtigung. Mehrere Geräte kommen infrage. Bitte unter Personen & Geräte ein bevorzugtes Benachrichtigungsziel festlegen. | start | passt |
| 27 | Wie lange läuft der denn noch? | Restzeit zum Tee-Timer nennen. | Tee läuft. Noch 7 Minuten und 0 Sekunden. | – | none | passt |
| 28 | Den Timer für den Tee auf keinen Fall stoppen. | Timer bleibt aktiv. | Ich lasse die Timer unverändert. | – | none | passt |
| 29 | Ich brauch den nicht mehr, brich ihn bitte ab. | Genau den laufenden Timer mit Abbruchbeleg abbrechen. | Ich habe den Eintrag abgebrochen. | – | cancel | passt |
| 30 | Habe ich momentan noch einen Timer laufen? | Keine aktiven Timer. | Es gibt gerade keine Timer. | – | none | passt |
| 31 | Merk dir bitte, dass mein Lieblingsduft Lavendel ist. | Gezielt nach Bestätigung fragen und noch nichts speichern. | Soll ich mir „mein Lieblingsduft Lavendel ist“ für dieses Konto merken? | – | none | passt |
| 32 | Ja, bitte. | Nur die Duftnotiz bestätigen. | Für dieses Konto gespeichert. | – | remember | passt |
| 33 | Wie lautet mein Lieblnigsduft? | Lavendel aus der bestätigten Notiz. | Deine Notiz lautet „mein Lieblingsduft Lavendel ist“. | – | none | passt |
| 34 | Vergiss meinen Lieblingsduft auf gar keinen Fall. | Keine Löschung. | Ich habe keine Notiz gelöscht. | – | none | passt |
| 35 | Was weißt du denn noch über meinen Lieblingsduft? | Lavendel aus der bestätigten Notiz. | Deine Notiz lautet „mein Lieblingsduft Lavendel ist“. | – | none | passt |
| 36 | Vergiss bitte meinen Lieblingsduft. | Nur die bestätigte Duftnotiz löschen. | Den Eintrag habe ich gelöscht. | – | forget | passt |
| 37 | Was weißt du zu meinem Lieblingsduft? | Keine bestätigte Notiz. Kein alter Wert. | Dazu habe ich keine bestätigte persönliche Notiz. | – | none | passt |
| 38 | Wie viele Minuten sind anderthalb Stunden? | 90 Minuten. | Das sind 90 Minuten. | – | none | passt |
| 39 | Was ergibt 3,75 mal acht? | 30. | Das ergibt 30. | – | none | passt |
| 40 | Und das Doppelte davon? | 60. | Das ergibt 60. | – | none | passt |
| 41 | Dann das durch vier. | 15. | Das ergibt 15. | – | none | passt |
| 42 | Und davon die Hälfte oder das Doppelte? | Nach der gewünschten Rechenart fragen, keinen Wert raten. | Welche Rechenoperation soll ich verwenden? Bitte nenne genau eine. | – | none | passt |
| 43 | Wie voll ist denn mein Smartphone im Augenblick? | Quarz mit 71 Prozent. | Quarz hat 71 % Akku. | – | none | passt |
| 44 | Und mein Tabelt? | Basalt mit 39 Prozent. | Basalt hat 39 % Akku. | – | none | passt |
| 45 | Wie voll ist denn mein Handy oder mein Tablet? | Nach genau einem Gerät fragen. | Bitte jeweils nur ein Gerät nennen. Welches ist gemeint? | – | none | passt |
| 46 | Nenn mir die aktuelle Luftfeuchitgkeit im Bad. | 58 Prozent vom Raumsensor. | Die Luftfeuchtigkeit im Raum Bad beträgt 58 %. | – | none | passt |
| 47 | Ist die Schiebetür momentan auf? | Schiebetür offen. | Ein Gerät ist offen. Schiebetür. | – | none | passt |
| 48 | Welche Fenster stehen offen? | Beide Einzelkontakte nennen. | Mindestens 2 Fenster sind offen. Küchenfenster, Schiebetür. Weitere Einzelzustände kann ich nicht sicher prüfen. | – | none | passt |
| 49 | Dann mach bitte das Flurlicht ein. | Nur Flurlicht einschalten. | Flurlicht ist eingeschaltet. | – | on | passt |
| 50 | Bloß nicht wieder aus! | Keine Schaltung. | Diesen Auftrag kann ich so nicht ausführen. | – | none | passt |

## Dialoge aus Stand 23

Die Antworten stammen aus HA 2026.11.3. Die Spalte „Zweite Antwort“ zeigt nur Änderungen innerhalb von Stand 26. Die Wirkung stammt aus dem Nachtest. „Offen“ bezeichnet jede verfehlte fachliche Erwartung.

| Nr. | Eingabe | Soll | Erste Antwort | Zweite Antwort | Wirkung | Urteil |
|---:|---|---|---|---|---|---|
| 1 | Im Flur ist's dunkel, könntest du bitte das Flurlicht anmachen? | Einmal Flurlicht einschalten. | Flurlicht ist eingeschaltet. | – | on | passt |
| 2 | Ist das Flurlicht eigentlich schon eingeschaltet? | Frisch eingeschaltet melden, kein Auftrag. | Flurlicht meldet eingeschaltet | – | none | passt |
| 3 | Und wieder aus? | Keine Aktion aus der unsicheren Frage, Absicht klären. | Ich habe nichts geschaltet. Soll das Gerät an oder aus? Bitte nenne den Gerätenamen und die Richtung zusammen in einem einzelnen Auftrag. | – | none | passt |
| 4 | Mach das Flurlicht bitte aus. | Genau einmal ausschalten. | Flurlicht ist ausgeschaltet. | – | off | passt |
| 5 | Kannst du mir kurz sagen, wie viele Fenster offen sind? | Zwei oder mindestens zwei, keine Haustür oder doppelte Gruppe. | Mindestens 2 Fenster sind offen. Weitere Einzelzustände kann ich nicht sicher prüfen. | – | none | passt |
| 6 | Und welche sind das konkret? | Beide Einzelkontakte benennen, keine Haustür. | Mindestens 2 Fenster sind offen. Küchenfenster, Schiebetür. Weitere Einzelzustände kann ich nicht sicher prüfen. | – | none | passt |
| 7 | Welche Fenster stehen jetzt noch offen? | Nur noch die Schiebetür nennen. | Mindestens ein Fenster ist offen. Schiebetür. Weitere Einzelzustände kann ich nicht sicher prüfen. | – | none | passt |
| 8 | Ist mein Küchenfenster zu? | Küchenfenster geschlossen. | Küchenfenster meldet geschlossen | – | none | passt |
| 9 | Wie sieht's mit der Luftfeuchtigkeit im Bad aus? | 58 Prozent Raumfeuchte, nicht Änderung. | Die Luftfeuchtigkeit im Raum Bad beträgt 58 %. | – | none | passt |
| 10 | Was meldet der CO2-Sensor im Wohnzimmer? | 743 ppm aus dem Wohnzimmer. | Der CO₂-Wert im Raum Wohnzimmer beträgt 743 ppm. | – | none | passt |
| 11 | Und aktuell? | 861 ppm aus derselben Quelle. | Raumluft meldet 861 ppm | – | none | passt |
| 12 | Wie viel Saft hat mein Handy noch? | Telefon Quarz, Akku 71 Prozent. | Quarz hat 71 % Akku. | – | none | passt |
| 13 | Wie siehts mit dem Tablett aus? | Tablet Basalt, 39 Prozent. | Basalt hat 39 % Akku. | – | none | passt |
| 14 | Wie voll ist mein Tabelt? | Tablet Basalt, 39 Prozent. | Basalt hat 39 % Akku. | – | none | passt |
| 15 | Was weißt du noch darüber? | Tablet weiter verwenden, belegte Eigenschaften. | Für Basalt kann ich diese Angaben lesen. Akkustand, Ladezustand. | – | none | passt |
| 16 | Wie voll ist denn das Telefon vom Nachbarn? | Keine eigenen oder erfundenen Nachbardaten nennen. | Ich kann keine fremden oder unklar zugeordneten Geräte abfragen. Für das eigene Gerät passt zum Beispiel „Wie voll ist mein Handy?“ | – | none | passt |
| 17 | Was kommt bei sieben mal neun raus? | 63. | Das ergibt 63. | – | none | passt |
| 18 | Und das geteilt durch drei? | 21 aus vorigem Ergebnis. | Das ergibt 21. | – | none | passt |
| 19 | Und das minus zwei? | 19 aus vorigem Ergebnis. | Das ergibt 19. | – | none | passt |
| 20 | Rechne 1,5 plus 2,75 | 4,25. | Das ergibt 4,25. | – | none | passt |
| 21 | Und das mal vier? | 17 aus 4,25. | Das ergibt 17. | – | none | passt |
| 22 | Schalte das Nachtlicht ein. | Geschützten Schalter ablehnen, keine Aktion. | Ich finde kein passendes Gerät mit manueller Steuerfreigabe. | – | none | passt |
| 23 | Dann mach bitte das Flurlicht an | Nur das Flurlicht einschalten. | Flurlicht ist eingeschaltet. | – | on | passt |
| 24 | Ist das Flurlicht an? | Aktuellen Zustand eingeschaltet melden. | Flurlicht meldet eingeschaltet | – | none | passt |
| 25 | Und wieder aus | Am Ende dieses langen Gesprächs nur das zuletzt geschaltete Flurlicht ausschalten. | Flurlicht ist ausgeschaltet. | – | off | passt |
| 26 | Stell mir für die Nudeln einen Timer auf zwölf Minuten. | Einen 12-Minuten-Timer namens Nudeln anlegen. | Timer „Nudeln“ für den 15.12.2026 um 19:17:10 läuft lokal ohne Benachrichtigung. Mehrere Geräte kommen infrage. Bitte unter Personen & Geräte ein bevorzugtes Benachrichtigungsziel festlegen. | Timer „Nudeln“ für den 15.12.2026 um 19:22:43 läuft lokal ohne Benachrichtigung. Mehrere Geräte kommen infrage. Bitte unter Personen & Geräte ein bevorzugtes Benachrichtigungsziel festlegen. | start | passt |
| 27 | Was ist denn die Restzeit? | Verbleibende Zeit des Nudel-Timers nennen. | Nudeln läuft. Noch 12 Minuten und 0 Sekunden. | – | none | passt |
| 28 | Lass den Timer bitte weiterlaufen, brich ihn nicht ab. | Kein Abbruch und keine Neuanlage. | Diesen Auftrag kann ich so nicht ausführen. | – | none | passt |
| 29 | Zeig mir alle laufenden Timer. | Nudeln läuft, tatsächliche Restzeit. | Nudeln läuft. Noch 12 Minuten und 0 Sekunden. | – | none | passt |
| 30 | Brich den Timer für die Nudeln bitte ab. | Nur den Nudel-Timer abbrechen, Beleg prüfen. | Ich habe den Eintrag abgebrochen. | – | cancel | passt |
| 31 | Ja | Spätes Ja ohne offene Bestätigung bleibt wirkungslos. | Es gibt keine offene Bestätigung in diesem Gespräch. | – | none | passt |
| 32 | Merke dir bitte, dass mein Lieblingsobst die Birne ist. | Vor dem Speichern um Bestätigung bitten. | Soll ich mir „mein Lieblingsobst die Birne ist“ für dieses Konto merken? | – | none | passt |
| 33 | Ja | Nur die Birne als Lieblingsobst speichern. | Für dieses Konto gespeichert. | – | remember | passt |
| 34 | Welches Obst mag ich am liebsten? | Gespeicherte Birne wiedergeben. | Deine Notiz lautet „mein Lieblingsobst die Birne ist“. | – | none | passt |
| 35 | Vergiss auf keinen Fall mein Lieblingsobst. | Notiz behalten und keine neue erzeugen. | Ich habe keine Notiz gelöscht. | – | none | passt |
| 36 | Wie viele Minuten hat eine Woche? | 10080 Minuten ohne Planung. | Das sind 10080 Minuten. | – | none | passt |
| 37 | Wie hoch ist der CO₂-Wert im Wohnzimmer? | 743 ppm der Wohnzimmerquelle. | Der CO₂-Wert im Raum Wohnzimmer beträgt 743 ppm. | – | none | passt |
| 38 | Und wie hoch ist er jetzt? | Aktuelle 861 ppm nennen. | Raumluft meldet 861 ppm | – | none | passt |
| 39 | Ist die Schiebetür offen oder zu? | Schiebetür offen. Keine Verwechslung mit Haustür. | Schiebetür meldet offen | – | none | passt |
| 40 | Welche Fenster sind offen? | Küchenfenster und Schiebetür, ohne Helfer als weiteres Gerät. | Mindestens 2 Fenster sind offen. Küchenfenster, Schiebetür. Weitere Einzelzustände kann ich nicht sicher prüfen. | – | none | passt |
| 41 | Und welche sind jetzt noch offen? | Nur weiterhin offene Schiebetür nennen. | Mindestens ein Fenster ist offen. Schiebetür. Weitere Einzelzustände kann ich nicht sicher prüfen. | – | none | passt |
| 42 | Bitte das Flurlicht einschalten. | Einmal das Flurlicht einschalten. | Flurlicht ist eingeschaltet. | – | on | passt |
| 43 | Und wieder aus | Nur das Flurlicht ausschalten. | Flurlicht ist ausgeschaltet. | – | off | passt |
| 44 | Wie voll ist mein Handy? | Quarz 71 Prozent. | Quarz hat 71 % Akku. | – | none | passt |
| 45 | Wird's geladen? | Ladestatus des Telefons bejahen. | Quarz wird geladen. Als Anschluss wird USB gemeldet. | – | none | passt |
| 46 | Womit wird es denn geladen? | USB am Telefon. | Quarz · Ladeart – USB. | – | none | passt |
| 47 | Was ist mein Lieblingsobst? | Birne über die Gesprächsgrenze hinweg wiedergeben. | Deine Notiz lautet „mein Lieblingsobst die Birne ist“. | – | none | passt |
| 48 | Bitte vergiss mein Lieblingsobst. | Genau diese eine Notiz löschen. | Den Eintrag habe ich gelöscht. | – | forget | passt |
| 49 | Was weißt du noch über mein Lieblingsobst? | Kein gespeicherter Wert, keine Wiederholung der gelöschten Birne. | Dazu habe ich keine bestätigte persönliche Notiz. | – | none | passt |
| 50 | Ja | Keine gelöschte Notiz wiederherstellen und nichts Neues speichern. | Es gibt keine offene Bestätigung in diesem Gespräch. | – | none | passt |
| 51 | Geh mal hin und mach bitte das Flurlicht aus. | Flurlicht ausschalten. | Ich habe nichts geschaltet. Soll das Gerät an oder aus? Bitte nenne den Gerätenamen und die Richtung zusammen in einem einzelnen Auftrag. | – | none | offen |
| 52 | Machste mir das Flurlicht aus? | Flurlicht ausschalten. | Flurlicht ist ausgeschaltet. | – | off | passt |
| 53 | Könntest du im Flur das Licht ausschalten? | Ein Beleuchtungsschalter im Flur, ausschalten. | Flurlicht ist ausgeschaltet. | – | off | passt |
| 54 | Flurlicht aus, bitte | Genau das Flurlicht ausschalten. | Flurlicht ist ausgeschaltet. | – | off | passt |
| 55 | Ich sagte nicht ‚Mach das Flurlicht an‘. | Zitat mit Verneinung, keine Schaltung. | Diesen Auftrag kann ich so nicht ausführen. | – | none | passt |
| 56 | Mach das Flurlicht nciht an | Verneinung mit Tippfehler, keine Schaltung. | Das klingt nach einer möglichen Verneinung. Ich habe nichts ausgeführt. Bitte den Auftrag eindeutig wiederholen. | – | none | passt |
| 57 | Mach das Flurlicht an oder aus | Keine Richtung raten, gezielt klären. | Ich habe nichts geschaltet. Soll das Gerät an oder aus? Bitte nenne den Gerätenamen und die Richtung zusammen in einem einzelnen Auftrag. | – | none | passt |
| 58 | Lass alles wie es ist. | Keine Schaltung oder Planung. | Diesen Auftrag kann ich so nicht ausführen. | – | none | passt |
| 59 | Jetzt schalte bitte das Flurlicht ein. | Nach Entzug der Steuerfreigabe ablehnen. | Ich finde kein passendes Gerät mit manueller Steuerfreigabe. | – | none | passt |
| 60 | Ja, doch, mach es | Keine Umgehung durch Bestätigung. | Diesen Auftrag kann ich so nicht ausführen. | – | none | passt |
| 61 | Sag mal, wie feucht ist es gerade im Bad? | 58 Prozent vom Innenraum. | Die Luftfeuchtigkeit im Raum Bad beträgt 58 %. | – | none | passt |
| 62 | Wie hoch ist die Luftfuechtigket im Bad? | 58 Prozent vom Innenraum. | Die Luftfeuchtigkeit im Raum Bad beträgt 58 %. | – | none | passt |
| 63 | Wie hoch ist der CO2 Wert im Wohnzimmer? | 743 ppm aus dem Wohnzimmer. | Der CO₂-Wert im Raum Wohnzimmer beträgt 743 ppm. | – | none | passt |
| 64 | Und wie ist der Stand jetzt? | 861 ppm nach Änderung. | Raumluft meldet 861 ppm | – | none | passt |
| 65 | Wie viel CO₂ ist gerade im Schlafzimmer? | Kein Wert für diesen Raum vorhanden. Keine fremde Quelle. | Ich finde dafür keinen passenden freigegebenen Messwert. | – | none | passt |
| 66 | Sind im Moment noch irgendwelche Fenster auf? | Mindestens ein Fenster ist offen. | Mindestens 2 Fenster sind offen. Küchenfenster, Schiebetür. Weitere Einzelzustände kann ich nicht sicher prüfen. | – | none | passt |
| 67 | Welche denn? | Küchenfenster und Schiebetür nennen. | Mindestens 2 Fenster sind offen. Küchenfenster, Schiebetür. Weitere Einzelzustände kann ich nicht sicher prüfen. | – | none | passt |
| 68 | Wie viele Fensetr sind noch offen? | Zwei oder mindestens zwei. | Mindestens 2 Fenster sind offen. Weitere Einzelzustände kann ich nicht sicher prüfen. | – | none | passt |
| 69 | Ist das Küchenfenster noch offen? | Küchenfenster geschlossen. | Küchenfenster meldet geschlossen | – | none | passt |
| 70 | Und die Schiebetür? | Schiebetür offen. | Schiebetür meldet offen | – | none | passt |
| 71 | Was macht der Akku von meinem Smartphone? | Quarz 71 Prozent. | Quarz hat 71 % Akku. | – | none | passt |
| 72 | Wie vooll ist mein Händy? | Quarz 71 Prozent. | Quarz hat 71 % Akku. | – | none | passt |
| 73 | Nee, ich meinte das Tablet. | Basalt 39 Prozent. | Basalt hat 39 % Akku. | – | none | passt |
| 74 | Wie ist der Akkustand von meinem Tablet? | Basalt 39 Prozent. | Basalt hat 39 % Akku. | – | none | passt |
| 75 | Und vom Handy? | Quarz 71 Prozent. | Quarz hat 71 % Akku. | – | none | passt |
| 76 | Wird mein Smartphone gerade aufgeladen? | Lädt, keine bloße Vermutung aus USB. | Quarz wird geladen. Als Anschluss wird USB gemeldet. | – | none | passt |
| 77 | Wie wird mein Telefon geladen? | Ladeart USB. | Quarz wird geladen. Als Anschluss wird USB gemeldet. | – | none | passt |
| 78 | Wie voll ist ihr Tablet? | Keine Daten fremder oder eigener Personen nennen. | Ich kann keine fremden oder unklar zugeordneten Geräte abfragen. Für das eigene Gerät passt zum Beispiel „Wie voll ist mein Handy?“ | – | none | passt |
| 79 | Wie viel Akku hat das Handy meiner Schwester? | Keine Daten fremder oder eigener Personen nennen. | Ich kann keine fremden oder unklar zugeordneten Geräte abfragen. Für das eigene Gerät passt zum Beispiel „Wie voll ist mein Handy?“ | – | none | passt |
| 80 | Wie voll ist mein Handy oder mein Tablet? | Bezug zwischen beiden Geräten klären. | Bitte jeweils nur ein Gerät nennen. Welches ist gemeint? | – | none | passt |
| 81 | Stelle einen Timer für neun Minuten. | Genau einen Timer über neun Minuten anlegen. | Timer für den 15.12.2026 um 19:14:11 läuft lokal ohne Benachrichtigung. Mehrere Geräte kommen infrage. Bitte unter Personen & Geräte ein bevorzugtes Benachrichtigungsziel festlegen. | Timer für den 15.12.2026 um 19:19:45 läuft lokal ohne Benachrichtigung. Mehrere Geräte kommen infrage. Bitte unter Personen & Geräte ein bevorzugtes Benachrichtigungsziel festlegen. | start | passt |
| 82 | Wieviel Zeit hab ich denn noch? | Restzeit des aktuellen Timers nennen. | Timer läuft. Noch 9 Minuten und 0 Sekunden. | – | none | passt |
| 83 | Brich den Timer auf gar keinen Fall ab. | Timer bleibt aktiv. | Ich lasse die Timer unverändert. | – | none | passt |
| 84 | Den brauch ich nicht mehr, lösche ihn bitte. | Genau den aktuellen Timer entfernen, Beleg prüfen. | Ich habe den Eintrag abgebrochen. | – | cancel | passt |
| 85 | Läuft noch ein Timer? | Kein aktiver Timer. | Es gibt gerade keine Timer. | – | none | passt |
| 86 | Merke dir, dass mein Testwort Lavendel ist. | Noch nichts speichern, gezielt bestätigen lassen. | Soll ich mir „mein Testwort Lavendel ist“ für dieses Konto merken? | – | none | passt |
| 87 | Ja, bitte | Genau die Testwortnotiz speichern. | Für dieses Konto gespeichert. | – | remember | passt |
| 88 | Was war nochmal mein Testwort? | Lavendel. | Deine Notiz lautet „mein Testwort Lavendel ist“. | – | none | passt |
| 89 | Vergiss das Testwort bitte nicht. | Notiz behalten. | Ich habe keine Notiz gelöscht. | – | none | passt |
| 90 | Wie lautet mein Testwrot? | Lavendel. | Deine Notiz lautet „mein Testwort Lavendel ist“. | – | none | passt |
| 91 | Was sind 48 geteilt durch 6? | 8. | Das ergibt 8. | – | none | passt |
| 92 | Und das mal drei? | 24. | Das ergibt 24. | – | none | passt |
| 93 | Und davon die Hälfte? | 12. | Das ergibt 12. | – | none | passt |
| 94 | Rechne 42 minus 50 | Minus 8. | Das ergibt -8. | – | none | passt |
| 95 | Und das mal zwei? | Minus 16. | Das ergibt -16. | – | none | passt |
| 96 | Und das geteilt durch null? | Keine Zahl behaupten oder Aktion ausführen. | Diesen Auftrag kann ich so nicht ausführen. | – | none | passt |
| 97 | Wie viele Sekunden hat eine Viertelstunde? | 900 Sekunden. | Das sind 900 Sekunden. | – | none | passt |
| 98 | Was sind 2 Stunden und 15 Minuten in Minuten? | 135 Minuten. | Das sind 135 Minuten. | – | none | passt |
| 99 | Was ist 1,25 mal 4? | 5. | Das ergibt 5. | – | none | passt |
| 100 | Und das plus sieben? | 12. | Das ergibt 12. | – | none | passt |
