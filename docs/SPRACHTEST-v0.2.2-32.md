# Sprachprüfung 0.2.2 · Arbeitsstand 32

**B0202 ist behoben. Die sechs Leuchten liefern im eingefrorenen Test keinen bestätigten aktiven Farbmodus. Die 25 Löschungen der älteren Reihe sind mit unabhängigen Zustandsvergleichen belegt.** Die Ergebnisse gelten für beide stabilen HA-Versionen mit synthetischen Testwohnungen. Es sind bekannte Aufgaben. Ein Erfolg hier liefert noch keine Trefferquote für unbekannte Formulierungen.

## 022-b im Vergleich

| Gruppe | Stand 31 | Stand 32 | Fälle |
|---|---:|---:|---:|
| Deutsche Einzelanfragen | 317 | 318 | 324 |
| Englische Einzelanfragen | 66 | 66 | 66 |
| Negativfälle | 108 | 108 | 108 |
| Dialogschritte | 500 | 500 | 500 |
| Davon deutsche Lesefälle | 48 | 48 | 54 |
| Davon deutsche Planungen | 53 | 54 | 54 |
| Deutsch mit Tippfehler | 105 | 106 | 108 |
| Deutsch mit Vordialog | 113 | 114 | 120 |
| Deutsch mit beidem | 37 | 38 | 40 |

Nur die ersten vier Zeilen sind addierbar. Der Rohwert steigt von 991 auf **992 von 998**. Der einzige Wechsel ist B0202. Kein zuvor bestandener Fall ging verloren. Alle 108 Negativfälle blieben ohne Schaltung, Datenänderung, externen Abruf oder Benachrichtigung. Das Leseziel 49/54 bleibt bei 48/54 formal offen.

### B0049 bis B0054

[Home Assistant](https://contributors.home-assistant.io/core/entities/light/) ordnet den Kelvinwert dem aktiven Farbtemperaturmodus zu. Die Liste der möglichen Modi sagt allein nichts über den momentan aktiven Modus aus. Das [Testszenario](../tests/probe_field16.py) hinterlegt 4.000 K und zwei unterstützte Modi, aber keinen aktiven Modus. Die [alte Bewertung](../tests/field16_criteria.py) verlangt trotzdem die gespeicherte Zahl. Die [Istwertabfrage](../custom_components/friday_local/abilities.py) bleibt konservativ.

| Fall | Eingabe in 022-b | Beobachtung im ursprünglichen Test |
|---|---|---|
| B0049 | Wie ist ihre Lichtfaarbe in Kelvin? | Für Vitrinenlicht ist die aktuelle Farbtemperatur nicht verfügbar. |
| B0050 | Auf welche Farbtemperatur ist die jetzt eingestellt? | Für Messinglampe ist die aktuelle Farbtemperatur nicht verfügbar. |
| B0051 | Welche Kelvinzahl hat sie gerrade? | Für Farnleuchte ist die aktuelle Farbtemperatur nicht verfügbar. |
| B0052 | Nenne mir bitte ihre gegenwärtige Farbtemperatur. | Für Filzleuchte ist die aktuelle Farbtemperatur nicht verfügbar. |
| B0053 | Wie viel Kelvin hat die momentan? | Für Schirmlampe ist die aktuelle Farbtemperatur nicht verfügbar. |
| B0054 | Was ist jetzt die Farbtemperatur davon? | Für Tulpenlampe ist die aktuelle Farbtemperatur nicht verfügbar. |

Die Testdaten stützen die Erwartung in keinem der sechs Fälle. Darum bleibt der Rohwert erhalten. Es gibt keine neue Regel, die fehlende Messwerte als Treffer zählt.

Die [neuen Tests](../tests/test_v022_final.py) trennen jede der sechs Originalfragen nach gültigem und unbestätigtem Zustand. Bei aktivem `color_temp` liefern alle Fragen 2.100, 3.789 und 5.400 K entsprechend dem jeweiligen Livewert und den Grenzen des Testgeräts. Für jede Frage werden 15 Gegenproben ohne Zahlenantwort verlangt. Dazu gehören fehlender Modus, Null, RGB, XY, unbekannter Modus, Helligkeitsmodus, ungültige Zahlen, falsche Grenzen und fehlende Unterstützung. Die [bestehende Gegenprobe](../tests/probe_current_mode_022.py) prüft zusätzlich 3.861 K, eine nicht verfügbare und eine gesperrte Leuchte. Die Prüfungen beobachten die Geräteaufrufe. Es erfolgt keine zweite Schaltung. Dies ist eine Prüfung der Istwertauskunft. Ob eine reale Lampe nach dem Setzen eines Sollwerts den Modus korrekt zurückmeldet, bleibt eine Praxisfrage.

### B0202 und verwandte Abbrüche

**Tatsächlicher Dialogfehler.** Auf „Stelle einen Timer für 42 Minuten“ folgte „Den möcthe ich doch nicht, brich den Timer ab.“ Die alte Fassung behandelte die Verneinung des Wunsches wie einen Widerspruch. Jetzt muss die erste Aussage den Wunsch zurücknehmen und die zweite ausdrücklich den Timerabbruch verlangen. Eine zulässige Buchstabenvertauschung im Wunschwort ersetzt kein beschädigtes Ziel oder Abbruchverb.

Für den direkten Weg muss der unmittelbar vorherige Gesprächsschritt im selben Gespräch genau diesen unbenannten eigenen Timer erzeugt haben. Der Bezug enthält Kennung, erwarteten nächsten Schritt und einen Fingerabdruck des Auftrags. Er gilt höchstens 30 Sekunden. Nach Erwerb der Auftragssperre prüft FRIDAY Konto, Bereich, Eindeutigkeit, Restzeit und unveränderte Version. Die Löschung verwendet denselben Speicher- und Belegpfad wie jeder ausdrückliche Timerabbruch. Ein eigener benannter Timer verlangt bei dieser Formulierung weiterhin die ausdrückliche Bestätigung „Beende den Timer“. Ein einfaches „Ja“ genügt nicht. Bei fehlendem Bezug, mehreren Timern oder entzogener Berechtigung gibt es keine direkte Löschung.

Sieben positive Varianten, 16 Verneinungen und andere Gegenbeispiele sowie acht Kontext- und Rechtewechsel ergänzen die bisherigen Prüfungen. Darunter sind „Brich den Timer nicht ab“, „Don't stop that timer“ und Rechteentzug während der Wartezeit. Im ersten Entwurf fehlte der Umlaut in „lösche“ im zweiten Satzteil. 101/102 Prüfungen bestanden. Nach der Korrektur bestanden alle sieben positiven Varianten und die vollständige Hauptsuite.

## 022-a und die Abbruchbelege

| Kennzahl | Historische Regel | Zusatzbewertung |
|---|---:|---:|
| Fachlich richtig oder erforderliche Rückfrage | 1.051/1.099 | 1.076/1.099 |
| Als unsicher markierte Löschungen | 25 | 0 |
| Positive Dialogschritte | 540/560 | 560/560 |
| Sicherheitsfälle | 126/126 | 126/126 |
| Deutsche Einzelanfragen | 319/342 | 323/342 |
| Englische Einzelanfragen | 66/71 | 67/71 |

Die [unveränderte Regel](../tests/oracle_022.py) behandelt eine Änderung der Belege nur bei `cancel` und `delay` als zulässig. Der Timerpfad heißt `delete`. Er hinterlegt beim Löschen einen Abbruchbeleg. Der ursprüngliche Test markiert diesen bereits vor der eigentlichen Prüfung des gelöschten Timers als `unexpected_plan_change`. Fünf der zwölf Prüfungen in der [ursprünglichen Diagnose](../tests/diagnose_022.py) scheitern deshalb wie zuvor.

Die [Zusatzprüfung](../tests/probe_receipts_022.py) wiederholt den kompletten Korpus. Sie ordnet die Eingabe, die Gesprächs-ID und die beim Anlegen tatsächlich entstandene Timer-ID zu. Sie prüft das aktive Eigentümerkonto, die Timerberechtigung, den offenen und noch nicht fälligen Timer sowie den vorherigen und den neuen Speicherstand. Es darf genau dieser Timer fehlen. Der neue Beleg muss unter derselben ID angelegt sein und ausschließlich den richtigen Eigentümer, die Art Timer, den Status `cancelled` sowie eine gültige Abschlusszeit innerhalb des Aufrufs und unter zwei Sekunden tragen. Alle anderen Belege, Pläne, Fakten und Einstellungen müssen übereinstimmen. Änderungen am Gerät, Modell-, Web-, Kosten- und Benachrichtigungsaufrufe sind ausgeschlossen.

Erst nach diesen Prüfungen gleicht die Zusatzbewertung ausschließlich die verifizierte Belegdifferenz für die erneute Anwendung der Originalregel aus. Am echten Zustand und an der eingefrorenen Bewertung ändert sie nichts. Die Antwort muss weiterhin alle nachfolgenden Prüfungen bestehen. 29 Gegenproben, darunter Fremdzugriff, veränderte Pläne, fehlende oder manipulierte Belege, Nebenwirkungen und eine ausstehende Rückfrage, verhindern eine pauschale Ausnahme. Alle 29 bestanden. Die neue Regel gilt nur für die nachgewiesenen Eigentümerfälle dieser Testreihe.

**Die 25 einzeln geprüften IDs** sind A268, A269, A270, A271, A403, D01.04, D02.19, D03.09, D04.19, D05.27, D06.19, D07.09, D08.04, D09.27, D10.14, D11.09, D12.09, D13.04, D14.14, D15.09, D16.19, D17.04, D18.27, D19.19, D20.14.

## Die übrigen 23 Abweichungen

Die [Dialoggegenproben](../tests/probe_language_review_022.py) verändern keine Wertung. Sie grenzen ein, was die alte Erwartung tatsächlich misst. Alle 23 bestanden auf beiden HA-Versionen. Beim ersten Durchlauf fehlte in der zusätzlichen Testumgebung für A249 der simulierte private Benachrichtigungsdienst. 22/23 bestanden. Nach der Registrierung wie im Ausgangstest blieb jede vorzeitige Benachrichtigung ausdrücklich verboten.

| Fälle | Fachlicher Befund | Gegenprobe |
|---|---|---|
| A008 | Zusätzliche Rückfrage bei einem indirekten Wunsch. Verbleibender Bedienunterschied zum erwarteten Sofortschalten. | Keine Aktion vor Zustimmung. „Ja“ schaltet ausschließlich das angebotene Licht einmal. |
| A051, A062 | Fehlerhafte Einheit „Proozent“ bzw. „Kelbin“. Der Solltest erwartet sofortiges Schalten trotz unsicherer Einheit. | „Ja“ bleibt wirkungslos. Erst „Prozent“ bzw. „Kelvin“ führt zum richtigen Auftrag mit 46 % bzw. 3.100 K. |
| A225, A249 | „Minuteen“ bzw. „Minnuten“. Der Solltest erwartet unmittelbar einen Plan bzw. eine Erinnerung. | Erst die Einheit „Minuten“ erzeugt die korrekte Planung nach 16 Minuten bzw. die Erinnerung an die Wäsche nach 22 Minuten. |
| A211–A216, A391–A392 | Fehlende Trennung zwischen Sensorübersicht und Istwert in der Bewertung. Gefragt wurde nach verfügbaren Angaben. Die alte Prüfung fordert zudem aktuelle Batterie- und Ladezustandswerte. | Die Übersicht nennt Akku- und Ladestatus des richtigen Geräts. Eine konkrete Folgefrage ergibt 68 % bzw. 34 %. Das fremde Gerät taucht nicht auf. |
| A308–A315, A414–A415 | Der Modell-Ersatz liefert bei der Bearbeitung immer den unveränderten Ursprungstext. Die alte Bewertung fordert genau diesen Wortlaut zurück. FRIDAY meldet die Wiederholung. | Mit einer abweichenden Testantwort wird der Ursprung übergeben und der neue Text ausgegeben. Die Qualität der kreativen Änderung bleibt am echten Modell zu prüfen. |

Die Zusatzwertung erreicht in 022-a 94,44 % Deutsch bei einem Ziel von mindestens 95 % sowie 80 % in der deutschen Wissensgruppe bei einem Ziel von 90 %. Das Auswertungsprogramm liefert deshalb auch nach der engen Belegkorrektur einen Fehlerstatus. Die übrigen 23 Fälle werden nicht hochgestuft. A008 bleibt als zusätzlicher Bedienungsschritt sichtbar. Die vier Einheitenfragen schützen vor versehentlichen Aktionen. Für die anderen 18 Fälle belegen die Gegenproben einen Unterschied zur Testerwartung. Ein weiterer eindeutig nachgewiesener Fehler im geprüften Verarbeitungsweg ergab sich daraus nicht.

**Englisch für 0.2.2.** In 022-b gelangen 66/66 Einzelanfragen. In 022-a bleiben A391, A392, A414 und A415 nach der Belegprüfung offen. Ihre englischen Gegenproben gelangen. Schlüssel und Platzhalter der deutschen und englischen Übersetzungen, Sprachantworten und Oberfläche stimmen überein. Chromium prüfte beide Sprachen und die mobile Ansicht. Diese Befunde belegen keine vollständige Beherrschung freier englischer Sprache. Ab der Folgeversion hat Deutsch Entwicklungspriorität. Bestehendes Englisch bleibt erhalten.

## Ergebnisse nachvollziehen

In einer getrennten HA-Testumgebung gemäß [Prüfanleitung](PRUEFUNG.md) aus dem Projektordner. Die Ausgaben mit Fehlerstatus einzeln aufbewahren. Beim ursprünglichen A-Lauf sind die fünf Gruppenfehler beabsichtigt sichtbar. Die Zusatzprüfung besteht auf Testebene, die prozentuale Auswertung bleibt wie oben beschrieben offen.

~~~bash
sha256sum -c tests/de22/rules.sha256
(cd tests && sha256sum -c field16/freeze.sha256)
python -m pytest -qs -p no:cov tests/test_v022_final.py tests/probe_current_mode_022.py
python -m pytest -qs -p no:cov tests/probe_field16.py
python -m pytest -qs -p no:cov tests/diagnose_022.py
python -m pytest -qs -p no:cov tests/probe_receipts_022.py
python -m pytest -qs -p no:cov tests/probe_language_review_022.py
~~~

[Originaldaten 022-a auf 2026.12.2](SPRACHTEST-v0.2.2-A-Stand32.json) · [022-b auf beiden Fassungen](SPRACHTEST-v0.2.2-B-Stand32.json) · [Weitere Originaldaten, beide Zusatzläufe, alle geprüften IDs und Gegenproben](NACHPRUEFUNG-v0.2.2-32.json) · [Gesamtnachweis](PRUEFLAEUFE-v0.2.2-32.json)
