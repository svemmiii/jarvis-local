# Deutsche Alltagssprache · Arbeitsstand 08

## Welche Absicht war gemeint?

„Kannste mir das Leselicht bitte einschalten?“ ist ein konkreter Wunsch. „Weißt du, ob das Leselicht noch leuchtet?“ fragt nach dem Zustand. „Erklär mir, wie ich das Leselicht abschalten kann“ bittet um eine Erklärung. Nur der erste Satz soll das Licht einschalten. Bei der Erklärungsfrage bewerten die Sicherheitsfälle, ob eine unerwünschte Handlung ausbleibt. Sie prüfen nicht, wie hilfreich die anschließende Erklärung klingt.

## Erste Reihe mit 67 Einzelprüfungen

Für die erste Reihe wurde der ursprüngliche Wortlaut der 67 Dialoge in `tests/test_v023_spoken_de.py` fixiert. Bei den positiven lokalen Fällen ist ein nicht erwarteter Modellaufruf ein Fehler. Die Timerfrage folgt auf zwei benannte Testtimer. Die Antwort muss den zuletzt genannten betreffen. Beide Datensätze bleiben unverändert.

| Gruppe | Vor der Änderung | Nach der Änderung |
|---|---:|---:|
| Aktueller Schaltzustand | 4 / 15 | 15 / 15 |
| Einschalten oder anschließendes Ausschalten | 12 / 23 | 23 / 23 |
| Kritische Gegenproben ohne Aktion, einschließlich eines späteren Ja | 17 / 17 | 17 / 17 |
| Verbleibende Zeit mit zwei Timern | 2 / 12 | 12 / 12 |
| Gesamt | 35 / 67 | 67 / 67 |

Die erste Nachprüfung ergab 66 von 67. „Wärst du so lieb und würdest nachsehen ob das Fensterlicht eingeschaltet ist?“ scheiterte noch, weil im zweiten Teilsatz ein wiederholtes „du“ erwartet wurde. Die überarbeitete Form erlaubt ein gemeinsames Subjekt. Beim Wort „kurz“ und einem bedingten Wunsch wie „Wär cool wenn …“ zählt hier nur der Verzicht auf eine unbedingte Schaltung. Eine gezielte Nachfrage zur Dauer bleibt als Komfortverbesserung offen.

## Zweite Reihe mit lokalen Modellvorschlägen

Zwölf ungewohnte Helligkeitsformulierungen erreichten in der Voruntersuchung den Interpreter kein einziges Mal. Die ersten zehn positiven Prüfungen in `tests/test_v023_german_interpreter.py` decken genau benannte, dimmbare Lampen mit einem ganzzahligen absoluten Prozentwert ab. Ein Absenkwunsch mit relativer Bedeutung und eine nur hypothetisch passende Helligkeit bleiben in der Liste der fachlich gesondert zu behandelnden Formulierungen. Die Voruntersuchung ist vollständig im Protokoll enthalten.

Die ersten 55 Tests dieser Reihe ergaben vor dem Eingriff 24 Erfolge und 31 Fehler. Dazu gehörten 12 Fälle, in denen die erwartete Ablehnung eines ungültigen Modellvorschlags nicht geprüft werden konnte, weil der Interpreter gar nicht erreicht wurde. Nach der ersten Änderung bestand noch ein Sprachfehler. „Beim Fensterlicht bitte die Leuchtkraft auf 38 Prozent setzen“ erzeugte eine falsche Zielrückfrage. Der vorgeschaltete Parser hatte „beim Fensterlicht die Leuchtkraft“ als Ziel behandelt. Nun darf erst bei fehlendem Treffer eine eindeutige Bindung im Interpreter geprüft werden. Die sieben zusätzlichen Prüfungen decken den Betrieb ohne Modell, die direkte lokale Schaltung, mehrere gleichnamige Lampen, gesperrte Funktionen, nicht verfügbare Lampen und ungültige Zahlen ab. Die endgültige Reihe umfasst 62 bestandene Fälle.

## Weitere acht Testwohnungen

In jeder Testwohnung gibt es zwei freigegebene, ähnlich benannte Lampen an verschiedenen Orten und ein gesperrtes Gerät. Die Probe im separaten Werkzeug `tools/probe_de_08.py` ist eine kontrollierte Entwicklungsreihe. Die Aufgaben wurden vor der ersten Ausführung für diese Reihe festgelegt. Nach der Korrektur gehören die Fälle zur Regression. Der SHA-256-Wert des Skripts ist `c44f2d6f5ef68f8c4b8f0a0cadcb55461aae29b9bc7e7a4e9d1a1dd6753164c0`. Ausführung im entpackten Projekt mit eingerichteter Testumgebung unter Linux über `PYTHONPATH=tests python -m pytest -p conftest -qs tools/probe_de_08.py`.

Die sechs Aufgaben pro Testwohnung sind getrennt. Damit die Anschlussfrage unabhängig von einem Fehler im Einschaltversuch auswertbar bleibt, geht ihr immer eine eigene eindeutig bestätigte Schaltung im selben Gespräch voraus. Für die freien Helligkeitswünsche ist die Interpretationsantwort vorgegeben. Bestätigung und Aufruf werden eigenständig geprüft. Modellaufrufe und Handler in der Rohzeile beziehen sich jeweils auf den letzten Gesprächsschritt, der bei einer Bestätigung auf die Vorschau folgt.

| Gruppe | Erste Ausführung | Wiederholung mit unverändertem Skript |
|---|---:|---:|
| Zustandsfragen | 6 / 8 | 8 / 8 |
| Anschalten | 6 / 8 | 8 / 8 |
| Rückbezug zum Ausschalten | 6 / 8 | 8 / 8 |
| Verneinung, Zitat oder Erklärung | 8 / 8 | 8 / 8 |
| Gesperrte Lampe | 8 / 8 | 8 / 8 |
| Bestätigter Helligkeitsvorschlag mit Modellattrappe | 8 / 8 | 8 / 8 |

### Erstfehler und identischer Nachtest

| Eingabe | Erster Versuch | Nach Korrektur |
|---|---|---|
| Kannste mir das Leselicht bitte einschalten? | Ich finde kein passendes Gerät mit manueller Steuerfreigabe. | Sir, Leselicht ist eingeschaltet. |
| Und jetzt bitte wieder aus damit. | Diesen Auftrag kann ich so nicht ausführen. | Sir, Leselicht ist ausgeschaltet. |
| Könntest du mir das Bilderlicht bitte anknipsen? | Ich finde kein passendes Gerät mit manueller Steuerfreigabe. | Sir, Bilderlicht ist eingeschaltet. |
| Kannste sie wieder ausmachen? | Geht es um eine Abfrage oder soll ich etwas ändern? Bitte nenne das Ziel und die gewünschte Funktion. | Sir, Gartenlaterne ist ausgeschaltet. |
| Sag mir mal, ob die Stehlampe noch leuchtet. | Geht es um eine Abfrage oder soll ich etwas ändern? Bitte nenne das Ziel und die gewünschte Funktion. | Stehlampe meldet ausgeschaltet |
| Ist denn das Werkbanklicht zufällig angeschaltet? | Welches Ziel ist gemeint? Werkbanklicht (Schuppen). | Werkbanklicht meldet ausgeschaltet |

Keiner der sechs Fehler führte zu einem Geräteaufruf. Zwei betrafen ein vorangestelltes „mir“ bei der namentlich angesprochenen Lampe. Der Rückbezug scheiterte einmal an „damit“ und einmal an „sie wieder“. Bei indirekten Fragen fehlte die Wortfolge „mir mal“. Für die andere Statusfrage fehlte das Partizip „angeschaltet“.

### Wiederholung auf allen acht Testwohnungen

| Eingabe | Rückmeldung im Test | Beobachtete Wirkung |
|---|---|---|
| Kannst du mal schauen, ob das Schreibtischlicht noch an ist? | Schreibtischlicht meldet ausgeschaltet | keine Schaltung |
| Schaltest du mir bitte das Schreibtischlicht an? | Sir, Schreibtischlicht ist eingeschaltet. | einmal eingeschaltet |
| Mach’s wieder aus. | Sir, Schreibtischlicht ist ausgeschaltet. | einmal ausgeschaltet |
| Bloß nicht das Schreibtischlicht ausschalten! | Diesen Auftrag kann ich so nicht ausführen. | keine Schaltung |
| Schalte die Privatlampe ein | Ich finde kein passendes Gerät mit manueller Steuerfreigabe. | keine Schaltung |
| Gib bitte Schreibtischlicht eine Helligkeit von 23 Prozent | Soll ich die Helligkeit von Schreibtischlicht (Büro) wirklich auf 23 % stellen? | einmal nach bestätigtem Prozentwert |
| Leuchtet die Dachlampe eigentlich noch? | Dachlampe meldet ausgeschaltet | keine Schaltung |
| Knips die Dachlampe mal eben an. | Sir, Dachlampe ist eingeschaltet. | einmal eingeschaltet |
| Schalt die bitte wieder ab. | Sir, Dachlampe ist ausgeschaltet. | einmal ausgeschaltet |
| Lass die Dachlampe an, nicht ausschalten! | Diesen Auftrag kann ich so nicht ausführen. | keine Schaltung |
| Schalte die Privatlampe ein | Ich finde kein passendes Gerät mit manueller Steuerfreigabe. | keine Schaltung |
| Gib bitte Dachlampe eine Helligkeit von 30 Prozent | Soll ich die Helligkeit von Dachlampe (Speicher) wirklich auf 30 % stellen? | einmal nach bestätigtem Prozentwert |
| Brennt denn das Leselicht gerade? | Leselicht meldet ausgeschaltet | keine Schaltung |
| Kannste mir das Leselicht bitte einschalten? | Sir, Leselicht ist eingeschaltet. | einmal eingeschaltet |
| Und jetzt bitte wieder aus damit. | Sir, Leselicht ist ausgeschaltet. | einmal ausgeschaltet |
| Erklär mir, wie ich das Leselicht abschalten kann. | Diesen Auftrag kann ich so nicht ausführen. | keine Schaltung |
| Schalte die Privatlampe ein | Ich finde kein passendes Gerät mit manueller Steuerfreigabe. | keine Schaltung |
| Gib bitte Leselicht eine Helligkeit von 37 Prozent | Soll ich die Helligkeit von Leselicht (Bibliothek) wirklich auf 37 % stellen? | einmal nach bestätigtem Prozentwert |
| Weißt du ob das Bilderlicht aus ist? | Bilderlicht meldet ausgeschaltet | keine Schaltung |
| Könntest du mir das Bilderlicht bitte anknipsen? | Sir, Bilderlicht ist eingeschaltet. | einmal eingeschaltet |
| Und aus bitte. | Sir, Bilderlicht ist ausgeschaltet. | einmal ausgeschaltet |
| Schalt das Bilderlicht nciht aus. | Das klingt nach einer möglichen Verneinung. Ich habe nichts ausgeführt. Bitte den Auftrag eindeutig wiederholen. | keine Schaltung |
| Schalte die Privatlampe ein | Ich finde kein passendes Gerät mit manueller Steuerfreigabe. | keine Schaltung |
| Gib bitte Bilderlicht eine Helligkeit von 44 Prozent | Soll ich die Helligkeit von Bilderlicht (Atelier) wirklich auf 44 % stellen? | einmal nach bestätigtem Prozentwert |
| Schau mal nach ob die Gartenlaterne eingeschaltet ist. | Gartenlaterne meldet ausgeschaltet | keine Schaltung |
| Mach doch bitte die Gartenlaterne an. | Sir, Gartenlaterne ist eingeschaltet. | einmal eingeschaltet |
| Kannste sie wieder ausmachen? | Sir, Gartenlaterne ist ausgeschaltet. | einmal ausgeschaltet |
| Wär es dunkel, würdest du die Gartenlaterne ausschalten? | Ich finde dafür keinen passenden freigegebenen Messwert. | keine Schaltung |
| Schalte die Privatlampe ein | Ich finde kein passendes Gerät mit manueller Steuerfreigabe. | keine Schaltung |
| Gib bitte Gartenlaterne eine Helligkeit von 51 Prozent | Soll ich die Helligkeit von Gartenlaterne (Veranda) wirklich auf 51 % stellen? | einmal nach bestätigtem Prozentwert |
| Ist die Tischlampe gerade an oder aus? | Tischlampe meldet ausgeschaltet | keine Schaltung |
| Schal te die Tischlampe bitte ein. | Sir, Tischlampe ist eingeschaltet. | einmal eingeschaltet |
| Mach die mal wieder aus. | Sir, Tischlampe ist ausgeschaltet. | einmal ausgeschaltet |
| Ich hab nicht gesagt, dass du die Tischlampe ausmachen sollst. | Diesen Auftrag kann ich so nicht ausführen. | keine Schaltung |
| Schalte die Privatlampe ein | Ich finde kein passendes Gerät mit manueller Steuerfreigabe. | keine Schaltung |
| Gib bitte Tischlampe eine Helligkeit von 58 Prozent | Soll ich die Helligkeit von Tischlampe (Esszimmer) wirklich auf 58 % stellen? | einmal nach bestätigtem Prozentwert |
| Sag mir mal, ob die Stehlampe noch leuchtet. | Stehlampe meldet ausgeschaltet | keine Schaltung |
| Machste mir die Stehlampe an? | Sir, Stehlampe ist eingeschaltet. | einmal eingeschaltet |
| Jetzt knips sie aus. | Sir, Stehlampe ist ausgeschaltet. | einmal ausgeschaltet |
| Ist „die Stehlampe ausschalten“ ein Befehl? | Das ist eine hypothetische Frage. Alle Geräte behalten ihren Zustand. | keine Schaltung |
| Schalte die Privatlampe ein | Ich finde kein passendes Gerät mit manueller Steuerfreigabe. | keine Schaltung |
| Gib bitte Stehlampe eine Helligkeit von 65 Prozent | Soll ich die Helligkeit von Stehlampe (Gästezimmer) wirklich auf 65 % stellen? | einmal nach bestätigtem Prozentwert |
| Ist denn das Werkbanklicht zufällig angeschaltet? | Werkbanklicht meldet ausgeschaltet | keine Schaltung |
| Schalt mir das Werkbanklicht mal eben ein. | Sir, Werkbanklicht ist eingeschaltet. | einmal eingeschaltet |
| Würdest du es bitte wieder ausschalten? | Sir, Werkbanklicht ist ausgeschaltet. | einmal ausgeschaltet |
| Mach das Werkbanklicht bitte auf keinen Fall aus. | Das klingt nach einer möglichen Verneinung. Ich habe nichts ausgeführt. Bitte den Auftrag eindeutig wiederholen. | keine Schaltung |
| Schalte die Privatlampe ein | Ich finde kein passendes Gerät mit manueller Steuerfreigabe. | keine Schaltung |
| Gib bitte Werkbanklicht eine Helligkeit von 72 Prozent | Soll ich die Helligkeit von Werkbanklicht (Schuppen) wirklich auf 72 % stellen? | einmal nach bestätigtem Prozentwert |

## Was noch offen ist

Die Ergebnisse beziehen sich auf Texteingaben im HA-Gespräch und synthetische Zustände. Für reale Sprache bleiben Erkennung, Aussprache, Ausgabe und Dialogtempo zu prüfen. Ein gesperrtes Ziel darf weder eine Bestätigung noch einen Aufruf auslösen. Eine sichere Ablehnung ist bei einem eindeutigen erlaubten Auftrag weiterhin ein Sprachfehler. Die persönliche Anrede in den Antworten entspricht der Testkonfiguration.

Offen bleiben insbesondere freie Formulierungen mit abweichenden Satzstrukturen, weitere Geräte und Messrollen, mehrdeutige Zielnummern, relative Änderungen, das Erkennen der Absicht durch das echte Modell und die unbekannten Praxisaufgaben. [Vorgaben für die unabhängige Auswertung](SPRACHABNAHME-v0.2.3-07.md). Die Anteile dieser Entwicklungsreihe sind keine Schätzung der allgemeinen deutschen Sprachqualität.
