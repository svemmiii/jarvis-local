# Änderungen

## v0.2.3 · Arbeitsstand 29

- Einzeln angesprochene Lampen und ausdrücklich als Beleuchtung freigegebene Schalter können eine direkte Bitte mit einleitendem „Geh mal hin und …“ verstehen. Ein Ziel, eine Richtung, keine zweite Geräteaktion.
- Bei einer offenen Richtungsfrage zum Lichtschalter zählt der nächste eindeutige Auftrag. Eine Zustimmung allein schaltet nichts.
- Für diese und die kurzen gerahmten Lichtbitten werden Identität, aktuelle Rechte, Zweck, Katalog, Einzelgerät und Gespräch bis zum Aufruf kontrolliert. Tests ändern diese Bedingungen gezielt während der Wartezeit.
- 68 neue Integrationstests. [Prüfbericht](docs/STAND-v0.2.3-29.md) mit Grenzen der Aussagekraft, Wiederherstellung und Verweisen auf die Einzelprotokolle.

## v0.2.3 · Arbeitsstand 28

- Vollständige Lichtfragen bei offener Geräteauswahl direkt beantworten und die alte Auswahl beenden. Veraltete Positionsangaben lokal klären.
- Getrennt geschriebene Zeitwörter und fehlerhafte Lesefragen innerhalb des geprüften Lesepfads erkennen.
- Anrede, vollständige Handlungsrichtung und den Namen einer einzelnen Leuchte bei umgangssprachlichen Bitten prüfen. Der Schutz bei mehrdeutigen Richtungen und Verneinungen bleibt aktiv.
- 100 zusätzliche Integrationstests, zwei Sprachreihen zu je 2.750 Eingaben und 64 zusätzliche Gesprächsverläufe je Core. [Messwerte und Grenzen](docs/STAND-v0.2.3-28.md).

## v0.2.3 · Arbeitsstand 27

- Eigene laufende Timer zählen oder ausdrücklich abbrechen. Pausierte Timer und Erinnerungen bleiben erhalten. Bei Änderungen während des Wartens die Auswahl verwerfen.
- Verneinungen beim Abbrechen und beim Löschen einer Notiz beachten. Eine reine Zustandsfrage löst keine Schaltung aus.
- Messwerte neu lesen, Kontaktfragen bei eindeutigen Buchstabendrehern begrenzt auflösen und Prozent- sowie Bruchrechnungen im Gespräch fortsetzen.
- 81 weitere HA-Tests, ein dokumentierter Durchlauf mit 2.750 generierten Beiträgen und getrennte Nachtests. [Bericht und verbleibende Grenzen](docs/STAND-v0.2.3-27.md).

## v0.2.3 · Arbeitsstand 26

- Raum vor dem Lichtnamen erkennen. Bei Konflikten, Gruppen oder geänderter Auswahl keine Leuchte erraten. Neue Abfragen lesen den aktuellen Zustand.
- Eindeutige Buchstabendreher und fehlende Doppelbuchstaben im Raumnamen bei eng begrenzten Messwertfragen berücksichtigen. Keine Übernahme der Korrektur in Schaltaufträge.
- Persönliche Merkfragen lokal klären, Notizen erst nach gültiger Bestätigung speichern und beim Löschen mehrdeutige Schlüssel schützen.
- 51 neue Raum- und Dialogprüfungen, 25 Notizprüfungen, 50 neue Eingaben und eine ergänzende Werkzeugprüfung. [Erste Ergebnisse und offene Punkte](docs/STAND-v0.2.3-26.md).

## v0.2.3 · Arbeitsstand 25

- Private Tablet- und Notizfragen lokal bearbeiten. Eindeutige interne Buchstabendreher nur beim Abruf eigener bestätigter Notizen berücksichtigen.
- Einzelne Lichtaufträge mit Raumhinweis und Kurzformen auf ausdrücklich freigegebene Beleuchtung begrenzen. Vorangestellte Timerzwecke und die Wirkung eines benannten Abbruchverbots prüfen.
- Zeitspannen und Bruchteile lokal berechnen. Änderungen einzelner Kontakte bei Nachfrage neu abfragen.
- 74 zusätzliche HA-Tests, 50 neue Eingaben und eine ergänzende HTTP-Prüfung. [Ergebnisse und Einschränkungen](docs/STAND-v0.2.3-25.md).

## v0.2.3 · Arbeitsstand 24

- Fenster zählen, frische Kontaktzustände abfragen und bei widersprüchlichen Schaltwünschen gezielt nachfragen.
- Timerzwecke, Restzeit, ausdrückliche Verneinungen, Notizen sowie Folgefragen zu Raumwerten und Mobilgeräten verbessert.
- 70 neue HA- und Green-Prüfungen sowie ein getrennter Modellvergleich. [Ergebnisse und Einschränkungen](docs/STAND-v0.2.3-24.md).

## v0.2.3 · Arbeitsstand 23

- 68 zusätzliche HA- und Green-Prüfungen zur deutschen Gesprächsführung und zu unklaren Schaltwünschen.
- Neue Werkzeuge für 100 deutsche Eingaben in sieben Gesprächen mit getrennter Beurteilung.
- [Prüfbericht](docs/STAND-v0.2.3-23.md) mit Nachprüfung des unveränderten Integrationscodes und separat dokumentiertem Entwurf für Timer und persönliche Notizen.

## v0.2.3 · Arbeitsstand 22

- Tippfehler in deutschen Lichtfragen bei eindeutiger Zuordnung lokal auswerten. 60 zusätzliche Haupttests.
- Folgefragen zu Fenstergruppen, einem als Beleuchtung freigegebenen Schalter, Raumwerten und Rechenergebnissen an den passenden Gesprächskontext binden. Simulierte Modellvorschläge werden für die geprüften kurzen Mess- und Rechenfragen nicht benötigt.
- [Prüfstand, offene Leistungsgrenze und verbleibende Tests](docs/STAND-v0.2.3-22.md).

## v0.2.3 · Arbeitsstand 21

- Deutsche Zustandsfragen mit eindeutigem Leuchtennamen, eingebettetem Fragesatz, getrennten Wörtern und der abschließenden Alternative „oder nicht“ auswerten. Bei einem beschädigten Schaltwort kann die Bitte um eine vollständige Anweisung konkreter ausfallen.
- 83 zusätzliche Haupttests und 2.011 Green-Funktionstests. Je 58 Zustandsfragen bei ein- und ausgeschalteter Lampe, 92 zusätzliche Folgeabläufe und eine weitere Reihe mit 2.750 Anfragen.
- Die unabhängige Sprachauswertung verlangt neben der geplanten Länge 20 vollständig bestandene Gespräche. Prozentvorgaben, Rechte, Leistungsgrenzen und Ausführungsregeln unverändert. [Prüfbericht](docs/STAND-v0.2.3-21.md).

## v0.2.3 · Arbeitsstand 20

- Aktuellen Lichtzustand nach einer Richtungsfrage über die vorhandene Leseauswertung ermitteln. Eine kombinierte Helligkeits- und Farbtemperaturfrage darf sich zweimal auf dieselbe Leuchte beziehen.
- Bei indirekten Rückfragen kann das lokale Modell eine eng begrenzte Leseabsicht vorschlagen. Alle Werte bleiben an die tatsächlichen HA-Daten gebunden. Die vorangehende Richtungsfrage erteilt keine Freigabe.
- 78 neue HA-Tests, 16 zusätzliche HTTP-Testdialoge und eine Timerprüfung mit Sekundenvergleich neben der alten Minutensuche. Neue Testreihe mit 2.750 Anfragen auf beiden Cores. [Ergebnisse und Grenzen](docs/STAND-v0.2.3-20.md).

## v0.2.3 · Arbeitsstand 19

- Kurze Antworten auf die deutsche Ein/Aus-Frage für genau eine Leuchte auswerten. Rücknahmen beenden die Rückfrage. Gegenfragen lesen den aktuellen HA-Zustand. Die Freigabe und die Identität werden erneut geprüft.
- 97 zusätzliche Haupttests. Getrennter Vergleich mit Stand 18 anhand von 344 Gesprächsverläufen. Zusätzliche Zeitprüfung für eine fehleranfällige Timererwartung im bisherigen Sprachtest.
- Offline-Bogen für die späteren 20 persönlichen Erstversuche mit lokalem Speichern und Fortsetzen. [Bericht und Abnahmegrenzen](docs/STAND-v0.2.3-19.md).

## v0.2.3 · Arbeitsstand 18

- Bei einer neuen eigenständigen Frage zu persönlichen Geräten oder zum Raumklima eine unpassende Rückfrage beenden. Eine ungeklärte Richtung bleibt ohne Schaltwirkung.
- Bei der Geräteauswahl den ausdrücklich erfragten Akkustand oder Ladezustand erhalten. Fehlversuche verlängern die Frist nicht.
- 90 neue Haupttests, zusätzliche Prüfung der Modellrollen und weniger gleichzeitig belegter temporärer Speicher im Green-Labor. [Ergebnisse und Einschränkungen](docs/STAND-v0.2.3-18.md).

## v0.2.3 · Arbeitsstand 17

- Deutsche Geräteauswahl, Rückfragen zu Messreihen und vorsichtige Richtungsabfrage für Leuchten verbessert.
- 128 zusätzliche Haupttests und eine Dialogprobe mit Themenwechseln. [Prüfbericht](docs/STAND-v0.2.3-17.md). Keine Freigabe.

## v0.2.3 · Arbeitsstand 16

- Timer und Schaltaufträge auch ohne diktierte Satzzeichen gezielter stornieren und den Bezug unmittelbar vor der Änderung kontrollieren.
- Bei einer eindeutig erkannten Testleuchte die Richtung erneut erfragen. Eine bloße Zustimmung löst keine Schaltung aus.
- Gerätefragen von der Selbstauskunft trennen, genannte Tage für die Verlaufsrückfrage berücksichtigen und eine Wissensantwort direkt vertiefen.
- 130 zusätzliche Haupttests und zusätzliche Sprachproben im [Standbericht](docs/STAND-v0.2.3-16.md). Nur für interne Tests.

## v0.2.3 · Arbeitsstand 15

- Verneinung und ausdrücklichen Planabbruch im selben Gespräch getrennt geprüft.
- Testserver übernimmt seinen gebundenen Port. Authentifizierung und Vorschau bleiben vollständig geprüft.
- [Sprachvergleich, Modellbericht und Befunde](docs/STAND-v0.2.3-15.md). Interner Teststand.

## v0.2.3 · Arbeitsstand 14

- Die deutsche Wortkorrektur schützt die Schaltrichtung und den Anfang des Verbstamms auch bei Kurzformen und höflicher Anrede. Verwechselbare Wörter dürfen keine Schaltung und keinen Bestätigungsauftrag erzeugen.
- Bei vollständiger und eindeutiger Raum- und Lampenangabe kann die vorhandene Lichterkennung weiterhin einen eindeutigen Buchstabentausch verarbeiten.
- Gruppenfragen unterstützen kombinierte Raum- und Antwortwechsel. Raumangaben bleiben bei den geprüften Lesefragen im lokalen Abgleich. Der Interpreter darf nur strukturierte Vorschläge abgeben.
- Steckdosen melden einen Schaltzustand mit Hinweis auf die Aussagegrenze. Das Green-Labor enthält 1.362 Vorprüfungen.

[Prüfbericht und offene Punkte](docs/STAND-v0.2.3-14.md)

## v0.2.3 · Interner Arbeitsstand 13

„Und welche genau?“ und „Wie viele davon?“ können sich auf die zuletzt abgefragte Gerätegruppe beziehen. Bei unklarer Schaltrichtung verlangt FRIDAY einen neuen Auftrag. Im Vergleich gelangen 52 von 64 zusätzlichen Schritten. Die übrigen zwölf sind dokumentiert.

**Nur für ein getrenntes Testsystem.** Die vollständige Wiederholungsprüfung nach der letzten Korrektur, reale Gemma und Home Assistant Green stehen aus.

[Prüfstand](docs/STAND-v0.2.3-13.md) · [Sprache](docs/SPRACHE-v0.2.3-13.md) · [Matrix](docs/MATRIX-v0.2.3-13.md) · [Speichern und Rücksicherung](docs/SPEICHERN-v0.2.3-11.md) · [Green-Labor](docs/GREEN-v0.2.3-13.md)

## v0.2.3 · Arbeitsstand 12

- Deutsche Gruppenfragen können beim Raumwechsel die Geräteart, den Zustand und die gewünschte Antwortform übernehmen. Zuordnung, Leserechte und Messwerte werden neu geprüft.
- Der lokale Interpreter darf bei passenden Gruppenfragen eine Anzahl, Aufzählung oder Existenzfrage vorschlagen. FRIDAY ersetzt für diesen Weg den Bereichsnamen durch einen Platzhalter. Abweichende Vorschläge führen zur Rückfrage.
- Einzelne Umlaute und getrennte Wörter werden in ausgewählten grammatischen Positionen erkannt. Bei unklarer Schaltrichtung bittet FRIDAY um einen vollständigen neuen Auftrag.
- 95 neue Funktionsprüfungen, 1.153 Fälle im Green-Labor und ein zusätzlicher lokaler Modelltest für Gruppenfragen. Bei der erweiterten Sprachprobe sind 11 von 32 Gruppenaufgaben offen.
- [Prüfbericht](docs/STAND-v0.2.3-12.md) · [Sprachbericht](docs/SPRACHE-v0.2.3-12.md) · [Abnahmematrix](docs/MATRIX-v0.2.3-12.md)

## v0.2.3 · Arbeitsstand 11

- Admins können Anrede und Antwortstil im FRIDAY-Panel dauerhaft speichern. Getrennte Rückmeldungen für Stil und Gedächtnis. Neue Sitzungskennung beim Start der Integration zum Schutz vor alten Einstellungsansichten.
- Sichtbare Speicheraktionen in der Geräteverwaltung, bei Gruppen, automatischen Freigaben, Recherche und Gewohnheiten. Sicherheitsabfragen bleiben erhalten.
- Deutsche Tippfehler in Satzteilen vor und nach einem eindeutigen Lampennamen, Anrede vor einem Folgeauftrag und kurze relative Lichtänderungen. Kein Wechsel der Standardanrede.
- 88 zusätzliche Haupttests. Die Green-Vorprüfung umfasst 1.058 Fälle. Browserprüfung über den echten WebSocket mit Neustart auf beiden HA-Testversionen.
- [Bedienung](docs/SPEICHERN-v0.2.3-11.md) · [Sprachbericht](docs/SPRACHE-v0.2.3-11.md) · [Prüfbericht](docs/STAND-v0.2.3-11.md)

## v0.2.3 · Arbeitsstand 10

- Restzeit für benannte und zuvor erwähnte Timer über einen eigenen Lesepfad ermitteln. Die Prüfung umfasst aktuelle Freigaben, Identität, Ablauf, konkurrierende Namen und pausierte Timer.
- Deutsche Fragen nach Dimmstufe und Lichtfarbe ergänzen. Kleine Helligkeitsänderungen bleiben an eine eindeutig gesteuerte Lampe gebunden. Zusätzliche Korrektur von Schreibfehlern in reinen Lesefragen.
- 134 neue Haupttests. Die Green-Vorprüfung umfasst 970 Fälle. Reproduzierbare Sprachprobe mit acht Testwohnungen und 2.750 Schritten pro Startwert.
- [Sprachbericht](docs/SPRACHE-v0.2.3-10.md) · [Prüfbericht](docs/STAND-v0.2.3-10.md) · [Green und Rückweg](docs/GREEN-v0.2.3-10.md)

## v0.2.3 · Arbeitsstand 09

- Deutsche Fragen zu Helligkeit und Farbtemperatur gemeinsam aus einem aktuellen Zustand beantworten. Schaltbezug nach passender Rückfrage erhalten.
- Kleine relative Anpassungen und absolute Helligkeitswünsche anhand des Originaltexts und einer einzelnen aktuellen Referenz prüfen. Geänderte Vorschläge benötigen ein neues Ja innerhalb der unveränderten Frist.
- 200 zusätzliche reguläre Tests. Die Green-Vorprüfung umfasst 836 Fälle. Eine optionale HTTP-Prüfung mit 45 Aufgaben ist vorbereitet. Die zusätzliche Sprachprobe führt elf offene Fälle auf.
- [Sprachbericht](docs/SPRACHE-v0.2.3-09.md) · [Prüfbericht](docs/STAND-v0.2.3-09.md) · [Green und Rückweg](docs/GREEN-v0.2.3-09.md)

## v0.2.3 · Arbeitsstand 08

- Zustandsfragen mit eingebettetem „ob“, verkürzte höfliche Bitten, Partikeln und Rückbezüge auf eine einzelne Lampe verbessert.
- Bei weiteren Restzeitfragen den zuletzt genannten Timer über den bestehenden Scheduler lesen.
- Ein ausdrücklich angegebener absoluter Helligkeitswert kann als lokale Referenz an den Interpreter gehen. Die Ausführung erfolgt erst nach gesonderter Zustimmung und erneuter Prüfung.
- 129 neue reguläre Tests und eine zusätzliche Sprachprobe in acht synthetischen Wohnungen. Die Vorprüfung der Green-App umfasst 636 Fälle.
- [Sprachbericht](docs/SPRACHE-v0.2.3-08.md) · [Prüfbericht](docs/STAND-v0.2.3-08.md) · [Green und Rückweg](docs/GREEN-v0.2.3-08.md)

## v0.2.3 · Arbeitsstand 07

- Benannte Änderungen von Feuchte und CO₂ können negativ sein. Die Prüfung absoluter Werte bleibt erhalten. Bei Zeitmustern wird der Fehlanteil sichtbar.
- Lokale Datumsrechnung berücksichtigt die Zeitumstellung. Bereiche und einseitige Grenzen dienen nicht als exakte Vergleichswerte.
- Fortsetzungen mit aktivem Erzählkontext und echte Gerätebefehle werden getrennt verarbeitet.
- Die Wikipedia-Vorschau erkennt kurze Suchaufträge. Eine unmittelbare Altersfrage kann lokal die bestätigte Quelle nutzen. Nach einer Namenskorrektur werden die Zustimmungen erneut eingeholt.
- Das Green-Labor umfasst 507 Vorprüfungen. Ein separates Werkzeug zählt unabhängig bewertete Sprachfälle und kennzeichnet fehlende, falsche und unsichere Ergebnisse.
- [Prüfbericht](docs/STAND-v0.2.3-07.md) · [Sprachabnahme](docs/SPRACHABNAHME-v0.2.3-07.md) · [Green und Rückweg](docs/GREEN-v0.2.3-07.md)

## v0.2.3 · Arbeitsstand 06

- R23-10 sichert höfliche Timerfolgen an Auftrag, Konto, Gespräch und Zeitgrenze.
- R23-11 ergänzt lokale Vorlieben, bevorzugte Anrede und gezielte Auswahl bei mehreren eigenen Notizen.
- R23-12 und R23-13 trennen abgeleitete Werte und Sollwerte von Raumwerten und halten die Quelle beim Wechsel zum höchsten Messwert fest.
- Die Green-App prüft jetzt 452 Fälle. Keine Änderung der Leistungsgrenzen oder der GitHub-Testmatrix.
- [Prüfbericht](docs/STAND-v0.2.3-06.md) · [Green und Rückweg](docs/GREEN-v0.2.3-06.md)

## v0.2.3 · Arbeitsstand 05

- Das eigene Telefon und Tablet unterstützen verkürzte Akkufragen im privaten Textchat, eine gerätebezogene Folgefrage zur Übersicht und die getrennte Auswertung von Batteriestatus und Ladeart. Widersprüche und fehlende Messungen werden ausdrücklich benannt.
- Die Oberfläche zeigt dem Eigentümerkonto konkrete Hinweise zu eigener HA-Person, aktivem Tracker, Rechten, Messrolle und Datenalter. Ein Vorschlag setzt keine Rechte. Für einzelne Kalendertage gibt es eine lokale, einwilligungsgebundene Abfrage belegter Heimkehrzeiten.
- 48 zusätzliche Funktionstests, 367 Vorprüfungen im getrennten Green-Labor und ein zusätzlicher Sprachtest mit sechs Dialogen. Vier dieser Dialoge bleiben offen.
- [Prüfbericht](docs/STAND-v0.2.3-05.md) · [Abnahmematrix](docs/MATRIX-v0.2.3-05.md) · [Green und Wiederherstellung](docs/GREEN-v0.2.3-05.md)

## v0.2.3 · Arbeitsstand 04

- Getrennte Freigabe für automatisch lesbare Haushaltszustände im Eigentümerkonto, sichtbare Ausschlüsse und Vorrang für Sperren. Fragen zu Räumen und Gruppen unterscheiden unbekannte Zustände und Sammelmeldungen.
- Beide Core-Versionen nutzen je einen eigenen pip-Cache und zwei Testprozesse. Zeitkritische Messungen bleiben getrennt. 37 neue Prüffälle ergänzen das Green-Labor.
- [Messungen und offene Punkte](docs/STAND-v0.2.3-04.md) · [Anleitung für Green](docs/GREEN-v0.2.3-04.md)

## v0.2.3 · Arbeitsstand 03

- [Home Assistant Green](docs/GREEN-v0.2.3-03.md) ersetzt den Pi als Abnahmehardware. Separate lokale HAOS-App mit 282 Vorprüfungen, Vergleichsmessungen, Ressourcen- und Langzeittests.
- Zwei im Hauptlauf entdeckte Regressionen bei persönlichen Timeraktionen und Helligkeitsrückfragen korrigiert. [Prüfstatus](docs/STAND-v0.2.3-03.md)

## v0.2.3 · Arbeitsstand 02

- Lichtfolgen unterscheiden absolute und relative Helligkeit. Eine persönliche Rückfrage zur Lichtfarbe liest den aktuellen HA-Farbmodus. Nummerierte Lichtnamen mit einem Buchstabenfehler benötigen eine Bestätigung.
- Die Geräteklasse fließt in die TV-Auswahl ein. Native Lautstärkeschritte sind von berechneten Ersatzwerten getrennt. Nur eine passende Rückmeldung bestätigt den Schritt.
- Eigene Timer unterstützen ein nachgestelltes Thema, eine gebundene Nachfrage zur Dauer und die Auswahl aus den angezeigten Einträgen. Das Speichern prüft Berechtigung und Fälligkeit erneut.
- Neue synthetische Dialoge, aktualisierter Pi-Vortest und [Prüfbericht](docs/STAND-v0.2.3-02.md). Keine neue Berechtigung und keine Änderung der Ressourcen- oder Sicherheitsgrenzen.

## v0.2.3 · Arbeitsstand 01

- Der Interpreter kann einen lokalen Auftrag auch ohne Treffer in der bisherigen Auswahlliste vorschlagen. Der Router bindet Geräte an die aktuelle Anfrage und prüft die Rechte erneut.
- Höfliche Bitten, vorangestellte Ziele und kurze Grüße funktionieren in weiteren deutschen Varianten ohne Modell.
- Die lokale Suche erkennt eigene bestätigte Fakten nach ihrem Schlüssel. Eine eindeutige eigene Timerrestzeit und aktuelle Anwesenheit können ohne Modell abgefragt werden.
- Die Diagnose unterscheidet Modellrollen. Neue Tests decken unter anderem Rechteentzug, unzulässige Vorschläge, Wiederholungen und Neustarts ab.
- Datenformat, Domain und Leistungsgrenzen bleiben erhalten. [Bericht und offene Abnahme](docs/STAND-v0.2.3-01.md).


## Arbeitsstand 32 mit CI-Korrektur

- Gitleaks behandelt nur die bestätigte Prüfsummenzeile von `access.py` in den 25 historischen Prüfberichten 08 bis 32 als Fehlalarm. Alle Standardregeln bleiben aktiv.
- Die Paketprüfung nimmt die Konfiguration in künftige Quellarchive auf. Die Integration, alle bestehenden Prüfberichte, Testfälle und Grenzwerte bleiben unverändert.
- [Ursache, Upload und Gegenproben](docs/CI-FIX-v0.2.2-32.md)

## Arbeitsstand 32

- Unmittelbar nach Erstellung eines eigenen, eindeutigen und unbenannten Timers erkennt FRIDAY den ausdrücklich verlangten Abbruch nach einer verneinten Wunschaussage. Das Abbruchverb selbst darf nicht verneint sein. Berechtigung und unveränderter Timer werden unter der Auftragssperre geprüft.
- 43 weitere Haupttests decken Abbrüche, Kontext- und Rechtewechsel sowie gültige und ungültige Farbtemperaturzustände ab. Die bisherige Istwertprüfung bleibt erhalten.
- Eine getrennte Prüfung verifiziert 25 Timerlöschungen und ihre Belege in der älteren Sprachreihe. Die ursprünglichen Bewertungen, Grenzwerte und bisherigen Tests bleiben erhalten.
- [Docker-Testablauf mit Rückweg](docs/PI-DOCKER-v0.2.2-32.md) und [Abnahmestand](docs/FREIGABE-v0.2.2-32.md). Keine neue Funktion, Datenmigration oder öffentliche Freigabe.

## Arbeitsstand 31

- FRIDAY lässt die vorhandene Identifizierungsaufgabe für reguläre Anfragen im nächsten Durchlauf der HA-Ereignisschleife starten. Die Kontoprüfung wird vor dem Zugriff auf den Gesprächszustand erneut abgesichert. Stopp behält seinen direkten Start und benötigt weiterhin eine erfolgreiche Identifizierung.
- Der Wiederholungsschutz vergleicht den aktuellen Zeitpunkt direkt mit dem Ablaufzeitpunkt. Bei bestimmten Zeitstempeln konnte die bisherige Subtraktion den Grenzpunkt von 120 Sekunden um einen Rundungsschritt überschreiten. Die Vorschau bei vollem Speicher und die endgültige Zulassung verwenden jetzt denselben Grenzpunkt.
- Acht neue Funktionsprüfungen und ein Vergleich mit 64 unmittelbar aufeinanderfolgenden Anfragen ergänzen die unveränderten bisherigen Tests. Alle Zeit-, Kapazitäts- und Sicherheitsgrenzen bleiben erhalten.

[Testergebnisse](docs/TESTBERICHT-v0.2.2.md#arbeitsstand-31) · [Leistung](docs/LEISTUNG-v0.2.2-31.md) · [Freigabestand](docs/FREIGABE-v0.2.2-31.md)

## Arbeitsstand 30

- Bei unveränderten Gerätedaten entfällt das erneute Anlegen der unveränderlichen Beschreibung. FRIDAY berücksichtigt alle 17 Felder einschließlich der Assist-Freigabe. Bei Geräten ohne Labels entfallen die leeren Mengen für die Zusammenführung von Labels.
- Neue Tests prüfen Änderungen vor der nächsten Katalogaktualisierung und den Entzug der HA-Steuerberechtigung, während eine Schaltung wartet. Der Zeitvergleich erfasst die Abfrage der Gerätedaten, die Berechtigungsprüfung und die Zustandsverarbeitung getrennt.
- Die bisherigen Kapazitätsgrenzen, Abnahmekriterien, Sprachtests und Prüfwerkzeuge bleiben unverändert.

[Prüfergebnisse](docs/TESTBERICHT-v0.2.2.md#arbeitsstand-30) · [Zeitvergleich](docs/LEISTUNG-v0.2.2-30.md) · [Offene Nachweise](docs/FREIGABE-v0.2.2-30.md)

## Arbeitsstand 29

- FRIDAY erkennt direkte englische Wünsche zum Ein- und Ausschalten einer eindeutig benannten Leuchte. „It“ setzt genau eine passende, zuletzt gesteuerte Leuchte im selben Gespräch voraus.
- In der Kapazitätsprüfung erhalten direkte Schaltwünsche wie „Ich möchte, dass du das Fensterlicht einschaltest“ denselben Vorrang wie ein Imperativ. Der normale Weg zur Prüfung von Gerät, Berechtigung und Wiederholung bleibt erhalten.
- Der neue Zusatzversuch kombiniert eine belegte Modellwarteschlange mit 512 belegten Wiederholungsplätzen, einem Stopp und der Erholung nach Ende der Last.

[Entwicklungstests](docs/TESTBERICHT-v0.2.2.md#arbeitsstand-29) · [Sprachprüfung](docs/SPRACHTEST-v0.2.2-29.md) · [Lastvergleich](docs/LEISTUNG-v0.2.2-29.md)

## Arbeitsstand 28

- Ein [gemeinsamer Prüflauf](tools/check_pi.py) startet die vorhandenen Versuche nacheinander. Er speichert nach jedem Schritt einen lesbaren Bericht und die Messwerte für die weitere Auswertung. Fehlgeschlagene Läufe bleiben enthalten.
- Die Auswertung trennt die HA-Verzögerung vom eigenen Zeitlimit für Abfragen bei 8.000 Freigaben. Die zusätzliche Einzelmessung protokolliert die Zahl der geprüften Kandidaten und gleichzeitig beobachtete Speicherbereinigungen.
- Der vollständige Funktionstest der Verwaltungskorrektur aus Stand 27 bestand auf beiden geprüften HA-Versionen. Die bisherige Integration, alle bestehenden Prüfskripte und die Grenzwerte blieben unverändert.

[Last und Messwerte](docs/LEISTUNG-v0.2.2-28.md) · [Testumfang](docs/TESTBERICHT-v0.2.2.md#arbeitsstand-28) · [Testsystem vorbereiten](docs/Pi-Vergleich-v0.2.2.md#vergleich-für-stand-28)

## Arbeitsstand 27

- Beim Öffnen der persönlichen Adminansicht kann eine vorgemerkte Aktualisierung des Gerätekatalogs zuerst abschließen. Die Wartezeit ist auf 500 ms begrenzt. Es gibt keine automatische Wiederholung eines Schreibvorgangs.
- Eine zusätzliche Testreihe erfasst die zeitliche Überschneidung von Verzögerungen mit Aufrufen und Speicherbereinigungen. Eine getrennte Kontrolle entlädt FRIDAY in allen Messphasen.
- Die bisherigen Grenzwerte und Testskripte blieben unverändert. Die kurzen Lastvergleiche schwankten stark.

[Vergleichsmessungen](docs/LEISTUNG-v0.2.2-27.md) · [Testumfang](docs/TESTBERICHT-v0.2.2.md#arbeitsstand-27)

## Arbeitsstand 26

- Bei einfachen Textantworten kann Home Assistant die bereits vorhandenen Anzeigefelder erneut verwenden. Es bleiben alle Gesprächsbeiträge sichtbar. Private Kontextmarkierungen und gestreamte Antworten verwenden weiter den bisherigen Weg.
- Das Gesprächsfenster zählt den Speicherbedarf unveränderlicher Paarverweise beim Einfügen und Verdrängen mit. Bevor FRIDAY wegen der Speichergrenze einen Auftrag ablehnt oder Kontext entfernt, rechnet es bei Bedarf exakt nach.
- Bei Verlaufsabfragen blockieren bereits abgeschlossene Datenbankaufträge keine freien Plätze mehr. Zwei laufende Abfragen belegen weiterhin beide Plätze.
- 16 neue Funktionstests prüfen Anzeige, Kopieren, JSON-Ausgabe, Kontextgrößen und tatsächliche Auslastung der Verlaufsdatenbank. Zusätzliche Messungen trennen die Kosten für FRIDAY und die Anzeige des HA-Verlaufs.

[Messungen](docs/LEISTUNG-v0.2.2-26.md) · [Testumfang](docs/TESTBERICHT-v0.2.2.md#arbeitsstand-26)

## Arbeitsstand 25

- Ein ausdrücklicher Schaltauftrag mit „dass du“ kann eine eindeutig benannte und freigegebene Leuchte direkt schalten. Bei einer passenden einzelnen Lichtreferenz funktioniert auch „Die bitte gleich wieder ausmachen“.
- Bei widersprüchlichen Timerwünschen nennt FRIDAY den betroffenen Timer und bittet um einen eindeutigen Abbruchbefehl. „Ja“ allein beendet ihn nicht. Die 30 Sekunden laufen auch bei wiederholter Rückfrage weiter.
- 53 zusätzliche Prüfungen decken unter anderem Zitate, Verneinungen, entzogene Rechte, doppelte Zustellung und konkurrierende Gespräche ab. Die bisherigen Testfälle und Grenzwerte bleiben unverändert.

[Testergebnisse](docs/TESTBERICHT-v0.2.2.md#arbeitsstand-25) · [Sprachprüfung](docs/SPRACHTEST-v0.2.2-25.md) · [Lastversuche](docs/LEISTUNG-v0.2.2-25.md)

## Arbeitsstand 24

- Die Restzeit in Assist und im Bedienfeld zählt erst nach einer vollen Sekunde herunter. Pausieren und Fortsetzen verwenden weiterhin den genauen Wert.
- Wiederholte Restzeitfragen belegen auf Dauer weniger Plätze für Aktionen. Bei einem vollständig belegten Wiederholungsspeicher darf FRIDAY für einen vorrangigen Auftrag eine bereits abgeschlossene Leseanfrage kompakter speichern. Der Wiederholungsschutz bleibt dabei erhalten.
- 18 neue Prüfungen ergänzen den [Pi-Test](docs/Pi-Vergleich-v0.2.2.md#kapazitätsprüfung-für-stand-24). Eine gesonderte Messung zeigt den Aufwand langer HA-Gesprächsverläufe.

[Prüfbericht](docs/TESTBERICHT-v0.2.2.md#arbeitsstand-24) · [Messwerte und Grenzen](docs/LEISTUNG-v0.2.2-24.md)

## Arbeitsstand 23

- Das am längsten ungenutzte, abgeschlossene Gespräch kann einem neuen Gespräch Platz machen. Aktive und wartende Anfragen, Bestätigungen und offene Fragen sind ausgenommen.
- Eine Anfrage belegt vor jeder Ausführung einen geschützten Eintrag. Erst nach bestimmten rein lesenden Ergebnissen kann FRIDAY ihn kompakter speichern. Der Schutz für Aktionen, externe Dienste und unklare Fälle bleibt erhalten.
- Für lokale Aufgaben und Stopp gibt es reservierte Kapazitäten. Die Diagnose zählt Ablehnungsgründe getrennt.
- Elf neue Funktionsprüfungen, ein Speichervergleich und ein [Prüfbefehl für den Pi](docs/Pi-Vergleich-v0.2.2.md#kapazitätsprüfung-für-stand-23) ergänzen den unveränderten Spitzenversuch.

[Prüfbericht](docs/TESTBERICHT-v0.2.2.md#arbeitsstand-23) · [Messwerte und Grenzen](docs/LEISTUNG-v0.2.2-23.md)

## Arbeitsstand 22

Bei vollem Wiederholungsschutz beantwortet FRIDAY abgewiesene direkte Textanfragen ohne einen weiteren Eintrag im HA-Gesprächsverlauf. Der Aufrufer erhält die lokalisierte Rückmeldung. Für laufende Assist-Dialoge und Geräte bleibt die normale Ausgabe erhalten. Wird während der Anmeldung ein Platz frei, prüft FRIDAY die Berechtigung vor der Ausführung erneut. Die bereits verbrauchte Zeit zählt weiter. Die Kapazitätsgrenzen und die Sperrfrist bleiben gleich.

[Prüfbericht](docs/TESTBERICHT-v0.2.2.md#arbeitsstand-22) · [Lastmessungen](docs/LEISTUNG-v0.2.2-22.md)

## Arbeitsstand 21

Bei eindeutigen CO₂-, Temperatur- und Feuchtefragen grenzt FRIDAY die Suche anhand der Geräteklasse ein. Für die Anzeige der Steuerfunktion werden reine Lesesensoren in großen Verzeichnissen übersprungen. Aktuelle Werte, Identitäten und Rechte werden weiter bei der Anfrage geprüft. Die neuen Gruppen liegen nur im Arbeitsspeicher.

Ein zweites Fenster kann die zuvor gespeicherte Wartezeit nicht mehr unbemerkt überschreiben. Bei veralteten Einstellungen für Wartezeit oder Gewohnheitskategorien erhalten berechtigte Personen einen Hinweis zur Aktualisierung. [Prüfbericht und offene Punkte](docs/TESTBERICHT-v0.2.2.md#arbeitsstand-21)

## Arbeitsstand 20

Timer verstehen mehr Start-, Pausen- und Abbruchwünsche. Bei mehreren laufenden Timern löst ein relativer Zeitbezug eine Auswahl aus. Verzögerte Lichtaufträge behalten die gewünschte Frist. Die Helligkeit wird vor einer Absenkung erneut geprüft. Bei Geschichten bleiben Änderungen an den vorherigen Text gebunden. Eine Suchvorschau mit höflicher Einleitung bewahrt den angefragten Begriff und erfordert weiterhin eine Freigabe.

In der zweiten Sprachprüfung gelangen 315 von 324 deutschen und 63 von 66 englischen Einzelanfragen. [Prüfbericht und offene Punkte](docs/TESTBERICHT-v0.2.2.md#arbeitsstand-20)

## Arbeitsstand 19

Fragen nach dem aktuellen Lichtzustand benötigen bei eindeutigem Namen weniger Verarbeitungsschritte. Bei einem Raumwechsel kann FRIDAY dieselbe Messgröße neu abfragen. Rückfragen zu Helligkeit, Farbtemperatur, Ladestatus und Werten des eigenen Geräts werden besser erkannt. Eine fehlende Gerätezuordnung bei einer Lichtfrage wird lokal geklärt.

In der zweiten Sprachprüfung gelangen 279 von 324 deutschen Einzelanfragen. Die Produktivfreigabe bleibt wegen der offenen Sprachfälle, der Lastgrenzen und ausstehender Realtests offen. [Ergebnisse und Einschränkungen](docs/TESTBERICHT-v0.2.2.md#arbeitsstand-19)

## Arbeitsstand 18

FRIDAY versteht weitere Befehle zum Schalten, Dimmen und Einstellen der Farbtemperatur. Eine Rückfrage zu gleichnamigen Leuchten kann über den angebotenen Raum beantwortet werden. Ändert sich das Geräteverzeichnis vor der Auswahl, kann FRIDAY eine neue Anfrage verlangen. Für offene Schaltpläne gibt es weitere Möglichkeiten zur Rücknahme.

Im zweiten Sprachtest gelangen 243 von 324 deutschen Einzelanfragen. Bei Schaltbefehlen stieg die Zahl von 12 auf 47 von 54. Die Produktivfreigabe bleibt wegen der Sprachqualität, Überlast und ausstehender Realtests offen. [Ergebnisse und Einschränkungen](docs/TESTBERICHT-v0.2.2.md#arbeitsstand-18)

## Arbeitsstand 17

FRIDAY berechnet weitere frei formulierte Aufgaben lokal, behält nach einer Helligkeitsfrage den Bezug zur ausgewählten Leuchte und trennt bei Wikipedia das Stichwort vom Suchauftrag. Vor dem Versand des Suchbegriffs ist weiterhin eine ausdrückliche Zustimmung erforderlich. Timer verstehen weitere Zeitangaben und fragen bei mehreren passenden Einträgen nach.

Im zweiten Sprachtest gelangen 193 von 324 deutschen Einzelanfragen und 500 von 500 Dialogschritten. Die Produktivfreigabe bleibt wegen der Sprachqualität, einer Zeitüberschreitung, Überlast und ausstehender Realtests offen. [Ergebnisse und Einschränkungen](docs/TESTBERICHT-v0.2.2.md#arbeitsstand-17)

## Arbeitsstand 16

**Prüfbuild vom 13. Dezember 2026. Die Freigabe bleibt offen.** [Sprachtest und Einzelbelege](docs/SPRACHTEST-v0.2.2-16.md) · [Leistung und Prüfprotokolle](docs/LEISTUNG-v0.2.2-16.md)

FRIDAY trennt die Akkuladung vom laufenden Ladevorgang. Eine Frage nach Wetter oder anderen Geräten darf keine Daten des vorherigen Handys liefern. Bei einer nummerierten Auswahl werden auch Zahlwörter, Höflichkeitsformen und Namenskollisionen berücksichtigt. 51 von 70 neuen Fällen scheiterten mit Stand 15, alle 70 bestanden danach.

Auf beiden HA-Versionen bestanden vor der letzten Absicherung des Modellpfads je 1.231 Haupttests und 100 zusätzliche Fälle. Die Abdeckung lag bei 91,10 % unter 2026.11.3 und 91,09 % unter 2026.12.2, in den drei besonders geprüften Dateien jeweils bei 100 %. Nach der Absicherung bestanden je 96 gezielt wiederholte Prüfungen und die drei regulären Leistungstests. Im neuen Sprachversuch gelangen nach der Korrektur 98 von 324 deutschen Eingaben, 30 von 66 englischen und 340 von 500 Dialogschritten. Die 108 Negativfälle bestanden. Das reicht nicht zur Freigabe.


## v0.2.2 · Arbeitsstand 15 vom 13. Dezember 2026

Prüfstand für eine getrennte Testinstallation. [Testergebnisse](docs/TESTBERICHT-v0.2.2.md#arbeitsstand-15) · [Leistung](docs/LEISTUNG-v0.2.2-15.md) · [Sprache](docs/SPRACHTEST-v0.2.2-15.md)

- Auf eine nummerierte Frage nach dem Gerät oder Timer versteht FRIDAY unter anderem „Nr. 2“, „die zweite“ und „the second one“. Zitate und hochgestellte Ziffern in den geprüften Auswahlantworten lösen keine Schaltung oder Timeränderung aus.
- Bei Live-Fragen entfallen unnötige Suchen nach historischen Quellen. Die Schreibprüfung verwirft aussichtslose Kandidaten vor dem detaillierten Vergleich. Die Größenprüfung des Gesprächs zählt alle Felder und gemeinsam verwendete Werte weiterhin genau einmal.
- Neue Vergleichsmessungen trennen die CPU-Zeit für lokale Anfragen, die Aufbereitung des HA-Chatverlaufs und auffällige Aufrufe in der Ereignisschleife. Das Speicherformat, der Zugriffsschutz und die Grenzwerte bleiben unverändert.

## v0.2.2 · Arbeitsstand 14 vom 13. Dezember 2026

Prüfstand für eine getrennte Testinstallation. Die Sprachabnahme und die Messung am Raspberry Pi sind offen. [Testergebnisse](docs/TESTBERICHT-v0.2.2.md#arbeitsstand-14) · [Leistung](docs/LEISTUNG-v0.2.2-14.md) · [Bedienung](docs/BEDIENUNG-v0.2.2.md)

- Ein fragendes, zitiertes oder abgebrochenes Ja kann keine früher vorgeschlagene Aktion bestätigen. Nach einer verworfenen Bestätigung muss der Auftrag neu gestellt werden. Auch typografische Fragezeichen und Zitate nach kurzen Anreden werden erkannt.
- Fragen nach Lichtstärke, Farbtemperatur und Lautstärke beziehen sich auf das eindeutig zugeordnete Gerät. FRIDAY prüft Identität, Leserechte, Zustand und Wertebereich erneut. Bei einer ausgeschalteten Leuchte meldet FRIDAY den Aus-Zustand.
- Kurze Rückfragen zur Restzeit verwenden denselben Timer. Bei mehreren passenden Timern und einer allgemeinen Timerfrage verlangt FRIDAY eine Auswahl. Die Zeitangabe ändert keinen Timer.
- Zwei abwechselnd geführte Gespräche pro Testhaushalt prüfen Gerätezustände, Schaltaufrufe und Timerbelege. Der bisherige Sprachtest bleibt unverändert. Die Grenzwerte und das Speicherformat bleiben gleich.

## v0.2.2 · Arbeitsstand 13 vom 13. Dezember 2026

In Entwicklung. Bitte noch nicht produktiv installieren oder veröffentlichen. Die bekannte deutsche Sprachprüfung liegt bei 93,27 %. Die unabhängige Abnahme und der Pi-Test stehen aus. [Sprachprüfung](docs/SPRACHTEST-v0.2.2-13.md) · [Leistung und Lasttests aus Stand 08](docs/LEISTUNG-v0.2.2-08.md) · [Abnahme auf dem Testsystem](docs/ABNAHME-v0.2.2.md) · [Bedienung](docs/BEDIENUNG-v0.2.2.md) · [Update und Rückweg](docs/MIGRATION.md) · [Prüfstand und offene Arbeiten](docs/TESTBERICHT-v0.2.2.md)

- Eine doppelte Anfrage oder volle Wiederholungsliste belegt keinen zusätzlichen Gesprächsplatz mehr. Ein abgelehnter Kanalwechsel entwertet weiterhin ausstehende Bestätigungen. [Messwerte und Grenzen](docs/LEISTUNG-v0.2.2-13.md)
- Eine deutsche Wortendung auf „-glocke“ oder „-glocken“ kann bei einer Leuchte nach manueller Auswahl von „lock“ unterschieden werden. Keine automatische Übernahme, keine neue Freigabe über alte Identitäten.
- Persönliche Akkufragen ohne „mein“ erkennen den verifizierten Benutzer im Assist-Textchat. Bei gleichwertigen Geräten folgt eine Auswahl. Die Liste der Sensorarten bleibt von der Werteabfrage getrennt.
- Bei Lichtwünschen mit eindeutigem Anzeigenamen fragt FRIDAY vor der Schaltung nach. Zitate und Bedingungen gelten weiterhin nicht als Auftrag.
- Bei unveränderter Personenzuordnung werden die aktuellen Quellen gezielt geprüft. Die Zuweisung eines anderen Trackers oder der Entzug einer Freigabe führen weiterhin zu einer Neubewertung.
- Die Prüfung der Gesprächsabsicht nutzt einen Index der bekannten Wortbestandteile. Die Gewichtung bleibt erhalten. Der neue Index belegt zusätzlich rund 150 KiB im Test.
- Der vollständige Neuaufbau automatischer Freigaben erfolgt abschnittsweise. Veraltete Zwischenergebnisse werden verworfen. Die Identitätsprüfung verwendet für identische Eingaben einen auf 64 Einträge begrenzten Zwischenspeicher.
- Bei knappem RAM werden Diagnoseeinträge und ihre Größenangaben zusammen entfernt. Die Gesamtsumme wird beim Hinzufügen und Entfernen fortgeschrieben.
- Die [Lasttests](docs/LEISTUNG-v0.2.2-12.md) trennen den Betrieb mit und ohne FRIDAY, Diagnose, Modellserver und die Überlastprobe.
- Die Diagnose zeigt für aufgezeichnete Anfragen die Anzahl, den Median, p95 und den Höchstwert. Lokale Antworten und bestätigte Schaltungen haben eigene Grenzwerte. Beim Aktualisieren wird auch der Export um die Übersicht ergänzt.
- Bei vielen schnellen Zustandsänderungen kann FRIDAY bereits geprüfte Namen und einen passenden Weckzeitpunkt erneut verwenden. Berechtigungen und die Zuordnung zum Gerät prüft FRIDAY weiter bei der jeweiligen Anfrage.
- Auch nach einem bestätigten Lichtbefehl und bei nachgestelltem „stellen“ lässt sich eine unklare Einheit gezielt ergänzen.
- Bei einfachen Erinnerungen mit fehlender oder fehlerhafter Zeiteinheit fragt FRIDAY gezielt nach. Die Antwort muss zur Zahl passen. Ein Wechsel des Zustellziels verhindert die Speicherung über die alte Rückfrage.
- Nach dem Speichern nennt FRIDAY die Art des Auftrags, den Zeitpunkt oder die Ankunft und den vorgesehenen Zustellweg. Ein rein lokaler Timer ist als solcher erkennbar.
- Bei mehreren passenden Timern prüft FRIDAY vor dem Ändern erneut die angezeigten Einträge. Doppelte Namen lassen sich per Nummer unterscheiden. Ein bloßes „Ja“ kann bei der Auswahl keinen Timer löschen. Würde eine Verkürzung die Restzeit aufbrauchen, verlangt FRIDAY eine ausdrückliche Anweisung zum Beenden.
- Unvollständige Uhrzeiten und erkennbare zweite Zeitangaben in Erinnerungen können nicht mehr still als Teil der Nachricht übernommen werden.
- FRIDAY fragt bei bestimmten Lichtbefehlen, Timern und verzögerten Schaltungen nur nach der fehlenden oder unklaren Einheit. Eine Antwort mit einem anderen Wert setzt den ursprünglichen Befehl nicht um.
- Bei Zeitaufträgen zeigt die Geräteauswahl Nummer und Raum. Eine Umbenennung kann die Schaltung während der Rückfrage nicht auf ein Ersatzgerät umlenken. Ein ausdrücklich genannter Folgetag bleibt beim Ergänzen einer Uhrzeit erhalten.
- Ein entzogenes Recht, eine manuelle Zustandsänderung oder eine abgelaufene Rückfrage verhindern die Ausführung der alten Anweisung. Die Zeitgrenze wird auch nach dem Warten auf die Verarbeitung geprüft.
- FRIDAY grenzt eindeutige Zustandsfragen nach Bereich und Bereichsalias ein. Bei Umbenennung und Verschieben aktualisiert die Integration den Index. Eindeutige allgemeine Wissensfragen aus dem geprüften Themenkatalog benötigen keine vollständige Geräteliste.
- Das Kürzel pH wird als Messgröße erkannt. Begriffe wie „Photosynthese“, „Phase“ und „Phone“ lösen darüber keine pH-Abfrage mehr aus.
- Die freiwillige Diagnose zeigt zusätzlich Zeitanteile für Modellwarteschlange, Bereitschaftsprüfung, Dienstaufruf, Zustandsbestätigung und Textformatierung. Wartezeiten auf eine Webantwort zählen getrennt von der lokalen Verarbeitung.
- Zeitversetzte Lichtbefehle und der Abbruch eigener Aufträge erkennen weitere Formulierungen. Widersprüchliche Auslöser, Zitate, unsichere Maßeinheiten und getrennt geschriebene Verneinungen werden vor der Ausführung geprüft.
- Bei Folgefragen zu einem fremden Handy wird die bisherige Zuordnung zum eigenen Telefon nicht einfach übernommen.
- Schreibaufträge lassen sich überarbeiten. Eine wortgleiche Antwort ersetzt die letzte gültige Fassung im Gesprächsverlauf nicht.
- Natürliche Befehle und Rückfragen berücksichtigen zusätzliche deutsche und englische Formulierungen. Die Erkennung prüft bekannte Gerätenamen, Verneinungen, Zahlen und uneindeutige Ziele.
- Timer erkennen weitere Formulierungen für Pause, Restzeit und Abbruch. Mehrdeutige Wörter dürfen keine Zeitaufträge ändern.
- Rechen- und Umrechnungsfragen unterstützen ausgeschriebene Zahlen und Folgeaufträge. Die Recherche erkennt weitere Formen öffentlicher Sachfragen und zeigt den konkreten Wikipedia-Suchbegriff zur Bestätigung an.
- Fremde Gerätenamen und unklare Besitzangaben dürfen keine allgemeine Batterieabfrage auslösen. Vor dem bestätigten Wikipedia-Abruf werden aktuelle Companion-Namen erneut geprüft.
- Mehrdeutige Vorzeichen, Prozentangaben und Auswahlnummern werden vor der Normalisierung abgefangen.
- Neue Timer und Erinnerungen binden das persönliche Ziel an die gewählte Registrierung. Die Ansicht zeigt den zuletzt tatsächlich genutzten Weg, den privaten Ersatzweg und Gründe für ausgebliebene oder unklare Meldungen.
- Die Diagnose unterscheidet technische Antwort, Rückfrage, Speicherung und beobachtete Zustandsänderung. Bei persönlichen Sensoren werden Messrolle und Quellenanzahl erfasst.
- Die manuelle und automatische Modellwartung setzen eine bestätigte exklusive Servernutzung voraus. Mehrdeutige Statusantworten, belegte Warteschlangen und ein Versionswechsel beim Nachweis verhindern eine positive Rückmeldung.
- Das Prüfwerkzeug für den Versionswechsel startet 0.2.1 und 0.2.2 aus vollständigen ZIPs mit synthetischen Daten und prüft auch den Rückweg.
- Eigene Ankunft nutzt frische, datierte Positionsmessungen verknüpfter und freigegebener Tracker. Die HA-Person liefert die Zuordnung zum Konto. Fehlende Rechte, nicht belegte Übergänge und Konflikte haben eigene Antworten.
- Laufzeit und Einschalthäufigkeit berücksichtigen lokale Tagesgrenzen, Ausnahmedaten, vorherige Zustände und Zeitumstellungen. Details nennen Quelle, Zeitraum und Methode. Stark schwankende Werte bleiben eine statistische Auskunft.
- Die Oberfläche zeigt bestätigte Statistiken mit Stichprobenumfang. Auch nach einer Sperre kann das eigene Konto seine gespeicherten Gewohnheiten löschen.
- „Heute Nacht“ und „Modus Nacht“ werden als Zeitangabe bzw. Modus erkannt. Eine mögliche Verneinung vor einem Schaltbefehl bleibt gesperrt.
- Übersicht und Details verwenden dieselbe Companion-Registrierung. Die Oberfläche unterscheidet deaktivierte Sensoren, fehlende Leserechte und Konflikte der Kontozuordnung.
- Typische Tippfehler bei Geräteklassen, Zählfragen und kurzen Stilwünschen werden auf das jeweilige Wort begrenzt ausgewertet. Unscharfe Schaltziele erfordern Bestätigung oder Auswahl.
- Verlauf und aktuelle Messungen berücksichtigen die zuletzt ausdrücklich gewählte Messgröße. Technische Sensoren werden bei allgemeinen Raumtemperaturfragen ausgefiltert.
- Der lokale Interpreter wählt zwischen vorgegebenen Bedeutungen. Ein gemeinsames Budget begrenzt Modellaufrufe und Wiederholungen.
- Umrechnungen übernehmen bei direkten Folgefragen die Zieleinheit. Der Vergleich zweier eindeutiger früherer Werte berücksichtigt Einheiten und Rundung.
- Die Wikipedia-Suche fragt bei einem fehlenden Treffer nach einer Korrektur. Jeder neue Begriff erfordert erneut eine konkrete Bestätigung. Unvollständige Auszüge werden nicht mehr mitten im Satz vorgelesen.

## Vorversionen

## v0.2.1 · Privater Testbuild vom 12. Dezember 2026

- Die Oberfläche bündelt die Einstellungen in sechs Bereichen. Vorschau, Filter und Hinweise auf ungeklärte Geräte erleichtern die Bestandsübernahme. Persönliche Konten sehen die für sie verfügbaren Bereiche.
- Die Gerätefunktion eines Schalters kann getrennt vom Steuerrecht gepflegt werden. Eine Gruppenaktion berücksichtigt die vorhandenen Fähigkeiten und Rechte. Bei unerwartetem Zustand lässt sich ein Ein- oder Aus-Befehl einmal bewusst wiederholen.
- Companion-Zuordnungen unterscheiden fehlende Registrierungsdaten, widersprüchliche Konten, fehlende Leserechte und nicht verfügbare Sensoren. Persönliche Akkuanfragen bleiben lokal.
- Eine historische Auswahl behält Zeitraum und Auswertung. Folgefragen nach Zeitstempel, Tagesmittel und anderem Tag prüfen die Quelle erneut. Die neuen Gewohnheitsbereiche für Geräte und eigene Ankunft erfordern eine eigene Freigabe.
- Dialoge unterscheiden kreative Änderungen, persönliche Erinnerungen, Faktenvergleiche und offene Rückfragen. Die öffentliche Recherche zeigt den Suchbegriff vor der Übertragung und unterscheidet Netzwerk- und Ergebnisfehler.
- Optionale lokale OlliteRT-Wartung mit manueller Bestätigung, täglicher Planung und begrenzter Fehlerbehandlung. Auch vorhandene Stoppskripte benötigen nach dem Update eine erneute Freigabe und einen getesteten Wiederanlauf.
- [Bedienung und Migration](docs/BEDIENUNG-v0.2.1.md) und [Laborergebnisse mit offenen Punkten](docs/TESTBERICHT-v0.2.1.md).

## v0.2.0 · Vorabversion vom 11. Dezember 2026

- Die Rechtevorschau erfasst auch ältere Entitäten. Eine bestätigte Bestandsübernahme kann einer geeigneten Leuchte Steuerrechte geben. Sperren, individuelle Lesebeschränkungen, die Registry-Identität und die HA-Rechte gelten bei jeder Verwendung.
- Eigene Companion-Geräte lassen sich als Smartphone oder Tablet bestätigen. Anfragen nach Akku oder Ladezustand, die Primärauswahl und das Zustellziel beziehen sich auf das angemeldete Konto.
- FRIDAY zählt die tatsächlich steuerbaren Geräte, versteht Zeitaufträge bis zu einer Uhrzeit und prüft Helligkeit und Farbtemperatur gemeinsam. Bei Messwerten nutzt der Verlauf die Quellenbewertung der Liveabfrage. Folgefragen nach der Extremzeit verwenden den Recorder.
- Die Seitenleiste unterstützt bestätigte Leuchtengruppen und getrennte Freigaben für einen Versorgungsschalter. Für einen ausgewählten Schalter und eine Leuchte prüft FRIDAY auf Wunsch im Recorder, wie oft das Schalten und die Wiedererreichbarkeit der Leuchte zeitlich zusammenfielen.
- Persönlich aktivierte Gewohnheitsauswertungen nutzen Ereignisse aus dem Recorder. Die optionale Wikipedia-Recherche fragt vor der Übertragung nach dem konkreten öffentlichen Begriff. Der einstündige Diagnosetest und der Ergebnisexport erleichtern die Praxisabnahme.

## v0.1.4 · 11. Dezember 2026

- Nach einmaliger Zustimmung nutzen aktive HA-Konten geeignete Assist-Entitäten. HA-Rechte, persönliche Sperren, bestätigte Zwecke und die Bindung an die konkrete Geräteidentität gelten bei jeder Verwendung. Alte Installationen behalten zunächst ihre Freigaben.
- Die Seitenleiste zeigt eigene Fakten, Timer und Zeitaufträge. Die Verwaltung von Geräten und zentralen Berechtigungen ist HA-Administratoren vorbehalten.
- Lampen, Mediengeräte und Komfortlüfter melden ihre Fähigkeiten aus dem laufenden HA-Zustand. Eindeutige Zeitaufträge unterscheiden Dauer, Verzögerung und Uhrzeit. Eine unvollständige Zeitangabe löst keine sofortige Schaltung aus.
- Timer-IDs, Gerätebezüge, Raumvergleiche und der letzte Fehler stehen für Folgefragen bereit. Öffentliche Wissensdialoge und kreative Fortsetzungen greifen auf bereits ausgegebene Antworten zurück.
- Bestätigte Namen, Antwortstil, Gerätealiase und Notizen bleiben je Nutzer erhalten. Rückblicke nutzen vorhandene Recorder-Zustände und melden die Datenabdeckung.
- Der automatische Modellpfad prüft die Bereitschaft bei Bedarf. Warteschlange, Laden und Antwort teilen sich eine Frist. Die optionale Fortschrittsanzeige bleibt von der endgültigen Antwort getrennt.
- [Update und Rückweg](docs/MIGRATION.md), [Bedienung und Grenzen](docs/BEDIENUNG-v0.1.4.md), [Abnahmematrix](docs/TESTBERICHT-v0.1.4.md).

## v0.1.3 · 11. Dezember 2026

- Die lokale KI verwendet eine gemeinsame Zeitrechnung ab Eingang der Anfrage. Normale Fragen haben standardmäßig 30 Sekunden, Kaltstarts bei neuen Installationen 60 Sekunden. Eine explizite frühere Einstellung bleibt erhalten. Die Diagnose macht Statusannahmen, Fristen, Wartezeiten und Abbrüche sichtbar.
- Persönliche HA-Konten erhalten getrennte Optionen für Namen, Anrede, Lesen, Steuern, Timer, Erinnerungen, private Benachrichtigungen und Akkusensoren. Bestehende Konten erhalten keine zusätzlichen Rechte. Die Seitenleiste zeigt die wirksamen Rechte für das ausgewählte Profil.
- Schalter mit bestätigtem Zweck Beleuchtung lassen sich lokal als Lampen ansprechen. FRIDAY prüft den Istzustand, beobachtet die Rückmeldung von HA und fragt bei einem unbestätigten Folgeauftrag nach.
- Raumvergleiche unterscheiden aktuelle Raumwerte, technische Messungen, Sollwerte und abgeleitete Werte. Gleichrangige, abweichende Quellen und unsichere Differenzen werden benannt. Für Kontakte und Akkus gelten Gruppen- und Profilbezüge.
- Die Gesprächslogik trennt Rückfragen, abgeschlossene Antworten und kreative Fortsetzungen. Die Tests prüfen unter anderem den übermittelten Kontext, verzögerte HTTP-Antworten und den Neustart mit v0.1.2-Daten.
- [Updateanleitung](docs/MIGRATION.md) und [Testbericht](docs/TESTBERICHT-v0.1.3.md) mit den noch offenen Geräteprüfungen.

## v0.1.2 · 10. Dezember 2026

- Umbenennung zu FRIDAY Local mit eigener Domain, Panel, WebSocket-Namensraum, Speicher, Entitäten und Manifest. Ein Offline-Werkzeug sichert und übernimmt v0.1.0/0.1.1-Einträge samt Jobs und Profilen. Es unterstützt die bytegenaue Rücknahme vor Änderungen und eine Rückmigration des aktuellen Datenstands.
- Persönliche HA-Konten können ausdrücklich für Lesen und getrennt für manuelle Steuerung ausgewählt werden. Gerätebasierte Freigaben mit Vorschau, wirksamen Rechten und dauerhaften Einzelausschlüssen. Bei Auswahl und Lesen gelten Identität, Profil und HA-Berechtigungen.
- Schreibvarianten, kommunikative Absicht und Unsicherheit werden getrennt berücksichtigt. Ergänzt wurden Mengen- und Identitätsfragen, genauere Wohnungs- und Raumfragen, Gleichstand und Differenz sowie lokales Rechnen, Umrechnungen, Datum und Uhrzeit.
- Besserer Themenbezug bei Pronomen, Rangfolgen und Rückfragen. Passende vollständige Paare aus demselben HA-Chat werden innerhalb des Modellbudgets verwendet. Kreative Wünsche gehen bevorzugt ans lokale Modell und haben eine endliche, sprachabhängige Offline-Sammlung mit Folgefragen.
- Der Modellprompt beschreibt Identität, Sprache, Stil und Funktionsgrenzen. Antwortbudgets berücksichtigen Länge und Aufgabe. Abgeschnittene Ergebnisse und tatsächliche Tokenzahlen werden ausgewertet.
- Im Kaltstartprofil teilen sich der Modellstart und die Antwort die restliche Gesamtfrist. Die frühere 12-Sekunden-Grenze entfällt auf diesem Pfad. Optionale skriptgebundene Leerlaufabschaltung mit Prüfung laufender Inferenz, Fortschrittsmeldung bei unterstütztem Assist-Streaming und ereignisgesteuertem Betrieb.
- Erweiterte DE/EN-Diagnose und Export mit Benutzerstatus, Zeitbudget, Verlaufspaaren, Verarbeitungsphase, Umfang und Laufzeit. Größere Berechtigungslisten geben den HA-Eventloop bei der Suche regelmäßig frei.
- Die CI-Matrix deckt die stabile und vorherige Monatsversion ab. Realer lokaler HTTP-Testserver, HA-Serviceprüfungen, Migrations- und Hardware-unabhängige Kaltstartszenarien ergänzen die Regressionstests. [Messwerte und offene Abnahme](docs/TESTBERICHT-v0.1.2.md)


## v0.1.1 · 10. Dezember 2026

- Das Zahnrad unter Geräte & Dienste öffnet die Optionen. Die administrativen Freigaben und die exportierbare Anfragediagnose stehen in der Seitenleiste.
- Messwerte können durch HA-Metadaten, Einheit und Raumbezug erkannt werden. Die Auswahl unterscheidet Innenraum, Außensensor, weitere Standorte, Prognose, Sollwert und Bewertung. Raumvergleiche und Differenzen verwenden aktuelle Werte und erhalten einen begrenzten Gesprächsbezug.
- Ein kleiner lokaler Wort- und Zeichengruppenklassifikator erkennt einfache Unterhaltung. FRIDAY kann offline Auskunft zu Version, Funktionen, freigegebenen Entitäten und dem bekannten Modellstatus geben.
- Bestätigte Bezeichnungen und Raumkorrekturen lassen sich im Panel bearbeiten. Die Stilvorschau verwendet die Anrede einmal. Persönliche Timer behalten die Schreibweise ihres Namens bei.
- Die Lastprüfungen decken bis zu 10.000 indizierte Entitäten ab. Die praktische Abnahme mit Pi, Tablet und Sprachgerät ist im [Testbericht](docs/TESTBERICHT-v0.1.1.md) beschrieben.

## v0.1.0 · 9. Dezember 2026

Erste zur Veröffentlichung vorbereitete Fassung von FRIDAY Local. Die Versionsnummer gilt für das gesamte Paket einschließlich Integrationsmanifest und Diagnose. Der ursprüngliche Entwicklungsauftrag liegt unter [docs/ENTWICKLUNGSAUFTRAG.md](docs/ENTWICKLUNGSAUFTRAG.md).

- Höfliche deutsche und englische Gerätebefehle, kurze Folgeanweisungen und Begrüßungen laufen lokal. Eine optionale semantische Schaltzuordnung muss zum Auftrag und zur geprüften Geräteauswahl passen. Vor der Ausführung fragt FRIDAY nach.
- Wissensfragen können auf bis zu sechs passende, vollständige Frage-Antwort-Paare des HA-Gesprächs zurückgreifen. Berechtigungen, Kanal, Thema und Eingabebudget begrenzen den Verlauf.
- Nach einer Schaltaktion klärt FRIDAY reine Raumangaben wie „Und die Küche?“ auch ohne gesprochenes Fragezeichen. Erst eine eindeutige Antwort löst den neuen Schaltvorgang aus.
- Benannte Timer akzeptieren höfliche Aufträge, gesprochene Zahlen sowie Dezimal- und Tausendertrennzeichen der Dialogsprache. Negative und widersprüchliche Angaben werden abgelehnt. Ein gebundenes gemeinsames Sprachgerät kann eigene Timer anlegen und fortführen. Für persönliche Erinnerungen gelten eigene Freigaben.
- Raum- und Gerätesuchen geben Home Assistant bei großen Freigabelisten zwischendurch Rechenzeit. Bei zwischenzeitlich geänderten Berechtigungen oder Registryeinträgen fordert FRIDAY eine neue Anfrage an. Ein geänderter Ruhe- oder Modellstatus aktualisiert nur noch die zugehörigen HA-Entitäten. Der Lasttest erfasst auch große Freigabelisten und den Zeitpunkt, zu dem eine HA-Automation ihr Testereignis erhält.
- Timer verstehen gruppierte Ziffern mit Leerzeichen, zusammengesetzte Dauern mit Nullanteil und „Timer für 5 Minuten, bitte?“. Bei „1.00 Sekunden“ bittet FRIDAY im deutschen Dialog um einen vollständig wiederholten Auftrag.
- Fällige Termine nutzen den freigegebenen Satelliten oder das gebundene Handy. Ruhe-Timer können auf einem ausdrücklich geprüften Gerät einen leisen generischen Clip verwenden. Ungewisse Zustellversuche stehen in den Belegen.
- Companion-, FRITZ!- und Personenquellen liefern getrennte Anwesenheitsindizien. Die letzte echte Bestätigung bleibt mit ihrem ursprünglichen Zeitpunkt erhalten. Ein Berechtigungsentzug wird berücksichtigt.
- Lokale Stilvorschau, vier wirksame Regler, Du/Sie, persönliche Anrede, sichtbarer Modellstatus und optionaler Ressourcenschutz.
- Schutz bei Abbruch und Reload, zweckgebundene Steuerfreigaben, Prüfung beschädigter Speicherdateien, enger externer Wissenskatalog, Kostenschätzung und Auswertung gemeldeter Token.
- Der Baguette-Dialog, ausgeschriebene Zahlen, Bruchteile und zusammengesetzte Dauern sind über neue Regressionstests abgedeckt. Gemeinsame Raumtimer bevorzugen den Ursprungssatelliten. Verifizierte Eigentümer können einen eindeutigen Gesprächsbezug auf einem anderen persönlichen Gerät fortführen.
- Wetterabfragen unterscheiden aktuelle Bedingungen, Tages- und Stundenprognosen sowie verfügbare Tag-/Nachtabschnitte. Ortswetter lässt sich HA-Zonen zuordnen.
- Optionaler lokaler Piper-Ausgabekanal für leise normale Assist-Antworten. Ein fest gebundenes Startskript kann den lokalen Modellserver auf Eigentümeranfrage wecken. Für gemeinsame Sprachgeräte gibt es eine eigene Freigabe je Satellit. Der Start erfolgt dann über das zugeordnete Gastkonto. Unterstützte Kanäle können beim Kaltstart eine Zwischenmeldung ausgeben.
- Für den eigenen Code gilt die PolyForm Noncommercial License 1.0.0. Lizenz und erforderlicher Urheberrechtshinweis liegen auch im installierbaren Integrationsordner.
- Die Quell-ZIP, Integrationsstruktur und Sprachkataloge werden automatisch geprüft. Messwerte und offene Geräteabnahmen stehen im [Testbericht](docs/TESTBERICHT.md). Die Rechte für den eigenen Code sind in [LICENSE](LICENSE) festgehalten.
