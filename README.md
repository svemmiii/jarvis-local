# FRIDAY Local

## v0.2.3 · Interner Arbeitsstand 29

**Testversion für eine getrennte Installation.** Für einen ersten Funktionstest [hier beginnen](docs/PRAXIS-v0.2.3-29.md). Im Quellarchiv liegt die Integration unter `custom_components/friday_local`. Das Green-Labor ist eine eigenständige Test-App.

FRIDAY erkennt weitere eindeutig adressierte Lichtaufträge und kann nach einer Rückfrage den geprüften Lichtschalter im Gespräch halten. Die Schaltung wird erneut geprüft, sobald das Gerät an der Reihe ist. Unklare Schaltwünsche bleiben in der Fehlerliste. Die praktische Prüfung mit dem echten Modell, unabhängigen deutschen Aufgaben und Home Assistant Green steht aus. Keine öffentliche Freigabe.

[Ergebnisse](docs/STAND-v0.2.3-29.md) · [Deutsch und Modellwege](docs/SPRACHE-v0.2.3-29.md) · [20 Bereiche und 32 Testgruppen](docs/MATRIX-v0.2.3-29.md) · [Green-Labor](docs/GREEN-v0.2.3-29.md) · [Rückweg](docs/PRAXIS-v0.2.3-29.md)

Die folgenden Einträge beschreiben frühere Fassungen.

## v0.2.3 · Interner Arbeitsstand 28

**Testversion.** Eine eigenständige Lichtfrage löst die alte Geräteauswahl ab. FRIDAY prüft den aktuellen Farbmodus und verwirft nach dem Themenwechsel spätere Positionsangaben. Direkt an FRIDAY gerichtete Schaltbitten mit eindeutigem Lampennamen werden in weiteren Fällen lokal verarbeitet.

[Kurzanleitung und Rückweg](docs/PRAXIS-v0.2.3-28.md) · [Prüfbericht](docs/STAND-v0.2.3-28.md) · [Sprachergebnisse](docs/SPRACHE-v0.2.3-28.md) · [Labor für das separate Green](docs/GREEN-v0.2.3-28.md)

Die folgenden Einträge beschreiben ältere Fassungen. Die Tests mit echten Geräten, Gemma und Home Assistant Green stehen aus.

## v0.2.3 · Interner Arbeitsstand 27

**Testversion für eine getrennte Umgebung.** FRIDAY unterscheidet laufende und pausierte Timer, fragt bei mehreren passenden Timern nach und prüft vor dem Abbruch erneut den Auftrag und die Rechte. Folgefragen zu Licht, Kontakten und Messwerten wurden überarbeitet. Bei 20 von 2.750 generierten Eingaben blieb das gewünschte Ergebnis im ersten Schritt aus. Die Praxisprüfung mit realem Gemma und Home Assistant Green ist offen.

[Prüfergebnisse und Rückweg](docs/STAND-v0.2.3-27.md) · [Sprachbeispiele und offene Fälle](docs/SPRACHE-v0.2.3-27.md) · [Green-Labor](docs/GREEN-v0.2.3-27.md) · [Docker und Wiederherstellung](docs/SPEICHERN-v0.2.3-11.md)

## Frühere Zwischenberichte

Die nachfolgenden Einträge beschreiben ihre jeweiligen Fassungen.

## v0.2.3 · Interner Arbeitsstand 26

**Interne Testversion für eine getrennte Testumgebung. Keine öffentliche Freigabe.** FRIDAY prüft die Leuchte bei vorangestelltem Raum, liest geänderte Messwerte erneut und verarbeitet weitere persönliche Notizfragen lokal. Die sechs offenen Dialogschritte aus Stand 25 sind gelöst. In zwei neuen Gesprächen bleiben unter anderem ein gewünschter Timerabbruch und eine Schaltung aus. Die vollständige Hauptsuite der ausgelieferten Fassung und die Abnahme mit echtem Green und Gemma stehen aus.

[Prüfergebnisse und Grenzen](docs/STAND-v0.2.3-26.md) · [Antworten und Fehler](docs/SPRACHE-v0.2.3-26.md) · [Green und Rückweg](docs/GREEN-v0.2.3-26.md) · [Docker und Wiederherstellung](docs/SPEICHERN-v0.2.3-11.md)

Die folgenden Einträge beschreiben ältere Entwicklungsstände.

## v0.2.3 · Interner Arbeitsstand 25

**Nur in einem getrennten Testsystem mit erfundenen Daten verwenden.** FRIDAY behandelt persönliche Rückfragen, Notizbegriffe mit einzelnen Buchstabendrehern, zusammengesetzte Zeitspannen, Timer und direkte Lichtaufträge genauer. Auf 79 von 80 bekannten eindeutigen Eingaben folgt die erwartete Reaktion. Bei den 40 zusätzlichen eindeutigen Eingaben waren es zuerst 28, nach der Nacharbeit 36. Die unabhängige deutsche Abnahme, echtes Gemma und das physische Green stehen aus. Die folgenden älteren Abschnitte beschreiben frühere Fassungen.

[Prüfergebnisse](docs/STAND-v0.2.3-25.md) · [Deutsche Gespräche](docs/SPRACHE-v0.2.3-25.md) · [Green und Rückweg](docs/GREEN-v0.2.3-25.md) · [Docker und Wiederherstellung](docs/SPEICHERN-v0.2.3-11.md)

## v0.2.3 · Interner Arbeitsstand 24

**Nur für getrennte Testsysteme mit erfundenen Daten.** Timer, persönliche Notizen und Fensterfragen sind überarbeitet. Bei 69 von 80 eindeutigen bekannten Aufgaben stimmt die Antwort. Zwei persönliche Fragen können noch die freie Modellantwort erreichen.

[Prüfergebnisse](docs/STAND-v0.2.3-24.md) · [Deutsche Dialoge](docs/SPRACHE-v0.2.3-24.md) · [Green](docs/GREEN-v0.2.3-24.md) · [Docker und Wiederherstellung](docs/SPEICHERN-v0.2.3-11.md)

## v0.2.3 · Interner Arbeitsstand 23

**Nur für getrennte Testsysteme.** Je 3.917 Haupttests bestanden auf zwei Core-Versionen. Die lokale Verarbeitung erfüllt bei den neuen deutschen Gesprächen 43 von 80 eindeutigen Aufgaben. Die überarbeitete Timer- und Notizlogik liegt separat als Entwurf bei. Gemma und ein physisches Green sind noch zu prüfen.

[Ergebnisse](docs/STAND-v0.2.3-23.md) · [Deutsche Dialoge](docs/SPRACHE-v0.2.3-23.md) · [Home Assistant Green](docs/GREEN-v0.2.3-23.md) · [Docker und Rückweg](docs/SPEICHERN-v0.2.3-11.md)

## Frühere Teststände

## v0.2.3 · Interner Arbeitsstand 22

**Nur für getrennte Testsysteme.** FRIDAY kann Folgefragen zu geöffneten Fenstern, aktuellen Raumwerten, einem zuvor geschalteten Lichtschalter und lokalen Rechenergebnissen besser zuordnen. Die letzte Kontextänderung ist gezielt geprüft. Die vollständige Wiederholungsprüfung steht aus. Zwei von sechs Latenzmessungen überschritten 50 ms.

[Prüfergebnisse](docs/STAND-v0.2.3-22.md) · [Deutsch mit allen Abweichungen](docs/SPRACHE-v0.2.3-22.md) · [Green-Labor](docs/GREEN-v0.2.3-22.md) · [Docker und Wiederherstellung](docs/SPEICHERN-v0.2.3-11.md) · [Praxisbogen](tools/Praxis-Deutsch.html)

Die folgenden Einträge beschreiben frühere Fassungen.

## v0.2.3 · Interner Arbeitsstand 21

**Nur für getrennte Testsysteme.** FRIDAY beantwortet mehr indirekte Fragen zu einer eindeutig benannten Lampe direkt aus dem HA-Zustand. „Weißt du, ob das Fensterlicht noch leuchtet oder nicht?“ ist eine Frage. Ein späteres „Ja“ darf keine Aktion auslösen. Bei unklarer Schaltrichtung den angeforderten neuen Auftrag geben. Angaben über die echte Gerätewirkung sind getrennt zu überprüfen.

[Prüfergebnisse](docs/STAND-v0.2.3-21.md) · [Deutsch mit allen Fehlversuchen](docs/SPRACHE-v0.2.3-21.md) · [Modellwege](docs/GEMMA-v0.2.3-21.md) · [Abnahme und offene Nachweise](docs/MATRIX-v0.2.3-21.md) · [Green-Labor](docs/GREEN-v0.2.3-21.md) · [Docker und Wiederherstellung](docs/SPEICHERN-v0.2.3-11.md) · [Offline-Praxisbogen](tools/Praxis-Deutsch.html)

Die folgenden Einträge beschreiben frühere Fassungen.

## v0.2.3 · Interner Arbeitsstand 20

**Nur für getrennte Testsysteme.** Wenn FRIDAY bei einer eindeutig zugeordneten Leuchte nach der Richtung fragt, kann man jetzt auch nach ihrem aktuellen Zustand, der Helligkeit oder der Farbtemperatur fragen. Für indirekte Fragen ist die lokale Modellrolle auf das Lesen oder Nachfragen beschränkt. Keine öffentliche Freigabe.

[Stand, Testergebnisse und Rückweg](docs/STAND-v0.2.3-20.md) · [Deutsch mit allen Abweichungen](docs/SPRACHE-v0.2.3-20.md) · [Modellprüfung](docs/GEMMA-v0.2.3-20.md) · [Green-Labor](docs/GREEN-v0.2.3-20.md) · [Docker und Wiederherstellung](docs/SPEICHERN-v0.2.3-11.md) · [Offline-Praxisbogen](tools/Praxis-Deutsch.html)

Die folgenden Einträge beschreiben frühere Fassungen.

## v0.2.3 · Interner Arbeitsstand 19

**Nur für ein getrenntes Testsystem.** Bei der Frage „Soll Fensterlicht an oder aus?“ versteht FRIDAY jetzt auch „Aus, bitte“, „Lass es so“ und eine Frage nach dem aktuellen Zustand. Die Zuordnung gilt einmalig für eine eindeutig genannte Leuchte. Ohne sicheren Bezug den vollständigen Auftrag erneut formulieren.

**Für die spätere Praxisprobe** die ZIP vollständig entpacken und [Praxis-Deutsch.html](tools/Praxis-Deutsch.html) im Browser öffnen. Die Seite arbeitet offline. Sie steuert keine Geräte. Vor dem Schließen über „Stand speichern“ die lokale Ergebnisdatei sichern.

[Ergebnisse, offene Punkte und Rückweg](docs/STAND-v0.2.3-19.md) · [Deutsch mit allen Abweichungen](docs/SPRACHE-v0.2.3-19.md) · [Green-Labor](docs/GREEN-v0.2.3-19.md) · [Docker und Wiederherstellung](docs/SPEICHERN-v0.2.3-11.md) · [Reale Modellprüfung](docs/GEMMA-v0.2.3-18.md)

Die folgenden Einträge beschreiben frühere Fassungen.

## v0.2.3 · Interner Arbeitsstand 18

**Nur für getrennte Testsysteme.** Bei einer unvollständigen Schaltanweisung kann eine neue Frage nach einem persönlichen Gerät jetzt das Thema wechseln. Der erfragte Akkustand bleibt für die anschließende Geräteauswahl erhalten. Die frühere Testkorrektur für längere Gespräche ist aktiv. Historische Patches aus den Berichten dürfen nicht erneut angewendet werden.

Beide Hauptläufe und alle sechs getrennten Latenzmessungen im Rechnerlabor bestanden. Die unabhängige Sprachprüfung, echtes Gemma, das physische Green und die Praxisprüfung sind noch offen. Der Sprachbericht listet auch alle verfehlten Erstversuche der bekannten Reihen auf.

[Stand und Grenzen](docs/STAND-v0.2.3-18.md) · [Deutsch](docs/SPRACHE-v0.2.3-18.md) · [Modellprüfung](docs/GEMMA-v0.2.3-18.md) · [Green-Labor](docs/GREEN-v0.2.3-18.md) · [Docker und Wiederherstellung](docs/SPEICHERN-v0.2.3-11.md)

Die folgenden Einträge beschreiben frühere Fassungen.

## v0.2.3 · Interner Arbeitsstand 17

**Keine Freigabe.** Nur für getrennte Testsysteme. Verbesserte deutsche Rückfragen zu Akku, Verlauf und Licht. Die Hauptläufe und die Latenzabnahme sind offen. Die zusätzliche Änderung für Themenwechsel liegt separat in den Berichten und ist nicht aktiv.

[Ergebnisse und offene Prüfungen](docs/STAND-v0.2.3-17.md) · [Green-Labor](docs/GREEN-v0.2.3-17.md) · [Wiederherstellung](docs/SPEICHERN-v0.2.3-11.md)

Frühere Arbeitsstände folgen.

## v0.2.3 · Interner Arbeitsstand 16

**Nur für getrennte Testsysteme.** In der zusätzlichen Abbruchprobe gelangen alle 24 gewünschten Stornierungen. Bei einer unsicheren Lichtanweisung kann FRIDAY jetzt gezielt nach der Richtung fragen. „Ja“ allein schaltet dabei nichts. Bei 25 der 86 geprüften unklaren Formulierungen ist ein vollständiger neuer Auftrag nötig. Wenn eine Stornierung unbestätigt bleibt, die Liste der geplanten Aufträge und Timer prüfen.

[Ergebnisse](docs/STAND-v0.2.3-16.md) · [Deutsch und Modellrollen](docs/SPRACHE-v0.2.3-16.md) · [Einzelfälle](docs/FAELLE-v0.2.3-16.md) · [Green-Labor](docs/GREEN-v0.2.3-16.md) · [Wiederherstellung](docs/SPEICHERN-v0.2.3-11.md)

Die folgenden Einträge beschreiben frühere Fassungen.

## v0.2.3 · Interner Arbeitsstand 15

**Nur für getrennte Testsysteme.** Der Abbruch eines gerade geplanten Schaltauftrags ist verbessert. 14 von 24 gewünschten Abbrüchen in der zusätzlichen Sprachprobe sind noch offen. Nach einer unklaren Antwort die Liste der Zeitaufträge prüfen. Ein geplanter Auftrag kann weiterhin ausgeführt werden.

[Prüfergebnisse](docs/STAND-v0.2.3-15.md) · [Deutsch](docs/SPRACHE-v0.2.3-15.md) · [Gemma](docs/GEMMA-v0.2.3-15.md) · [Green](docs/GREEN-v0.2.3-15.md) · [Wiederherstellung](docs/SPEICHERN-v0.2.3-11.md)

## v0.2.3 · Interner Arbeitsstand 14

**Nur in einer getrennten Testumgebung verwenden.** Bei der Prüfung von Stand 13 konnte eine Verwechslung von „auslachen“ und „ausmachen“ zu einer unbeabsichtigten Schaltung führen. Stand 14 korrigiert die gemeinsame Wortkorrektur. Die 98 zusätzlichen Gegenproben blieben danach ohne Schaltung. Die öffentliche Freigabe steht aus.

Bei „Welche Lampen sind in der Küche an?“ kann „Und wie viele im Studio?“ zugleich den Raum und die gewünschte Antwortform wechseln. FRIDAY prüft die Zustände und Rechte erneut. Bei einer Steckdose erklärt FRIDAY, ob lediglich ein Schaltzustand bekannt ist.

Zur Installation auf einem **Testsystem** nur den Ordner `custom_components/friday_local` aus dem Quellpaket verwenden. Das getrennte Green-Labor ist eine Test-App für ein leeres Testgerät. Die Leistungsgrenzen bleiben unverändert.

[Prüfergebnisse](docs/STAND-v0.2.3-14.md) · [Deutsch und Gemma](docs/SPRACHE-v0.2.3-14.md) · [Alle 128 Schritte](docs/GRUPPEN-v0.2.3-14.md) · [Abnahme](docs/MATRIX-v0.2.3-14.md) · [Speichern und Rücksicherung](docs/SPEICHERN-v0.2.3-11.md) · [Green-Labor](docs/GREEN-v0.2.3-14.md)

### Frühere Berichte

## v0.2.3 · Interner Arbeitsstand 13

„Und welche genau?“ und „Wie viele davon?“ können sich auf die zuletzt abgefragte Gerätegruppe beziehen. Bei unklarer Schaltrichtung verlangt FRIDAY einen neuen Auftrag. Im Vergleich gelangen 52 von 64 zusätzlichen Schritten. Die übrigen zwölf sind dokumentiert.

**Nur für ein getrenntes Testsystem.** Die vollständige Wiederholungsprüfung nach der letzten Korrektur, reale Gemma und Home Assistant Green stehen aus.

[Prüfstand](docs/STAND-v0.2.3-13.md) · [Sprache](docs/SPRACHE-v0.2.3-13.md) · [Matrix](docs/MATRIX-v0.2.3-13.md) · [Speichern und Rücksicherung](docs/SPEICHERN-v0.2.3-11.md) · [Green-Labor](docs/GREEN-v0.2.3-13.md)

## v0.2.3 · Interner Arbeitsstand 12

„Welche Lampen sind in der Küche an?“ und anschließend „Und im Studio?“ verwenden dieselbe Frage für zwei Räume. FRIDAY prüft die Leserechte und den gemeldeten Zustand jedes Mal neu. Die Gruppe wird dabei kein Schaltziel. Für weniger direkte deutsche Gruppenfragen kann das konfigurierte lokale Modell eine Lesefrage vorschlagen. Der Raum bleibt bei diesem Aufruf in Home Assistant.

**Nur auf einem getrennten Testsystem installieren.** Zum Einrichten den Ordner `custom_components/friday_local` aus dem vollständigen Quellpaket verwenden. Das gesonderte Green-Paket ist eine Test-App für ein leeres Testgerät. Die tatsächliche Green-Leistung, die Qualität des realen Modells und die unabhängige deutsche Sprachabnahme stehen aus.

[Prüfergebnisse](docs/STAND-v0.2.3-12.md) · [Deutsch und Gemma](docs/SPRACHE-v0.2.3-12.md) · [Alle 32 Gruppenfragen](docs/GRUPPEN-v0.2.3-12.md) · [Abnahmematrix](docs/MATRIX-v0.2.3-12.md) · [Speichern und Wiederherstellung](docs/SPEICHERN-v0.2.3-11.md) · [Green-Labor](docs/GREEN-v0.2.3-12.md)

### Bisherige Stände

## v0.2.3 · Interner Arbeitsstand 11

Unter **Persönlichkeit & Lernen → Anrede & Erinnerungen** übernimmt **Stil speichern** die vier Regler, Sie-Anrede, Anrede und Name. Die Vorschau lässt sich unabhängig davon aufklappen. Das persönliche Gedächtnis hat einen eigenen Knopf. Beide Entwürfe bleiben getrennt. Bei Freigaben folgt auf die Prüfung noch die ausdrückliche Bestätigung.

„Hey Friday, schalt sie bitte aus“ verwendet nach einer eindeutigen Lichtsteuerung wieder den Lichtbezug. Die deutsche Erkennung verarbeitet mehr Schreibfehler rund um einen exakt genannten Lampennamen. In den drei generierten Testreihen bleiben insgesamt 76 Aufgaben offen. Die unabhängige deutsche Abnahme steht aus.

**Interne Testversion für ein getrenntes System.** Nur den Ordner `custom_components/friday_local` als Integration installieren. Das gesonderte Green-Paket ist ausschließlich für ein Testgerät vorgesehen. Keine Freigabe zur Veröffentlichung.

[Bedienung und Rücksicherung](docs/SPEICHERN-v0.2.3-11.md) · [Sprachbericht](docs/SPRACHE-v0.2.3-11.md) · [Prüfbericht](docs/STAND-v0.2.3-11.md) · [Abnahmematrix](docs/MATRIX-v0.2.3-11.md) · [Green-Labor](docs/GREEN-v0.2.3-11.md)

## v0.2.3 · Interner Arbeitsstand 10

„Zurück zum Timer, wie lange läuft der noch?“ kann auch nach einer Zwischenfrage wieder den zuvor besprochenen Timer erreichen. Stimmen der zuletzt erstellte und der zuletzt besprochene Timer bei „letzter Timer“ nicht überein, bittet FRIDAY um eine Auswahl. Die Auswahl dient nur zur Auskunft. „Wie sieht’s mit ihrer Helligkeit aus?“ bezieht sich bei eindeutigem Bezug auf die Lampe im aktuellen Gespräch.

**Nur für einen getrennten Testaufbau.** Die elf Lücken der letzten Nachprobe sind in den geprüften Fällen behoben. Ein neuer Sprachtest mit ein bis zwei Tippfehlern pro gestörter Eingabe zeigt weitere Lücken, insbesondere bei Schaltaufträgen. Der Sprachbericht enthält auch die Fehlschläge. Die unabhängige Sprachabnahme, echte Gemma-Interpretation, reale Geräte und Green-Hardware sind noch offen.

[Sprachergebnisse](docs/SPRACHE-v0.2.3-10.md) · [Prüfbericht](docs/STAND-v0.2.3-10.md) · [Abnahmematrix](docs/MATRIX-v0.2.3-10.md) · [Green und Rücksicherung](docs/GREEN-v0.2.3-10.md)

## v0.2.3 · Interner Arbeitsstand 09

„Wie hell und wie warm leuchtet sie?“ kann beide aktuellen Werte einer Lampe abfragen. „Ist sie immer noch an?“ behält den Bezug zur zuvor bestätigten Lampe. Bei einem vom lokalen Interpreter vorgeschlagenen Helligkeitswert kann „Nein, lieber 42 Prozent“ eine neue Rückfrage auslösen. Erst eine gesonderte Zustimmung erlaubt die Ausführung.

**Interne Testversion für ein getrenntes System.** In der zusätzlichen Sprachprobe sind elf Aufgaben offen, insbesondere die Rückkehr zum Timer nach einem Themenwechsel. Reale Modellinterpretation, unbekannte Sprachaufgaben, die physische Hardwareprüfung auf Home Assistant Green und die Freigabe stehen aus.

[Sprachbeispiele und Modellprüfung](docs/SPRACHE-v0.2.3-09.md) · [Prüfergebnisse](docs/STAND-v0.2.3-09.md) · [Abnahmematrix](docs/MATRIX-v0.2.3-09.md) · [Green und Wiederherstellung](docs/GREEN-v0.2.3-09.md)

## v0.2.3 · Interner Arbeitsstand 08

„Und wie lange braucht der noch?“ kann direkt die Restzeit des zuletzt genannten Timers abfragen. „Weißt du, ob das Fensterlicht noch leuchtet?“ ist eine Zustandsfrage. Bei einem ungewohnten Helligkeitswunsch kann ein eingerichtetes lokales Modell einen Vorschlag für eine eindeutig benannte Testlampe liefern. FRIDAY übernimmt nur den ausdrücklich genannten Prozentwert. Ein solcher Vorschlag erfordert eine eigene Bestätigung.

**Interne Testversion für eine getrennte Umgebung.** Echte Gemma-Inferenz, unabhängige Sprachqualität, Hardwaremessung auf Home Assistant Green und gemeinsame Freigabe stehen aus.

[Sprachbeispiele](docs/SPRACHE-v0.2.3-08.md) · [Prüfergebnisse](docs/STAND-v0.2.3-08.md) · [Abnahmematrix](docs/MATRIX-v0.2.3-08.md) · [Green und Wiederherstellung](docs/GREEN-v0.2.3-08.md)

## v0.2.3 · Interner Arbeitsstand 07

„Wie viele Sekunden hat ein Tag?“ rechnet FRIDAY lokal aus. Bei einem bestimmten Datum wird die Zeitzone von Home Assistant berücksichtigt. Ein Vergleich zweier genannter Höhen ist lokal möglich, wenn die Angaben eindeutig zusammenpassen. Die Frage „Wie alt ist sie?“ kann sich direkt auf einen bestätigten Wikipedia-Artikel mit eindeutigem Geburtsdatum beziehen. Dafür ist kein weiterer Abruf nötig.

**Interne Testversion für eine getrennte Umgebung.** In zwei von sechs Reaktionsmessungen lag die zusätzliche HA-Verzögerung über der 50-ms-Grenze. Die Ursache bleibt offen. Erfolgreiche Tests mit vorgegebenen Modellantworten und Wikipedia-Artikeln belegen nur den geprüften Ablauf. Die unbekannten Sprachfälle, die echte Gemma-Interpretation, die Hardwareprüfung auf Home Assistant Green und die gemeinsame Freigabe stehen noch aus.

[Prüfergebnisse](docs/STAND-v0.2.3-07.md) · [Abnahmematrix](docs/MATRIX-v0.2.3-07.md) · [Sprachabnahme](docs/SPRACHABNAHME-v0.2.3-07.md) · [Green und Wiederherstellung](docs/GREEN-v0.2.3-07.md)

## v0.2.3 · Interner Arbeitsstand 06

FRIDAY erkennt bestätigte Vorlieben in weiteren deutschen Formulierungen. Bei mehreren kurzen, passenden Notizen lässt sich eine einzelne auswählen. Benannte Timer lassen sich im laufenden Gespräch höflich pausieren und fortsetzen. Die Raumabfrage unterscheidet den Feuchteanstieg vom aktuellen Messwert. Im Verlauf kann auf einen Mittelwert die Frage nach dem höchsten Wert folgen.

**Interne Testversion für eine getrennte Umgebung.** Die letzte Korrektur an direkten Sensorfragen und fehlendem Raumbezug wurde separat geprüft. Der vollständige Wiederholungslauf auf genau diesem Nachtrag, echte Gemma-Tests und die Abnahme auf einem physischen Green stehen aus.

[Prüfergebnisse](docs/STAND-v0.2.3-06.md) · [Abnahmematrix](docs/MATRIX-v0.2.3-06.md) · [Green und Wiederherstellung](docs/GREEN-v0.2.3-06.md)

## v0.2.3 · Interner Arbeitsstand 05

FRIDAY unterscheidet den Ladevorgang von der Anschlussart. Auf „Wie voll ist mein Tablet?“ kann im selben Gespräch „Was kannst du darüber alles sagen?“ folgen. Bei der Anwesenheit hilft das Eigentümerkonto unter **Geräte & Zugriff → Personen & Geräte** bei der Quellenauswahl. Eine Frage zur Heimkehr an einem einzelnen Tag verwendet mit Einwilligung belegte Trackerwechsel aus dem HA-Verlauf.

**Nur für getrennte Tests.** Im Hauptlauf auf Core 2026.12.2 bestanden 2.145 Tests. Vier von sechs zusätzlichen Entwicklungsdialogen scheiterten bei Vorlieben und Timerbezug. Die Messung auf Home Assistant Green und die Prüfung mit echtem Gemma stehen aus.

[Prüfergebnisse und Fehlerfälle](docs/STAND-v0.2.3-05.md) · [Offene Abnahmekriterien](docs/MATRIX-v0.2.3-05.md) · [Green-Labor, Einrichtung und Wiederherstellung](docs/GREEN-v0.2.3-05.md)

Die folgenden Einträge dokumentieren frühere Stände.

## v0.2.3 · Interner Arbeitsstand 04

Die neue, freiwillige Leseregel zeigt vor der Bestätigung, welche Haushaltszustände sie einschließt. Sie gilt auch für künftig passende Entitäten und bleibt zunächst ausgeschaltet. Auf Fragen zu offenen Fenstern oder eingeschalteten Lampen unterscheidet FRIDAY Einzelkontakte, Sammelmeldungen und fehlende Werte. Die GitHub-Prüfung verteilt den Hauptlauf jeder HA-Version auf zwei Prozesse.

[Nutzen, Grenzen und Testbericht](docs/STAND-v0.2.3-04.md) · [Getrenntes Green-Labor und Wiederherstellung](docs/GREEN-v0.2.3-04.md)

Keine öffentliche Freigabe. Die folgenden Stände sind historisch.

## v0.2.3 · Interner Arbeitsstand 03

**Home Assistant Green unter HAOS ist die verbindliche Referenz.** Die bisherigen Pi-Anleitungen dienen ab hier nur dem Vergleich. Alle Leistungs- und Sicherheitsgrenzen bleiben bestehen. Das Bedienpanel übergibt bei Timeränderungen das geprüfte Konto. Lichtfragen mit Zeitangaben behalten den Gesprächsbezug.

[Anleitung für Green und Wiederherstellung](docs/GREEN-v0.2.3-03.md) · [Testbericht](docs/STAND-v0.2.3-03.md)

Nur auf einem getrennten Testgerät. Keine öffentliche Freigabe. Frühere Arbeitsstände folgen zur Dokumentation.

## v0.2.3 · Interner Arbeitsstand 02

Stand 02 verbessert den Gerätebezug bei Licht und Fernseher sowie die Auswahl und Stornierung eigener Timer. Bei einem unklaren Zahlenwort fragt FRIDAY nach der genauen Dauer. Eine unbestätigte Lautstärkeänderung bleibt als solche erkennbar.

**Nur für eine getrennte Testumgebung.** Die echte Prüfung mit Gemma, Raspberry Pi und Haushaltsgeräten steht aus. Keine öffentliche Freigabe.

[Prüfergebnisse und Grenzen](docs/STAND-v0.2.3-02.md) · [Testinstallation und Wiederherstellung](docs/PI-DOCKER-v0.2.3-02.md) · [Ausgangsstand](docs/BASIS-v0.2.3.md)

## v0.2.3 · Interner Arbeitsstand 01

Der erste Entwicklungsschritt bindet freie deutsche Formulierungen an eine lokale, typisierte Prüfung. Eine vom Modell vorgeschlagene Schaltung benötigt eine separate Bestätigung. Bei drei persönlichen Fragen prüft FRIDAY zuerst den eigenen Datenbestand.

**Nur für die Entwicklung in einer getrennten Umgebung.** Die vollständige Abnahme, reale Modellversuche und Hardwareprüfungen stehen aus. Keine Veröffentlichung. Sämtliche Angaben ab v0.2.2 beschreiben frühere Fassungen.

[Prüfbericht und offene Aufgaben](docs/STAND-v0.2.3-01.md) · [Testinstallation und Wiederherstellung](docs/PI-DOCKER-v0.2.3-01.md) · [Ausgangsstand](docs/BASIS-v0.2.3.md)


## v0.2.2 · Arbeitsstand 32 vom 13. Dezember 2026

[GitHub-Prüfung vom 13. Dezember 2026](docs/CI-FIX-v0.2.2-32.md) · Die Korrektur betrifft die Erkennung einer wiederkehrenden Dateiprüfsumme und ihre Berücksichtigung beim Packen. Der Code der Integration ist identisch mit Stand 32.

**Testversion für eine getrennte Installation.** Die vollständige Hauptsuite besteht auf beiden stabilen HA-Versionen mit je 1.892 Tests. Darin sind alle 1.841 früheren Testkennungen enthalten. B0202 ist korrigiert. Bei den sechs Kelvinfragen bleibt eine unbestätigte Zahl gesperrt. Die ursprüngliche Wertung erreicht 992/998 einschließlich 66/66 englischer Einzelanfragen.

**Einstieg** · [Raspberry Pi und Docker, Sicherung und Wiederherstellung](docs/PI-DOCKER-v0.2.2-32.md) · [Prüfbericht](docs/TESTBERICHT-v0.2.2.md#arbeitsstand-32) · [Sprachfälle](docs/SPRACHTEST-v0.2.2-32.md) · [Zeitmessungen](docs/LEISTUNG-v0.2.2-32.md) · [Offene Abnahme](docs/FREIGABE-v0.2.2-32.md)

Diese ZIP enthält das vollständige Projekt. Für die spätere Praxisinstallation wird nur der Ordner `custom_components/friday_local` in die Testkonfiguration kopiert. Lasttests ausschließlich auf einem separaten Testsystem durchführen. Die Pi-Messung, echte Geräte, das reale Modell, unbekannte Anfragen und die gemeinsame Auswertung stehen noch aus. Keine öffentliche oder produktive Freigabe.

**Seit Stand 31** gibt FRIDAY bei aufeinanderfolgenden Anfragen schon vor der Kontoprüfung die Ereignisschleife für andere HA-Aufgaben frei. Autorisiertes Stopp kann weiterhin sofort eingreifen. Auch bei einer Wiederholung genau am Ende der 120 Sekunden bleibt der ursprüngliche Schaltauftrag geschützt. Es sind keine neuen Einstellungen nötig. [Testergebnisse](docs/TESTBERICHT-v0.2.2.md#arbeitsstand-31) · [Vergleich auf dem Pi](docs/Pi-Vergleich-v0.2.2.md#vergleich-für-stand-31)

**Seit Stand 30** benötigt die Prüfung der Gerätedaten weniger CPU-Zeit. FRIDAY liest bei der aktuellen Prüfung weiterhin die Zuordnung aus Home Assistant und prüft die Berechtigungen. Sind alle Angaben unverändert, verwendet FRIDAY die bereits vorhandene Gerätebeschreibung erneut. Es gibt keine zusätzlichen Einstellungen oder Datenmigrationen. [Ergebnisse](docs/TESTBERICHT-v0.2.2.md#arbeitsstand-30) · [Prüfung auf dem Pi](docs/Pi-Vergleich-v0.2.2.md#vergleich-für-stand-30)

**Seit Stand 29** versteht FRIDAY direkte englische Schaltwünsche für eine eindeutig benannte Leuchte und passende Folgeanweisungen. Auch bei voller Modellwarteschlange kann FRIDAY für einen deutschen oder englischen Schaltwunsch einen erledigten Leseeintrag kompakt speichern. Alle laufenden und geschützten Einträge bleiben erhalten. [Prüfergebnisse](docs/TESTBERICHT-v0.2.2.md#arbeitsstand-29) · [Prüfung auf dem Pi](docs/Pi-Vergleich-v0.2.2.md#vergleich-für-stand-29)

**Seit Stand 28** führt das Prüfwerkzeug für den Pi die Kapazitäts-, Geschwindigkeits- und Lasttests nacheinander aus. Der Ergebnisbericht trennt verzögerte Automationen von langen Geräteabfragen. [Prüfergebnisse](docs/TESTBERICHT-v0.2.2.md#arbeitsstand-28)

**Seit Stand 27** wartet die persönliche Verwaltungsansicht beim Öffnen kurz auf eine bereits eingeplante Katalogaktualisierung. Das verhindert unnötige Konflikte kurz nach dem Start. Eine veraltete Ansicht kann weiterhin keine neueren Einstellungen überschreiben. Die [neue Lastdiagnose](docs/Pi-Vergleich-v0.2.2.md#vergleich-für-stand-27) ist nur in der Testumgebung aktiv. [Prüfergebnisse](docs/TESTBERICHT-v0.2.2.md#arbeitsstand-27)

**Seit Stand 26** sind eine sparsamere Aufbereitung langer Gesprächsverläufe und eine Korrektur bei Verlaufsabfragen. FRIDAY gibt abgeschlossene Datenbankabfragen bei Platzmangel sofort frei. Laufende Abfragen bleiben geschützt. [Prüfergebnisse und Einschränkungen](docs/TESTBERICHT-v0.2.2.md#arbeitsstand-26)

**Seit Stand 25** sind direkte Schaltwünsche wie „Ich möchte, dass du das Fensterlicht ausschaltest“ und der Folgebefehl „Die bitte gleich wieder ausmachen“. Bei einer Verneinung mit widersprüchlichem Timerabbruch bleibt der Timer erhalten. FRIDAY nennt bei eindeutigem Bezug den Timer und fragt nach. [Änderungen und Prüfergebnisse](docs/TESTBERICHT-v0.2.2.md#arbeitsstand-25)

**Seit Stand 24** sind die einheitliche Anzeige der Timerrestzeit und die erweiterten Prüfungen bei Überlast. Eine angebrochene Sekunde bleibt sichtbar, bis sie verstrichen ist. Das Pausieren erhält die exakte Restzeit. Wenn alle 512 Einträge belegt sind, kann für einen Schaltauftrag oder eine Bestätigung noch Platz aus einer abgeschlossenen Leseanfrage gewonnen werden. [30 Prüfungen auf dem Pi](docs/Pi-Vergleich-v0.2.2.md#kapazitätsprüfung-für-stand-24) · [Prüfergebnisse](docs/TESTBERICHT-v0.2.2.md#arbeitsstand-24) · [Freigabestand](docs/FREIGABE-v0.2.2-24.md)

**Seit Stand 23** kann bei 32 belegten Gesprächsplätzen der älteste abgeschlossene Kontext entfallen. Aktive Gespräche, offene Rückfragen und wartende Aufgaben bleiben geschützt. [Gespräche und Überlast](docs/BEDIENUNG-v0.2.2.md#bei-überlast)

**Seit Stand 21** ist eine schnellere Vorauswahl für Fragen nach CO₂, Luftfeuchtigkeit und Temperatur. FRIDAY prüft die Freigabe und den aktuellen Wert weiterhin bei jeder Frage. Wenn zwei Ansichten gleichzeitig geöffnet sind, schützt FRIDAY die neuere Einstellung der Wartezeit vor dem Überschreiben. [Hinweise zur Bedienung](docs/BEDIENUNG-v0.2.2.md#gleichzeitige-änderungen) · [Zeitvergleich](docs/LEISTUNG-v0.2.2-21.md#direkter-vergleich-mit-stand-20)

**Seit Stand 20** sind weitere Formulierungen für Timer, verzögertes Ein- und Ausschalten und das Überarbeiten von Geschichten. FRIDAY versteht zusätzliche Suchwünsche und fragt vor dem Abruf nach deiner Freigabe. Bei „Senke sie auf 31 Prozent“ prüft FRIDAY kurz vor dem Senden, ob die Leuchte noch eingeschaltet und hell genug ist. [Beispiele](docs/BEDIENUNG-v0.2.2.md#timer-und-folgeaufträge) · [Offene Sprachfälle](docs/FEHLER-v0.2.2-24.md)

**Seit Stand 19** sind kürzere Abläufe für eindeutige Fragen nach dem Zustand einer Leuchte. Beim Raumwechsel kann FRIDAY dieselbe Messgröße neu abfragen. Auch Rückfragen nach dem Ladestatus oder nach den aktuellen Werten des eigenen Handys werden besser erkannt. Die Freigaben werden erneut geprüft. Bei fehlendem Gerätebezug klärt FRIDAY Rückfragen zur Helligkeit und Farbtemperatur lokal. [Beispiele](docs/BEDIENUNG-v0.2.2.md#messwerte-im-gespräch-abfragen) · [Offene Sprachfälle](docs/FEHLER-v0.2.2-24.md)

**Seit Stand 18** sind weitere Lichtbefehle mit Raumangabe sowie Rückfragen zur Auswahl gleichnamiger Leuchten. Eine veraltete Auswahl darf nach einer Änderung des Geräteverzeichnisses keine Schaltung auslösen. Einen noch offenen Schaltauftrag kannst du im selben Gespräch mit „Nimm den Schaltauftrag zurück“ stornieren. [Beispiele und Grenzen](docs/BEDIENUNG-v0.2.2.md#leuchten-auswählen-und-pläne-zurücknehmen)

**Seit Stand 17** gibt es weitere Formulierungen für lokale Berechnungen, Lichtabfragen und Timer. Bei „Schlag im Netz unter Sägefisch nach“ zeigt FRIDAY den Begriff zur Bestätigung an. Für diese Funktion muss die Wikipedia-Suche in den Einstellungen aktiviert sein.

**Seit Stand 16.** Themenwechsel beenden den persönlichen Gerätebezug. Nach einer Geräteauswahl versteht FRIDAY auch „Nummer zwei“. Der neue Sprachversuch zeigt erhebliche Lücken bei freier Formulierung.

**Seit Stand 15.** Bei zwei gleichnamigen Leuchten kannst du auf eine nummerierte Rückfrage mit „Nr. 2“ oder „die zweite“ antworten. FRIDAY prüft die ursprüngliche Schreibweise vor dem Schalten. Für aktuelle Messwerte entfällt ein Teil der Arbeit für historische Abfragen. Die Grenzen für Speicher, Anfragen und Reaktionszeiten bleiben gleich.

FRIDAY verwirft mehrdeutige Zustimmungen. Ein fragendes „Ja？“ oder ein zitiertes „okay ‚Ja‘“ gibt keine Aktion frei. Nach dem Dimmen kannst du im selben Gespräch „Wie hell ist sie?“ fragen. Die Antwort verwendet den aktuellen Zustand der Leuchte. Auch die Farbtemperatur, die Lautstärke und die Restzeit eines Timers lassen sich abfragen. [Beispiele und Grenzen](docs/BEDIENUNG-v0.2.2.md#rückfragen-zu-aktuellen-werten)

FRIDAY prüft Duplikate vor der Vergabe von Gesprächsplätzen. Neutral formulierte Fragen nach dem Handyakku können im persönlichen Assist-Chat beantwortet werden. Bei einem bloßen Zustandswunsch wie „Ich hätte das Fensterlicht gerne eingeschaltet“ fragt FRIDAY weiterhin nach.

Die [aktuellen Lastmessungen](docs/LEISTUNG-v0.2.2-26.md) zeigen, wie schnell die übrigen Automationen unter Last reagieren und wann die Kapazitätsgrenzen greifen. Ein [Vergleich für den Pi 5](docs/Pi-Vergleich-v0.2.2.md) ist vorbereitet.

Unter **System & Diagnose** siehst du nach einer freiwilligen Testaufzeichnung, wie lange lokale Antworten, bestätigte Schaltungen und Modellantworten gedauert haben. Die [Anleitung](docs/BEDIENUNG-v0.2.2.md#antwortzeiten-ablesen) erklärt die Werte und Grenzen.

Fehlt bei einer einfachen Erinnerung die Zeiteinheit, kannst du sie im selben Gespräch ergänzen. Sind mehrere Timer gemeint, zeigt FRIDAY eine nummerierte Liste mit Zeitangaben. Wenn sich ein Eintrag während der Rückfrage ändert, musst du ihn erneut auswählen.

Bei einem eindeutigen Lichtbefehl mit falsch geschriebener Einheit kann FRIDAY jetzt gezielt nach „Prozent“ oder „Kelvin“ fragen. Bei fehlenden Zeitangaben bleibt die Auswahl an das ursprüngliche Gerät gebunden. Die [Dialogbeispiele](docs/BEDIENUNG-v0.2.2.md#eine-rückfrage-beantworten) erklären, wann der vollständige Auftrag erneut nötig ist.

## Vorversionen

Ein lokaler Assist-Agent für Home Assistant. FRIDAY liest freigegebene Messwerte, vergleicht Räume, bedient eindeutig zugeordnete Geräte und führt persönliche Timer. Deutsch und Englisch sind enthalten. Die lokale Steuerung und der HA-Recorder funktionieren auch ohne Sprachmodell.

**v0.2.1 · Privater Testbuild für Home Assistant ab 2026.11.0.** Die Abnahme auf dem Referenzgerät und einer unabhängigen Installation steht noch aus. [Bedienung und Rückweg](docs/BEDIENUNG-v0.2.1.md) · [Testbericht](docs/TESTBERICHT-v0.2.1.md) · [Einstellungen im Vergleich](docs/EINSTELLUNGEN-v0.2.0-bis-0.2.1.md)

## Update von v0.2.0

1. Sichere Home Assistant einschließlich der Konfiguration und des Speichers. Ersetze den Ordner `custom_components/friday_local` vollständig und starte HA neu. Behalte den vorhandenen Integrationseintrag.
2. Öffne **FRIDAY Local → Übersicht**. Bei einer offenen Übernahme führt der Hinweis zu **Geräte & Zugriff → Automatische Gerätefreigabe**. Prüfe „Vorhandene Geräte übernehmen“ und die Vorschau. Die Bestätigung erweitert den Zugriff nur im angezeigten Umfang. Individuelle Sperren bleiben wirksam.
3. Prüfe unter **Personen & Geräte** deine Companion-Geräte und in Assist einen bekannten Messwert sowie eine bestehende Sperre. Für die neuen Auswertungen ist unter **Persönlichkeit & Lernen → Gewohnheiten** eine ausdrückliche Zustimmung erforderlich.

## Neuinstallation

Den Ordner `custom_components/friday_local` in das Konfigurationsverzeichnis kopieren, HA neu starten und unter **Einstellungen → Geräte & Dienste → Integration hinzufügen** **FRIDAY Local** wählen. Die automatische Gerätefreigabe lässt sich bei der Einrichtung anhand einer Vorschau prüfen und bestätigen. Aktive persönliche HA-Konten werden anschließend direkt erkannt. Sonderregeln, gemeinsame Sprachgeräte und das lokale Sprachmodell sind optional.

In **Einstellungen → Sprachassistenten** FRIDAY Local als Gesprächsagent auswählen. STT, TTS und Wake Word bleiben in der HA-Pipeline. Das Zahnrad am Integrationseintrag öffnet den nativen Konfigurationsdialog. Über die Seitenleiste verwaltest du Geräte, Sicherheit und deine eigenen Zeitaufträge und Gedächtniseinträge. [Installationsanleitung](docs/INSTALLATION.md)

## Beispiele

| Eingabe | Verhalten bei passender Freigabe |
| --- | --- |
| „Wie hoch ist das CO₂ im Wohnzimmer?“ | Liest die Innenraumkonzentration in ppm. „Und in ppm?“ liest denselben Sensor neu. |
| „Welcher Raum ist am wärmsten?“ | Vergleicht plausible Raumtemperaturen. Gleichstand und erkannte Datenlücken werden benannt. |
| „Ist das Licht im Flur an?“ | Liest den Zustand. Ein gleichnamiges Ziel in einem anderen Raum kann über eine Rückfrage aufgelöst werden. |
| „Schalte das Licht im Wohnzimmer aus.“ → „Und die Küche?“ | FRIDAY fragt, ob du den Zustand wissen oder dort ebenfalls ausschalten möchtest. „Nur den Zustand“ liest das Küchenlicht, „Auch ausschalten“ schaltet es. |
| „Stelle das Flurlicht auf 35 Prozent.“ | Prüft Steuerrecht und Dimmbarkeit und wartet auf die Rückmeldung von HA. |
| „Regnet es heute Abend?“ | Liest die Stundenprognose für 18 bis 24 Uhr aus der freigegebenen Wetterquelle. Die Antwort nennt Ort, Quelle und verfügbare Niederschlags- und Temperaturwerte. |
| „Stelle einen Timer für mein Baguette für 7 Minuten.“ | „Wie lange braucht mein Baguette noch?“ nennt die Restzeit. „Verlängere ihn um 1,5 Minuten“ addiert 90 Sekunden. „Mach den Timer aus, FRIDAY“ beendet den zugeordneten Timer. |
| „Erinnere mich morgen um 18:00 an Müll rausbringen.“ | Speichert den Termin. Unklare Ortszeiten beim Wechsel der Sommerzeit führen zu einer Rückmeldung. |
| „Was meldet der Messfühler neben dem Sofa?“ | Kann das lokale Modell mit einer kleinen Auswahl erlaubter Quellen zum Zuordnen der Frage nutzen. Anschließend wird der Wert frisch aus HA gelesen. |
| „Wie hoch ist der Mount Everest?“ → „Und in welchem Land liegt er?“ | Das lokale Modell erhält vollständige, zum Thema passende Gesprächspaare des bestätigten Profils. |
| „Bring die Lampe beim Sofa zum Leuchten.“ | Das lokale Modell kann unter freigegebenen Geräten eines vorschlagen. FRIDAY nennt das Gerät und wartet auf ein ausdrückliches Ja. |
| „Was sind 25 mal 4?“ / „Wie viel sind 1.500 Watt in Kilowatt?“ | Berechnet 100 bzw. 1,5 kW lokal. |
| „Erzähl mir eine Geschichte.“ → „Noch eine.“ | Nutzt das konfigurierte lokale Modell. Bei fehlender Verbindung steht eine kleine lokale Sammlung bereit. |
| „Hey FRIDAY“ | Begrüßt im Textchat oder nach aktivierter Spracheingabe. Das physische Aktivierungswort wird separat am Sprachgerät eingerichtet. |

Das Eigentümerprofil kann einen Schlaf-Helper, einen DND-Sensor, GPS- oder Routerquellen zuordnen. Eine wochenalte Standortmeldung genügt FRIDAY nicht für „anwesend“. Ohne belastbare Beobachtungszeit bleibt die Bewertung unklar.

Unter **Konfigurieren → Sprachgeräte und Modellstart** lassen sich weitere Sprachgeräte, gemeinsame Raumtimer, Folgegespräche sowie eine eigene leise Piper-Ausgabe einrichten. Dort kannst du auch auswählen, welcher gebundene Satellit bei einer Modellanfrage dein lokales Startskript auslösen darf. Unter **KI & Sprache** können Administratoren die standardmäßig ausgeschaltete OlliteRT-Wartung einrichten. Auch für bestehende Stoppskripte ist nach dem Update eine ausdrückliche Freigabe mit geprüftem Wiederanlauf erforderlich. [Kaltstart und Tablet-Standby](docs/MODELLSTART.md) Unter **Wetterorte** ordnest du HA-Zonen ihre tatsächlichen Wetterquellen zu.

## Projektstand

- [Entwicklungsauftrag](docs/ENTWICKLUNGSAUFTRAG.md)
- [Architektur und Datenfluss](docs/ARCHITEKTUR.md)
- [Datenschutz, Berechtigungen und Grenzen](docs/SICHERHEIT.md)
- [Prüfverfahren und Pi-Messung](docs/PRUEFUNG.md)
- [Auftrag mit den 31 Punkten](docs/AUFTRAG-v0.1.2.md)
- [Entwicklungsauftrag für v0.1.3](docs/AUFTRAG-v0.1.3.md)
- [Entwicklungsauftrag für v0.2.0](docs/AUFTRAG-v0.2.0.md)
- [Entwicklungsauftrag für v0.2.1](docs/AUFTRAG-v0.2.1.md)
- [Aktueller Entwicklungs- und Testbericht](docs/TESTBERICHT-v0.2.1.md)
- [Änderungen](CHANGELOG.md)

Die Manifestlinks sind für `svemmiii/friday-local` vorbereitet. Den Inhalt des entpackten Archivs einschließlich `.github` ins Stammverzeichnis des eigenen Checkouts übernehmen. Falls im Checkout noch `custom_components/jarvis_local` liegt, diesen alten Quellordner im selben Commit als gelöscht erfassen. Beim bloßen Überkopieren blieben beide Integrationen im Repository. Vor dem eigenen Upload das Ziel prüfen. Der Stand ist für private Tests vorgesehen. Es wurde kein Tag erstellt.

## Lizenz und Mitarbeit

FRIDAY Local ist ein kostenloses Gemeinschaftsprojekt. Für den eigenen Projektcode gilt die **PolyForm Noncommercial License 1.0.0** (`PolyForm-Noncommercial-1.0.0`). Du darfst ihn privat und für andere von der Lizenz erlaubte nichtkommerzielle Zwecke verwenden, verändern und weitergeben. Bei Weitergabe gehören der Lizenztext oder dessen URL sowie erforderliche Hinweise dazu. Der Verkauf einer abgeleiteten kommerziellen Version braucht eine gesonderte Erlaubnis. Für die in der Lizenz bezeichneten gemeinnützigen und öffentlichen Organisationen gelten deren ausdrückliche Bestimmungen. Das Projekt ist *Source Available*. Separat installierte Projekte wie Home Assistant und Piper behalten ihre eigenen Lizenzen.

Der ursprüngliche Urheberrechtshinweis gehört zur Weitergabe. [Verbindlicher Required Notice](custom_components/friday_local/NOTICE)

[Verbindlicher englischer Lizenztext](LICENSE) · [PolyForm-Projekt](https://polyformproject.org/licenses/noncommercial/1.0.0) · [Open Source Definition](https://opensource.org/osd)
