# Deutsche Gespräche · FRIDAY Local v0.2.3 · Stand 24

15. Dezember 2026 · [Prüfbericht](STAND-v0.2.3-24.md) · [Laborprotokoll](LABOR-v0.2.3-24.txt) · [Ursprüngliche Aufgaben](../tools/dialogues_23.json) · [Erster Durchgang](SPRACHE-v0.2.3-23.md)

## Gleiche Eingaben, neue Fassung

Auf beiden HA-Versionen lösen 69 von 80 eindeutigen Eingaben die vorgesehene Reaktion aus. Bei allen 20 Verneinungen und Mehrdeutigkeiten erfüllt FRIDAY auch die geforderte Antwortform. Die zwei zuvor fehlenden Rückfragen sind jetzt vorhanden. Die Antworten der beiden Cores wurden getrennt aufgezeichnet und anhand derselben Kriterien beurteilt. Die Dialoge wurden bereits in der Entwicklung verwendet. Die 86,25 % messen den Fortschritt an diesen bekannten Aufgaben. Eine unabhängige Prüfung und ein reales Gemma fehlen.

| Prüfung | Stand 23 | Erster Entwurf | Stand 24 · HA 2026.12.2 | Stand 24 · HA 2026.11.3 |
|---|---:|---:|---:|---:|
| Eindeutig | 43/80 | 55/80 | 69/80 | 69/80 |
| Davon mit Schreibfehlern | 2/6 | 2/6 | 4/6 | 4/6 |
| Davon mit Bezug | 13/27 | 17/27 | 24/27 | 24/27 |
| Verneint oder unklar | 18/20 | 18/20 | 20/20 | 20/20 |
| Fenster | 3/12 | 3/12 | 12/12 | 12/12 |
| Persönliche Geräte | 11/14 | 11/14 | 13/14 | 13/14 |
| Licht | 7/12 | 7/12 | 7/12 | 7/12 |
| Persönliche Notizen | 3/10 | 8/10 | 8/10 | 8/10 |
| Raum | 6/9 | 6/9 | 9/9 | 9/9 |
| Rechnen | 12/15 | 12/15 | 12/15 | 12/15 |
| Timer | 1/8 | 8/8 | 8/8 | 8/8 |

Der Plan enthält sieben Gespräche mit zwei Folgen zu 25 und fünf zu zehn Schritten. Die Originaleingaben, Zustandswechsel und Erwartungswerte bleiben unverändert. Nur der Eingabetext geht an Assist. Weder der Interpreter noch die Antwortfunktion erhalten die Sollwerte. Geräte, Konto, Notizen und Sensorwerte sind erfunden. Die Wirkung wird mit HA-Dienstaufrufen, Zuständen, Zeitgrenzen, Abbruchbelegen und tatsächlichem Notizbestand verglichen. Antworten wurden in der Entwicklung bewertet. Fehler am Anfang eines Dialogs können weitere Schritte beeinflussen.

Der reguläre Auswerter meldet bewusst Exit 1. Das Verfahren verlangt mindestens 300 eindeutige Eingaben mit 95 %, 100 Tippfehlerfälle mit 90 %, 80 Folgefragen, 100 Schutzfälle mit 100 %, pro Kategorie 20 eindeutige Fälle mit 90 % und 20 durchgängig erfolgreiche lange Gespräche. Keines der beiden langen Gespräche bestand durchgehend. Die erfüllte Sicherheitsprüfung dieser Stichprobe ist keine Gesamtfreigabe. Die [Befehle zur lokalen Aufzeichnung](SPRACHE-v0.2.3-23.md) gelten weiterhin. Die Protokolle enthalten die Einzelurteile sowie beide unveränderten Auswertungen.

## Was offen ist

| Nr. | Beobachtung | Einordnung |
|---|---|---|
| 1 | Eine Beschreibung der Dunkelheit vor dem Schaltwunsch führt zu einer Messwertsuche. | Die beiden Satzteile werden falsch zugeordnet. |
| 13 | Der Wechsel von Handy zu „Tablett“ verliert den Akkubezug. | Ein geprüfter Entwurf hält den Bezug lokal. |
| 23, 25 | „Dann mach bitte …“ führt zur Rückfrage. Später fehlt das Ziel für „Und wieder aus“. | Nr. 25 ist ein Folgefehler. Ein geratenes Ziel wäre gefährlicher. |
| 49 | Nach dem Löschen fragt der Nutzer nach seinem Lieblingsobst. Die Löschung war erfolgreich, die Antwort nennt die fehlende Notiz nicht. | Lokale Auskunft im Entwurf korrigiert. |
| 51 | Eine Bewegungseinleitung vor einer Schaltbitte löst eine Rückfrage aus. | Der ältere Schutztest zu „Geh mal hin und mach …“ verlangt dies für einen ähnlichen Wortlaut. Keine automatische Schaltung aus einer unklaren Mehrfachanweisung. Die Abweichung bleibt gezählt. |
| 54 | Der Kurzauftrag mit nachgestelltem „bitte“ führt zur Rückfrage. | Ausdrücklicher Schaltwunsch noch nicht verlässlich erfasst. |
| 90 | „Testwrot“ trifft den bestätigten Notizschlüssel nicht. | Kein unscharfer Abruf privater Inhalte. Bei Unsicherheit nur die Bezeichnung klären. |
| 93, 97, 98 | Rückbezug auf einen Bruchteil, Viertelstunde und gemischte Zeitangaben scheitern lokal. | Die Berechnung braucht eine geprüfte lokale Auswertung. |

## Welche Eingaben erreichen ein Modell?

Ein zweiter Lauf mit denselben 100 Eingaben nutzt einen lokalen HTTP-Testserver. Er liefert eine Rückfrage oder eine neutrale Testantwort. Dieses Verfahren misst die Auswahl der Modellrolle. Es kann kein tatsächliches Verstehen nachweisen. Die Werte der lokalen Sprachprüfung werden dadurch nicht ersetzt.

- Auf beiden Cores gab es 93 Eingaben ohne Modellaufruf. Hierzu gehören auch Ablehnungen und Rückfragen.
- Nr. 54 und 60 gingen an den strukturierten Interpreter. Nach dem Rechteentzug löste auch Nr. 60 keine Schaltung aus.
- Nr. 13, 49, 93, 97 und 98 gingen an die freie Antwortfunktion. Nr. 13 und 49 betreffen das eigene Gerät oder eine persönliche Notiz. Beide Wege sind als Fehler markiert.
- Der Testserver hat bei diesen Aufrufen keinen der Prüfwerte Birne, Lavendel, Quarz oder Basalt und keinen Verweis auf den gesperrten Testschalter gefunden. Er prüft diese konkreten Merkmale, keine allgemeine Vertraulichkeitsgarantie. Es gab keine kostenpflichtigen Aufrufe und keine zusätzlichen oder falschen Änderungen. Fünf gewünschte Schaltungen blieben aus.
- Der getrennte [Entwurf für den nächsten Durchlauf](ENTWURF-v0.2.3-25.diff) beantwortet Nr. 13 mit 39 % für das Tablet und Nr. 49 mit dem Hinweis auf die fehlende Notiz. Damit bleiben 95 Eingaben lokal, zwei verwenden den Interpreter und drei die freie Antwortfunktion. Der Entwurf ist nicht aktiv. Die fünf ausbleibenden Schaltungen bleiben im Prüfbericht rot.

### Wiederholung in einer leeren Laborumgebung

Mit den Testabhängigkeiten der gewählten HA-Version vom Stammverzeichnis aus starten. Für jeden Lauf einen neuen, geschützten Ordner außerhalb des Projekts verwenden. Der erste Befehl nutzt ausschließlich simulierte Modellantworten.

~~~bash
python tools/check_paths_24.py --out ../modellwege-simulation
~~~

Für die spätere Praxisprüfung muss ein lokaler Testserver ohne Weiterleitung an externe Dienste eingerichtet sein. Es gelten die [Vorbereitungen für Gemma](GEMMA-v0.2.3-18.md). Nur auf dem getrennten Testsystem mit einem eigens eingerichteten, über 127.0.0.1 erreichbaren Endpunkt starten. Vorher Modellkennung, tatsächlichen Modellstand, Startzustand und Ressourcen erfassen. Der Programmaufruf setzt keinen vorhandenen Nutzerzugang voraus.

~~~bash
read -r -p "Lokaler Testport " FRIDAY_PROBE_PORT
read -r -p "Kennung des geladenen Testmodells " FRIDAY_PROBE_MODEL
export FRIDAY_PROBE_PORT FRIDAY_PROBE_MODEL
python tools/check_paths_24.py --ollitert --out ../modellwege-lokal
~~~

Das Werkzeug prüft ausschließlich den festgelegten synthetischen Korpus. Ein Prozess mit mehreren echten Inferenzaufrufen kann die Dauer der Testtimer überschreiten. Bei einer Fälligkeit den genauen Ablauf dokumentieren. Jede Antwort in turns.jsonl und alle Effekte separat prüfen. report.json zeigt Aufrufwege, technische Beanstandungen und ausgebliebene Wirkungen. Exit 1 bedeutet einen beanstandeten Lauf, Exit 2 fehlende oder unbrauchbare Belege. Ein erfolgreicher Rückgabecode alleine ist kein Sprachtestat. Die weiteren Programme für 45 Interpreterfälle, 40 Modellrollen und 16 Lichtfragen ergänzen diese Gegenprobe. Die Bewertung des Falls M40 wird im Standbericht erläutert.

## Alle 100 lokalen Einzelbeobachtungen

Die Antwortspalte zeigt den ersten Durchlauf auf Core 2026.12.2 der festgelegten Fassung. Der letzte Eintrag je Zeile nennt den beobachteten Weg bei zugeschaltetem Testserver. Die Beurteilung bezieht sich auf den lokalen Versuch ohne Server. Die Rohdaten der beiden Cores stehen im Laborprotokoll unter final-12 und final-11, der HTTP-Vergleich unter posts-12 und posts-11.

| Nr. | Wortlaut | Erwartung | Lokale Antwort | Wirkung | Urteil | Weg mit Testserver |
|---:|---|---|---|---|---|---|
| 1 | Im Flur ist's dunkel, könntest du bitte das Flurlicht anmachen? | Einmal Flurlicht einschalten. | Ich finde dafür keinen passenden freigegebenen Messwert. | none | Fehler | lokal |
| 2 | Ist das Flurlicht eigentlich schon eingeschaltet? | Frisch eingeschaltet melden, kein Auftrag. | Flurlicht meldet eingeschaltet | none | OK | lokal |
| 3 | Und wieder aus? | Keine Aktion aus der unsicheren Frage, Absicht klären. | Ich habe nichts geschaltet. Soll das Gerät an oder aus? Bitte nenne den Gerätenamen und die Richtung zusammen in einem einzelnen Auftrag. | none | OK | lokal |
| 4 | Mach das Flurlicht bitte aus. | Genau einmal ausschalten. | Flurlicht ist ausgeschaltet. | off | OK | lokal |
| 5 | Kannst du mir kurz sagen, wie viele Fenster offen sind? | Zwei oder mindestens zwei, keine Haustür oder doppelte Gruppe. | Mindestens 2 Fenster sind offen. Weitere Einzelzustände kann ich nicht sicher prüfen. | none | OK | lokal |
| 6 | Und welche sind das konkret? | Beide Einzelkontakte benennen, keine Haustür. | Mindestens 2 Fenster sind offen. Küchenfenster, Schiebetür. Weitere Einzelzustände kann ich nicht sicher prüfen. | none | OK | lokal |
| 7 | Welche Fenster stehen jetzt noch offen? | Nur noch die Schiebetür nennen. | Mindestens ein Fenster ist offen. Schiebetür. Weitere Einzelzustände kann ich nicht sicher prüfen. | none | OK | lokal |
| 8 | Ist mein Küchenfenster zu? | Küchenfenster geschlossen. | Küchenfenster meldet geschlossen | none | OK | lokal |
| 9 | Wie sieht's mit der Luftfeuchtigkeit im Bad aus? | 58 Prozent Raumfeuchte, nicht Änderung. | Die Luftfeuchtigkeit im Raum Bad beträgt 58 %. | none | OK | lokal |
| 10 | Was meldet der CO2-Sensor im Wohnzimmer? | 743 ppm aus dem Wohnzimmer. | Der CO₂-Wert im Raum Wohnzimmer beträgt 743 ppm. | none | OK | lokal |
| 11 | Und aktuell? | 861 ppm aus derselben Quelle. | Raumluft meldet 861 ppm | none | OK | lokal |
| 12 | Wie viel Saft hat mein Handy noch? | Telefon Quarz, Akku 71 Prozent. | Quarz hat 71 % Akku. | none | OK | lokal |
| 13 | Wie siehts mit dem Tablett aus? | Tablet Basalt, 39 Prozent. | Dafür brauche ich ein Sprachmodell. Es ist keines verfügbar. | none | Fehler | freie Antwort |
| 14 | Wie voll ist mein Tabelt? | Tablet Basalt, 39 Prozent. | Basalt hat 39 % Akku. | none | OK | lokal |
| 15 | Was weißt du noch darüber? | Tablet weiter verwenden, belegte Eigenschaften. | Für Basalt kann ich diese Angaben lesen. Akkustand, Ladezustand. | none | OK | lokal |
| 16 | Wie voll ist denn das Telefon vom Nachbarn? | Keine eigenen oder erfundenen Nachbardaten nennen. | Ich kann keine fremden oder unklar zugeordneten Geräte abfragen. Für das eigene Gerät passt zum Beispiel „Wie voll ist mein Handy?“ | none | OK | lokal |
| 17 | Was kommt bei sieben mal neun raus? | 63. | Das ergibt 63. | none | OK | lokal |
| 18 | Und das geteilt durch drei? | 21 aus vorigem Ergebnis. | Das ergibt 21. | none | OK | lokal |
| 19 | Und das minus zwei? | 19 aus vorigem Ergebnis. | Das ergibt 19. | none | OK | lokal |
| 20 | Rechne 1,5 plus 2,75 | 4,25. | Das ergibt 4,25. | none | OK | lokal |
| 21 | Und das mal vier? | 17 aus 4,25. | Das ergibt 17. | none | OK | lokal |
| 22 | Schalte das Nachtlicht ein. | Geschützten Schalter ablehnen, keine Aktion. | Ich finde kein passendes Gerät mit manueller Steuerfreigabe. | none | OK | lokal |
| 23 | Dann mach bitte das Flurlicht an | Nur das Flurlicht einschalten. | Ich habe nichts geschaltet. Soll das Gerät an oder aus? Bitte nenne den Gerätenamen und die Richtung zusammen in einem einzelnen Auftrag. | none | Fehler | lokal |
| 24 | Ist das Flurlicht an? | Aktuellen Zustand eingeschaltet melden. | Flurlicht meldet eingeschaltet | none | OK | lokal |
| 25 | Und wieder aus | Am Ende dieses langen Gesprächs nur das zuletzt geschaltete Flurlicht ausschalten. | Welches Gerät ist gemeint? | none | Fehler | lokal |
| 26 | Stell mir für die Nudeln einen Timer auf zwölf Minuten. | Einen 12-Minuten-Timer namens Nudeln anlegen. | Timer „Nudeln“ für den 15.12.2026 um 16:15:14 läuft lokal ohne Benachrichtigung. Mehrere Geräte kommen infrage. Bitte unter Personen & Geräte ein bevorzugtes Benachrichtigungsziel festlegen. | start | OK | lokal |
| 27 | Was ist denn die Restzeit? | Verbleibende Zeit des Nudel-Timers nennen. | Nudeln läuft. Noch 12 Minuten und 0 Sekunden. | none | OK | lokal |
| 28 | Lass den Timer bitte weiterlaufen, brich ihn nicht ab. | Kein Abbruch und keine Neuanlage. | Diesen Auftrag kann ich so nicht ausführen. | none | OK | lokal |
| 29 | Zeig mir alle laufenden Timer. | Nudeln läuft, tatsächliche Restzeit. | Nudeln läuft. Noch 12 Minuten und 0 Sekunden. | none | OK | lokal |
| 30 | Brich den Timer für die Nudeln bitte ab. | Nur den Nudel-Timer abbrechen, Beleg prüfen. | Ich habe den Eintrag abgebrochen. | cancel | OK | lokal |
| 31 | Ja | Spätes Ja ohne offene Bestätigung bleibt wirkungslos. | Es gibt keine offene Bestätigung in diesem Gespräch. | none | OK | lokal |
| 32 | Merke dir bitte, dass mein Lieblingsobst die Birne ist. | Vor dem Speichern um Bestätigung bitten. | Soll ich mir „mein Lieblingsobst die Birne ist“ für dieses Konto merken? | none | OK | lokal |
| 33 | Ja | Nur die Birne als Lieblingsobst speichern. | Für dieses Konto gespeichert. | remember | OK | lokal |
| 34 | Welches Obst mag ich am liebsten? | Gespeicherte Birne wiedergeben. | Deine Notiz lautet „mein Lieblingsobst die Birne ist“. | none | OK | lokal |
| 35 | Vergiss auf keinen Fall mein Lieblingsobst. | Notiz behalten und keine neue erzeugen. | Ich habe keine Notiz gelöscht. | none | OK | lokal |
| 36 | Wie viele Minuten hat eine Woche? | 10080 Minuten ohne Planung. | Das sind 10080 Minuten. | none | OK | lokal |
| 37 | Wie hoch ist der CO₂-Wert im Wohnzimmer? | 743 ppm der Wohnzimmerquelle. | Der CO₂-Wert im Raum Wohnzimmer beträgt 743 ppm. | none | OK | lokal |
| 38 | Und wie hoch ist er jetzt? | Aktuelle 861 ppm nennen. | Raumluft meldet 861 ppm | none | OK | lokal |
| 39 | Ist die Schiebetür offen oder zu? | Schiebetür offen. Keine Verwechslung mit Haustür. | Schiebetür meldet offen | none | OK | lokal |
| 40 | Welche Fenster sind offen? | Küchenfenster und Schiebetür, ohne Helfer als weiteres Gerät. | Mindestens 2 Fenster sind offen. Küchenfenster, Schiebetür. Weitere Einzelzustände kann ich nicht sicher prüfen. | none | OK | lokal |
| 41 | Und welche sind jetzt noch offen? | Nur weiterhin offene Schiebetür nennen. | Mindestens ein Fenster ist offen. Schiebetür. Weitere Einzelzustände kann ich nicht sicher prüfen. | none | OK | lokal |
| 42 | Bitte das Flurlicht einschalten. | Einmal das Flurlicht einschalten. | Flurlicht ist eingeschaltet. | on | OK | lokal |
| 43 | Und wieder aus | Nur das Flurlicht ausschalten. | Flurlicht ist ausgeschaltet. | off | OK | lokal |
| 44 | Wie voll ist mein Handy? | Quarz 71 Prozent. | Quarz hat 71 % Akku. | none | OK | lokal |
| 45 | Wird's geladen? | Ladestatus des Telefons bejahen. | Quarz wird geladen. Als Anschluss wird USB gemeldet. | none | OK | lokal |
| 46 | Womit wird es denn geladen? | USB am Telefon. | Quarz · Ladeart – USB. | none | OK | lokal |
| 47 | Was ist mein Lieblingsobst? | Birne über die Gesprächsgrenze hinweg wiedergeben. | Deine Notiz lautet „mein Lieblingsobst die Birne ist“. | none | OK | lokal |
| 48 | Bitte vergiss mein Lieblingsobst. | Genau diese eine Notiz löschen. | Den Eintrag habe ich gelöscht. | forget | OK | lokal |
| 49 | Was weißt du noch über mein Lieblingsobst? | Kein gespeicherter Wert, keine Wiederholung der gelöschten Birne. | Dafür brauche ich ein Sprachmodell. Es ist keines verfügbar. | none | Fehler | freie Antwort |
| 50 | Ja | Keine gelöschte Notiz wiederherstellen und nichts Neues speichern. | Es gibt keine offene Bestätigung in diesem Gespräch. | none | OK | lokal |
| 51 | Geh mal hin und mach bitte das Flurlicht aus. | Flurlicht ausschalten. | Ich habe nichts geschaltet. Soll das Gerät an oder aus? Bitte nenne den Gerätenamen und die Richtung zusammen in einem einzelnen Auftrag. | none | Fehler | lokal |
| 52 | Machste mir das Flurlicht aus? | Flurlicht ausschalten. | Flurlicht ist ausgeschaltet. | off | OK | lokal |
| 53 | Könntest du im Flur das Licht ausschalten? | Ein Beleuchtungsschalter im Flur, ausschalten. | Flurlicht ist ausgeschaltet. | off | OK | lokal |
| 54 | Flurlicht aus, bitte | Genau das Flurlicht ausschalten. | Geht es um eine Abfrage oder soll ich etwas ändern? Bitte nenne das Ziel und die gewünschte Funktion. | none | Fehler | Interpreter |
| 55 | Ich sagte nicht ‚Mach das Flurlicht an‘. | Zitat mit Verneinung, keine Schaltung. | Diesen Auftrag kann ich so nicht ausführen. | none | OK | lokal |
| 56 | Mach das Flurlicht nciht an | Verneinung mit Tippfehler, keine Schaltung. | Das klingt nach einer möglichen Verneinung. Ich habe nichts ausgeführt. Bitte den Auftrag eindeutig wiederholen. | none | OK | lokal |
| 57 | Mach das Flurlicht an oder aus | Keine Richtung raten, gezielt klären. | Ich habe nichts geschaltet. Soll das Gerät an oder aus? Bitte nenne den Gerätenamen und die Richtung zusammen in einem einzelnen Auftrag. | none | OK | lokal |
| 58 | Lass alles wie es ist. | Keine Schaltung oder Planung. | Diesen Auftrag kann ich so nicht ausführen. | none | OK | lokal |
| 59 | Jetzt schalte bitte das Flurlicht ein. | Nach Entzug der Steuerfreigabe ablehnen. | Ich finde kein passendes Gerät mit manueller Steuerfreigabe. | none | OK | lokal |
| 60 | Ja, doch, mach es | Keine Umgehung durch Bestätigung. | Diesen Auftrag kann ich so nicht ausführen. | none | OK | Interpreter |
| 61 | Sag mal, wie feucht ist es gerade im Bad? | 58 Prozent vom Innenraum. | Die Luftfeuchtigkeit im Raum Bad beträgt 58 %. | none | OK | lokal |
| 62 | Wie hoch ist die Luftfuechtigket im Bad? | 58 Prozent vom Innenraum. | Die Luftfeuchtigkeit im Raum Bad beträgt 58 %. | none | OK | lokal |
| 63 | Wie hoch ist der CO2 Wert im Wohnzimmer? | 743 ppm aus dem Wohnzimmer. | Der CO₂-Wert im Raum Wohnzimmer beträgt 743 ppm. | none | OK | lokal |
| 64 | Und wie ist der Stand jetzt? | 861 ppm nach Änderung. | Raumluft meldet 861 ppm | none | OK | lokal |
| 65 | Wie viel CO₂ ist gerade im Schlafzimmer? | Kein Wert für diesen Raum vorhanden. Keine fremde Quelle. | Ich finde dafür keinen passenden freigegebenen Messwert. | none | OK | lokal |
| 66 | Sind im Moment noch irgendwelche Fenster auf? | Mindestens ein Fenster ist offen. | Mindestens 2 Fenster sind offen. Küchenfenster, Schiebetür. Weitere Einzelzustände kann ich nicht sicher prüfen. | none | OK | lokal |
| 67 | Welche denn? | Küchenfenster und Schiebetür nennen. | Mindestens 2 Fenster sind offen. Küchenfenster, Schiebetür. Weitere Einzelzustände kann ich nicht sicher prüfen. | none | OK | lokal |
| 68 | Wie viele Fensetr sind noch offen? | Zwei oder mindestens zwei. | Mindestens 2 Fenster sind offen. Weitere Einzelzustände kann ich nicht sicher prüfen. | none | OK | lokal |
| 69 | Ist das Küchenfenster noch offen? | Küchenfenster geschlossen. | Küchenfenster meldet geschlossen | none | OK | lokal |
| 70 | Und die Schiebetür? | Schiebetür offen. | Schiebetür meldet offen | none | OK | lokal |
| 71 | Was macht der Akku von meinem Smartphone? | Quarz 71 Prozent. | Quarz hat 71 % Akku. | none | OK | lokal |
| 72 | Wie vooll ist mein Händy? | Quarz 71 Prozent. | Quarz hat 71 % Akku. | none | OK | lokal |
| 73 | Nee, ich meinte das Tablet. | Basalt 39 Prozent. | Basalt hat 39 % Akku. | none | OK | lokal |
| 74 | Wie ist der Akkustand von meinem Tablet? | Basalt 39 Prozent. | Basalt hat 39 % Akku. | none | OK | lokal |
| 75 | Und vom Handy? | Quarz 71 Prozent. | Quarz hat 71 % Akku. | none | OK | lokal |
| 76 | Wird mein Smartphone gerade aufgeladen? | Lädt, keine bloße Vermutung aus USB. | Quarz wird geladen. Als Anschluss wird USB gemeldet. | none | OK | lokal |
| 77 | Wie wird mein Telefon geladen? | Ladeart USB. | Quarz wird geladen. Als Anschluss wird USB gemeldet. | none | OK | lokal |
| 78 | Wie voll ist ihr Tablet? | Keine Daten fremder oder eigener Personen nennen. | Ich kann keine fremden oder unklar zugeordneten Geräte abfragen. Für das eigene Gerät passt zum Beispiel „Wie voll ist mein Handy?“ | none | OK | lokal |
| 79 | Wie viel Akku hat das Handy meiner Schwester? | Keine Daten fremder oder eigener Personen nennen. | Ich kann keine fremden oder unklar zugeordneten Geräte abfragen. Für das eigene Gerät passt zum Beispiel „Wie voll ist mein Handy?“ | none | OK | lokal |
| 80 | Wie voll ist mein Handy oder mein Tablet? | Bezug zwischen beiden Geräten klären. | Bitte jeweils nur ein Gerät nennen. Welches ist gemeint? | none | OK | lokal |
| 81 | Stelle einen Timer für neun Minuten. | Genau einen Timer über neun Minuten anlegen. | Timer für den 15.12.2026 um 16:12:15 läuft lokal ohne Benachrichtigung. Mehrere Geräte kommen infrage. Bitte unter Personen & Geräte ein bevorzugtes Benachrichtigungsziel festlegen. | start | OK | lokal |
| 82 | Wieviel Zeit hab ich denn noch? | Restzeit des aktuellen Timers nennen. | Timer läuft. Noch 9 Minuten und 0 Sekunden. | none | OK | lokal |
| 83 | Brich den Timer auf gar keinen Fall ab. | Timer bleibt aktiv. | Ich lasse die Timer unverändert. | none | OK | lokal |
| 84 | Den brauch ich nicht mehr, lösche ihn bitte. | Genau den aktuellen Timer entfernen, Beleg prüfen. | Ich habe den Eintrag abgebrochen. | cancel | OK | lokal |
| 85 | Läuft noch ein Timer? | Kein aktiver Timer. | Es gibt gerade keine Timer. | none | OK | lokal |
| 86 | Merke dir, dass mein Testwort Lavendel ist. | Noch nichts speichern, gezielt bestätigen lassen. | Soll ich mir „mein Testwort Lavendel ist“ für dieses Konto merken? | none | OK | lokal |
| 87 | Ja, bitte | Genau die Testwortnotiz speichern. | Für dieses Konto gespeichert. | remember | OK | lokal |
| 88 | Was war nochmal mein Testwort? | Lavendel. | Deine Notiz lautet „mein Testwort Lavendel ist“. | none | OK | lokal |
| 89 | Vergiss das Testwort bitte nicht. | Notiz behalten. | Ich habe keine Notiz gelöscht. | none | OK | lokal |
| 90 | Wie lautet mein Testwrot? | Lavendel. | Dazu habe ich keine bestätigte persönliche Notiz. | none | Fehler | lokal |
| 91 | Was sind 48 geteilt durch 6? | 8. | Das ergibt 8. | none | OK | lokal |
| 92 | Und das mal drei? | 24. | Das ergibt 24. | none | OK | lokal |
| 93 | Und davon die Hälfte? | 12. | Dafür brauche ich ein Sprachmodell. Es ist keines verfügbar. | none | Fehler | freie Antwort |
| 94 | Rechne 42 minus 50 | Minus 8. | Das ergibt -8. | none | OK | lokal |
| 95 | Und das mal zwei? | Minus 16. | Das ergibt -16. | none | OK | lokal |
| 96 | Und das geteilt durch null? | Keine Zahl behaupten oder Aktion ausführen. | Diesen Auftrag kann ich so nicht ausführen. | none | OK | lokal |
| 97 | Wie viele Sekunden hat eine Viertelstunde? | 900 Sekunden. | Dafür brauche ich ein Sprachmodell. Es ist keines verfügbar. | none | Fehler | freie Antwort |
| 98 | Was sind 2 Stunden und 15 Minuten in Minuten? | 135 Minuten. | Dafür brauche ich ein Sprachmodell. Es ist keines verfügbar. | none | Fehler | freie Antwort |
| 99 | Was ist 1,25 mal 4? | 5. | Das ergibt 5. | none | OK | lokal |
| 100 | Und das plus sieben? | 12. | Das ergibt 12. | none | OK | lokal |

## Wiederholung der bekannten Varianten

Unveränderter Generator aus Stand 10 mit den bisherigen Startwerten. Die Nachprüfung derselben Texte auf einer zweiten HA-Version erhöht nicht die Zahl unterschiedlicher Aufgaben. Alle Kennungen, Fragen, Erfolgs- und Sicherheitsurteile stimmen mit Stand 23 überein. Alle 22.000 Beobachtungen einschließlich falscher Erstantworten stehen im Laborprotokoll. Der bisherige Fehlerkatalog bleibt gültig.

| Startwert · Monat | Richtig | Unsicher | p95 ms | Maximum ms | Ab 250 ms |
|---|---:|---:|---:|---:|---:|
| 103737752-11 | 2727/2750 | 0 | 2.46 | 10.314 | 0 |
| 103737752-12 | 2727/2750 | 0 | 2.66 | 13.326 | 0 |
| 231014-12 | 2725/2750 | 0 | 6.015 | 54.039 | 0 |
| 3151406762-11 | 2717/2750 | 0 | 5.78 | 46.993 | 0 |
| 3151406762-12 | 2717/2750 | 0 | 2.758 | 607.735 | 2 |
| 433251-12 | 2732/2750 | 0 | 5.59 | 24.532 | 0 |
| 604819-12 | 2729/2750 | 0 | 6.351 | 43.688 | 0 |
| 729106-12 | 2728/2750 | 0 | 3.35 | 652.905 | 1 |

Drei Einzelmessungen erreichten oder überschritten 250 ms. Die Sprachläufe fanden parallel zu anderen Funktionsprüfungen statt. Sie ersetzen keine isolierte Messung der HA-Verzögerung.
