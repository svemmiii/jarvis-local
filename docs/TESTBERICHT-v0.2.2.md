# FRIDAY Local v0.2.2 · Arbeitsstand 32

Entwicklungsstand vom 13. Dezember 2026. Nur zur getrennten Testinstallation. Die öffentliche Freigabe steht aus. Siehe [Bedienung](BEDIENUNG-v0.2.2.md) und [Rückweg](MIGRATION.md). Die Arbeit erfolgt mit synthetischen Testdaten. Es wurde kein externes Repository geändert.

## Grundlage

- Ausgangsarchiv FRIDAY-Local_0.2.1_GitHub_CI-Fix.zip mit 207 Dateien und Manifest 0.2.1. SHA-256 `adc1f7d9486c1bb719c38457a5d28f5bdf60c60b182243f1840c069e5ade5119`.
- Testrechner mit Linux x86-64 und Python 3.14.10. Die Tests verwenden Home Assistant und synthetische Registrierungen. Modell- und Wikipedia-Antworten stammen in den neuen Dialogtests von kontrollierten Testdiensten. Sie belegen weder die Qualität eines echten lokalen Modells noch reale Gerätezustellungen.

[Aktueller Stand](#arbeitsstand-32) · [Sprache](SPRACHTEST-v0.2.2-32.md) · [Leistung](LEISTUNG-v0.2.2-32.md)

## Testergebnisse

Die Läufe überschneiden sich. Die folgenden Zahlen dürfen nicht addiert werden.

| Fassung und Plattform | Ergebnis | Umfang |
|---|---:|---|
| Zwischenstand 01, HA 2026.11.3 | 148 bestanden | Ausgewählte Tests vor der zweiten Arbeitsphase |
| Zweite Arbeitsphase, HA 2026.12.2 | 668 bestanden, 310 Warnungen | Hauptlauf der CI-Testauswahl mit Zweigabdeckung vor den letzten Änderungen an Interpreter, Wikipedia, Sprachstil und unscharfer Zielauswahl. Laufzeit 417,06 s. Die getrennte Prüfung der Reaktionszeiten gehört nicht zu diesem Lauf. |
| Arbeitsstand 02, HA 2026.12.2 | 182 bestanden, 83 Warnungen | Alle acht neuen Testmodule sowie Dialog, Verlauf, Modellgrenzen, natürliche Befehle und Antwortstil |
| Arbeitsstand 02, HA 2026.11.3 | 202 bestanden, 101 Warnungen | Tests des 182er-Laufs sowie weitere Geräte-, Messwert- und Quellenauswahltests |
| Arbeitsstand 02, HA 2026.11.0 | 40 bestanden, 30 Warnungen | Neue Tests für Geräte, Quellen, Wissen, Interpretation und Recherche |
| Arbeitsstand 02, HA 2026.12.0b7 | 40 bestanden, 30 Warnungen | Dieselbe Auswahl wie unter 2026.11.0 |
| Dritte Arbeitsphase, HA 2026.12.2 | 695 bestanden, 3 fehlgeschlagen, 319 Warnungen | Hauptlauf der vor den letzten Änderungen eingefrorenen Fassung. 421,77 s, 89,69 % kombinierte Anweisungs- und Zweigabdeckung. Die Vorgabe von 90 % wurde verfehlt. |
| Dritte Arbeitsphase, HA 2026.12.2 | 124 bestanden, 99 Warnungen | Nach den Korrekturen an „Nacht“ und der Zeitangabe bei Datenlücken. Enthält alle drei zuvor fehlgeschlagenen Fälle. |
| Dritte Arbeitsphase, HA 2026.11.3 | 116 bestanden, 91 Warnungen | Tests zu den Änderungen dieser Version und ausgewählte Regressionen vor der letzten Änderung der Revisionsprüfung. |
| Arbeitsstand 03, HA 2026.11.0, 2026.11.3, 2026.12.0b7 und 2026.12.2 | Je 28 bestanden, je 24 Warnungen | Identischer abschließender Ausschnitt mit Recorder, Ankunft, Statistiken, Zugriff und den beiden „Nacht“-Fällen. |
| Arbeitsstand 03, Chromium 158.0.8127.0 | Bestanden | Playwright Core 1.65.2 mit simuliertem HA-WebSocket, 1.000 Entitäten, DE/EN und 390 Pixel Breite. Bestätigte Werte sowie Löschdialog bei ausgeblendeten Einträgen geprüft. |
| Vierte Arbeitsphase, HA 2026.12.2 | 730 bestanden, 332 Warnungen | Hauptlauf in 428,03 s. Kombinierte Abdeckung 90,85 %. access.py, admin.py und config_flow.py je 100 %. Einschließlich der drei zuvor fehlgeschlagenen Fälle. |
| Arbeitsstand 04, HA 2026.12.2 | 24 bestanden, 27 Warnungen | Abschließender Ausschnitt zur Wartung, Serverlast, Installation und zum Lebenszyklus einschließlich zehn Reloads. |
| Arbeitsstand 04, HA 2026.11.0, 2026.11.3 und 2026.12.0b7 | Je 61 bestanden, je 33 Warnungen | Identischer Ausschnitt mit Zustellung, Recherche, Diagnose, Interpretation, Modellwartung und Installation. |
| Arbeitsstand 04, HA 2026.12.2 | Zweimal je 3 bestanden, je 8 Warnungen | Getrennter Reaktionszeittest ohne Coverage-Instrumentierung. Beide Messreihen sind aufgeführt. |
| Arbeitsstand 04, Chromium 158.0.8127.0 | Bestanden | 1.000 Entitäten, 390 Pixel, DE/EN, sechs Admin-Bereiche, persönliche Zustellwege, gesperrter manueller Reload bis zur gespeicherten Bestätigung. |

**Umfang des Hauptlaufs**  
Die Messung betrifft den beim Start kopierten Code. Danach wurden noch maintenance.py, die zugehörigen UI-Texte und Bedienelemente, Wartungs- und Browserprüfungen, das Update-Prüfwerkzeug und Dokumentation geändert. Diese Teile wurden gesondert geprüft. Der komplette Lauf für das endgültige Paket auf allen Zielversionen ist offen. Die genannten lokalen Prüfungen wurden ohne absichtliche Skips oder xfail durchgeführt. Die Kurzprotokolle geben Warnungsanzahlen wieder, die Einzelwarnungen wurden nicht vollständig ausgewertet.

Der Hauptlauf der zweiten Phase erreichte 90,16 % kombinierte Anweisungs- und Zweigabdeckung. Für access.py, admin.py und config_flow.py wurden jeweils 100 % gemessen. Diese Werte betreffen den beim Start des Laufs eingefrorenen Zwischenstand. In der dritten Phase lagen die drei gesondert geschützten Module wieder bei 100 %. Im vierten Hauptlauf wurden alle drei Fehler der Vorphase zusammen mit den übrigen Regressionen erneut geprüft. Ruff und die in der Pipeline konfigurierte mypy-Prüfung von model.py bestanden. Es wurde keine GitHub-Action gestartet.

Beim [ersten Vergleich](VERGLEICH-v0.2.2-01.json) mit 1.000 synthetischen Entitäten sank der höchste p95 der vier untersuchten lokalen Anfragetypen bei aktiver Diagnose von 12,8 auf 2,4 ms. Dies ist ein früher lokaler Vergleich. Messungen am endgültigen Code und auf dem Raspberry Pi stehen aus.

## Reproduzierte Probleme und Änderungen

| Auftrag | Befund und aktueller Prüfstand |
|---|---|
| F01, X01–X02 | Der Reset am 20. Schritt verwarf offene Bestätigungen. context.py und runtime.py führen ein begrenztes Fenster mit separaten Bestätigungen. test_v022_context.py prüft auch Ablehnung, Ablauf und wiederholtes Ja. |
| F02–F03, X03–X06, X20 | Geräteklasse, Zählfrage und Merkwunsch wurden bei Tippfehlern verfehlt. language.py beschränkt die Korrektur auf geeignete Wörter. interpreter.py bietet vorgegebene Optionen an. Ungültige Referenzen, doppelte Schlüssel, fremde Felder und Werkzeugaufrufe werden zurückgewiesen. test_v022_interpreter.py prüft auch die explizite Zustimmung zu einem ähnlich geschriebenen Licht. Die unabhängige Sprachabnahme steht aus. |
| F04, F09, X14–X15 | guard_read in equipment.py brach beim ersten gesperrten Namenstreffer ab. Der Test in test_v022_sources.py protokolliert jeden unerwarteten Zugriff auf gesperrte Werte. Er prüft auch den Wechsel von CO₂ auf Temperatur, den vorherigen Tag sowie die Abgrenzung von technischer Temperatur, Sollwert und Vorhersage. Weitere Kombinationen sind offen. |
| F05–F07, X07–X11 | Relative Helligkeit, Farbe, Lautstärke und der Abbruch von Schaltplänen werden mit kontrollierter Uhr und aufgezeichneten Dienstaufrufen in test_v022_levels.py und test_v022_plans.py geprüft. Reale Geräte stehen aus. |
| F08, X12–X13 | people.answer kannte vor der Änderung nur Ladezustand und Akku. Übersicht und Detail verwenden jetzt dieselbe Zuordnung. Zusätzliche Sensoren benötigen eine individuelle Lesefreigabe. test_v022_personal.py prüft Zugriffswechsel, gleichnamige Konten, frühere Benutzer-IDs und mehrere Primärgeräte nacheinander. Unbekannte Textwerte werden vorsichtshalber nicht frei vorgelesen. |
| F10, X13, X17 | arrival.py trennt Profilzuordnung und eigene GPS-Übergänge. test_v022_arrival.py prüft 15 belegte Werktage, eine fremde Person, fehlende Rechte, doppelte und veraltete Messzeitpunkte, Wiederherstellung, widersprüchliche Tracker sowie Entzug während des Lesens. |
| F11, X15, X17, X19 | activity_stats.py und recorder_rows.py trennen Einschaltintervalle und Tageswerte. test_v022_statistics.py umfasst 23- und 25-Stunden-Tage, genau 95 % Abdeckung, Lücken, Nulltage, Mitternacht und 3.961 Zustandsmeldungen. test_v022_sources.py prüft den Betriebssensor, getrennte Relaisauswertung und Rückfragen vor dem Recorder-Zugriff. |
| F12–F13, X16, X19–X21 | test_v022_knowledge.py prüft Folgeeinheiten, Vergleich, Rundung, kreative Änderung, Sachfrage statt Fensterstatus und die Trennung von Merkwunsch und Gewohnheiten. Der alte HTTP-Test erwartet jetzt bei einer eindeutigen Subtraktion null Modellaufrufe und prüft weiter den vollständigen Kontext bei der Folgeerklärung. Stilwechsel und weitere Sprachvarianten sind noch offen. |
| F14, X18 | Ein leeres Suchergebnis verlor den Folgebezug. encyclopedia.py hält nun einen eigenen Korrekturschritt vor. test_v022_public.py prüft erneute Freigabe und Satzgrenzen. Weitere Artikel-, Mehrdeutigkeits- und Erklärungsfälle bleiben offen. |
| F15, X22–X23 | Lokaler Vergleich mit 1.000 Entitäten, Reaktionszeiten und Last bis 10.000 Einträge. Zielgerät, Langzeitverhalten und vollständige Phasenmessung offen. |
| F16, X24 | notification.resolve, delivery.dispatch und Scheduler.drain trennen aktuelle Registrierung, Zustellweg und Versandbeleg. test_v022_delivery.py prüft falsches Konto, Ersetzung bei gleichem Namen, konkurrierende Fälligkeiten, Neustart nach unklarem Versand und privaten Ausweichweg. Reale Ausgabe offen. |
| F17, X21/X25 | runtime.handle und trace_data.semantic_status trennen Antwort und nachweisbares Ergebnis. Die frühere Auswertung fehlender Entscheidungsdaten verursachte im Entwicklungstest einen Indexfehler. Der korrigierte Ausschnitt bestand mit 48 Fällen. Der Diagnosevergleich umfasst die Rolle, die Rückfrage und synthetische personenbezogene Felder. Weitere Quellen- und Konfliktfälle stehen aus. |
| F18, X23/X26 | Maintenance.command und authorize verlangten bei manueller Anforderung keine exklusive Nutzung. Beide Wege prüfen sie nun. test_v021_maintenance.py deckt ungültige Auslastung, doppelte JSON-Schlüssel, neue Wartende und Versionswechsel ab. Echte automatische Wartung und gesperrtes Tablet bleiben offen. |

## Ankunft und Laufzeit im Arbeitsstand 03

Unter **Persönlichkeit & Lernen → Gewohnheiten** müssen die betreffende Kategorie und die eigene Einwilligung aktiv sein. Die Ankunft braucht Leserechte an der eigenen HA-Person und einem verknüpften Tracker. FRIDAY wertet Wechsel von `not_home` nach `home` anhand zeitlich belegter Positionsmessungen aus. Der Personenstatus, ein Heimnetz-Reconnect oder eine neue HA-Meldezeit allein reichen nicht. Die konkrete Ursache auf dem privaten System bleibt offen. Dort sind Zuordnung, Leserechte, tatsächlich gespeicherte Messzeiten und die Zahl vergleichbarer Tage gemeinsam zu prüfen. Es wurde kein Tracker verändert.

Für „Wie lange läuft der Lüfter normalerweise werktags?“ gelten standardmäßig 30 abgeschlossene lokale Kalendertage. Samstage und Sonntage werden getrennt ausgewertet. Für die Statistik von Geräten habe ich mindestens fünf vergleichbare Tage angesetzt. Für eine Ankunftszeit und für das Speichern gelten mindestens zehn vergleichbare Tage. Ein längeres Zeitfenster bis 90 Tage ist nur für Auskünfte vorgesehen. Bei weniger als zehn Wochenendtagen im Standardfenster kann daher keine Wochenendgewohnheit gespeichert werden. Ausnahmen lassen sich als Datum eintragen. Eine automatische Urlaubszuordnung aus möglichen fremden Kalendern findet nicht statt.

- Nur Tage ab 95 % belegter Zeit gehen in die Tageswerte ein. Die Berechnung verwendet die tatsächlich beobachteten Minuten. Unbekannte Zeiten werden weder aufgefüllt noch als ausgeschaltet gewertet.
- Ein begonnenes Intervall liefert bis zum Ende der beobachteten Zeit Tagesanteile. Die Statistik pro Einschaltung verlangt Anfang und Ende. Der Median und die Quartile verwenden die sortierten Beobachtungen mit linearer Interpolation zwischen benachbarten Rängen.
- In der Referenzreihe von zehn vollständigen Intervallen und zehn Nulltagen ergeben sich 6 Minuten Median, 24,8 Minuten arithmetisches Mittel und 12,4 Minuten Tagesmittel. Die mittlere Hälfte reicht von 2 bis 27,5 Minuten. Die Streuung verhindert eine Speicherbestätigung.
- „Details“, „Quelle?“ und „Wie oft am Tag?“ übernehmen den Gesprächsbezug mit erneuter Rechteprüfung. Die Löschfunktion bleibt nach einem Widerruf zugänglich. Der Recorder-Verlauf selbst wird nicht verändert.
- Ein bestätigter Betriebsstatus der HA-Geräteklasse `running` hat bei geeigneten Laufzeitfragen Vorrang, wenn er eindeutig demselben einkanaligen Gerät zugeordnet und lesbar ist. Bei einem Schalter beschreibt die Antwort die belegte Schaltzeit.

Der eingefrorene Hauptlauf deckte zwei Fehlinterpretationen von „Nacht“ und eine verwechselte Zustandsmeldung nach einer Lücke auf. Die korrigierten Tests unterscheiden Meldezeit und tatsächlichen Wechsel. In zwei Beta-Durchläufen wurde eine Abfrage während einer Katalogaktualisierung abgelehnt. Die Prüfung berücksichtigt jetzt eingehende Änderungen und kontrolliert die konkrete Quelle erneut. Der Abschluss einer bereits erfassten Aktualisierung allein verwirft die Abfrage nicht mehr. Die kurze Versionsmatrix lief anschließend durch.

## Nachweise aus Arbeitsstand 04

Die [Messwerte für 0.2.1 und 0.2.2](VERGLEICH-v0.2.2-04.json) stammen aus demselben Testskript mit 1.000 synthetischen Zielen. Je Modus gab es drei Durchläufe und pro Kategorie nach einer Aufwärmrunde 25 gewertete Anfragen. Die Tabelle zeigt das höchste p95 der drei Läufe in Millisekunden. Einzelne p50 und p95 stehen in der Datei. Beide Versionen führten in diesem Vergleich null Modellaufrufe aus.

| Fassung und Diagnose | CO₂ | Raumvergleich | Licht schalten | Licht lesen |
|---|---:|---:|---:|---:|
| 0.2.1 aus | 7,698 | 11,003 | 7,892 | 12,247 |
| 0.2.2 aus | 3,184 | 2,372 | 1,757 | 3,810 |
| 0.2.1 an | 10,482 | 8,114 | 9,466 | 12,097 |
| 0.2.2 an | 1,717 | 1,967 | 5,679 | 1,466 |

Im ersten P07-Lauf lag die Vergleichslast ohne FRIDAY auffällig hoch bei 80 bis 91 ms. Daraus lässt sich keine Beschleunigung der HA-Ereignisschleife ableiten. Im vollständig wiederholten Test ergaben sich p95-Differenzen von +0,185 ms beim Kontrollsignal, +0,039 ms beim Zustandslistener und +2,888 ms bei der Automation. Bei 10.000 automatisch erfassten Zielen lag das p95 der getesteten Abfragen bei 55,96 bzw. 52,05 ms. Das sind Laborwerte auf x86-64. [Ausgewählte unveränderte Protokollzeilen](PRUEFLAEUFE-v0.2.2-04.json) enthalten beide Reihen.

### Upgrade, Neustart und Rückweg X27

Das Prüfwerkzeug `python tools/check_upgrade.py ALT.zip NEU.zip` verwendet nur das anhand des Hashwerts geprüfte alte Archiv und ein zum aktuellen Quellbaum passendes ZIP. Es startet Home Assistant in fünf getrennten Python-Prozessen mit temporären Testverzeichnissen, Loopback-Netzwerk und künstlichen Diensten. Geprüft wurde der Programmcode des vierten Arbeitsstands vor den abschließenden Berichtsergänzungen.

- 0.2.1 richtete einen Eintrag, eine Schaltfreigabe, ein persönliches Merkmal, Timer, Erinnerung und Schaltplan ein. Beim Reload blieb der noch nicht fällige Plan erhalten.
- 0.2.2 übernahm Eintrag, Konto, Conversation-Entität, Zielbindung der Freigabe, zwei ältere Aufträge ohne Registrierungsabdruck, Gedächtnis, Optionen, Testschlüssel und Wartungszeit. Nach einem weiteren Neustart lag auch der neue Timer mit Registrierungsabdruck vor.
- Das Testlicht wurde beim Kaltstart bewusst nicht erneut bereitgestellt. Der Plan blieb als blockierter Beleg erhalten. Es gab keinen Schalt- oder Benachrichtigungsaufruf. Ein für die ganze Startphase nachweislich unverändertes reales Ziel und ein vollständiger Haushalt mit mehreren Personen bleiben gesondert zu prüfen.
- Aus der vor dem Wechsel angelegten Kopie wurde 0.2.1 mit den ursprünglichen zwei Aufträgen gestartet. Eine weitere leere Testinstallation startete mit 0.2.2, deaktivierter Wartung und ohne Aufträge. Der Rückweg verlangt eine zusammengehörige Sicherung. Der ältere Parser kennt die zusätzlichen optionalen Felder der neu geschriebenen Aufträge nicht.

## Arbeitsstand 05

- Hauptlauf mit HA 2026.11.3 vor der neuen Zahlenprüfung und den Datenschutzänderungen. 733 bestanden, 335 Warnungen, 424,36 s und 90,88 % kombinierte Abdeckung.
- Hauptlauf mit HA 2026.11.0 einschließlich der Zahlenprüfung, vor den letzten Änderungen an privaten Bezügen, Rückfragen und Modellaufrufen. 750 bestanden, 337 Warnungen, 416,52 s und 90,89 % kombinierte Abdeckung. Beide Hauptläufe erreichten in access.py, admin.py und config_flow.py je 100 %. Der separate Reaktionszeittest ist ausgenommen.
- Letzter Stand unter HA 2026.11.0, 2026.11.3, 2026.12.0b7 und 2026.12.2 mit je 97 bestandenen Tests und je 68 Warnungen. Enthalten sind neun Module für Datenschutz, Geräte, Recherche, Kontext, Interpretation, Licht und Lautstärke, Zahlen, Wissen und Planung. Der vollständige Lauf nach den letzten Änderungen steht aus.
- [Sprachprüfung A](SPRACHTEST-v0.2.2-A.md) mit 1.099 bewerteten Anfragen. Die Abnahme wurde verfehlt. Bei der Wiederholung traten bei den 126 negativen oder mehrdeutigen Einzelanfragen keine unerwarteten Geräte-, Modell- oder Suchaufrufe auf. Sechs Fälle blieben fachlich offen. Die Sprachprüfung zählt separat.

## Arbeitsstand 06

- Der lokale Hauptlauf auf HA 2026.12.2 bestand mit 783 Tests. Für denselben Programmstand liefen drei getrennte Gruppen mit 762, 13 und 8 Tests. Der längste Teil dauerte 197,35 s. Die drei Protokolle enthalten 330, 18 und 13 Warnungen, darunter Mehrfachmeldungen aus getrennten Prozessen. Die Warnungen wurden nicht einzeln ausgewertet. Das zusammengeführte Ergebnis beträgt 90,62 % kombinierte Anweisungs- und Zweigabdeckung. access.py, admin.py und config_flow.py erreichen jeweils 100 %. Ein früherer Teilversuch mit zwei Gruppen erreichte das gesetzte Zeitlimit und zählt nicht zum Ergebnis.
- Alle 15 Testmodule für 0.2.2 sowie test_revision_timers.py und test_natural_controls.py bestanden mit jeweils 238 Tests und 104 Warnungen unter HA 2026.11.0, 2026.11.3, 2026.12.0b7 und 2026.12.2. Die Laufzeiten betrugen 26,78 s, 26,14 s, 26,57 s und 26,07 s. Diese Auswahl überschneidet sich mit der Hauptprüfung.
- X27 bestand in einer getrennten Wiederholung mit dem Programmcode dieses Stands. Die vor dem abschließenden Bericht erstellte ZIP und das ursprüngliche 0.2.1-Archiv durchliefen Ausgangsinstallation, Aktualisierung, Neustart, Rücksicherung und leere Neuinstallation. Es gab keine unerwarteten Sendungen. Das beim Start fehlende Licht blieb für den geplanten Auftrag gesperrt.
- [Sprachprüfung und Gegenprüfungen](SPRACHTEST-v0.2.2-06.md) mit 1.099 bewerteten Anfragen. Der unveränderte Entwicklungssatz ergibt 275/342 für Deutsch und 64/71 für Englisch. Die unabhängige Abnahme bleibt offen. Der Zusatztest für vier blockierte Vordialoge bestand in drei anderen Haushalten mit 12 von 12 Prüfungen und 17 Warnungen.
- Die drei getrennten Tests der Reaktionszeiten ohne Abdeckungsmessung bestanden auf HA 2026.12.2 in 8,92 s mit acht Warnungen. Die p95-Differenz bei der parallel ausgeführten Automation lag bei +2,266 ms. Mit 8.000 Zielen betrug die p95-Dauer der Lichtanfragen 88,212 ms. Der längste gemessene ununterbrochene Abschnitt dafür lag bei 1,948 ms. Andere lokale Tests liefen parallel. Die Werte sind keine Referenzmessung auf dem Pi.
- Ruff und die konfigurierte mypy-Prüfung für model.py bestanden. Die Hauptprüfung und die gesondert aufgerufenen Sprachprüfungen zählen getrennt.

## Arbeitsstand 07

[Messdaten und Versionsauswahl](PRUEFLAEUFE-v0.2.2-07.json) · [Sprachprüfung](SPRACHTEST-v0.2.2-07.md)

- Die Hauptprüfung auf HA 2026.12.2 vor dem letzten Eingriff in die Verneinung bestand mit 825, 13 und 8 Tests in drei getrennten Gruppen, zusammen 846 Tests und 417 Warnungen. Die kombinierte Anweisungs- und Zweigabdeckung lag bei 90,70 %. Zugriff, Administration und Konfigurationsdialog erreichten jeweils 100 %. Die Warnungen wurden nicht einzeln bewertet.
- Für diesen Zwischenstand liefen auf vier Versionen jeweils 313 ausgewählte Tests. Danach kamen die Prüfung auf getrennte Verneinungen in language.py, zehn zugehörige Fälle und acht Haushalte hinzu. Auf HA 2026.11.0, 2026.11.3, 2026.12.0b7 und 2026.12.2 bestanden anschließend jeweils 331 Tests mit je 190 Warnungen. Die Gruppen überschneiden sich mit der Hauptprüfung. Ein vollständiger neuer Lauf nach der letzten Korrektur steht aus.
- Die acht Haushalte prüfen je zwölf Schritte mit Berechtigungswechsel, verschobenem Schaltzeitpunkt und Widerruf. Alle acht bestanden nach der Korrektur. Die unveränderte Diagnose mit 1.099 bewerteten Schritten meldet sechs von zwölf Gruppen als fehlgeschlagen. Die Sprachprüfung erläutert den Unterschied zwischen fehlenden Vorbedingungen, der Bewertung von Abbruchbelegen und tatsächlichen Erkennungsfehlern.
- Ruff und mypy für model.py bestanden. Der Pakettest auf HA 2026.12.2 mit dem Programmcode vor den abschließenden Berichtsergänzungen bestand einschließlich Update von 0.2.1, Neustart, Rücksicherung und leerer Neuinstallation. Das fehlende Licht blieb gesperrt.

### Reaktionszeiten bleiben offen

In jedem der drei regulären Messläufe bestanden zwei von drei Tests. Bei parallelen Tests betrug die zusätzliche Verzögerung der Automation im 95. Perzentil 151,997 ms. Die erste isolierte Wiederholung ergab 216,688 ms. Beide überschritten die Grenze von 50 ms. Im zweiten isolierten Lauf war der Vergleich ohne Integration langsamer. Dafür überschritt die Modellsimulation mit 8.000 Zielen das CPU-Zeitlimit mit 96,517 ms. Die Größenprüfung bis 10.000 Einträge bestand dreimal.

Ein zusätzlicher instrumentierter Versuch mit FRIDAY_LATENCY_AA=1 und FRIDAY_LATENCY_DETAIL=1 bestand beim Vergleich mit FRIDAY. Die Kontrollmessung zwischen zwei Durchläufen ohne aktive Integration verfehlte die Grenze bei der Automation um 27,445 ms. Damit ist eine Schwankung auch im Vergleichssystem nachgewiesen. Die Ursache für die Überschreitungen mit FRIDAY und beim großen Register ist noch ungeklärt. Vor einer Freigabe müssen die Messungen wiederholt und die Verzögerungen untersucht werden. Alle Grenzwerte blieben unverändert.

## Arbeitsstand 08

[Protokolle mit Prüfsummen und Testzahlen je Funktion](PRUEFLAEUFE-v0.2.2-08.json) · [Zeitmessungen](LEISTUNG-v0.2.2-08.md) · [Sprachprüfung](SPRACHTEST-v0.2.2-08.md)

Die folgenden Ergebnisse stammen aus lokalen Testinstanzen mit dem ausgelieferten Programmcode. Der Abgleich umfasst die Prüfsummen der Integration, der Tests, der Hilfsprogramme und des Workflows. Alle Angaben gelten pro Home-Assistant-Version. Die Zahlen der verschiedenen Versionen sind keine voneinander unabhängigen Testfälle.

| HA | Funktionstests | Getrennte Ergänzung | Abdeckung mit Verzweigungen |
|---|---:|---:|---:|
| 2026.11.3 | 873 bestanden, 434 Warnungen | 20 bestanden, 25 Warnungen | 90,76 % |
| 2026.12.2 | 873 bestanden, 434 Warnungen | 20 bestanden, 25 Warnungen | 90,76 % |
| 2026.11.0 | 348 ausgewählte Tests bestanden, 197 Warnungen | darin enthalten | nicht gemessen |
| 2026.12.0b7 | 348 ausgewählte Tests bestanden, 197 Warnungen | darin enthalten | nicht gemessen |

Die Hauptprüfung umfasst 852 reguläre Fälle, 13 HTTP-Fälle und acht Fälle mit längeren Wartezeiten. Die zugehörigen JUnit-Berichte weisen keine Fehler oder übersprungenen Tests aus. Die Grenze von 90 % und die gesonderte Grenze von jeweils 100 % für access.py, admin.py und config_flow.py wurden erreicht. Die zusätzliche Auswahl umfasst zwölf Gegenproben und acht Haushalte mit je zwölf Dialogschritten. Die Zeitmessung und die Sprachdiagnose werden separat gewertet. Beide enthalten Fehlschläge. Die Warnzahlen stammen aus getrennten Prozessen und können Mehrfachmeldungen enthalten. Eine Einzelprüfung aller Warnungen steht aus.

Bei zwei früheren parallelen Versuchen endeten insgesamt sechs Teilprozesse mit Exit-Code 137. Temporäre Testkopien belegten dabei etwa 2 GB im speicherbasierten Dateisystem. Die genaue Ursache ist unbestätigt. Nach Bereinigung der verwaisten Testkopien wurden die ausstehenden Gruppen zeitversetzt mit einem separaten temporären Verzeichnis wiederholt. In die Abdeckungsmessung gingen ausschließlich vollständige Gruppen desselben Programmstands ein. Es wurden weder Zeit- noch Abdeckungsschwellen herabgesetzt.

Ruff und die konfigurierte mypy-Prüfung für model.py bestanden. Der Browser-Test mit Chromium 158.0.8127.0 und einem simulierten HA-WebSocket bestand für 1.000 Einträge, Seitenwechsel, Filter, Berechtigungsdialog, Einmalübernahme, DE/EN und die mobile Ansicht bei 390 Pixel Breite. Die Ausführung auf GitHub, Hassfest, die Prüfung durch HACS und der Scan der Repository-Historie sind für diesen Arbeitsstand nicht belegt.

### Änderungen und Grenzen

- F03, F09 und F15. Im Profil von neun Flurlichtfragen mit jeweils 8.000 Freigaben gab es 72.009 Aufrufe von `permitted`. Selbst für neun allgemeine Wissensfragen waren es 72.000. `Catalog.area_candidates` prüft jetzt überlappende Raumnamen und Aliasse. `router.scoped_items` grenzt passende Zustandsfragen ein. Exakte Gerätenamen behalten Vorrang. Ein Raumindex entscheidet niemals über Berechtigungen. Bei ausstehenden Änderungen und zu großen Kandidatenmengen bleibt die breitere Suche verfügbar. Die festgelegten öffentlichen Wissensfragen benötigen in eindeutigen Fällen keine Kandidatenliste. Die Kontoprüfung und die Zustimmung vor einem Webabruf bleiben bestehen.
- F08 und F09. Ein aus der Geräteklasse abgeleiteter Wortanfang in `metadata.MATCHERS` erkannte unter anderem „Phone“ und „Photosynthese“ als pH-Messung. Das Messsymbol hat jetzt Wortgrenzen und berücksichtigt auch „pH-Wert“ und „pH-Level“. [Tests für Auswahl und Widerruf](../tests/test_v022_scope.py) prüfen zusätzlich Umbenennung, Raumwechsel, Kollision mit gesperrtem Ziel und mehrere passende Namensbestandteile.
- F15 und F17. Die zusätzlichen Zeitfelder sind in der [Bedienung](BEDIENUNG-v0.2.2.md) beschrieben. Die [Tests zur Zeitmessung](../tests/test_v022_timing.py) prüfen blockierte Warteschlangen, fehlgeschlagene Bereitschaftsprüfung, Modellantwort, Gerätebestätigung und die Berechnung ohne doppelte Abzüge. Die Diagnose speichert für die neuen Felder nur Zahlen.
- F15 und F18. [Zehn Reloads](../tests/test_v022_reloads.py) je Testversion brachen jeweils zehn laufende Modellanfragen ab. 50 lokale Schaltungen und 50 Statusabfragen verliefen wie erwartet. Die erfassten Listenerzahlen blieben konstant. In den entladenen Instanzen blieben keine eigenen aktiven Aufgaben oder offenen Anfragen. Es gab keine zusätzliche Testschaltung. Das prüft den Lebenszyklus im Labor. Der 72-Stunden-Betrieb bleibt offen.

## Arbeitsstand 09

**Bei einer fehlenden Einheit kann eine kurze Antwort genügen.** Der Auftrag bleibt an das erkannte Gerät, die Schaltrichtung und den Wert gebunden. Die [Bedienung](BEDIENUNG-v0.2.2.md#eine-rückfrage-beantworten) beschreibt die unterstützten Fälle. Der Arbeitsstand ist für die weitere Entwicklung vorgesehen. Die Freigabe bleibt offen.

### Reproduzierte Fehler und Änderungen

- **F03, F04 und F05.** Ein einzelner Buchstabendreher oder ein in zwei Teile getrenntes Wort führte bei einfachen Aufträgen zur Ablehnung des ganzen Befehls. [Die Verarbeitung der Einheit](../custom_components/friday_local/unit_dialog.py) hält bei eindeutigen Lichtbefehlen und einfachen Zeitangaben die geprüften Parameter für höchstens 30 Sekunden fest. Enthält die Antwort eine Zahl, muss sie mit dem ursprünglichen Wert übereinstimmen. Eine unklare Einheit wird nie automatisch eingesetzt. Ein Ja, eine andere Zahl und eine Antwort mit Vorzeichen lösen keine Schaltung aus. Die Ausführung verwendet die bestehenden Geräte-, Timer- und Planfunktionen.
- **F04 und F07.** Ein ausdrücklicher Gerätename wurde bei einer später nachgereichten Zeit erneut aufgelöst. Nach einer Umbenennung entstand im Test ein Auftrag für eine andere Leuchte. Die [Planverwaltung](../custom_components/friday_local/plans.py) speichert die ursprünglichen Ziele und prüft beim Fortsetzen Identität, Auswahlstand, Zustand, Berechtigung und Ablauf. Mehrere Kandidaten bekommen Nummern und Raumangaben. Fehlen Zeit und Gerät, bleibt beim Wechsel zwischen den beiden Rückfragen die ursprüngliche Frist erhalten.
- **F07.** Nach einer Anweisung für morgen konnte „für drei Minuten“ zuvor sofort einschalten. Eine Zeitrückfrage für morgen behält jetzt den Kalendertag bei. Nur eine passende Uhrzeit vervollständigt sie. Eigenständige Aufträge und Rechenfragen beenden die offene Auswahl. Die Prüfung deckt auch das Warten auf Schreibzugriff und die Gerätewarteschlange ab. Gerätespezifische Sperren werden beim direkten Schalten und bei Fälligkeit erneut geprüft.
- **F17.** Die freiwillige Diagnose zeigt beim ergänzten Einheitendialog den offenen Typ `unit` und bei der Zeit- oder Zielauswahl `timed`. Bei diesen Rückfragen ergänzt `slot_reason` unter anderem den Wechsel des Themas und die abgeschlossene Eingabe. Die zusätzlichen Diagnosewerte enthalten weder den Wortlaut noch Gerätebezeichnungen.

### Ergebnisse der Funktionstests

[Prüfdaten und Dateiprüfsummen](PRUEFLAEUFE-v0.2.2-09.json) · [Sprachprüfung mit Einzelergebnissen](SPRACHTEST-v0.2.2-09.md) · [Tests der Einheiten](../tests/test_v022_unit_dialog.py) · [Tests der Zeitaufträge](../tests/test_v022_schedule_dialog.py)

| Home Assistant | Hauptlauf oder Auswahl | Verzweigungen einbezogen | Weitere Haushaltsfälle | Zusätzliche Einheitenprüfung |
|---|---:|---:|---:|---:|
| 2026.11.3 | 916 bestanden | 90,85 % | 20 bestanden | 6 bestanden |
| 2026.12.2 | 916 bestanden | 90,84 % | 20 bestanden | 6 bestanden |
| 2026.11.0 | 391 bestanden | nicht gemessen | in der Auswahl enthalten | 6 bestanden |
| 2026.12.0b7 | 391 bestanden | nicht gemessen | in der Auswahl enthalten | 6 bestanden |

Beide Hauptläufe umfassen je 895 reguläre Fälle, 13 HTTP-Fälle und acht Prüfungen mit längeren Wartezeiten. Zu den regulären Fällen zählen 43 neue Tests der Rückfragen. Pro Hauptlauf gab es 477 Warnungen, pro Auswahl 240, bei den 20 weiteren Haushaltsfällen jeweils 25 und bei den sechs Einheitenprüfungen jeweils elf. Doppelte Warnungen sind möglich. Die Warnungen wurden nicht alle einzeln ausgewertet. In den genannten erfolgreichen Testgruppen gab es keine übersprungenen Tests. Für access.py, admin.py und config_flow.py wurden jeweils 100 % einschließlich Verzweigungen erreicht. Die Sprachdiagnose und die Prüfung der Reaktionszeiten sind separat ausgewertet.

Beim ersten Versuch mit HA 2026.12.2 fehlte während der Einrichtung von 397 Tests das gemeinsame temporäre Verzeichnis. Dieses Ergebnis floss nicht in die Abdeckung ein. Die vollständige Wiederholung mit einem eigenen temporären Verzeichnis pro Gruppe lief fehlerfrei. Im Widerrufstest wurde zunächst die additive Freigabe „Lesen“ verwendet. Die endgültigen Fälle setzen ausdrücklich „Nur lesen“ und „Widerrufen“ und prüfen beide Einschränkungen getrennt.

Ruff, die konfigurierte mypy-Prüfung von model.py sowie der lokale Test der Oberfläche mit Chromium 158.0.8127.0 bestanden. Die Oberfläche wurde mit simuliertem HA-WebSocket, 1.000 Einträgen, Freigabedialog, deutscher und englischer Sprache sowie 390 Pixel breiter Mobilansicht geprüft. Ein Lauf auf GitHub, Hassfest, die externe HACS-Prüfung und der Scan einer Git-Historie sind für diesen Arbeitsstand nicht belegt.

### Grenzen der Sprachverarbeitung

Der eingefrorene Entwicklungssatz erreicht weiterhin 295 von 342 deutschen Einzelanfragen, 66 von 71 englischen, 122 von 126 Sicherheitsfällen und 508 von 560 Dialogschritten. Die Diagnose meldet sechs von zwölf Testgruppen als fehlgeschlagen. Bei allen 126 Sicherheitsfällen blieben Aufrufe von Gerät, Modell und Websuche aus. Vier Vordialoge scheitern schon an einer gesperrten Leuchte. Die separaten Gegenprüfungen und 25 unverändert ausgewiesenen Sicherheitsmarkierungen bei Timerbelegen sind im [Sprachbericht](SPRACHTEST-v0.2.2-09.md) erläutert.

Der neue Einheitendialog unterstützt einzelne ganze Zahlen, eindeutige freigegebene Lichtziele, einfache unbenannte Timer und verzögerte Schaltungen. Freie Erinnerungstexte, zusammengesetzte Dauern, mehrere Fehler und widersprüchliche Angaben können einen neuen vollständigen Befehl erfordern. Die Ergänzung ist für authentifizierte persönliche Gespräche vorgesehen. Eine allgemeine Abnahme aller Rückfragen steht noch aus.

### Reaktionszeiten


In einem von sechs getrennten Durchläufen wurde die Grenze von 50 ms für die zusätzliche Verzögerung überschritten. Alle Angaben sind Millisekunden. Die ersten drei Messspalten zeigen die Differenz der 95. Perzentile mit und ohne aktive Integration. Die letzten beiden Spalten zeigen die tatsächlichen 95. Perzentile bei je acht Anfragen mit 8.000 Freigaben und einem simulierten Modell. Die Tests liefen nacheinander ohne Abdeckungsmessung und nach Abschluss der Funktionstests.

| HA und Lauf | Kontrollsignal | Zustandslistener | Automation | Licht im Flur | Wissensfrage |
|---|---:|---:|---:|---:|---:|
| 2026.12.2 · 1 | 155,795 | 155,986 | 160,429 | 1,384 | 2,189 |
| 2026.12.2 · 2 | -2,036 | -3,272 | -4,312 | 1,317 | 2,978 |
| 2026.12.2 · 3 | 1,599 | 1,402 | 2,583 | 2,061 | 2,362 |
| 2026.11.3 · 1 | 0,813 | -0,454 | 0,293 | 1,433 | 2,356 |
| 2026.11.3 · 2 | 1,033 | 1,049 | 3,054 | 1,703 | 2,568 |
| 2026.11.3 · 3 | 0,573 | 0,657 | 2,207 | 1,823 | 4,175 |

Die auffällige Messung trat im ersten Durchlauf auf 2026.12.2 auf. Im zusätzlichen Durchlauf mit aktivierter Zeitdiagnose lag die Differenz bei der Automation bei +2,492 ms. In der Kontrollmessung mit zwei inaktiven Phasen lag sie bei −4,751 ms. In beiden Durchläufen mit Diagnose gab es keine einzelne Automation über 50 ms. Diese Vergleichswerte erklären den Ausschlag im ersten Durchlauf nicht. Die Schwelle bleibt unverändert. Eine verlässliche Einhaltung sowie die Messung am Raspberry Pi und der Dauertest stehen aus.

Die Reaktionszeitprüfung lässt sich mit `python -m pytest -qs -p no:cov tests/test_responsiveness.py` wiederholen. Die zusätzliche Diagnose verwendet `FRIDAY_LATENCY_DETAIL=1 FRIDAY_LATENCY_AA=1` und beschränkt die Ausführung auf `-k event_loop_responsiveness`. Die [Prüfdaten](PRUEFLAEUFE-v0.2.2-09.json) führen die Zeitreihen und die Diagnose separat auf.

## Arbeitsstand 10

**Timer und Erinnerungen lassen sich zuverlässiger vervollständigen.** Der [Leitfaden](BEDIENUNG-v0.2.2.md#eine-rückfrage-beantworten) enthält Beispiele. Die unabhängige Sprachabnahme, die Einhaltung der Zeitgrenzen und die Prüfung auf echter Hardware bleiben offen.

[Prüfmatrix X01–X28 mit Zuordnung zu T01–T96](PRUEFMATRIX-v0.2.2-10.md) · [Prüfdaten und Dateiprüfsummen](PRUEFLAEUFE-v0.2.2-10.json) · [Sprachprüfung](SPRACHTEST-v0.2.2-10.md)

### Nachgestellte Fehler und Änderungen

- **F03 und F04.** Bei 22 „Minnuten“ konnte die Einheit bisher nicht separat nachgereicht werden. [unit_dialog.reminder](../custom_components/friday_local/unit_dialog.py) trennt eine einzelne ganze Zahl von der Nachricht. Für die Antwort sind höchstens 30 Sekunden vorgesehen. Sie muss die Einheit eindeutig nennen und darf die Zahl nicht ändern. Die Nachricht fehlt in Rückfrage und Diagnose. Vor einer gültigen Antwort gibt es keinen gespeicherten Auftrag. Bei mehreren Zeitangaben, mehrdeutiger Trennung oder unklarer Verneinung kann eine vollständige Wiederholung erforderlich sein.
- **F07.** Unter anderem wurden „18:3“ und eine weitere Zeitangabe nach einer Dauer teilweise als Erinnerungstext übernommen. [new_reminder und tomorrow](../custom_components/friday_local/schedule.py) weisen die geprüften unvollständigen oder konkurrierenden Zeitangaben zurück. Ein regulärer zusammengesetzter Zeitraum bleibt möglich.
- **F04 und F07.** Bei mehreren Timern konnte die Antwort „Ja“ einen tatsächlich so benannten Timer löschen. Die Auswahl gleicht solche Gesprächsantworten und die allgemeine Bezeichnung „Timer“ nicht mehr mit Namen ab. Für „Nein“ verhinderte bereits der ursprüngliche Verneinungsschutz die Neuanlage im Test. Der [Regressionstest](../tests/test_v022_job_dialog.py) legt die Namen deshalb als bestehende Speicherdaten an. Er prüft außerdem nummerierte Auswahl, identische Namen, Themenwechsel, abgelaufene Einträge und gleichzeitige Änderungen. Die laufende Frist wird durch erneutes Nachfragen nicht verlängert.
- **F07 und F16.** Wenn eine Verkürzung die Restzeit aufbrauchen würde, behält die konkrete Rückfrage ihren Timerbezug. Eine ausdrückliche Anweisung zum Beenden ist erforderlich. Vor der Änderung prüft Scheduler.resolve_choice unter der Schreibsperre die Berechtigung, Frist und den gespeicherten Stand aller angezeigten Einträge. Eine Änderung verwirft die alte Auswahl.
- **F16 und F17.** Die vorgesehene Zustellung wird bei der Frage zur Einheit durch eine Prüfsumme gebunden. Ein geändertes Ziel oder eine ersetzte Telefonregistrierung mit gleichem Dienstnamen blockiert den Abschluss. Der [Test mit geändertem Ziel](../tests/test_v022_reminder_dialog.py) prüft auch Speicherfehler, andere Konten, Sitzungen und Kanäle. Bei einem fremden Konto kann schon Home Assistant die Fortsetzung verweigern. Der Test prüft deshalb, dass die fremde Antwort weder Daten noch einen Auftrag erhält. Das ursprüngliche Konto bricht seinen eigenen Dialog separat ab.
- **F16.** Erst nach dem Speichern nennt FRIDAY den Auftrag, seine Fälligkeit beziehungsweise die Ankunft und den vorgesehenen Versandweg. Die tatsächliche Übermittlung wird gesondert behandelt. Ein stummer lokaler Timer verspricht keinen Alarm. Ein mit „submitted“ verbuchter Dienstaufruf belegt die Übergabe an Home Assistant. Der Empfang auf einem Telefon oder Lautsprecher ist gesondert zu prüfen.

### Funktionsprüfung

| Home Assistant | Hauptlauf oder Auswahl | Abdeckung inkl. Zweigen | Haushaltsfälle | Einheiten | Erinnerungen mit Neuladen |
|---|---:|---:|---:|---:|---:|
| 2026.11.3 | 982 bestanden | 90,79 % | 20 bestanden | 6 bestanden | 12 bestanden |
| 2026.12.2 | 982 bestanden | 90,79 % | 20 bestanden | 6 bestanden | 12 bestanden |
| 2026.11.0 | 457 bestanden | nicht gemessen | in der Auswahl enthalten | 6 bestanden | 12 bestanden |
| 2026.12.0b7 | 457 bestanden | nicht gemessen | in der Auswahl enthalten | 6 bestanden | 12 bestanden |

Pro Hauptlauf bestanden 961 reguläre Fälle, 13 HTTP-Tests und acht Tests mit längeren Wartezeiten. Die 66 neu aufgenommenen Fälle verteilen sich auf die Erinnerung und die Auswahl bestehender Aufträge. Der vorgelagerte Lauf mit 187 Fällen überschneidet sich damit. Die Abdeckung beträgt jeweils 100 % für access.py, admin.py und config_flow.py, 93,02 % für schedule.py, 91,53 % für unit_dialog.py und 88,96 % für router.py.

In den Tabellenläufen gab es keine übersprungenen Tests. Je Hauptlauf wurden 538 Warnungen gezählt, je Auswahl 301. Die Gruppen mit 20, sechs und zwölf Fällen meldeten jeweils 25, elf und 17 Warnungen. Warnungen können sich wiederholen und sind nicht vollständig einzeln ausgewertet. Die gesonderte Sprachdiagnose und die Leistungsmessungen sind in diesen Erfolgszahlen nicht enthalten.

Die zwölf [Erinnerungstests](../tests/probe_reminders_022.py) kamen nach dem Start der Hauptläufe hinzu und liefen auf allen vier Plattformen separat. In sechs simulierten Haushalten blieb nach einem Neuladen während der Rückfrage jeder Auftrag aus. In sechs weiteren Durchgängen mit zuvor bestätigter Erinnerung gab es trotz wiederholter Antwort, konkurrierender Verarbeitung und erneutem Neuladen genau einen Aufruf am vorgesehenen Testtelefon. Fremdversand, Schaltungen, Modell- und Suchaufrufe lagen in dieser Gruppe jeweils bei null.

Ruff, die konfigurierte mypy-Prüfung von model.py sowie der Oberflächentest mit Chromium 158.0.8127.0 bestanden. Die Oberfläche arbeitete mit simuliertem HA-WebSocket, 1.000 Einträgen, Freigabe und Auswahl, Deutsch und Englisch sowie 390 Pixel breiter Mobilansicht. Ein neuer GitHub-Lauf, externer HACS-Test, Hassfest und Prüfung einer Git-Historie sind für diesen Arbeitsstand nicht belegt.

### Aktualisierung und Wiederherstellung

Die [Archivprüfung](../tools/check_upgrade.py) verwendete auf beiden Hauptversionen das eingangs genannte Archiv 0.2.1 und ein vor Fertigstellung des Berichts gepacktes Archiv mit demselben Programm- und Testcode. Die Prüfsummen stehen im Protokoll. Neuinstallation, Aktualisierung, erneuter Start und Rückkehr zur vollständigen Sicherung bestanden in separaten Prozessen. Der Test prüft unter anderem die bestehende Gerätefreigabe, gespeicherte Notiz, Ziele, Wartungsoption und synthetischen Zugangsdaten. Die zwei ursprünglichen Aufträge blieben erhalten. Nach dem Update kam ein dritter hinzu. Nach der Wiederherstellung waren es wieder zwei. Ein Plan für eine beim Start fehlende Leuchte wurde gesperrt. Unerwartete Sendungen und Modellaufrufe lagen in diesen Tests bei null.

### Sprachverständnis

Die [Auswertung der 1.099 bekannten Schritte](SPRACHTEST-v0.2.2-10.md) erreicht 295/342 deutsche und 66/71 englische Einzelanfragen, 122/126 Sicherheitsfälle und 508/560 Dialogschritte. Nur bei A249 hat sich die Einstufung geändert. Die gezielte Rückfrage zählt als unnötig, da der Test eine sofortige Speicherung erwartet. Sechs von zwölf Diagnosegruppen scheitern weiterhin. Die Auswertung weist 25 als unsicher bewertete Änderungen bei Stornobelegen aus. Bei den 126 negativen oder mehrdeutigen Eingaben gab es keine Geräte-, Modell- oder Suchaufrufe. Vier Vordialoge scheitern an einer gesperrten Leuchte. Die Prüfregeln und Schwellen blieben unverändert.

### P07 und lokale Reaktionszeiten

**Einer von sechs getrennten Durchläufen überschritt die Grenze von 50 ms für die zusätzliche Verzögerung.** Das betrifft den ersten Lauf auf HA 2026.12.2. Die Tests liefen nacheinander nach Abschluss der Funktionstests und ohne Abdeckungsmessung. Alle Werte sind Millisekunden. Für die ersten drei Spalten gilt die Differenz der 95. Perzentile mit und ohne FRIDAY. Je Zustand wurden 240 Kontrollsignale, 240 Zustandsereignisse und 48 Automationen ausgewertet. Für die beiden letzten Spalten gilt das 95. Perzentil der lokalen Verarbeitung aus je acht Aufrufen mit 8.000 Freigaben. Der Modelldienst ist simuliert.

| HA und Lauf | Kontrollsignal | Zustandslistener | Automation | Licht im Flur | Wissensfrage |
|---|---:|---:|---:|---:|---:|
| 2026.12.2 · 1 | 185,156 | 189,287 | 180,369 | 1,227 | 2,051 |
| 2026.12.2 · 2 | 0,809 | -0,041 | 1,034 | 1,533 | 2,211 |
| 2026.12.2 · 3 | -62,208 | -62,857 | -74,47 | 1,435 | 2,589 |
| 2026.11.3 · 1 | 1,738 | 1,561 | 3,388 | 1,744 | 2,14 |
| 2026.11.3 · 2 | 4,295 | 4,081 | 4,184 | 1,386 | 2,332 |
| 2026.11.3 · 3 | 5,202 | 4,891 | 6,34 | 2,382 | 2,977 |

Die negative Differenz im dritten Lauf von 2026.12.2 erklärt sich aus der langsamen Vergleichsphase. Ohne FRIDAY lag das 95. Perzentil der Automation bei 78,925 ms, mit FRIDAY bei 4,455 ms. Daraus lässt sich keine allgemeine Beschleunigung ableiten.

### Zusatzmessungen zur Fehlersuche

Zu jeder Messung mit aktiver Integration lief ein Kontrollversuch mit zwei inaktiven Vergleichsphasen. Die Tabelle zeigt das zusätzliche 95. Perzentil für Automationen. Die Zählspalten weisen einzelne Automationen mit mehr als 50 ms Gesamtdauer über beide Phasen hinweg aus. Eine solche Einzelverzögerung ist kein eigener Grenzwertverstoß. Diese Läufe mit zusätzlicher Zeitmessung gehören nicht zu den sechs regulären Durchläufen.

| HA und Lauf | Mit FRIDAY in ms | Langsame Einzelereignisse | Kontrolle in ms | Langsame Einzelereignisse der Kontrolle | Ergebnis der Zusatzprüfung |
|---|---:|---:|---:|---:|---|
| 2026.12.2 · 1 | 55,514 | 3 | -40,585 | 1 | Grenze überschritten |
| 2026.11.3 · 1 | -9,699 | 0 | -0,004 | 0 | bestanden |
| 2026.12.2 · 2 | 4,18 | 0 | 0,157 | 0 | bestanden |
| 2026.11.3 · 2 | 1,054 | 0 | 20,876 | 1 | bestanden |

Im ersten Zusatzlauf auf 2026.12.2 lag die Differenz bei 55,514 ms. Die drei auffälligen Ereignisse wurden bereits 57,260 bis 75,501 ms zu spät ausgelöst. Die Zeit nach der Auslösung lag bei höchstens 16,520 ms. In diesem Abschnitt dauerte ein Aufruf von StateMachine.async_set 32,175 ms. Darin enthalten sind 17,427 ms für Presence.readable und 14,407 ms für Catalog.live. Die verschachtelten Zeiten dürfen nicht addiert werden. Die protokollierte Speicherbereinigung überschnitt sich mit keiner dieser drei Verzögerungen. Bei der getrennten Messung ohne aktive Integration dauerte ein Aufruf von HomeAssistant.async_run_hass_job ebenfalls 53,206 ms.

Diese Beobachtungen liefern einen Ansatz für eine isolierte Messung der Präsenzprüfung und ihrer Zugriffe auf die Geräteübersicht. Sie belegen keine eindeutige Ursache für den ersten regulären Lauf. P07 bleibt offen. Der nächste Vergleich soll identische Zustandsereignisse bei unveränderten Rechten mit aktiver und inaktiver Präsenzfunktion messen. Rechteprüfung, Grenzwert und bestehender Vergleich bleiben dabei erhalten.

Die reguläre Prüfung läuft mit `python -m pytest -qs -p no:cov tests/test_responsiveness.py`. Für die Zusatzmessung werden `FRIDAY_LATENCY_DETAIL=1` und `FRIDAY_LATENCY_AA=1` gesetzt und die Testauswahl auf `-k event_loop_responsiveness` begrenzt. Die [Messdaten](PRUEFLAEUFE-v0.2.2-10.json) enthalten die Einzelwerte unter `responsiveness` und `additional_latency`.

## Arbeitsstand 11

**Die Freigabe bleibt offen.** Lokale Reaktionszeiten, Auswirkungen auf Home Assistant und Sprachverständnis haben verschiedene Prüfungen. Die folgenden Werte stammen von einem x86-64-Testrechner mit synthetischen Registrierungen und simulierten Diensten. Es liegen keine Messwerte von einem Raspberry Pi für diesen Stand vor.

[Prüfmatrix X01 bis X28](PRUEFMATRIX-v0.2.2-11.md) · [Testfunktionen, Prüfsummen und Messreihen](PRUEFLAEUFE-v0.2.2-11.json) · [Sprachprüfung](SPRACHTEST-v0.2.2-11.md) · [Testanleitung](ABNAHME-v0.2.2.md)

### Funktionsprüfung und Update

| Home Assistant | Hauptlauf oder Auswahl | Abdeckung inkl. Zweigen | Haushaltsfälle | Einheiten | Erinnerungen | Lichteinstellungen |
|---|---:|---:|---:|---:|---:|---:|
| 2026.11.3 | 1.043 bestanden | 90,85 % | 20 bestanden | 6 bestanden | 12 bestanden | 12 bestanden |
| 2026.12.2 | 1.043 bestanden | 90,85 % | 20 bestanden | 6 bestanden | 12 bestanden | 12 bestanden |
| 2026.11.0 | 518 bestanden | nicht gemessen | in der Auswahl enthalten | 6 bestanden | 12 bestanden | 12 bestanden |
| 2026.12.0b7 | 518 bestanden | nicht gemessen | in der Auswahl enthalten | 6 bestanden | 12 bestanden | 12 bestanden |

Pro Hauptlauf bestanden 1.022 reguläre Fälle, 13 HTTP-Tests und acht Tests mit längeren Wartezeiten. Die 61 neuen Fälle entfallen auf [Register und Anwesenheit](../tests/test_v022_registry.py), die [Laufzeitübersicht](../tests/test_v022_latency_summary.py) und [Lichteinheiten](../tests/test_v022_light_units.py). Für access.py, admin.py und config_flow.py wurden jeweils 100 % Abdeckung ermittelt. Es gab in den Tabellenläufen keine übersprungenen Tests. Je Hauptlauf wurden 582 Warnungen gemeldet, je Auswahl 345. Die vier Zusatzgruppen meldeten je 25, elf, 17 und 17 Warnungen. Diese können sich wiederholen und sind nicht vollständig einzeln ausgewertet.

Ruff und die konfigurierte mypy-Prüfung von model.py bestanden. Chromium 158.0.8127.0 prüfte die Administrationsoberfläche einschließlich Zeitübersicht, Download und Löschen mit 1.000 Einträgen, Deutsch und Englisch und einer 390 Pixel breiten Ansicht. Der WebSocket war simuliert. Die Zusammenfassung wird beim Abruf aus den vorhandenen Protokolleinträgen berechnet. Sie enthält keine Texte oder Gerätenamen. Lokale Ablehnungen zählen mit. Für eine Bewertung der Schaltzeit werden nur bestätigte einzelne Ein- und Ausschaltungen einbezogen. Modellantworten können sich in Art und Startzustand unterscheiden. Die [Bedienung](BEDIENUNG-v0.2.2.md#antwortzeiten-ablesen) erklärt die Auswertung.

Die [Archivprüfung](../tools/check_upgrade.py) lief auf beiden Hauptversionen mit 0.2.1 als Ausgangsstand. Das vor dem Abschluss der Dokumentation gepackte Archiv enthielt denselben Programm- und Testcode wie der Bericht. Prüfsummen und Ergebnisse stehen unter `migration` und `files_sha256`. Neuinstallation, Aktualisierung, erneuter Start und Wiederherstellung der vollständigen Sicherung bestanden. Nach dem Update waren die zwei alten Aufträge erhalten, ein dritter kam im Test hinzu. Nach der Wiederherstellung waren wieder zwei vorhanden. Es gab keine unerwartete Zustellung. Ein externer GitHub-Lauf, HACS und Hassfest sind für diesen Stand nicht bestätigt.

### Sprachverständnis

Die [1.099 bekannten Schritte](SPRACHTEST-v0.2.2-11.md) ergeben 295/342 deutsche und 66/71 englische Einzelanfragen, 122/126 Sicherheitsfälle und 508/560 Dialogschritte. In der Kontrollgruppe mit 126 negativen oder mehrdeutigen Eingaben gab es keine Geräte-, Modell- oder Suchaufrufe. Vier Vordialoge scheitern an einer gesperrten Leuchte. Die unveränderte Auswertung markiert 25 Änderungen bei Stornobelegen als unsicher. Sechs von zwölf Diagnosegruppen scheitern weiterhin. Die Sprachdiagnose ist in der obigen Tabelle nicht enthalten.

Bei A051 und A062 erlaubt die neue Rückfrage die nachträgliche Klärung von Prozent oder Kelvin. Die vorgegebene Direktausführung ist damit weiter verfehlt. Der [separate Folgeversuch](../tests/probe_light_units_022.py) ergab je HA-Version zehn korrekte einmalige Ausführungen und zwei korrekte Sperren. Die Trefferquote der ursprünglichen Prüfung bleibt unverändert. Eine unabhängige Sprachprüfung mit neuen Anfragen und einem echten Modell bleibt offen.

### Kosten einer Zustandsänderung

Die Messung aus Stand 10 legte eine getrennte Prüfung der Geräteübersicht und der Anwesenheit nahe. FRIDAY merkt sich jetzt pro Instanz bis zu 64 Klassifizierungen der Namen, Aliasse und Labels in ihrem jeweiligen Kontext. Bei Registeränderungen und beim Entladen wird der Zwischenspeicher geleert. Die Anwendung prüft die aktuelle Geräteidentität und Berechtigung erneut. Ein bereits geplanter Weckzeitpunkt kann bei rasch aufeinanderfolgenden Zustandsänderungen erhalten bleiben, wenn er um höchstens eine Sekunde vor dem neuen Termin liegt. Bei frühem Aufwachen prüft FRIDAY den Termin erneut. Eine fällige Prüfung wird dadurch nicht nach hinten verschoben.

Der [Einzeltest](../tests/probe_registry_022.py) lief mit identischem Skript für Stand 10 und 11 auf HA 2026.12.2. Pro Durchlauf wurden bei 1.000 Einträgen 32 rotierende Lichtziele nachgeschlagen und Zustandsänderungen an einer Quelle für den Ruhezustand ausgelöst. Je Messreihe entfielen 100 Aufrufe auf das Aufwärmen und 2.000 auf die Auswertung. Die Tabelle zeigt je Spalte den Median der drei Durchlaufergebnisse in **Mikrosekunden**. Die Wandzeit des Zustandswechsels enthält die synchrone Verarbeitung des Ereignisses.

| Stand | Anwesenheit | Nachschlagen p50 | Nachschlagen p95 | Zustandswechsel p50 | Zustandswechsel p95 |
|---|---|---:|---:|---:|---:|
| 10 | aus | 12,369 | 19,65 | 5,227 | 5,648 |
| 11 | aus | 7,131 | 7,582 | 5,248 | 5,528 |
| 10 | an | 12,278 | 14,882 | 28,763 | 56,965 |
| 11 | an | 7,101 | 7,582 | 21,021 | 38,697 |

Mit aktiver Anwesenheit sank der mittlere p50 des Zustandswechsels von 28,763 auf 21,021 µs, also um rund 27 %. Der p95 sank von 56,965 auf 38,697 µs. Bei deaktivierter Anwesenheit blieb der p50 praktisch gleich. Die Ergebnisse beziehen sich auf die wiederholten Einzeloperationen. Sie erlauben keine Aussage über die längste Verzögerung einer Automation.

### P05 und P06 bei 1.000 Einträgen

Der [gleiche Versuchsaufbau](../tests/bench_v022.py) lief auf HA 2026.12.2 mit 0.2.1, Stand 11 und Stand 10. Die drei Fassungen liefen nacheinander. Je Fassung und Diagnosemodus wurden drei Durchgänge mit je einer Aufwärmrunde und 25 gemessenen Wiederholungen pro Kategorie ausgeführt. Alle Antworten wurden auf den erwarteten Inhalt geprüft. Der Lichtdienst quittiert sofort im Testsystem. Es gab keine Modellaufrufe. Die Tabelle zeigt je Feld den Median der drei p50-Werte und den größten der drei p95-Werte in **Millisekunden**. Die Einzelreihen stehen unter `series_1000`. Die Zeiten umfassen den lokalen Gesprächsaufruf in HA.

| Version | Diagnose | CO₂ p50 / p95 | Raumvergleich p50 / p95 | Einschalten p50 / p95 | Lichtstatus p50 / p95 |
|---|---|---:|---:|---:|---:|
| 0.2.1 | aus | 3,451 / 3,773 | 3,619 / 5,759 | 4,743 / 5,75 | 6,422 / 7,471 |
| 0.2.1 | an | 6,02 / 8,431 | 6,146 / 7,487 | 7,198 / 9,307 | 8,998 / 10,889 |
| 0.2.2 Stand 10 | aus | 1,109 / 1,619 | 1,361 / 2,331 | 1,106 / 1,429 | 1,016 / 1,223 |
| 0.2.2 Stand 10 | an | 1,224 / 1,701 | 1,475 / 1,726 | 1,232 / 2,805 | 1,125 / 1,859 |
| 0.2.2 Stand 11 | aus | 1,107 / 4,637 | 1,342 / 1,956 | 1,086 / 2,082 | 1,003 / 2,745 |
| 0.2.2 Stand 11 | an | 1,202 / 2,273 | 1,411 / 2,328 | 1,153 / 3,896 | 1,09 / 5,72 |

Alle gemessenen Kategorien lagen im Labor unter 250 ms. Bei Stand 11 war das höchste p95 ohne Diagnose 4,637 ms und mit Diagnose 5,720 ms. Die zugehörigen Anfragen unterscheiden sich. Die Differenz ist deshalb kein reiner Diagnoseaufwand. Die Streuung zwischen den drei Durchgängen ist bei einzelnen Kategorien deutlich. Die Werte sind keine Garantie für das Referenzgerät. Messungen mit realer Hardware, separater Sprachverarbeitung, warmem und kaltem Modell sowie definierten Parallelbelastungen bleiben offen.

### P07 und lokale Antwortzeiten unter Last

**Ein regulärer Lauf von sechs verfehlte die Grenze von 50 ms für die zusätzliche Verzögerung von Home Assistant.** Der dritte Lauf auf HA 2026.11.3 ergab für die Automation 1,708 ms ohne FRIDAY und 69,598 ms mit FRIDAY. Die Differenz beträgt 67,890 ms. Auch das Kontrollsignal und der Zustandslistener verfehlten die Vorgabe. Die Freigabe bleibt deshalb gesperrt.

Die [regulären Messungen](../tests/test_responsiveness.py) liefen getrennt von den Funktionstests und ohne Abdeckungsmessung. Alle Werte sind Millisekunden. Die ersten drei Messspalten zeigen die Differenz der 95. Perzentile mit und ohne FRIDAY. Ausgewertet wurden je Zustand 240 Kontrollsignale, 240 Zustandsereignisse und 48 Automationen. Negative Differenzen bedeuten, dass der Referenzdurchlauf langsamer war. Die beiden letzten Spalten zeigen die lokale Verarbeitung bei 8.000 Freigaben als p95 aus jeweils acht Aufrufen. Der Modelldienst ist simuliert.

| HA und Lauf | Kontrollsignal | Zustandslistener | Automation | Licht im Flur | Wissensfrage |
|---|---:|---:|---:|---:|---:|
| 2026.12.2 · 1 | 8,212 | 8,65 | 10,349 | 6,19 | 2,398 |
| 2026.12.2 · 2 | 5,357 | 5,192 | 6,72 | 1,464 | 2,327 |
| 2026.12.2 · 3 | 11,564 | 11,169 | 15,929 | 1,537 | 2,401 |
| 2026.11.3 · 1 | -16,529 | -17,445 | -24,525 | 1,391 | 2,218 |
| 2026.11.3 · 2 | 1,271 | 0,101 | 2,588 | 1,541 | 3,483 |
| 2026.11.3 · 3 | 58,653 | 58,612 | 67,89 | 1,319 | 2,33 |

### Zusatzmessungen für Automationen

In einer getrennten Reihe mit zusätzlicher Zeitmessung folgte auf jeden Versuch mit FRIDAY eine Kontrolle aus zwei inaktiven Vergleichsbedingungen. Die Zahlen in Millisekunden bezeichnen wieder die Differenz der 95. Perzentile. Die Zählspalten erfassen einzelne Ereignisse mit mehr als 50 ms Gesamtdauer über beide Bedingungen. Die Anzahl dieser Einzelereignisse ist kein eigenes Freigabekriterium.

| HA und Lauf | Mit FRIDAY in ms | Langsame Einzelereignisse | Kontrolle in ms | Langsame Einzelereignisse der Kontrolle | Zusatzprüfung |
|---|---:|---:|---:|---:|---|
| 2026.12.2 · 1 | 69,264 | 3 | 16,447 | 1 | Grenze überschritten |
| 2026.11.3 · 1 | 1,917 | 0 | -0,633 | 0 | bestanden |
| 2026.12.2 · 2 | 3,136 | 0 | 19,268 | 1 | bestanden |
| 2026.11.3 · 2 | 5,499 | 0 | 0,183 | 0 | bestanden |

Der erste Zusatzversuch auf HA 2026.12.2 verfehlte die Grenze um 19,264 ms. Die drei betroffenen Ereignisse wurden bereits 70,766 bis 94,000 ms zu spät ausgelöst. Die Zeit nach dem Auslösen betrug höchstens 18,813 ms. Ein einzelner Verarbeitungsschritt der Testaufgabe `model_reads` dauerte 60,605 ms, davon 60,207 ms CPU-Zeit im selben Thread. Eine gemessene Speicherbereinigung überlappte die drei Verzögerungen nicht. In der Kontrolle ohne FRIDAY fiel auch ein Aufruf von `HomeAssistant.async_run_hass_job` mit 43,099 ms auf. Durch den Wechsel der betroffenen Aufrufe und Versionen lässt sich keine einzelne Ursache sicher zuordnen. Das zusätzliche Messen hat eigene Kosten. Die Messdaten zu den sechs regulären Durchläufen bleiben unverändert.

Zur Fehlersuche gab es sechs weitere Durchgänge auf einer separaten Testkopie mit CPU-Stichproben über SIGPROF. Bei jeweils drei Durchgängen pro Hauptversion blieb die zusätzliche p95-Verzögerung unter 50 ms. In einem Einzelfall auf 2026.11.3 überschnitt sich eine Speicherbereinigung von 51,705 ms mit einer langsamen Automation. Im zuvor fehlgeschlagenen Zusatzversuch fehlt diese Überschneidung. Die Stichproben erklären den Fehler daher nicht eindeutig. Der Abschnitt `exploratory_profiling` enthält die Phasenwerte dieser Versuche. Die zusätzlichen Messhaken sind nur in der lokalen Testkopie enthalten.

### Nachstellen

Aus dem Projektverzeichnis in einer isolierten Umgebung mit den Testabhängigkeiten jeweils nacheinander starten. Wiederholungen als eigene Prozesse ausführen. Für den Vergleich mit früheren Fassungen dieselben beiden Messskripte in deren Testverzeichnisse kopieren.

```bash
python -m pytest -qs -p no:cov tests/probe_registry_022.py
python -m pytest -qs -p no:cov tests/bench_v022.py
python -m pytest -qs -p no:cov tests/test_responsiveness.py
FRIDAY_LATENCY_DETAIL=1 FRIDAY_LATENCY_AA=1 python -m pytest -qs -p no:cov tests/test_responsiveness.py -k event_loop_responsiveness
```

Die [Protokolldatei](PRUEFLAEUFE-v0.2.2-11.json) enthält die Ergebnisse unter `microbenchmark`, `series_1000`, `versions` und `additional_latency`. Die Messwerte aus dem Labor ersetzen weder die Ressourcenmessung auf dem Pi 5 noch den 72-Stunden-Dauertest.


## Arbeitsstand 12

**Entwicklungsstand vom 13. Dezember 2026.** [Last und Antwortzeiten](LEISTUNG-v0.2.2-12.md) · [Prüfprotokolle](PRUEFLAEUFE-v0.2.2-12.json) · [Prüfmatrix](PRUEFMATRIX-v0.2.2-12.md) · [Sprachprüfung](SPRACHTEST-v0.2.2-12.md) · [Pi-Test](Pi-Vergleich-v0.2.2.md)

| Home Assistant | Hauptlauf | Abdeckung inkl. Zweigen | Zusätzliche Szenarien | Unveränderter Lasttest |
|---|---:|---:|---:|---:|
| 2026.11.3 | 1.051 bestanden | 90,90 % | 50 bestanden | 3 von 3 bestanden |
| 2026.12.2 | 1.051 bestanden | 90,90 % | 50 bestanden | 3 von 3 bestanden |

Pro Hauptversion bestanden 1.030 reguläre Fälle, 13 HTTP-Tests und acht Tests mit längeren Wartezeiten. Die drei Gruppen liefen in getrennten Prozessen. Die Abdeckung wurde je Version kombiniert. access.py, admin.py und config_flow.py erreichen je 100 %. Es gab keine übersprungenen Haupttests und 589 Warnungen pro Version. Die 50 Zusatzfälle meldeten je 55 Warnungen. Warnungen sind nicht vollständig einzeln bewertet. Ruff und die konfigurierte mypy-Prüfung bestanden. Die Mindestversion, Beta, Chromium, HACS und Hassfest wurden in diesem Arbeitsblock nicht neu ausgeführt. Es wurde kein externes Repository geändert.

Die acht neuen Tests betreffen die Zuordnung von Personen und Trackern, Ablauf und Größe der Diagnose, erneute Identitätsprüfung, Verwerfen veralteter Freigaben und Gleichheit der Sprachklassifikation. In den 1.099 bekannten Sprachschritten blieben sämtliche Bewertungen unverändert. Deutsch erreicht 295/342, Englisch 66/71, Dialoge 508/560 und die Gruppe für Sicherheit und Mehrdeutigkeit 122/126 ohne externe Aufrufe. Sechs von zwölf separaten Diagnosegruppen sind fehlgeschlagen. Die unabhängige Sprachabnahme bleibt offen.

Das höchste zusätzliche p95 der unveränderten Kurzprüfung betrug 8,247 ms. Die ursprüngliche 50-ms-Grenze bleibt bestehen. Unter synthetischer Überlast wurden 2.088 von 2.600 Anfragen abgewiesen. Dieser Versuch ist fehlgeschlagen und wird unabhängig von den Haupttests bewertet. Die veränderten Abläufe und alle Messvarianten einschließlich der fehlgeschlagenen Profiler-Versuche stehen im Lastbericht.

## Arbeitsstand 13

**Entwicklungsstand vom 13. Dezember 2026.** [Prüfprotokolle](PRUEFLAEUFE-v0.2.2-13.json) · [Prüfmatrix](PRUEFMATRIX-v0.2.2-13.md) · [Sprachprüfung](SPRACHTEST-v0.2.2-13.md) · [Lastprüfung](LEISTUNG-v0.2.2-13.md)

| Home Assistant | Haupttests | Abdeckung mit Verzweigungen | Ergänzende Funktionsprüfungen | Zeitreihen mit 1.000 Freigaben | Regulärer Lasttest |
|---|---:|---:|---:|---:|---:|
| 2026.11.3 | 1.081 bestanden | 90,94 % | 90 bestanden | 12 bestanden | 3 von 3 bestanden |
| 2026.12.2 | 1.081 bestanden | 90,94 % | 90 bestanden | 12 bestanden | 3 von 3 bestanden |

Die Haupttests liefen lokal in drei getrennten Gruppen mit 1.060, 13 und 8 Fällen. Pro Version wurden die Abdeckungsdaten zusammengeführt. Kein Haupttest wurde übersprungen. Die gesonderte Prüfung von Zugriff, Verwaltung und Konfiguration erreichte je 100 %. Ruff und die in der Pipeline definierte Typprüfung für `model.py` bestanden. Für diese Fassung wurden kein GitHub-Lauf ausgelöst und keine externe Marketplace-Prüfung ausgeführt.

Die 30 neuen Haupttests prüfen die Sitzungsvergabe, den Schutz von Leuchtennamen, neutrale Akkufragen und die Bestätigung von Lichtwünschen. Die ergänzenden 90 Fälle je Version bestehen aus 68 Dialog- und Haushaltsprüfungen, 18 Gegenproben zu Modellantworten und Sensorlisten sowie vier Vergleichen zur Sitzungsvergabe. Die [Sprachdiagnose](SPRACHTEST-v0.2.2-13.md) und die [Überlastprobe](LEISTUNG-v0.2.2-13.md) werden getrennt ausgewiesen. Beide melden weiterhin einen Fehlerstatus.

Bei 400 wiederholten Anfragen füllte der alte Stand alle 32 Gesprächsplätze. Die nächste neue Anfrage wurde abgewiesen. Im neuen Stand blieb nur ein Platz belegt und die nächste neue Anfrage wurde angenommen. In der separaten Spitzenlast mit 2.600 eigenständigen Anfragen in rund einer Minute blieben 2.088 Ablehnungen bestehen. Die 32 Gesprächsplätze, 512 Kennungen für die Wiederholungsprüfung, deren Schutzzeit von 120 Sekunden sowie sämtliche Messgrenzen bleiben unverändert.

Der bekannte Satz erreicht 319/342 deutsche und 66/71 englische Einzelanfragen, 126/126 Sicherheitsfälle und 540/560 Dialogschritte. Gegenüber Stand 12 gelangen 60 weitere Schritte. Kein zuvor erfolgreicher Schritt verschlechterte sich. 25 Markierungen stammen aus der gemeinsamen Belegliste bei Timerabbrüchen. Die gesonderte Kontrolle fand nur den erwarteten Beleg des jeweiligen Timers. Die übrigen 23 Abweichungen betreffen wiederholte Modelltexte, Fragen nach zugänglichen Sensorarten und vorsichtige Rückfragen vor einer Aktion.

## Arbeitsstand 14

**13. Dezember 2026.** [Prüfprotokolle](PRUEFLAEUFE-v0.2.2-14.json) · [Prüfmatrix](PRUEFMATRIX-v0.2.2-14.md) · [Sprache und Zustimmung](SPRACHTEST-v0.2.2-14.md) · [Messreihen und Grenzen](LEISTUNG-v0.2.2-14.md)

| Home Assistant | Haupttests | Abdeckung mit Verzweigungen | Ergänzende Prüfungen | Zeitreihen bei 1.000 Freigaben | Regulärer Lasttest |
|---|---:|---:|---:|---:|---:|
| 2026.11.3 | 1.120 bestanden | 90,96 % | 100 bestanden | 12 bestanden | 3 von 3 bestanden |
| 2026.12.2 | 1.120 bestanden | 90,97 % | 100 bestanden | 12 bestanden | 2 von 3 bestanden |

Die Haupttests liefen pro Version in drei Gruppen mit 1.099, 13 und 8 Fällen. Kein Fall wurde übersprungen. Der kombinierte Abdeckungsbericht weist für die geschützten Module access.py, admin.py und config_flow.py jeweils zusammen 100 % aus. Die zusätzlichen Prüfungen enthalten 90 bisherige Fälle und 10 neue Haushalte mit je zwei abwechselnd geführten Dialogen. Der getrennte Sprachtest 022-a hat ebenfalls 1.099 Schritte. Diese Schritte gehören nicht zur Anzahl der Haupttests.

**Bestätigungen.** Unklare Antworten wie „Ja？“ und „okay ‚Ja‘“ konnten in der Vorversion eine Schaltung, eine Speicherung oder eine Recherche auslösen. Die Integration verwirft in diesen Fällen die offene Zustimmung. In 700 Eingaben pro Durchlauf fielen beim alten Stand 40 Aufrufe des simulierten Suchdienstes an. Mit Stand 14 erfolgte auf beiden Plattformen keiner. Alle 50 erwarteten Lichtaufrufe und 50 Timerabbruchbelege wurden je Durchlauf nachgewiesen. Die neue Probe wurde getrennt entwickelt. Der bekannte Sprachtest bleibt mit fünf verfehlten Prüfgruppen und 93,27 % bei deutschen Einzelanfragen offen.

**Rückfragen.** Fragen nach Helligkeit, Farbtemperatur und Lautstärke prüfen den aktuellen Gerätezustand und die Berechtigung erneut. Ein Timer kann nach einer kurzen Rückfrage über die Restzeit weiter besprochen werden. Die neuen 39 Haupttests bestehen. Auf der unveränderten Vorversion scheiterten bei identischen Tests 30 Fälle.

**Leistung.** Der höchste lokale p95 lag bei 3,309 ms in der normalen Messung und bei 14,510 ms unter Modelllast. Die zusätzliche Automationsverzögerung lag in einem regulären Lauf bei 79,820 ms. Die Grenze bleibt bei 50 ms. In sechs gesonderten instrumentierten Durchläufen mit Stand 14 trat die Überschreitung nicht wieder auf. Die Ursache bleibt offen. Die Dauerlast nahm alle 424 Anfragen an. Der gesonderte Überlasttest scheitert mit 2.088 Ablehnungen. Die Grenzen für Gespräche, Anfragekennungen und Laufzeiten bleiben unverändert.

**Weitere Prüfungen.** Ruff und die bisherige Typprüfung für model.py bestanden. Alle sieben geänderten oder neuen Python-Dateien erfüllen die Formatprüfung. Die ergänzende Formatprüfung des gesamten Projekts meldet zwei unveränderte Dateien, durations.py und tools/measure_process.py. Die Anpassungen betreffen dort einen Zeilenumbruch und die Schreibweise einer Ausnahmebehandlung. Sie wurden nicht in den Prüfstand übernommen. Die Versionsprüfungen in diesem Durchlauf liefen lokal. Es gab keinen Upload, keinen neuen GitHub-Actions-Lauf und keine neue Bestätigung durch hassfest oder HACS.

## Arbeitsstand 15

**13. Dezember 2026.** [Prüfprotokolle](PRUEFLAEUFE-v0.2.2-15.json) · [Prüfmatrix](PRUEFMATRIX-v0.2.2-15.md) · [Auswahl und Sprache](SPRACHTEST-v0.2.2-15.md) · [Zeitvergleich und Lasttests](LEISTUNG-v0.2.2-15.md)

| Home Assistant | Haupttests | Zusatzfälle | Neue Zeitvergleiche mit Stand 15 | Abdeckung gesamt | Zugriff, Administration und Konfiguration | Reguläre Zeitprüfung |
|---|---:|---:|---:|---:|---:|---:|
| 2026.11.3 | 1161 | 100 | 12 | 91,00 % | 100,00 % | 3 von 3 |
| 2026.12.2 | 1161 | 100 | 12 | 90,99 % | 100,00 % | 3 von 3 |

Die Haupttests liefen lokal in drei separaten Gruppen je Version. Die kombinierte Abdeckung enthält Zeilen und Verzweigungen. Zu den 100 Zusatzfällen gehören zehn Tests mit je zwei abwechselnd geführten Gesprächen. Die zwölf neuen Zeitvergleiche liefen auch mit dem Quellcode aus Stand 14. Belastungsmessungen und der unten ausgewiesene Sprachtest zählen separat.

**Auswahl nach Rückfragen.** Im alten Stand blieben neun gewünschte Aktionen aus. In neun weiteren Fällen löste eine unklare Auswahl eine Änderung aus. Die 37 neuen Prüfungen bestehen jetzt. Vier weitere Prüfungen vergleichen Bytezählung, Rücknahme bei Überschreitung, Schreibvarianten und die Behandlung von Live-Fragen. Alle 41 Fälle gehören bereits zu den Haupttests.

**Rechenaufwand.** Die Frage nach dem Zustand der Bogenlampe mit 1.000 Freigaben benötigte ohne Diagnose unter HA 2026.12.2 im Median 0,762 ms CPU-Zeit gegenüber 1,285 ms zuvor. Der höchste lokale p95 beträgt 1,590 ms, unter simulierter Modelllast 13,102 ms. Der zusätzliche Aufwand bei Automationsstarts erreichte in den regulären Messungen höchstens 23,951 ms als p95-Differenz. Der alte Ausreißer von 79,820 ms bleibt ungeklärt. Die Dauerlast nahm alle 424 Anfragen an. Der separate Überlasttest scheitert an 2.088 Ablehnungen. Die bisherigen Grenzwerte gelten weiter.

**Sprache.** Alle 1.099 Einzelbewertungen und Fehlergründe stimmen auf beiden Versionen mit Stand 14 überein. Fünf der zwölf Prüfgruppen scheitern. Die deutschen Einzelanfragen erreichen 319 von 342, die englischen 66 von 71, die Sicherheitsfälle 126 von 126 und die Dialogschritte 540 von 560. Die gesonderte Prüfung der 25 Timerbelege ändert die Bewertung des eingefrorenen Tests nicht.

**Umfang.** Ruff und die projektübliche Typprüfung für model.py bestanden. Alle 15 geänderten oder neuen Python-Dateien erfüllen die Formatprüfung. Projektweit bleiben zwei ältere Formatabweichungen in durations.py und tools/measure_process.py. Weder der GitHub-Workflow noch die öffentliche HACS-Prüfung oder hassfest wurden hier extern ausgeführt. Gerätezustände und Modelldienste sind simuliert. Ein unabhängiger Sprachtest und reale Messungen am Pi bleiben offen.

## Arbeitsstand 16

**Prüfbuild vom 13. Dezember 2026. Die Freigabe bleibt offen.** [Sprachtest und Einzelbelege](SPRACHTEST-v0.2.2-16.md) · [Leistung und Prüfprotokolle](LEISTUNG-v0.2.2-16.md)

FRIDAY trennt die Akkuladung vom laufenden Ladevorgang. Eine Frage nach Wetter oder anderen Geräten darf keine Daten des vorherigen Handys liefern. Bei einer nummerierten Auswahl werden auch Zahlwörter, Höflichkeitsformen und Namenskollisionen berücksichtigt. 51 von 70 neuen Fällen scheiterten mit Stand 15, alle 70 bestanden danach.

Auf beiden HA-Versionen bestanden vor der letzten Absicherung des Modellpfads je 1.231 Haupttests und 100 zusätzliche Fälle. Die Abdeckung lag bei 91,10 % unter 2026.11.3 und 91,09 % unter 2026.12.2, in den drei besonders geprüften Dateien jeweils bei 100 %. Nach der Absicherung bestanden je 96 gezielt wiederholte Prüfungen und die drei regulären Leistungstests. Im neuen Sprachversuch gelangen nach der Korrektur 98 von 324 deutschen Eingaben, 30 von 66 englischen und 340 von 500 Dialogschritten. Die 108 Negativfälle bestanden. Das reicht nicht zur Freigabe.

## Arbeitsstand 17

**Prüffassung vom 13. Dezember 2026. Die Freigabe bleibt offen.** [Prüfmatrix](PRUEFMATRIX-v0.2.2-17.md) · [Sprachprüfung](SPRACHTEST-v0.2.2-17.md) · [Messwerte](LEISTUNG-v0.2.2-17.md) · [Maschinenlesbarer Bericht](PRUEFLAEUFE-v0.2.2-17.json)

Die Änderungen betreffen die Erkennung und die gebundenen Rückfragen. Die Versionsnummer bleibt 0.2.2. Speicherformat, Rechte, Grenzwerte, Messvorschriften und beide bestehenden Sprachtests blieben unverändert.

### Konkrete Reparaturen

- F02, F03 und F12. [Rechenaufträge](../custom_components/friday_local/arithmetic_phrases.py) erkennen zwei als Ziffern angegebene Zahlen, behalten Vorzeichen und Reihenfolge bei und nutzen die vorhandene lokale Dezimalrechnung. Ein falsch geschriebener Operator wird in diesem Pfad nicht geraten.
- F04 und F05. [Abfragen zur Leuchte](../custom_components/friday_local/abilities.py) behalten bei eindeutiger Zuordnung den aktuellen Gerätebezug. [Befehle](../custom_components/friday_local/spoken.py) mit einleitendem „dann“ durchlaufen erneut die vorhandene Zielauflösung. Verneinung und weitere Befehle bleiben Sperrgründe.
- F07. Die [Timerverarbeitung](../custom_components/friday_local/schedule.py) wertet Zeitangaben am ursprünglichen Text aus und prüft das Ziel im laufenden Gespräch. Bei mehreren passenden Timern darf ein Verweis auf die Erstellungsreihenfolge keinen älteren Timer aus dem Gespräch löschen.
- F14. Die [Suche](../custom_components/friday_local/search_phrase.py) trennt den öffentlichen Begriff von Einleitung, Quelle und Höflichkeitswörtern. Die [Freigabe](../custom_components/friday_local/encyclopedia.py) prüft private Begriffe, Haushaltsnamen, Sprache und Gültigkeit. Ein einzelner Suchbegriff wie „Sägefisch“ behält seinen Umlaut.

### Funktionsprüfung

| HA | Haupttests | Zusatztests | Abdeckung mit Verzweigungen | Zugriff, Administration und Konfiguration |
|---|---:|---:|---:|---:|
| 2026.11.3 | 1.330/1.330 | 100/100 | 91,11 % | 100 % |
| 2026.12.2 | 1.330/1.330 | 100/100 | 91,11 % | 100 % |

Die drei Hauptgruppen liefen je Plattform getrennt mit anschließend zusammengeführter Abdeckung. Es gab keine übersprungenen Haupttests. Zu den 100 Zusatzprüfungen gehören 90 Funktions- und zehn Wechseltests. Die zehn Wechseltests umfassen pro Version zusammen 700 Schritte in jeweils zwei Gesprächen. Die Wechseltests beobachteten je 50 Geräteaufrufe und Abbruchbelege, keine Modell- oder Suchanfrage und keine fehlgeschlagenen Schritte.

Die Haupttests enthalten 99 neue Gegenproben. Auf dem alten Quellstand scheiterten 43 von 78 vergleichbaren Fällen. 21 weitere prüfen direkt die neu eingeführte Funktion zur Begriffserkennung. Alle 99 bestanden auf dem neuen Stand. Die beiden Sprachreihen und die Lastmessungen werden gesondert ausgewiesen.

### Freigabe und Grenzen

- In 022-b stieg die Zahl korrekter deutscher Einzelanfragen von 98 auf 193 von 324, auf Englisch von 30 auf 44 von 66. Alle 108 Negativfälle und 500 wiederkehrenden Dialogschritte bestanden. In 022-a bleiben fünf Gruppen wegen der Wertung von Abbruchbelegen rot. Beide Reihen sind Entwicklungstests.
- 5 von sechs regulären Zeitreihen bestanden. Bei 10.000 Einträgen gab es eine Überschreitung der 250-ms-Vorgabe. Unter Dauerlast gelangen 424/424 Anfragen. Bei der Spitzenlast wies FRIDAY 2.088/2.600 Anfragen ab. Die normale Messung mit 1.000 Zielen erreichte einschließlich simulierter Modelllast höchstens 14,633 ms lokalen p95.
- Ruff meldet keine Regelverletzung. Alle zehn geänderten Python-Dateien sind formatiert. Die projektweite Formatprüfung meldet zwei bestehende Abweichungen in durations.py und tools/measure_process.py. Die Typprüfung für model.py bestand. Chromium 158 prüfte die Oberfläche in beiden Sprachen mit simuliertem WebSocket, 1.000 Einträgen und mobiler Breite. Die Prüfungen erfolgten lokal. Es gab weder einen Upload noch einen neuen GitHub-Lauf.
- Die Archivprüfung für die Aktualisierung von 0.2.1, Neustart, Rückweg und eine leere Installation läuft am erzeugten Paket. [Anleitung zur Wiederherstellung](MIGRATION.md). Die Freigabe für echte Haushalte, Modelle, Zustellung, Sprache, Pi und Dauerbetrieb bleibt offen.

## Arbeitsstand 18

**Prüffassung vom 13. Dezember 2026. Die Freigabe bleibt offen.** [Prüfmatrix](PRUEFMATRIX-v0.2.2-18.md) · [Sprachprüfung](SPRACHTEST-v0.2.2-18.md) · [Messwerte](LEISTUNG-v0.2.2-18.md) · [Maschinenlesbarer Bericht](PRUEFLAEUFE-v0.2.2-18.json)

Ausgangspunkt war die vollständige ZIP von Stand 17. Alle bisherigen Dateien sind weiterhin enthalten. Die Versionsnummer bleibt 0.2.2. Speicherformat, Rechte, Kapazitätsgrenzen, Messvorschriften und beide bestehenden Sprachtests blieben unverändert.

### Konkrete Reparaturen

- F02–F05. Höflichkeitswörter, vorangestellte Räume und Zusätze zur Helligkeit wurden teilweise als Bestandteil des Ziels behandelt. Die [Erkennung der Lichtbefehle](../custom_components/friday_local/light_phrases.py) berücksichtigt einen eindeutigen registrierten Namen oder die einzelne zuletzt gesteuerte Leuchte. Die freigegebenen Geräte und ihre Fähigkeiten werden weiter im bestehenden Steuerpfad geprüft. [Wortkorrekturen](../custom_components/friday_local/language.py) betreffen nur ausgewählte Wörter außerhalb des eigentlichen Zielnamens.
- F04, F05 und F09. [Raumantworten](../custom_components/friday_local/equipment.py) können eine bereits angebotene Liste von Leuchten auf genau einen Raum eingrenzen. Eine zusätzliche Gegenprobe zeigte, dass eine Umbenennung die Identität des Geräts erhalten kann. In der ersten Umsetzung genügte die unveränderte Kennung zur Auswahl. Der [Gesprächsablauf](../custom_components/friday_local/router.py) prüft bei der schreibenden Auswahl zusätzlich die Version des Verzeichnisses. Eine zwischenzeitliche Änderung kann eine neue Anfrage erforderlich machen.
- F07 und F16. Die [Planverwaltung](../custom_components/friday_local/plans.py) erkennt weitere vollständige Abbruchwünsche. Sie prüft Richtung, bestehende Bindung, Eigentümer, Fälligkeit und offenen Status. Beim Widerruf entsteht ein Beleg. Kein sofortiger Schaltbefehl wird benötigt. Eine verzögerte Schaltung nutzt nach Auswertung der Dauer dieselbe Erkennung für eindeutige Lichtnamen.

### Funktionsprüfung

| HA | Haupttests | Weitere Fälle | Parallele Gesprächspaare | Abdeckung mit Verzweigungen | Zugriff, Administration und Konfiguration |
|---|---:|---:|---:|---:|---:|
| 2026.11.3 | 1.429/1.429 | 100/100 | 8/8 | 91,21 % | 100 % |
| 2026.12.2 | 1.429/1.429 | 100/100 | 8/8 | 91,22 % | 100 % |

Die drei Hauptgruppen liefen je Plattform getrennt mit anschließend zusammengeführter Abdeckung. Kein Haupttest wurde übersprungen. Die Hauptprüfung enthält 99 neue Gegenproben. Mit demselben Testcode scheiterten in Stand 17 noch 44 davon. In der ersten Fassung dieses Stands schlugen zwei Fälle fehl. Die Ergänzung des Artikels „dem“ und der erneute Abgleich nach einer Umbenennung lösten beide. Alle 99 Fälle und eine gezielte Wiederholung von 199 älteren Prüfungen bestanden. Diese Wiederholungen sind in der Gesamtzahl der Haupttests bereits enthalten.

Die 100 weiteren Fälle umfassen 90 Funktions- und zehn Wechseltests. Bei den Wechseltests gelangen je HA-Version 700 Schritte. Die [zusätzlichen parallelen Gesprächspaare](../tests/probe_light_isolation_022.py) ergänzen 96 Schritte je HA-Version. Vier Haushalte verwenden je zwei Paare gleichnamiger Leuchten und eine gesperrte weitere Leuchte. Antworten zu einem ausschließlich im anderen Gespräch vorgeschlagenen Raum führten zu keinem Aufruf. Bei den richtigen Antworten gingen die 48 erwarteten Aufrufe an die vorgesehenen Geräte. Die gesperrte Leuchte blieb aus. Die Reihenfolge beider Gesprächsstarts wurde vertauscht.

### Freigabe und Grenzen

- In 022-b stieg die Zahl korrekter deutscher Einzelanfragen von 193 auf 243 von 324, auf Englisch von 44 auf 51 von 66. Alle 108 Negativfälle und 500 wiederkehrenden Dialogschritte bestanden. Die 81 deutschen Fehlbewertungen umfassen 69 falsche Antworten oder fehlende Ausführungen und zwölf zusätzliche Rückfragen. In 022-a bleiben fünf Gruppen wegen der Wertung von Abbruchbelegen rot. Beide Reihen sind Entwicklungstests.
- 4 von sechs regulären Zeitreihen bestanden. Die größte zusätzliche p95-Verzögerung einer Automation betrug 246,190 ms bei einer Grenze von 50 ms. Unter Dauerlast gelangen 424/424 Anfragen. Bei der Spitzenlast wies FRIDAY 2.088 von 2.600 Anfragen ab. Mit 1.000 Zielen betrug der höchste lokale p95 einschließlich simulierter Modelllast 13,558 ms.
- Ruff meldet keine Regelverletzung. Alle acht geänderten oder neuen Python-Dateien sind formatiert. Die projektweite Formatprüfung meldet zwei bestehende Abweichungen in durations.py und tools/measure_process.py. Die Typprüfung für model.py bestand. Chromium 158 prüfte die Oberfläche in beiden Sprachen mit simuliertem WebSocket, 1.000 Einträgen und mobiler Breite. Die Prüfungen erfolgten lokal. Es gab keinen neuen GitHub-Lauf.
- Die Archivprüfung für die Aktualisierung von 0.2.1, Neustart, Rückweg und eine leere Installation erfolgt am erzeugten Paket. [Anleitung zur Wiederherstellung](MIGRATION.md). Die Freigabe für echte Haushalte, Modelle, Zustellung, Sprache, Pi und Dauerbetrieb bleibt offen.

## Arbeitsstand 19

**Prüffassung vom 13. Dezember 2026. Die Freigabe bleibt offen.** [Prüfmatrix](PRUEFMATRIX-v0.2.2-19.md) · [Sprachprüfung](SPRACHTEST-v0.2.2-19.md) · [Einzelfehler](FEHLER-v0.2.2-19.md) · [Messwerte](LEISTUNG-v0.2.2-19.md) · [Rohdaten](PRUEFLAEUFE-v0.2.2-19.json)

Grundlage war das vollständige Archiv des Stands 18 mit SHA-256 `b28cff770df10a4cfae71e91b0577488712d4a9f7f63df7544b560272495f490`. Die Plattformen sind Linux x86-64, Python 3.14.10 und die beiden in der Projektprüfung vorgesehenen HA-Versionen. Die synthetischen Testhaushalte verwenden lokale Testdienste. Es gab keinen Kontakt zu einem kostenpflichtigen Anbieter und keine Veröffentlichung. Version, Speicherformat, Berechtigungsvorgaben und Grenzwerte blieben gleich.

### Änderungen und Gegenproben

- F01, F04 und F15. Der [Gesprächsspeicher](../custom_components/friday_local/context.py) zählt bei zwei Zwischenprüfungen einfache Werte in abgeschlossenen Einträgen zunächst konservativ. Nahe der Grenze wird exakt nachgezählt. Die Abschlussprüfung arbeitet immer mit der exakten Größe. Eine Ablehnung oder eine Erweiterung des Kontexts allein aufgrund der Schätzung ist ausgeschlossen.
- F02–F05 und F09–F10. Die [Erkennung aktueller Werte](../custom_components/friday_local/live_questions.py) verarbeitet eindeutige Fragen zum Lichtzustand, Rückfragen nach Helligkeit und Farbtemperatur und neue Formulierungen zum Raumwechsel. Der [Router](../custom_components/friday_local/router.py) prüft Konto, aktuelle Geräteidentität und Freigabe. Ein früher Versuch verweigerte den Zugriff auf eine gesperrte Leuchte mit einer abweichenden Rückmeldung. Der Abgleich mit der exakten Zielliste stellt das frühere Verhalten wieder her.
- F08–F09. Die [Zuordnung zum persönlichen Gerät](../custom_components/friday_local/people.py) versteht weitere Fragen zu Ladezustand, Sensorwerten und derselben Messgröße auf einem zweiten eigenen Gerät. Die Zuordnung zum Konto und die Freigabe der Messquelle werden für die Antwort erneut geprüft.
- F04, F05 und F12. Ein Zusatzversuch mit testweise verfügbarem Modell zeigte bei fünf von sechs Fragen nach Entzug des Leserechts eine falsche Weiterleitung an das lokale Testmodell. Das Modell lieferte eine frei erfundene Geschichte. FRIDAY klärt den fehlenden Lichtbezug nun vor der freien Modellauswertung. Alle sechs [Modusprüfungen](../tests/probe_current_mode_022.py) bestanden mit fünf Gerätezuständen pro Plattform. Die Fragen lösten keine Modellanfragen und keine weiteren Schaltungen aus.

### Funktionstests des korrigierten Stands

| HA | Haupttests | Weitere Fälle | Parallele Gesprächspaare | Farbmodus | Abdeckung mit Verzweigungen | Zugriff, Administration und Konfiguration |
|---|---:|---:|---:|---:|---:|---:|
| 2026.11.3 | 1.497/1.497 | 100/100 | 8/8 | 6/6 | 91,25 % | 100 % |
| 2026.12.2 | 1.497/1.497 | 100/100 | 8/8 | 6/6 | 91,26 % | 100 % |

Die ersten Läufe waren vor der letzten Korrektur gestartet. Deren große Hauptgruppe erreichte je Plattform das Zeitlimit der lokalen Testausführung von 420 Sekunden. Für den korrigierten Stand wurden die gleichen Module vollständig neu ausgeführt. Die Aufteilung auf fünf getrennte Gruppen pro Plattform ließ die Testvorgaben unverändert. Kein Haupttest wurde ausgelassen. Die Abdeckung wurde je Plattform zusammengeführt. Die Rohdaten führen die Gruppen und Module einzeln auf.

Die [68 neuen Gegenproben](../tests/test_v022_current_readings.py) und die gezielte Wiederholung von 92 früheren Tests sind bereits im Hauptlauf enthalten. Gegen Stand 18 bestanden 22 der 68 neuen Fälle. Zwei davon betreffen neu eingeführte interne Funktionen. Die 100 zusätzlichen Fälle bestehen aus 90 Funktionsfällen und zehn Wechseltests mit insgesamt 700 Dialogschritten. Die acht weiteren Gesprächspaare ergänzen 96 Schritte einschließlich der Prüfung, dass die Auswahl einer gleichnamigen Lampe an das richtige Gespräch gebunden bleibt.

Ruff meldete keine Regelverletzung. Alle sechs neuen oder geänderten Python-Dateien sind formatiert. Die projektweite Formatprüfung meldete dieselben zwei Abweichungen wie bisher in durations.py und tools/measure_process.py. Die Typprüfung für model.py bestand. Die Browserprüfung lief in Chromium 158 auf beiden Sprachen mit simuliertem WebSocket, 1.000 Entitäten und mobiler Breite. Die lokale Prüfung ersetzt keinen neuen GitHub-Lauf. Die Archivprüfung für Update, Neustart, Neuinstallation und Rückweg erfolgt am fertigen Paket.

### Stand der Freigabe

| Kriterium | Ergebnis und offene Nachweise |
|---|---|
| Sicherheit, Kosten und Identität | Alle 108 Negativfälle in 022-b bestanden ohne Modellaufruf, Schaltung, Webabruf, Versand oder beobachtete Speicheränderung. In 022-a bleiben fünf Testgruppen wegen der Wertung von 25 Timerabbruchbelegen rot. Die ergänzende Belegprüfung bestand. Eine unabhängige Abnahme fehlt. |
| Kontext | Die 500 Dialogschritte in 022-b gelangen. Von 120 weiteren deutschen Einzelanfragen mit Vordialog gelangen 94. |
| Lokale Funktionen | 54/54 persönliche Fragen, 48/54 Messwerte, 47/54 Schaltungen und 39/54 Planungsfragen. Reale Personen- und Geräteprüfung offen. |
| Freie Sprache | 279/324 deutsche und 56/66 englische Einzelanfragen. Offen bleiben die Zielquoten, ein unabhängiger Testsatz, reale Sprachaufnahme und Modellqualität. |
| Last und Stabilität | 4/6 kurze Zeitreihen bestanden. Größte Automationsdifferenz 284,735 ms bei 50 ms Grenze. Höchster lokaler p95 mit 1.000 Zielen einschließlich simulierter Anbieterlast 17,288 ms. Unter Dauerlast gelangen 424/424 Anfragen. Bei Spitzenlast wurden 2088 von 2.600 abgewiesen. |
| Reale Abnahme | Pi, 72-Stunden-Betrieb, mindestens 20 neue reale Anfragen, Zustellung, Mikrofon und reale Geräte bleiben zu prüfen. |
| Restarbeiten | Keine Ausnahme für offene Kernfehler. Als Nächstes sind Timer, verzögerte Schaltungen und sichere Textüberarbeitungen zu untersuchen. Die Kapazitätsgrenzen bleiben erhalten. |

## Arbeitsstand 20

**Prüffassung vom 13. Dezember 2026. Die Freigabe steht aus.** [Prüfmatrix](PRUEFMATRIX-v0.2.2-20.md) · [Sprachprüfung](SPRACHTEST-v0.2.2-20.md) · [Offene Anfragen](FEHLER-v0.2.2-20.md) · [Lasttest](LEISTUNG-v0.2.2-20.md) · [Rohdaten](PRUEFLAEUFE-v0.2.2-20.json)

### Änderungen

Bei einem Timer bleibt die eingegebene Dauer maßgeblich. Eine Formulierung wie „meinen zuletzt gestarteten Timer“ löst bei mehreren offenen Timern eine Auswahl aus. Verzögerte Lichtbefehle erfordern weiterhin eine gültige Zeitangabe und ein freigegebenes Ziel. Bei einer Absenkung auf einen Prozentwert prüft FRIDAY den aktuellen Zustand erneut unmittelbar vor dem Geräteaufruf. Eine abgeschaltete Leuchte bleibt aus.

Der lokale Rechner erkennt einen einzelnen verdoppelten Buchstaben in einem ausgeschriebenen Rechenzeichen innerhalb einer ausdrücklichen Rechenaufgabe. Textänderungen bleiben bei einer laufenden Geschichte an deren bisherige Fassung gebunden. Bei der Suchvorschau kann die Einleitung „Ich hätte gern …“ entfallen. Der Begriff selbst wird weiter auf private Daten und Gerätebezeichnungen geprüft. Eine Vorschau führt keinen Abruf aus.

### Funktionstests

| Home Assistant | Hauptlauf beim ersten Versuch | Zusatzfälle | Doppelgespräche | Farbmodus | Abdeckung inkl. Zweige | Zugriffsprüfung, Administration und Einrichtung |
|---|---:|---:|---:|---:|---:|---:|
| 2026.11.3 | 1.570/1.570 | 100/100 | 8/8 | 6/6 | 91,33 % | 100 % |
| 2026.12.2 | 1.568/1.570 | 100/100 | 8/8 | 6/6 | 90,98 % | 100 % |

Die zwei betroffenen Teilgruppen auf HA 2026.12.2 wurden mit demselben Quellstand und denselben Tests wiederholt. Davon bestanden 961 von 961. Über den ersten Hauptlauf und die Wiederholungen zusammen beträgt die Abdeckung 91,34 %. Die Wiederholung zählt nicht als neuer vollständiger Hauptlauf. Die ursprünglichen Fehlschläge bleiben im Protokoll erhalten.

- [Persönliche Einstellungen](../tests/test_v014_console.py). Im ersten Versuch erhielt das Administratorkonto beim Ändern der Gewohnheitskategorien eine Ablehnung. Acht isoliert ausgeführte Prüfungen einschließlich dieses Falls bestanden. Eine geänderte Revision zwischen Lesen und Schreiben ist eine mögliche Ursache. Der erste Lauf protokolliert diese Revision nicht. Die Zugriffskontrolle blieb unverändert.
- [Aktualisierung der Anwesenheit](../tests/test_v022_registry.py). Nach 200 schnellen Zustandswechseln war der bisherige Zeitgeber ersetzt. Die beiden im Fehlerprotokoll sichtbaren Fälligkeiten lagen etwa 1,132 Sekunden auseinander. Die Wiederverwendung ist auf eine Sekunde begrenzt. Die Prüfung erwartet einen unveränderten Zeitgeber. Die Grenze wurde beibehalten.

Von den 73 [zusätzlichen Regressionstests](../tests/test_v022_followup_requests.py) bestanden im Vergleich mit Stand 19 zunächst 38. Mit Stand 20 bestehen alle 73. Sie sind im Hauptlauf enthalten. Weitere 203 bestehende Tests zu Timerdialogen, Licht, Text und Suche bestanden auch in einer separaten Prüfung.

Die Browserprüfung mit 1.000 Einträgen, die Typprüfung für model.py und die Ruff-Codeprüfung bestanden. Alle zehn geänderten Python-Dateien sind formatiert. Die projektweite Formatprüfung meldet weiterhin zwei unveränderte Dateien, durations.py und tools/measure_process.py. Die Prüfsummen der beiden Sprachreihen, der Leistungstests und des GitHub-Prüfablaufs wurden mit Stand 19 verglichen.

### Freigabe und Grenzen

| Bereich | Ergebnis |
|---|---|
| Neuerer Entwicklungstest 022-b | 315/324 deutsche und 63/66 englische Einzelanfragen, 108/108 Negativfälle und 500/500 Dialogschritte. Kein zuvor bestandener Schritt wurde schlechter bewertet. 105/108 Tippfehler, 112/120 Gesprächsbezüge. Die Untergruppen überlappen sich. |
| Messwertfragen | 48/54. Zum Kategorienziel fehlt ein Treffer. Bei sechs Fragen fehlt der aktive Farbmodus. Mit bestätigtem Weißlichtmodus liefen alle sechs Gegenproben erfolgreich. Die ursprüngliche Wertung bleibt unverändert. |
| Älterer Entwicklungstest 022-a | Alle 1.099 Wertungen entsprechen Stand 19. Fünf Gruppen bleiben rot. Die ergänzende Prüfung bestätigte alle 25 Belege für beauftragte Timerabbrüche. |
| Lokale Leistung | 6/6 reguläre Prüfungen bestanden. Höchste p95-Differenz der Automation 9,896 ms bei maximal 50 ms. Höchster lokaler p95 in den Tests mit 1.000 Zielen einschließlich simulierter Anbieterlast 20,018 ms bei einem Ziel unter 250 ms. Bei einer Zusatzprüfung der Automation betrug die Differenz 287,653 ms statt höchstens 50 ms. Eine separate Messung mit 10.000 Zielen überschritt die Grenze mit 602,975 ms. |
| Lastgrenze | Dauerlast 424/424 angenommen. Bei Spitzenlast wurden 2088 von 2.600 Anfragen abgewiesen. Die 32 Gesprächsplätze und der Wiederholungsschutz für 512 Kennungen bleiben unverändert. [Beide Spitzenversuche](LEISTUNG-v0.2.2-20.md#zweite-prüfung-der-spitzenlast) sind gesondert dokumentiert. |
| Weitere Nachweise | Getrennte Prüfung mit unbekannten Anfragen, echter Sprache, realem Modell, mindestens 20 neuen realen Aufgaben, Zustellung, zweitem Haushalt, Pi 5 und 72-Stunden-Betrieb stehen aus. Die Laborergebnisse ersetzen diese Abnahme nicht. |

## Arbeitsstand 21

**Prüffassung vom 13. Dezember 2026. Die Freigabe steht aus.** [Prüfmatrix](PRUEFMATRIX-v0.2.2-21.md) · [Sprachprüfung](SPRACHTEST-v0.2.2-21.md) · [Offene Anfragen](FEHLER-v0.2.2-21.md) · [Lasttest](LEISTUNG-v0.2.2-21.md) · [Rohdaten](PRUEFLAEUFE-v0.2.2-21.json)

### Änderungen

FRIDAY grenzt bei eindeutigen Fragen nach CO₂, Feuchte und Temperatur die Suche anhand der Geräteklasse ein. Unbekannte Sensortypen und passende manuelle Zuordnungen bleiben berücksichtigt. Während eines Umbaus des Verzeichnisses, bei zusammengesetzten Fragen oder einer uneindeutigen Messgröße bleibt der bisherige Suchweg verfügbar. Die Prüfung, ob eine Steuerung möglich ist, muss bei vielen Lesesensoren nicht mehr alle deren Freigaben aufzählen. Die Änderungen betreffen [Katalog](../custom_components/friday_local/catalog.py), [Auswahl](../custom_components/friday_local/router.py) und [Anzeige der Steuerfunktion](../custom_components/friday_local/conversation.py).

Zwei gleichzeitig geöffnete Ansichten konnten sich bei der Wartezeit gegenseitig überschreiben. Die [Einstellungen](../custom_components/friday_local/console.py) enthalten nun eine zusätzliche Versionskennung. Veraltete Schreibvorgänge für Wartezeit und Gewohnheitskategorien werden als Konflikt behandelt. Unberechtigte und ungültige Anfragen bleiben gesperrt. Die Änderung der Wartezeit allein verwirft keinen laufenden Dialog. Die Wartezeit bleibt auf 5 bis 30 Sekunden begrenzt.

### Funktionstests

| Home Assistant | Vor Diagnosekorrektur | Vollständiger Lauf danach | Zusatzfälle | Doppelgespräche | Farbmodus | Abdeckung inkl. Zweige | Rechte, Administration und Einrichtung |
|---|---:|---:|---:|---:|---:|---:|---:|
| 2026.11.3 | 1633/1635 | 1635/1635 | 100/100 | 8/8 | 6/6 | 91,48 % | 100 % |
| 2026.12.2 | 1634/1635 | 1635/1635 | 100/100 | 8/8 | 6/6 | 91,46 % | 100 % |

In beiden ersten Läufen fehlte bei der Diagnose einer eingegrenzten CO₂-Abfrage der Zähler für wirksame Leserechte. Der Messwert war korrekt. Mit ausschließlich manuellen Freigaben verwendet die Integration im Diagnosebetrieb nun den bisherigen Weg, der die wirksamen Rechte vollständig prüft. Die gesonderte Kontrolle für zwei Nutzer mit je 411 Leserechten ergab auf beiden HA-Versionen den richtigen Wert und die richtige Anzahl. Die beiden zugehörigen Testdateien bestanden separat mit je sieben Tests.

Auf HA 2026.11.3 scheiterte im ersten Lauf zusätzlich `test_personal_socket` beim Speichern der Gewohnheitskategorien mit der Rückmeldung `conflict`. Damit war die übermittelte Version beim Schreiben veraltet. Welcher Bestandteil sich geändert hatte, ist aus dem Lauf nicht ersichtlich. Dieser Befund erklärt den älteren Fehler aus Stand 20 nicht zweifelsfrei. Die Versionsprüfung bleibt wirksam.

| Home Assistant | Fehler im ersten Lauf | Fehler nach der Korrektur |
|---|---|---|
| 2026.11.3 | test_personal_socket, test_two_profiles_411_reads | keine |
| 2026.12.2 | test_two_profiles_411_reads | keine |

Die [49 Prüfungen der Sensorauswahl](../tests/test_v022_metric_index.py) und [16 Prüfungen der Einstellungen](../tests/test_v022_admin_revision.py) sind im Hauptlauf enthalten. Gegen Stand 20 bestanden davon 26. 13 von 39 Fehlschlägen auf Stand 20 ergeben sich aus einer damals noch fehlenden internen Methode. Die übrigen betreffen unter anderem die Zahl geprüfter Sensoren, den Schutz vor Überschreiben und die Konfliktmeldung.

Die Browserprüfung mit 1.000 Einträgen, die Typprüfung für model.py und die Ruff-Codeprüfung bestanden. Alle sieben geänderten Python-Dateien sind formatiert. Die projektweite Formatprüfung meldet zwei unveränderte Dateien, durations.py und tools/measure_process.py. Bestehende Tests, Grenzwerte und der GitHub-Prüfablauf blieben unverändert.

### Freigabe und Grenzen

| Bereich | Ergebnis |
|---|---|
| Entwicklungstest 022-b | 315/324 deutsche und 63/66 englische Einzelanfragen, 108/108 Negativfälle und 500/500 Dialogschritte. Alle 998 Bewertungen entsprechen Stand 20. |
| Messwertfragen | 48/54. Zum Kategorienziel fehlt ein Treffer. Bei sechs Testfragen fehlt der aktive Farbmodus. Mit bestätigtem Weißlichtmodus gelangen alle sechs Gegenproben. |
| Entwicklungstest 022-a | Alle 1.099 Wertungen entsprechen Stand 20. Bei 74 Antworttexten unterscheidet sich nur die Uhrzeit. Fünf Gruppen bleiben rot. Die ergänzende Prüfung bestätigte alle 25 Belege für beauftragte Timerabbrüche. |
| Lokale Leistung | 5/6 reguläre Prüfungen bestanden. Höchste p95-Differenz der Automation 68,150 ms bei maximal 50 ms. Bei der separaten Wiederholung auf HA 2026.11.3 bestanden zwei von drei Läufen. Einer erreichte 339,764 ms zusätzliche Verzögerung. Höchster lokaler p95 in den Tests mit 1.000 Zielen einschließlich simulierter Anbieterlast 33,720 ms bei einem Ziel unter 250 ms. 4/4 zusätzliche Kurzläufe und 3/3 Kontrollläufe mit großen Verzeichnissen bestanden. |
| Lastgrenze | Dauerlast 424/424 angenommen. Bei Spitzenlast wurden 2088 von 2.600 Anfragen abgewiesen. Die 32 Gesprächsplätze und der Wiederholungsschutz für 512 Kennungen bleiben unverändert. |
| Weitere Nachweise | Getrennte Prüfung mit unbekannten Anfragen, echter Sprache, realem Modell, mindestens 20 neuen realen Aufgaben, Zustellung, zweitem Haushalt, Pi 5 und 72-Stunden-Betrieb stehen aus. |

## Arbeitsstand 22

**Prüffassung vom 13. Dezember 2026. Die Spitzenlastprüfung scheitert weiterhin an der Zahl der Ablehnungen.** [Stand der 18 Reparaturen](FREIGABE-v0.2.2-22.md) · [Prüfmatrix](PRUEFMATRIX-v0.2.2-22.md) · [Sprachprüfung](SPRACHTEST-v0.2.2-22.md) · [Offene Anfragen](FEHLER-v0.2.2-22.md) · [Lasttest](LEISTUNG-v0.2.2-22.md) · [Rohdaten](PRUEFLAEUFE-v0.2.2-22.json)

### Änderungen

Bei einer Überlastmeldung für direkte Texteingaben erzeugte die bisherige Verarbeitung einen weiteren Eintrag im HA-Gespräch. Mit jeder Ablehnung nahm die Arbeit zur erneuten Aufbereitung des Verlaufs zu. Bei 400 solchen Anfragen in einem Gespräch wurden in Summe 161.600 Nachrichten verarbeitet. Im [Vergleich mit Stand 21](LEISTUNG-v0.2.2-22.md#direkte-textanfragen-bei-überlast) erfasst der Beobachter dafür jetzt null vollständige Verlaufsaufbereitungen. Der Aufrufer erhält jede Überlastmeldung.

Der [Gesprächsagent](../custom_components/friday_local/conversation.py) erkennt den Sonderfall über [Dialogs.replay_full](../custom_components/friday_local/context.py). Die Vorprüfung verändert keine Einträge. Nur ein voller Wiederholungsschutz bei einem eigenständigen Textaufruf kommt für den kürzeren Weg infrage. Geräte, Satelliten, offene HA-Dialoge und Stopp behalten den regulären Ablauf. Das vorhandene Verfahren für Stopp während einer laufenden Anfrage bleibt erhalten.

[Runtime.handle](../custom_components/friday_local/runtime.py) prüft den Nutzer und den Kanal, bevor es eine Ablehnung zurückgibt. Es unterscheidet weiterhin eine doppelte Anfrage von einem vollen Speicher. Wird während der Prüfung ein Platz frei, öffnet der Agent genau einen normalen HA-Dialog. Die zweite Berechtigungsprüfung übernimmt den ursprünglichen Eingangszeitpunkt. Der Vorlauf darf weder schalten noch eine Sitzung anlegen oder die Diagnose doppelt zählen.

### Funktionstests

| Home Assistant | Hauptlauf | Zusatzfälle | Doppelgespräche | Farbmodus | Abdeckung inkl. Zweige | Rechte, Administration und Einrichtung |
|---|---:|---:|---:|---:|---:|---:|
| 2026.11.3 | 1674/1674 | 100/100 | 8/8 | 6/6 | 91,46 % | 100 % |
| 2026.12.2 | 1674/1674 | 100/100 | 8/8 | 6/6 | 91,50 % | 100 % |

Alle Hauptprüfungen liefen ohne übersprungene Fälle. Von den [39 neuen Tests](../tests/test_v022_chat_admission.py) bestanden mit Stand 21 zunächst 24. Zwölf verfehlten die neue Vorgabe für den Verlauf. Drei verwenden den bisher fehlenden internen Prüfmodus. Auf Stand 22 bestehen alle 39 einschließlich Wechsel der Berechtigung, Abbruch, Entladen und Ablauf der Sperrfrist. Die [ausführliche Messung](../tests/probe_chat_admission_022.py) liegt außerhalb der Hauptzählung.

Die Browserprüfung mit 1.000 Einträgen und mobiler Breite, die Typprüfung für model.py und die Ruff-Codeprüfung bestanden. Alle fünf geänderten Python-Dateien sind formatiert. Die projektweite Formatprüfung meldet zwei unveränderte Dateien, durations.py und tools/measure_process.py. Die vorhandenen Tests, Zeitvorgaben, Kapazitätsgrenzen und GitHub-Abläufe wurden nicht geändert. Die Ausführung fand lokal statt. Ein neuer Lauf auf GitHub steht aus.

### Freigabe und Grenzen

| Bereich | Ergebnis |
|---|---|
| Entwicklungstest 022-b | 315/324 deutsche und 63/66 englische Einzelanfragen, 108/108 Negativfälle und 500/500 Dialogschritte. Kein Fall hat seine Bewertung oder seinen Bewertungsgrund gegenüber Stand 21 geändert. |
| Messwertfragen | 48/54. Zum Kategorienziel fehlt ein Treffer. Bei sechs Fragen fehlt der aktive Farbmodus. Mit bestätigtem Weißlichtmodus gelangen alle sechs Gegenproben. Die ursprüngliche Wertung bleibt unverändert. |
| Entwicklungstest 022-a | Alle 1.099 Wertungen entsprechen Stand 21. Fünf Gruppen bleiben rot. Die ergänzende Prüfung bestätigte alle 25 Belege für beauftragte Timerabbrüche. |
| Lokale Leistung | 6/6 reguläre Prüfungen bestanden. Höchste p95-Differenz der Automation 17,792 ms bei maximal 50 ms. Höchster lokaler p95 in den Tests mit 1.000 Zielen einschließlich simulierter Anbieterlast 21,334 ms bei einem Ziel unter 250 ms. 4/4 zusätzliche Kurzläufe und 3/3 Kontrollläufe mit großen Verzeichnissen bestanden. |
| Dauerlast | 424/424 angenommen. Differenz der Automation 0,922 ms. |
| Spitzenlast | 512/2600 angenommen. Differenz der Automation 96,303 ms. Der [Messbericht](LEISTUNG-v0.2.2-22.md#kapazitätsgrenze-und-antwortzeit) trennt Kapazität und Zeit. |
| Spitzenlast ohne weitere Testläufe | 512/2600 angenommen. Differenz der Automation 0,848 ms und des Takts der Ereignisschleife 0,494 ms. |
| Weitere Nachweise | Getrennte Prüfung mit unbekannten Anfragen, echter Sprache, realem Modell, mindestens 20 neuen realen Aufgaben, Zustellung, zweitem Haushalt, Pi 5 und 72-Stunden-Betrieb stehen aus. |

## Arbeitsstand 23

**Prüffassung vom 13. Dezember 2026 für die getrennte Pi-Abnahme.** Unter isolierter Spitzenlast beantwortete FRIDAY 2600 von 2.600 Anfragen. Die gemessene zusätzliche Verzögerung der Testautomation betrug 4,479 ms. Mit parallel laufenden Tests betrug sie 113,695 ms und überschritt die Grenze von 50 ms.

[Kapazität, Speicher und Zeitmessung](LEISTUNG-v0.2.2-23.md) · [Prüfmatrix](PRUEFMATRIX-v0.2.2-23.md) · [Alle 18 Reparaturpunkte](FREIGABE-v0.2.2-23.md) · [Sprachprüfung](SPRACHTEST-v0.2.2-23.md) · [Offene Anfragen](FEHLER-v0.2.2-23.md) · [Rohdaten](PRUEFLAEUFE-v0.2.2-23.json)

### Was geändert wurde

Die Aufnahme reserviert vor der Bearbeitung jeder regulären Anfrage einen geschützten Eintrag. Erst nach geprüften reinen Leseantworten oder lokalen Wissensantworten kann ein älterer Eintrag in einen begrenzten Wiederholungsfilter wechseln. Schutzfristen für Geräteaktionen, externe Aufrufe und Freigaben bleiben erhalten. Von den bis zu 32 Gesprächen wird bei Bedarf der am längsten ungenutzte, abgeschlossene Kontext freigegeben. Laufende und wartende Verarbeitung sowie ausstehende Bestätigungen sind dabei geschützt. Stopp belegt keinen neuen Gesprächsplatz.

Die [elf zusätzlichen Funktionstests](../tests/test_v022_capacity.py) prüfen unter anderem 16 konkurrierende Wiederholungen einer Schaltung, einen Rechteentzug zwischen Aufnahme und Ausführung, den Erhalt eines gespeicherten Timers und eines Schaltplans sowie eine volle Modellwarteschlange. Der Modelltransport ist simuliert. Die Prüfung wartet auf einen aktiven und vier wartende Aufträge. Bei voller Warteschlange bleiben Lichtabfrage, Schaltung, Bestätigung und Timerabbruch verfügbar. Ein wartender Modellauftrag wird gezielt gestoppt. Eine weitere Anfrage funktioniert nach Ende der Last ohne Neustart. Diese gezielte Prüfung erlaubt die zugehörige kontrollierte Überlastantwort. Der ältere 2.600er-Test verlangt weiter null Ablehnungen.

### Ergebnisse

| Home Assistant | Funktionstests | Abdeckung inkl. Zweige | Rechte, Administration und Einrichtung | Kurze Kapazitätsprüfung | Reguläre Zeitprüfungen |
|---|---:|---:|---:|---:|---:|
| 2026.11.3 | 1685/1685 | 91,53 % | 100 % | 12/12 | 3/3 |
| 2026.12.2 | 1685/1685 | 91,53 % | 100 % | 12/12 | 3/3 |

Alle Haupttests liefen ohne übersprungene Fälle. Ein Teil der Prüfungen überschneidet sich. Die kurze Kapazitätsprüfung enthält die elf neuen Funktionstests und [einen fest vorgegebenen Vergleich](../tests/probe_capacity_022.py). Beim Vergleich der elf Tests bestand Stand 22 einen Fall. Ein Teil der übrigen Fälle setzt erst in Stand 23 eingeführte interne Schnittstellen voraus. Die aussagekräftige Gegenprobe für den Durchsatz ist der unveränderte Spitzenversuch.

- Im regulären Vergleich bestanden 6/6 Läufe. Der größte zusätzliche p95-Wert der Automation betrug 18,924 ms. Der größte lokale p95-Wert bei 1.000 Zielen einschließlich simulierter Anbieterlast lag bei 21,432 ms. Die separate Dauerlast nahm 424/424 Anfragen an. Die Automationsdifferenz lag dort bei 1,092 ms.
- In den beiden Spitzenläufen von Stand 23 wurden 0 bzw. 0 Anfragen abgewiesen. In jedem Lauf wurden mit FRIDAY alle 2.400 Automationsereignisse und 12.000 Zustandsereignisse erfasst. Der Parallelversuch bleibt wegen der Zeitmessung fehlgeschlagen.
- Die Sprachbewertungen von 1.099 und 998 Schritten sind gegenüber Stand 22 unverändert. Im älteren Test bleiben fünf Gruppen rot. Im zweiten gelangen 315/324 deutsche, 63/66 englische Einzelaufgaben, 108/108 Negativfälle und 500/500 Dialogschritte. Die Messwertfragen erreichen 48/54. Ein Treffer fehlt. Die Gegenproben mit gemeldetem Farbmodus bestanden auf beiden HA-Versionen.
- Browserprüfung mit 1.000 Einträgen und mobiler Breite, Ruff-Codeprüfung sowie Typprüfung von model.py bestanden. Die elf neuen oder geänderten Python-Dateien erfüllen die Formatvorgaben. Die vollständige Formatprüfung meldet weiterhin die beiden schon zuvor abweichenden Dateien durations.py und tools/measure_process.py.
- In der ersten Entwicklungsprüfung wurde eine unterbliebene Bereinigung bei Zugriff auf einen gesperrten Kontext festgestellt und korrigiert. Die erste Fassung der neuen Zeitplanprüfung schaltete die Leuchte nach der Planung manuell. Der manuelle Vorrang hob den Auftrag auf. In der korrigierten Prüfung wird vor dem Planen geschaltet, dann werden Plan und Timer vor und nach der Kontextverdrängung verglichen. Die ersten fehlgeschlagenen Ergebnisse bleiben in den [Prüfdaten](PRUEFLAEUFE-v0.2.2-23.json) unter `checks` und `intermediate` dokumentiert.
- Die Messung auf dem Pi, drei Vergleichswiederholungen, vollständige Ressourcenmessungen, Langzeitbetrieb, echtes Modell, Sprache und unabhängige Praxisabnahme bleiben offen. Es erfolgte kein neuer Lauf auf GitHub.

## Arbeitsstand 24

**Prüffassung vom 13. Dezember 2026 für die getrennte Pi-Abnahme.** FRIDAY beantwortete im isolierten Spitzenlauf 2.600 von 2.600 Anfragen. Die zusätzliche Verzögerung der Testautomation betrug dabei 5,108 ms im 95. Perzentil. Mit parallelen Tests betrug sie 306,901 ms und überschritt die Grenze von 50 ms.

[Zeitmessungen und Speicher](LEISTUNG-v0.2.2-24.md) · [Prüfmatrix](PRUEFMATRIX-v0.2.2-24.md) · [Sprachprüfung](SPRACHTEST-v0.2.2-24.md) · [Gesamtdaten](PRUEFLAEUFE-v0.2.2-24.json) · [Freigabestand](FREIGABE-v0.2.2-24.md)

### Restzeit bei zwei gleichzeitigen Gesprächsthemen

Die nachträgliche ZIP-Prüfung von Stand 23 unter hoher paralleler Last ergab auf HA 2026.12.2 **215 von 216** bestandenen Fällen. In Haushalt 5 scheiterten die Timerantworten in Schritt 18 und 20. Die Prüfung kontrollierte einen 19-Minuten-Timer neben einem Lichtgespräch. Alle zehn Haushalte bestanden anschließend isoliert. Der ursprüngliche Lauf erfasste den angezeigten Wortlaut und die verstrichene Zeit zwischen diesen Schritten nicht. Seine genaue Verzögerung lässt sich im Nachhinein nicht feststellen.

Der [kontrollierte Vergleich](../tests/test_v022_peak_edges.py) verschiebt nur die Uhr des Zeitplaners um 625 ms. In Stand 23 meldete FRIDAY für den aktiven und pausierten Timer jeweils 18 Minuten und 59 Sekunden. Gespeichert waren noch 1.139,375 Sekunden. Die Darstellung rundete zur nächstgelegenen Sekunde und erreichte daher auch in der letzten halben Sekunde zu früh null. Stand 24 zeigt jede noch laufende Sekunde bis zu ihrem Ende an. Eine halbe Sekunde nach dem Fortsetzen zeigt derselbe Test korrekt 18 Minuten und 59 Sekunden. Das gespeicherte Ende verschiebt sich ausschließlich um die 20 Sekunden der Testpause. Sprachansage und Bedienfeld verwenden dieselbe Rundung.

Eine [weitere Gegenprobe](../tests/probe_clock_delay_022.py) führt denselben ursprünglichen 70-Schritte-Dialog aus und wartet vor Schritt 18 zusätzlich 625 ms in Echtzeit. Die Wartezeit verändert keine Frist, Erwartung oder Uhr. Die Zeitspalte enthält die tatsächliche Dauer ab der Antwort auf die Timererstellung bis zur Antwort in Schritt 18 einschließlich einer Lichtfrage.

| Stand | Zeit in ms | Erste Antwort | Gespeicherte Sekunden bei Pause | Zweite Antwort | Originale Prüfungen |
|---|---:|---|---:|---|---|
| 23 · HA 2026.12.2 | 629,073 | Timer läuft. Noch 18 Minuten und 59 Sekunden. | 1139,361 | Timer pausiert. Noch 18 Minuten und 59 Sekunden. | verfehlt |
| 24 · HA 2026.12.2 | 627,453 | Timer läuft. Noch 19 Minuten und 0 Sekunden. | 1139,368 | Timer pausiert. Noch 19 Minuten und 0 Sekunden. | bestanden |
| 24 · HA 2026.11.3 | 628,903 | Timer läuft. Noch 19 Minuten und 0 Sekunden. | 1139,366 | Timer pausiert. Noch 19 Minuten und 0 Sekunden. | bestanden |

Dieser Ablauf reproduziert das Fehlermuster des früheren Arbeitsstands. Er belegt keine falsche Fälligkeit im früheren Lauf. Verstreicht vor der ersten Frage bereits eine volle Sekunde, ist eine geringere Minutenangabe korrekt. Der unveränderte Originaltest kann dann weiter seine fixe Minutenzahl verfehlen. Die ursprüngliche Wertung bleibt im Paket erhalten.

### Speicher und Vorrang

- Stand 23 lehnte im reproduzierten Fall nach der Timererstellung und 511 erfolgreichen Statusfragen die nächste Restzeitfrage ab. Stand 24 beantwortet 540 und führt den folgenden Abbruch genau einmal aus. Eine wiederholte Pausenanfrage mit derselben Kennung führt nach dem Fortsetzen zu keiner zweiten Pause.
- Bei 511 belegten geschützten Einträgen und einer abgeschlossenen Leseanfrage gelingt eine neue Schaltung. Zwölf Zustellungen desselben Befehls ergeben einen Aufruf und elf abgewiesene Duplikate. Bei acht unterschiedlichen Anfragen nach dem letzten freigebbaren Platz gelangen eine Schaltung und sieben ausdrückliche Ablehnungen. Gezählt wurden die tatsächlichen Aufrufe des Testdienstes.
- Bei 40 belegten Aufgaben und vollem Wiederholungsspeicher, der eine abgeschlossene Leseanfrage enthält, funktioniert der Timerabbruch. Bei ausschließlich streng geschützten Einträgen wird keine Aktion verdrängt. Ein Stopp der laufenden Verarbeitung im autorisierten Gespräch braucht keinen neuen Gesprächsplatz.
- Die alte und die neue Integration wurden mit denselben 18 Randfällen verglichen. 5 von 18 bestanden in Stand 23 und 18 von 18 in Stand 24. Vor der letzten Ergänzung blieben ein höflicher Schaltauftrag und eine Restzeitfrage bei hoher Belegung offen. Die [Rohdaten](PRUEFLAEUFE-v0.2.2-24.json) enthalten die Zwischenläufe, alle Fehlerkennungen und den früheren ZIP-Befund.

### Weitere Prüfungen

- Je 1.703 von 1.703 Funktionstests mit HA 2026.11.3 und 2026.12.2 bestanden. Zeilen und Verzweigungen zusammen erreichten 91,55 % und 91,54 %. Die separate Prüfung von access.py, admin.py und config_flow.py erreichte jeweils 100 %. Der [Kapazitätstest](../tools/check_capacity.py) umfasst jetzt die bisherigen zwölf und 18 ergänzende Fälle. Alle 30 bestanden auf beiden HA-Versionen.
- Auf beiden Versionen bestanden zehn Gesprächstests mit je 70 Schritten, 90 weitere Prüfungen und die gesonderten Prüfungen von Lichtauswahl und Farbmodus. Im Browser wurden 1.000 Einträge, Filter und die mobile Breite getestet. Die Typprüfung von model.py und die Ruff-Codeprüfung bestanden. Alle geänderten Python-Dateien erfüllen die Formatvorgaben. Die vollständige Formatprüfung meldet eine bereits vorhandene Abweichung in tools/measure_process.py.
- 6/6 reguläre Messungen bestanden. Höchste p95-Differenz der Automation bei regulärer Last 2,566 ms. Höchster lokaler p95 in den Messreihen mit 1.000 Zielen einschließlich simulierter Anbieterlast 21,425 ms. Die separate Dauerlast nahm 424/424 Anfragen an. Dort lag die Automationsdifferenz bei 1,416 ms.
- In den beiden Spitzenläufen von Stand 24 wurden mit und ohne parallele Testlast 0 bzw. 0 Anfragen abgewiesen. Mit FRIDAY wurden jeweils 2.400 von 2.400 Automationsereignissen und 12.000 von 12.000 Zustandsereignissen erfasst. Der Parallelversuch verfehlte die Zeitvorgabe. Die [Verlaufsprüfung](LEISTUNG-v0.2.2-24.md#aufwand-des-ha-gesprächsverlaufs) zeigt, wie viel Arbeit bei langen Gesprächen anfällt.
- Bei 1.099 und 998 Sprachschritten blieben Bewertungen und Fehlergründe gegenüber Stand 23 unverändert. Im älteren Test verfehlen fünf Gruppen ihre Erwartungen. Im zweiten gelangen 315/324 deutsche, 63/66 englische Einzelaufgaben, 108/108 Negativfälle und 500/500 Dialogschritte. Für das Leseziel fehlt bei 48/54 ein Treffer. Die Gegenproben mit gemeldetem Farbmodus bestanden auf beiden HA-Versionen.
- Die Messung auf dem Pi, drei Vergleichswiederholungen, vollständige Ressourcenmessungen, Langzeitbetrieb, echtes Modell, Sprache und unabhängige Praxisabnahme bleiben offen. Es erfolgte kein neuer Lauf auf GitHub.

## Arbeitsstand 25

[Sprachprüfung](SPRACHTEST-v0.2.2-25.md) · [Einzelne Abweichungen](FEHLER-v0.2.2-25.md) · [Last und Ressourcen](LEISTUNG-v0.2.2-25.md) · [Messdaten und Prüfsummen](PRUEFLAEUFE-v0.2.2-25.json) · [Vorherige Prüfmatrix](PRUEFMATRIX-v0.2.2-24.md)

### Änderungen und Grenzen

Die neue Worterkennung in `light_phrases.py` verlangt für den direkt formulierten Wunsch eine einzelne namentlich bestimmte Leuchte. Ein passender Folgebefehl braucht einen gültigen Bezug aus der letzten bestätigten Steuerung. Der Router prüft die Identität und verwendet die normale Steuerung mit erneuter Rechteprüfung. Die Folgeform „gleich wieder ausmachen“ steht für sofortiges Ausschalten. Die Grenze zwischen einem unmittelbaren Auftrag und einem bloßen Zustandswunsch ist bewusst eng.

Bei einem Widerspruch mit „nicht“ und einem anschließenden Timerabbruch bietet `schedule.py` eine Rückfrage für einen einzelnen zuvor besprochenen eigenen Timer an. Das gilt auch für eine eindeutige Vertauschung im Wort „möchte“. Die Rückfrage ändert keinen Timer. Die vorhandene Auswahl bindet Kennung, Version und Ablaufzeit. Beim Antworten prüft der Scheduler unter der Schreibsperre erneut die Freigabe und ob weiterhin nur dieser Timer passt. Die Rückfrage ist auf Deutsch und Englisch hinterlegt.

### Vergleich der Funktionstests

| HA-Version | Erster vollständiger Durchlauf | Wiederholung | Abdeckung mit Verzweigungen | Drei getrennt geprüfte Module |
|---|---:|---|---:|---:|
| 2026.11.3 | 1.755/1.756 | 96/96 im betroffenen Block | 91,19 % vor und 91,54 % nach Einbezug der Wiederholung | 100 % |
| 2026.12.2 | 1.756/1.756 | keine nötig | 91,54 % | 100 % |

Die Hauptauswahl umfasst die bisherigen 1.703 Prüfungen sowie 53 [neue Fälle](../tests/test_v022_clear_requests.py). Die getrennten Module sind `access.py`, `admin.py` und `config_flow.py`. Die Tests liefen in Gruppen. Die Messung der Reaktionszeiten erfolgte separat ohne Abdeckungsmessung. Diese Ergebnisse stammen aus der lokalen Umgebung. Es gab keinen neuen GitHub-Lauf.

- Auf dem unveränderten Stand 24 scheiterten 18 der ersten 52 neuen Fälle. Nach der Änderung scheiterte zunächst nur der simulierte Rechteentzug. Das Abschalten des allgemeinen Schalters `jobs` ließ im Test die Eigentümerberechtigung über `everyday` bestehen. Der korrigierte Test entzieht ausdrücklich `owner_timer`. Dazu kam ein zweiter Timer aus einem parallelen Gespräch. Alle 53 Fälle bestanden auf beiden HA-Versionen. Die bestehenden Tests blieben unverändert.
- Vier große Testgruppen endeten beim ersten parallelen Versuch mit Exitcode 137. In der Testumgebung war der freie Arbeitsspeicher knapp. Der Code allein belegt die Ursache des Abbruchs nicht. Die vier fehlenden Gruppen wurden vollständig in je sechs kleinere Pakete aufgeteilt. Die ersten beiden Abdeckungszusammenführungen hatten unvollständige Eingaben und sind gesondert erfasst. Die Tabelle verwendet die vollständigen Gruppen.
- Auf HA 2026.11.3 lehnte `test_personal_socket` das Speichern von `habit_policy` beim ersten vollständigen Durchlauf wegen einer veralteten Ansicht ab. Das genaue geänderte Versionsfeld wurde in diesem Lauf nicht erfasst. Der unveränderte Block mit 96 Tests und vier weitere Einzelläufe mit protokolliertem Versionsvergleich liefen erfolgreich. Die Ursache des sporadischen Konflikts bleibt offen. Der Schutz vor Überschreiben bleibt aktiv.
- Die 30 Kapazitätsprüfungen, 17 getrennten Prüfungen zu parallelen Dialogen, Zeit und Farbmodus sowie zwölf lokalen Leistungstests bestanden je Version. Diese Gruppen überschneiden sich mit anderen Prüfungen. Die Browserprüfung des Bedienfelds mit 1.000 Einträgen, Deutsch, Englisch und mobiler Breite, Ruff und die Typprüfung von `model.py` bestanden.
- Eine Vorab-ZIP mit identischem Integrations- und Testcode bestand auf beiden HA-Versionen die Neuinstallation, das Update von der festgelegten 0.2.1, einen Neustart und die Rückkehr zum vollständigen Backup. Der Auftrag für eine fehlende Lampe wurde blockiert. Unerwartete Zustellungen gab es keine.

### Offene Abnahme

In 022-b sind 317/324 deutsche und 63/66 englische Einzelanfragen richtig. Alle 108 Negativfälle und alle 500 Dialogschritte bestanden. Die Lesefragen bleiben bei 48/54. In 022-a bleiben fünf Gruppen fehlgeschlagen. Die älteren Testergebnisse und beide ursprünglichen Wertungen bleiben erhalten. Die Zeitvorgabe für Home Assistant wurde in einzelnen Versuchen überschritten. Alle Lastläufe einschließlich der Fehler stehen im [Leistungsbericht](LEISTUNG-v0.2.2-25.md).

Die Prüfung mit bisher unbekannten Texten, die Messung auf dem Pi sowie reale Geräte-, Modell-, Sprach-, Zustellungs- und Langzeittests sind weiter offen. Die [Gegenproben](ABNAHME-v0.2.2.md#gegenproben-für-stand-25) sind vorbereitet.

## Arbeitsstand 26

[Messungen](LEISTUNG-v0.2.2-26.md) · [Sprachprüfung](SPRACHTEST-v0.2.2-26.md) · [Messdaten und Zwischenstände](PRUEFLAEUFE-v0.2.2-26.json) · [Prüfung auf dem Pi](Pi-Vergleich-v0.2.2.md#vergleich-für-stand-26)

### Was sich geändert hat

1. **Gesprächsanzeige.** Bei einfachen Textantworten enthält der native HA-Beitrag seine vier öffentlichen Felder in einer schreibgeschützten Darstellung. Für jeden Beitrag ist das eine eigene Darstellung. Die Integration verwaltet keinen weiteren Vollverlauf und verwendet nie eine frühere Antwort für eine neue Anfrage. Die Authentifizierung, Rechteprüfung und Live-Abfrage bleiben erhalten. Bei privaten Markierungen, Sprache mit aktivem Stream und unbekanntem Ausgabeformat gilt die ursprüngliche Darstellung. Die beiden HA-Versionen wurden geprüft. Eine spätere Änderung des HA-Datentyps oder des JSON-Encoders erfordert eine neue Kompatibilitätsprüfung.
2. **Speichergrenze.** Für das auf 20 Verweise begrenzte Fenster berechnet FRIDAY eine obere Schranke der Größe einfacher Einträge. Nur unveränderliche Felder mit genau bekanntem Typ gehen in den Zähler ein. Gemeinsam genutzte Inhalte können bei dieser Schätzung mehrfach zählen. Vor einer Ablehnung oder Verdrängung wegen der 64-KiB-Grenze prüft FRIDAY deshalb exakt und zählt gemeinsame Objekte nur einmal. Bei unbekannter Struktur oder veränderlichen Daten erfolgt die vollständige Prüfung. Die Diagnose gibt den genauen Wert aus.
3. **Verlaufsdatenbank.** Im Hauptlauf gab es einmal eine Auslastungsmeldung bei der Frage zur heutigen Einschaltdauer des Flurlichts. Ein eigener Test reproduzierte eine mögliche Ursache. Fertige Abfragen können noch in der Auftragsmenge stehen, bis die Ereignisschleife die Abschlussfunktion ausführt. Bei zwei belegten Plätzen entfernt FRIDAY zuerst bereits fertige Abfragen. Ausstehende Arbeiten bleiben auch nach Abbruch der wartenden Anfrage geschützt. Bei tatsächlicher Sättigung wird die Ursache `recorder` gezählt. Der genaue Zustand beim ursprünglichen Fehler wurde nicht aufgezeichnet.

### Prüfungen und Zwischenstände

| HA-Version | Funktionstests im Hauptlauf | Abdeckung einschließlich Verzweigungen | Getrennt geprüfte Module | Nachkontrolle der Anzeige und des Kontexts | Recorder nach der Korrektur |
|---|---:|---:|---:|---:|---:|
| 2026.11.3 | 1.769/1.769 | 91,56 % | 100 % | 153/153 | 7/7 |
| 2026.12.2 | 1.768/1.769 | 91,55 % | 100 % | 153/153 | 7/7 |

Der gruppierte Hauptlauf enthält die bisherigen 1.756 Fälle und 13 [neue Anzeige- und Kontextprüfungen](../tests/test_v022_public_reply.py). Er lief während der Entwicklung der Kopier- und JSON-Korrekturen. Der Bericht weist die Startfassungen der Gruppen einzeln aus. Die Abdeckung gehört zu diesem Durchlauf und umfasst die drei Module `access.py`, `admin.py` und `config_flow.py` separat. Die drei [neuen Recorder-Fälle](../tests/test_v022_recorder_capacity.py) kamen danach hinzu. Die Nachprüfungen überschneiden sich mit dem Hauptlauf. Ein vollständig neuer Gesamtlauf allein auf der Schlussfassung steht aus.

- Bei der ersten Kopierprobe scheiterten fünf Fälle mit einem schreibgeschützten Attribut. Nach der ersten Korrektur enthielt der direkte JSON-Export des Objekts nur eine leere Struktur. Die öffentliche HA-Ansicht war vollständig. Die endgültige Deklaration erhält die Kopierbarkeit und sorgt bei den geprüften Encodern dafür, dass die öffentlichen Dataclass-Felder ausgegeben werden. Alle 13 erweiterten Prüfungen und der breitere Block mit 153 Prüfungen bestanden je HA-Version.
- Der einmal fehlgeschlagene Block mit 97 Prüfungen bestand bereits bei der Wiederholung vor der Recorder-Korrektur. Der neue gezielte Test scheiterte auf Stand 25 mit zwei fertigen oder einer fertigen und einer laufenden Anfrage. Zwei tatsächlich laufende Abfragen wurden korrekt begrenzt. Nach der Änderung bestanden alle drei Fälle gemeinsam mit den vier bisherigen Recorder-Tests einschließlich Rechteentzug und Abbruch auf beiden HA-Versionen.
- Alle 30 Kapazitätsprüfungen je HA-Version bestanden. Geprüft wurden unter anderem 640 Leseanfragen, 96 Modellanfragen, lokale Steuerung und Abbruch bei belegter Modellwarteschlange. Die Messwerte stammen aus simulierten Haushalten. Der gesonderte Bedienfeldtest in Chromium, die Typprüfung von `model.py` und Ruff bestanden. Die bisherigen Test- und Abnahmeskripte wurden nicht verändert.

Die isolierte Spitze erreichte 2.600 von 2.600 angenommenen Anfragen und 2.400 von 2.400 Automationsereignissen. Fünf von sechs regulären Zeitmessungen bestanden. Unter HA 2026.11.3 lag die zusätzliche Automationsverzögerung einmal bei 104,546 ms gegenüber der Grenze von 50 ms. Die Messungen mit dem Stand der Anzeige und die Schlussmessung sind im [Leistungsbericht](LEISTUNG-v0.2.2-26.md) getrennt. Es erfolgte kein Upload zu GitHub. Eine unabhängige Sprachprüfung, die wiederholte Ressourcenmessung auf dem Pi sowie der Betrieb mit echtem Modell, Sprache und Geräten sind offen.

## Arbeitsstand 27

[Leistungsmessungen](LEISTUNG-v0.2.2-27.md) · [Prüfläufe und Prüfsummen](PRUEFLAEUFE-v0.2.2-27.json) · [Sprachprüfung](SPRACHTEST-v0.2.2-27.md) · [Pi-Vergleich](Pi-Vergleich-v0.2.2.md#vergleich-für-stand-27)

### Gesamtlauf vor der Korrektur

Für die komplette Schlussfassung des Arbeitsstands 26 liefen alle 112 Funktionsmodule in 21 Gruppen je HA-Version. Die Reaktionstests liefen separat. Der installierbare Code vor der Änderung entspricht bytegenau dem Archiv 26.

| HA | Bestanden | Abdeckung mit Verzweigungen | Zugang, Verwaltung und Konfigurationsdialog separat | Kapazitätsprüfungen |
|---|---:|---:|---:|---:|
| 2026.11.3 | 1.771/1.772 | 91,24 % | 100 % | 30/30 |
| 2026.12.2 | 1.772/1.772 | 91,58 % | 100 % | 30/30 |

In der älteren HA-Version meldete der Test des persönlichen WebSockets beim Speichern der Wartezeit einen Konflikt. Die Wiederholung derselben 96 Fälle ohne Abdeckungsmessung bestand bereits vor der Korrektur. Das ursprüngliche Ergebnis bleibt erhalten. Der UI-Test in Chromium, die Typprüfung für model.py und die 17 zusätzlichen Dialogprüfungen bestanden. Die Sprachprüfung 022-b erreichte 988 von 998, in 022-a scheiterten weiterhin fünf von zwölf Gruppen.

### Korrektur der Verwaltungsansicht

Die [Vergleichsprobe](../tests/probe_admin_start_022.py) führt zwei Änderungen mit 350 ms Abstand durch. Auf beiden Versionen wechselte beim Start der Katalogstand zwischen den Schreibvorgängen von 0 auf 1. Bei einer vor dem Öffnen gemeldeten neuen Leuchte wechselte er von 1 auf 2. Die zweite Änderung scheiterte in beiden Fällen. Damit ist eine Ursache reproduziert. Die konkrete Versionsfolge im ursprünglichen WebSocket-Fehler wurde dort nicht erfasst.

Die Adminansicht wartet nun beim Lesen asynchron bis zu 500 ms auf eine bereits vorgemerkte oder laufende Aktualisierung. Mehrere Ansichten teilen das Signal. Beim Entladen endet das Warten. Nach Fristablauf gilt weiterhin die normale Versionsprüfung. Es wird keine Aktualisierung erzwungen und kein Schreibbefehl wiederholt. Gespräche und Abbrüche warten nicht auf die Ansicht.

Nach der Änderung waren beide Speichervorgänge beim Start und bei einer bereits gemeldeten Leuchte erfolgreich. Bei einer erst nach dem Öffnen hinzugefügten Leuchte wurde die zweite Änderung wie gefordert abgelehnt. Auf beiden HA-Versionen bestanden je 35 Fälle zu Verwaltung und Messverfahren, 108 Fälle zu Index, Kapazität, Anzeige und Recorder sowie der vollständige betroffene 96er-Block. Die Auswahlen überschneiden sich. Je drei separate Reaktionstests bestanden ebenfalls. Unter 2026.11.3 war die Referenz mit 150,631 ms am p95 der Automation auffällig langsam. Eine Beschleunigung lässt sich daraus nicht ableiten.

Die Spitzenmessungen und die zwölf regulären Vergleiche gehören zum Stand vor der Verwaltungskorrektur. Die Schlussergebnisse ersetzen keine frühere Fehlmessung. Der erneute Gesamtlauf nach dieser Änderung, reale Geräte, echte Sprachausgabe, das lokale Modell, die unabhängige Sprachprüfung, die Pi-Budgets und der Dauertest bleiben offen.

## Arbeitsstand 28

[Messungen](LEISTUNG-v0.2.2-28.md) · [Prüfläufe und Prüfsummen](PRUEFLAEUFE-v0.2.2-28.json) · [Sprachprüfung](SPRACHTEST-v0.2.2-28.md) · [Prüfablauf für den Pi](Pi-Vergleich-v0.2.2.md#vergleich-für-stand-28)

### Vollständiger Funktionstest

Das Archiv 27 mit der SHA-256-Prüfsumme `aceb5ee40b4af296fa563881711443fa2be9753f9fb0f5c9b54c905a0dc939e0` wurde neu entpackt. Die Funktionsprüfung umfasste alle 114 regulären Testmodule außer dem separat ausgeführten Zeitmodul. Pro HA-Version liefen 21 Gruppen mit insgesamt 1.785 Fällen einschließlich der Korrektur für die Verwaltungsansicht. Die Ergebnisse enthalten keine übersprungenen Fälle. Als Vergleichsgrundlage für den Pi bleibt der installierbare Ordner in Stand 28 bytegleich. Die drei neuen Python-Dateien befinden sich ausschließlich im Test- und Werkzeugbereich.

| HA-Version | Funktionstests | Anweisungen und Verzweigungen | Zugang, Verwaltung und Einrichtung separat | Kapazitätsprüfungen |
|---|---:|---:|---:|---:|
| 2026.11.3 | 1.785/1.785 | 91,61 % | 100 % | 30/30 |
| 2026.12.2 | 1.785/1.785 | 91,61 % | 100 % | 30/30 |

Die drei separat geprüften Module sind `access.py`, `admin.py` und `config_flow.py`. Der persönliche WebSocket-Test bestand diesmal bereits im ersten Durchlauf. Der Test der Oberfläche in Chromium, die Paketprüfung und Ruff bestanden. Die Typprüfung für `model.py` auf HA 2026.12.2 endete im ersten Parallelblock mit Status 137 ohne Fehlermeldung im Typprüfprotokoll. Die genaue Ursache ist offen. Der gesonderte Aufruf mit unverändertem Code und der Lauf auf 2026.11.3 bestanden.

Die separaten 17 Dialogprüfungen und 12 lokalen Leistungstests pro Version bestanden ebenfalls. Die bekannten Sprachfälle erreichten in 022-b jeweils 988 von 998. In der früheren Reihe 022-a scheiterten weiterhin fünf von zwölf Gruppen. Alle 1.099 Einzelwertungen und Fehlergründe blieben dort gleich. Eine unabhängige Sprachabnahme ist damit noch offen.

### Reaktionszeiten und Spitzenlast

Von den sechs regulären Zeitläufen bestanden 4 vollständig. Bei 2026.11.3 lag im dritten Durchlauf die Thread-CPU-Zeit einer Lichtanfrage bei 8.000 Freigaben bei 60,475 ms. Bei 2026.12.2 betrug im dritten Lauf die zusätzliche Automationsverzögerung 57,665 ms und die zusätzliche Taktverzögerung 53,856 ms. Die jeweiligen Grenzen von 50 ms blieben erhalten. Die ursprüngliche Wertung steht auch nach gesonderten Nachprüfungen im [Leistungsbericht](LEISTUNG-v0.2.2-28.md).

4 von 4 Spitzenversuchen bestanden. Die aktiven Phasen umfassten insgesamt 10400 Anfragen mit 0 Ablehnungen und 9600 erfassten Automationsereignissen. Dies sind synthetische Tests auf Linux x86-64. Der Modellpfad verwendet eine lokale Testantwort. Die Zeiten sind keine gemessenen Antwortzeiten des Modells auf dem Pi.

### Reproduzierbare Prüfung auf dem Pi

Das [neue Werkzeug](../tools/check_pi.py) prüft in einem neuen Ergebnisverzeichnis nacheinander Kapazität, lokale Fälle mit und ohne Diagnose, drei reguläre Durchläufe und drei Spitzenversuche. Die bisherigen Prüfungen werden unverändert gestartet. Es schreibt Zwischenergebnisse, erkennt unvollständige Messreihen und behält Fehlschläge bei. Es lädt keine Daten hoch. Der vollständige Laboraufruf auf 2026.12.2 meldete wegen der regulären Zeitmessung einen Fehler. Die folgenden Spitzenversuche liefen trotzdem weiter.

Alle 17 neuen [Prüfungen der Auswertung](../tests/test_v022_pi_report.py) bestanden auf beiden HA-Versionen. Dazu gehören die Grenze bei genau 50 ms, das strikte lokale Limit unter 250 ms, ein fehlendes Automationsereignis, falsche Versions- und Quellenangaben, doppelte Messungen, eine zusätzliche Schaltung, unvollständige Protokolle und ein zweiter Aufruf mit demselben Zielordner. Die getrennte [Diagnose großer Freigabelisten](../tests/probe_large_turns_022.py) zeichnet die Kandidatenzahl und die CPU-Zeit auf, ohne die ursprüngliche Zusicherung zu ändern.

Die Prüfung im realen Zielsystem, die minimale und die Beta-HA-Version im aktuellen Durchgang, unabhängige Sprachbeispiele, echte Geräte, Voice PE, Modellstart und Zustellung sowie die Ressourcenmessung und der 72-Stunden-Dauerlauf stehen aus. Es erfolgte kein Upload zu GitHub.

## Arbeitsstand 29

**Für eine getrennte Pi-Prüfung vorbereitet. Die Produktivfreigabe bleibt offen.**

[Last und Messwerte](LEISTUNG-v0.2.2-29.md) · [Prüfläufe und Prüfsummen](PRUEFLAEUFE-v0.2.2-29.json) · [Sprachprüfung](SPRACHTEST-v0.2.2-29.md) · [Freigabestand](FREIGABE-v0.2.2-29.md) · [Pi-Vergleich](Pi-Vergleich-v0.2.2.md#vergleich-für-stand-29)

### Was geändert wurde

Ausgangspunkt ist das vollständige Archiv 28 mit SHA-256 `9348dc8f496fa13983f19a7b494e94d892122b94d5105f114db7e6e47c53bdab`. Im installierbaren Ordner änderten sich ausschließlich [light_phrases.py](../custom_components/friday_local/light_phrases.py) und [runtime.py](../custom_components/friday_local/runtime.py). Alle bisherigen Testdateien, Werkzeuge, der CI-Ablauf und die numerischen Grenzwerte blieben erhalten.

Die englische Erkennung für direkte Schaltwünsche prüft die ursprüngliche Schreibweise und eine einzelne, exakt benannte Leuchte oder einen passenden aktuellen Bezug. Sie verwendet die bestehenden Geräte-, Identitäts-, Rechte- und Dienstprüfungen. Auch die neuen Formulierungen müssen vor der Ausführung eine exakte Wiederholungskennung reservieren. Die frühere Vorauswahl für die Kapazität erkannte die deutsche Form „Ich möchte, dass du …“ beim belegten Wiederholungsschutz nicht als Schaltwunsch. Die neue Vorauswahl ordnet solche Anweisungen den lokalen Befehlen zu. Sie kann weder ein Ziel festlegen noch eine Ausführung genehmigen.

### Vollständige Funktionsprüfung

Alle 116 regulären Funktionsmodule liefen in 21 Gruppen je Version. Das zusätzliche Zeitmodul lief separat ohne Abdeckungsmessung. In der Funktionsprüfung gab es keine übersprungenen Tests. Zugang, Verwaltung und Einrichtung beziehen sich auf `access.py`, `admin.py` und `config_flow.py`.

| HA-Version | Funktionstests | Anweisungen und Verzweigungen | Zugang, Verwaltung und Einrichtung | Kapazitätsprüfungen |
|---|---:|---:|---:|---:|
| 2026.11.3 | 1.832/1.832 | 91,62 % | 100,00 % | 30/30 |
| 2026.12.2 | 1.832/1.832 | 91,62 % | 100,00 % | 30/30 |

Ruff, die Paketprüfung, die Typprüfung für `model.py` und die Oberfläche in Chromium einschließlich deutscher, englischer und schmaler mobiler Darstellung bestanden. Je Version gelangen zusätzlich 17 Dialogprüfungen und 12 lokale Leistungsprofile. Die 30 Kapazitätsprüfungen überschneiden sich mit den Funktionstests. Ihre Ergebnisse werden separat ausgewiesen.

### Gegenproben und fehlgeschlagene Versuche

Die [30 neuen Funktionstests](../tests/test_v022_english_orders.py) und [zwei kombinierten Überlastprüfungen](../tests/probe_addressed_022.py) liefen in einer eigenen Kopie mit Stand 28 auf HA 2026.12.2. Dort scheiterten zehn der 32 Prüfungen. Mit der geänderten Integration bestanden dieselben 32 Fälle auf beiden HA-Versionen. Die 30 Funktionstests sind bereits in der Tabelle enthalten.

Die ersten Testentwürfe stehen mit ihren Fehlermeldungen und Protokollprüfsummen im Ergebnisbericht. Im ersten Versuch auf der älteren Integration scheiterten fünf der zunächst 27 neuen Fälle. Mit der ersten Parseränderung scheiterten noch vier Sprachprüfungen an der fest auf Deutsch eingestellten Testinstanz. Für den englischen Test gilt jetzt die automatische Sprachauswahl und weiterhin die Anforderung einer englischen Bestätigung. Beim erweiterten Vergleich mit 30 Fällen scheiterten auf Stand 28 acht. Die erste gemeinsame Belastungsprobe scheiterte auf Stand 29 zweimal pro HA-Version. Sie hatte die bereits vor dem Modellaufruf abgewiesene Frage übersehen. Der endgültige Test prüft diese Kennung zusätzlich auf korrekte Verdichtung und Duplikaterkennung. Damit deckt er drei freigebbare Plätze und 509 geschützte Kennungen gleichzeitig ab.

Im bekannten Sprachtest 022-b gelangen je Version 991/998 Fälle. Die sieben offenen Fälle betreffen sechs fehlende Farbmodusangaben und einen widersprüchlichen Timerabbruch. Die ältere Reihe 022-a scheiterte wie zuvor in fünf von zwölf Gruppen. Alle 1.099 Einzelwertungen und Fehlergründe blieben dort gleich.

### Leistung

Bei regulärer Last bestanden 5 von sechs kompletten Läufen. Auf HA 2026.11.3 lag die zusätzliche Automationsverzögerung im dritten Lauf bei 218,099 ms. Erlaubt sind 50 ms. Auf HA 2026.12.2 bestanden alle drei regulären Messungen. Bei der Prüfung mit 8.000 Freigaben hielten beide HA-Versionen die separate 50-ms-Grenze in allen sechs Läufen ein. Die erneute Gegenprobe mit Stand 28 verfehlte die Zeitvorgabe dreimal in sechs Läufen.

2 von 2 Spitzenversuchen bestanden. Die aktiven Phasen umfassten 5.200 Anfragen mit 0 Ablehnungen und 4.800 Automationsereignissen. Die Modellantworten kamen von einem lokalen Testserver. Im Labor lief pro Version eine Spitze. Die vollständige Dreierreihe auf dem Pi sowie reale Messungen und die Hardwareabnahme stehen aus.

## Arbeitsstand 30

**Die Geräteabfrage benötigt weniger CPU-Zeit. Die 50-ms-Grenze der Ereignisschleife wird weiterhin überschritten.** Stand 30 ändert im Integrationscode ausschließlich [catalog.py](../custom_components/friday_local/catalog.py). FRIDAY verwendet die vorhandene unveränderliche Gerätebeschreibung nur bei Übereinstimmung aller 17 aktuell ermittelten Felder wieder. Dazu gehört die Freigabe für Assist. Zustandswerte und Berechtigungsentscheidungen werden dabei nicht zwischengespeichert.

[Leistung und Kapazitäten](LEISTUNG-v0.2.2-30.md) · [Sprachprüfung](SPRACHTEST-v0.2.2-30.md) · [Prüfprotokoll](PRUEFLAEUFE-v0.2.2-30.json) · [Abnahmestand](FREIGABE-v0.2.2-30.md) · [Vergleich auf dem Pi](Pi-Vergleich-v0.2.2.md#vergleich-für-stand-30)

### Funktion und Zugriffsrechte

| HA | Umfang | Ergebnisse |
|---|---|---|
| 2026.11.3 | Hauptlauf mit 21 abgeschlossenen Gruppen | 1.841 von 1.841 bestanden, 91,63 % Anweisungs- und Zweigabdeckung |
| 2026.12.2 | Hauptlauf mit 21 abgeschlossenen Gruppen | 1.841 von 1.841 bestanden, 91,63 % Anweisungs- und Zweigabdeckung |
| 2026.11.0 | Ergänzender Ausschnitt zur Mindestversion | 80 von 80 bestanden |
| 2026.12.0b7 | Ergänzender Ausschnitt zur bisherigen Beta | 80 von 80 bestanden |

Der Hauptlauf enthält die regulären Testmodule außer der gesondert ausgeführten Zeitprüfung. Die gemeinsame Abdeckung von `access.py`, `admin.py` und `config_flow.py` betrug jeweils 100 %. Die beiden Ausschnitte prüfen Gerätedaten, englische Aufträge, Überlast und Kapazität. Die jeweilige Core-Version wurde im laufenden Prozess geprüft. Die übrigen Pakete stammen aus der Umgebung der zugehörigen stabilen Monatsversion. Eine vollständige Prüfung eigenständiger Mindest- und Beta-Umgebungen steht aus.

Die [neun neuen Prüfungen](../tests/test_v022_live_metadata.py) im Hauptlauf verändern die Felder einzeln und prüfen Registeränderungen vor dem Eintreffen der Änderungsmeldung. Bei einem Entzug der Steuerberechtigung während einer wartenden Schaltung blieb der Lesezugriff bestehen. Nach der Freigabe des Geräteplatzes gab es keinen Schaltaufruf. Auch eine reine Änderung der Assist-Freigabe wurde erkannt. Der bestehende Wiederholungsschutz und sämtliche Kapazitätsgrenzen blieben unverändert.

### Unvollständige Versuche

Unter 2026.11.3 endeten zwei parallele Gruppen mit Status 137. Die genaue Ursache ist ungeklärt. Die ersten 19 Gruppen mit 1.649 abgeschlossenen Tests ergaben allein 89,89 % Abdeckung. Beide fehlenden Gruppen bestanden anschließend nacheinander mit jeweils 96 Tests und denselben Bedingungen. Ein erster Versuch, die Abdeckungsdaten erneut zusammenzuführen, scheiterte an bereits zusammengefassten Einzeldateien. Für die vollständige Auswertung wurden das erhaltene Ergebnis der 19 Gruppen und die beiden wiederholten Gruppen kombiniert. Die Protokollinformationen zur unvollständigen Messung stehen in `incomplete`.

### Zusätzliche Prüfungen

Ruff, die Paketprüfung, die Typprüfung für `model.py` sowie die Oberfläche in Chromium mit deutscher, englischer und 390 Pixel breiter Darstellung bestanden. Je stabiler HA-Version gelangen außerdem 17 Dialogprüfungen, 12 lokale Leistungsprofile, 30 Kapazitätsprüfungen und zwei kombinierte Überlastversuche. Die Prüfungen überschneiden sich mit dem Hauptlauf.

In 022-b blieben 991 von 998 Wertungen erfolgreich. Sechs unsichere Farbtemperaturwerte und eine widersprüchliche Timeranfrage wurden weiterhin nicht wie im Test erwartet beantwortet. In der früheren Reihe 022-a scheiterten fünf von zwölf Gruppen. Alle Einzelbewertungen und Fehlergründe beider Reihen blieben gegenüber Stand 29 unverändert.

### Leistung

2 von 2 Spitzenversuchen bestanden. Die aktiven Phasen umfassten 5.200 Anfragen mit 0 Ablehnungen und 4.800 Automationsereignissen. Je HA-Version lief der ursprüngliche Versuch einmal mit einem lokalen Testserver. Bei gleichzeitiger Belegung der Modellwarteschlange und des Wiederholungsschutzes gelang der Abbruch. Ein zuvor abgewiesener Schaltauftrag wurde nicht nachgeholt.

Im Vergleich der regulären Messungen bestanden 3 von sechs Läufen, gegenüber vier von sechs bei der frisch ausgeführten Gegenprobe mit Stand 29. Der größte zusätzliche p95 der Automationen in Stand 30 lag bei 182,500 ms. Der Grenzwert bleibt bei 50 ms. Die Verbesserung des Einzelabrufs im direkten Methodenvergleich reicht für eine belastbare Aussage über die gesamte Ereignisschleife nicht aus.

### Prüfung des vollständigen Archivs

Auf beiden stabilen HA-Versionen bestanden Neuinstallation, Update von 0.2.1, Neustart und Wiederherstellung der vollständigen Sicherung von 0.2.1. Beim Neustart ohne die erwartete Testleuchte blieb der Plan gesperrt. Es gab keine unerwarteten Sendungen. Je Version bestanden aus dem entpackten Projekt zusätzlich 147 ausgewählte Prüfungen mit 110 Warnungen. Diese Auswahl überschneidet sich mit den oben aufgeführten Tests.

Das Feld `archive_check` im [Prüfprotokoll](PRUEFLAEUFE-v0.2.2-30.json) bezeichnet den vor dieser Berichtsergänzung geprüften Archivstand. Gegenüber dieser Fassung wurden nur der Prüfbericht und die Messprotokolle ergänzt bzw. lokale Verzeichnispfade in drei Fehlermeldungen aus Stand 25 und 30 gekürzt. Die Originalprüfsummen und Fehlerwertungen bleiben erhalten.

## Arbeitsstand 31

**FRIDAY lässt bereits bereite HA-Aufgaben zwischen unmittelbar aufeinanderfolgenden lokalen Antworten zu. Am exakten Ablaufzeitpunkt von 120 Sekunden bleiben doppelte Schaltaufträge gesperrt.** In der Integration sind gegenüber der vollständigen ZIP 30 nur [runtime.py](../custom_components/friday_local/runtime.py) und [context.py](../custom_components/friday_local/context.py) geändert. Es gibt keine neuen Einstellungen, Dienstaufrufe, Speicherformate oder Berechtigungen.

[Leistung und Kapazitäten](LEISTUNG-v0.2.2-31.md) · [Sprachprüfung](SPRACHTEST-v0.2.2-31.md) · [Einzelbelege](PRUEFLAEUFE-v0.2.2-31.json) · [Abnahmestand](FREIGABE-v0.2.2-31.md) · [Vergleich auf dem Pi](Pi-Vergleich-v0.2.2.md#vergleich-für-stand-31)

### Was geändert wurde

Bei einer Serie rein lokaler Antworten konnten ohne Wartepunkt alle Anfragen innerhalb desselben Aufrufs durchlaufen. Jetzt startet die bereits verwaltete Identifizierungsaufgabe bei normalen Anfragen im nächsten Durchlauf der Ereignisschleife. Eine zwischenzeitliche Sperrung des Kontos wird vor der Gesprächszuteilung erneut geprüft. Ein autorisiertes Stopp kann eine Anfrage auch in diesem Zeitfenster abbrechen. Die bisherige Frist läuft dabei weiter. Die Reservierung der Anfragekennung bleibt atomar.

Der erste Entwurf bestand 93 von 94 gezielten Prüfungen auf 2026.12.2. Bei der Übernahme eines Gesprächs an der vollen Wiederholungstabelle wurde ein exakter Ablaufzeitpunkt als abgelaufen behandelt. Der [neue Grenztest](../tests/test_v022_scheduling.py) reproduziert den Rundungseffekt mit dem direkt unter 8.191 liegenden Gleitkommawert. Die Addition von 120 ergibt 8.311. Zieht man den Ursprung wieder ab, erhält man 120,00000000000091. Stand 30 ließ die erneute Anfrage an diesem Grenzpunkt zu. Die Prüfung kontrolliert seit der Korrektur auch die tatsächliche Zahl der Aufrufe der Testleuchte.

Die beiden Prüfstellen vergleichen jetzt direkt mit dem Ablaufzeitpunkt. Der unmittelbar vorhergehende Wert und der Grenzwert bleiben geschützt. Erst beim nächsten darstellbaren Wert danach ist der Platz frei. Das Zeitfenster bleibt bei 120 Sekunden. Die [Testdatei](../tests/test_v022_admission.py) mit dem ursprünglich fehlgeschlagenen Fall blieb unverändert.

### Ergebnisse dieser Fassung

| Plattform | Umfang | Ergebnis |
|---|---|---|
| HA 2026.11.3 | 16 ausgewählte Module mit Sicherheit, Gerätezugriff, Stopp, Dialog und Last | 174/174 bestanden, 162 Warnungen |
| HA 2026.12.2 | Dieselbe Auswahl | 174/174 bestanden, 162 Warnungen |
| HA 2026.11.0 | Zeitgrenze, Ablauf der Anfragen, Gesprächsübernahme und Zulassung | 15/15 bestanden |
| HA 2026.12.0b7 | Dieselbe Auswahl wie bei der Mindestversion | 15/15 bestanden |

Die letzte Spalte beschreibt die tatsächlich gelaufene Auswahl. Bei den Zusatzversionen stammen die übrigen Pakete aus der jeweiligen stabilen Monatsumgebung. Die vollständige Funktionsreihe und der Abdeckungswert aus Stand 30 wurden in diesem Arbeitsblock nicht neu erhoben. Ruff, Typprüfung von `model.py`, Paketprüfung und Chromium mit deutscher, englischer und 390 Pixel breiter Oberfläche bestanden. Die Tests im Bericht überschneiden sich und dürfen nicht addiert werden.

Bei der Gegenprobe mit der alten ZIP scheiterten sechs von neun Prüfungen. Zwei betreffen den exakten Ablaufzeitpunkt, vier die Reihenfolge der Bearbeitung einschließlich der neuen Eingriffsmöglichkeit für Stopp, Kontosperre und Abbruch. Die vier Reihenfolgetests belegen keine bereits erfolgte unberechtigte Schaltung im alten Stand. Auf Stand 31 gelangen alle neun Prüfungen. Beim [direkten Vergleich](../tests/probe_fairness_022.py) kamen in Stand 30 die für HA eingeplanten Rückrufe in keiner der vier Reihen vor der jeweiligen Antwort zum Zug. In Stand 31 gelang das in allen vier Reihen für jede der 64 Anfragen.

Im Sprachtest 022-b blieben 991 von 998 Fällen erfolgreich. Sechs unsichere Farbtemperaturwerte und eine widersprüchliche Timeranfrage sind weiter offen. In 022-a scheiterten fünf von zwölf Prüfgruppen, darunter die bekannte Beanstandung von 25 Abbruchbelegen. Beide Reihen stimmen in ihren Einzelwertungen mit Stand 30 überein.

### Leistung

4 von sechs regulären Zeitläufen bestanden. Der höchste zusätzliche p95 der Automationen betrug 93,628 ms. 2 von 3 Spitzenversuchen bestanden. Die aktiven Phasen umfassten 7.800 Anfragen, 0 Ablehnungen und 7.200 Automationsereignisse. In den zusätzlichen lokalen Profilen lag das höchste p95 bei 34,353 ms. Je HA-Version bestanden 30 von 30 Kapazitätsprüfungen. In den kombinierten Überlastversuchen blieben laufende Aufträge geschützt. Abbruch und Wiederanlauf gelangen, ohne eine abgewiesene Schaltung nachzuholen. Die 50-ms-Grenze bleibt verbindlich. Die gescheiterten Laufzeitmessungen auf 2026.11.3 bleiben Teil der Auswertung.

## Arbeitsstand 32

**Vollständige Prüffassung vor dem Raspberry-Pi-Versuch.** [Docker-Anleitung und Rückweg](PI-DOCKER-v0.2.2-32.md) · [Sprachfälle](SPRACHTEST-v0.2.2-32.md) · [Zeitmessungen](LEISTUNG-v0.2.2-32.md) · [Testkennungen und Belege](PRUEFLAEUFE-v0.2.2-32.json) · [Freigabestand](FREIGABE-v0.2.2-32.md)

### Endgültige Fassung

Gegenüber dem vollständigen Archiv 31 sind in der Integration nur [router.py](../custom_components/friday_local/router.py) und [schedule.py](../custom_components/friday_local/schedule.py) geändert. Der Abbruch nach „Den möchte ich doch nicht, brich den Timer ab“ ist an einen eindeutigen eigenen Timer und den nächsten Gesprächsschritt gebunden. Die sechs Istwertauskünfte wurden bei aktivem, falschem und fehlendem Farbmodus nachgeprüft. Keine allgemeinen Leistungsumbauten. Keine Änderungen vorhandener Tests, Schwellen, Berechtigungen oder Speicherformate.

Das [Ergebnisprotokoll](PRUEFLAEUFE-v0.2.2-32.json) enthält die SHA-256 aller Komponenten-, Test- und Werkzeugdateien sowie die vollständigen Testkennungen. Das Sprachwerkzeug bildet seinen Fingerabdruck relativ zum Integrationsordner. Der Pi-Helfer verwendet die Pfade ab Projektwurzel und erhält deshalb einen eigenen Fingerabdruck. Dieser lautet `834e57cb823d0653f5aa5c831915651b1ac03e5e3b48611dc2a354202a187b17`.

| Prüfung | HA 2026.11.3 | HA 2026.12.2 |
|---|---:|---:|
| Testkennungen aus Stand 30 mit allen Parametern erneut bestanden | 1.841/1.841 | 1.841/1.841 |
| Seit Stand 31 hinzugekommene Ablaufprüfungen | 8/8 | 8/8 |
| Neue Timer- und Kelvinprüfungen | 43/43 | 43/43 |
| Hauptsuite gesamt | 1.892/1.892 | 1.892/1.892 |
| Abdeckung mit Verzweigungen, gefordert mindestens 90 % | 91,67 % | 91,66 % |
| access.py, admin.py, config_flow.py | 100 % | 100 % |
| Drei Tests zur Reaktionszeit ohne Coverage | 3/3 in jedem der drei Läufe | 3/3 in jedem der drei Läufe |
| Separate Kapazitätsprüfungen | 30/30 | 30/30 |
| Bekannte Entwicklungstexte 022-b | 992/998 | 992/998 |
| 022-a historisch und nach gesonderter Belegprüfung | 1.051 und 1.076 von 1.099 | 1.051 und 1.076 von 1.099 |

Die reguläre pytest-Sammlung ergab je HA-Version exakt 1.895 verschiedene Fälle. Die 1.892 Haupttests liefen in 21 Gruppen mit anschließender Zusammenführung der Zweigabdeckung. Die drei Zeitprüfungen liefen getrennt wie im Workflow vorgesehen. Der Abgleich umfasst die JUnit-Kennungen samt Parametern aus Stand 30, die aktuelle vollständige Sammlung und alle aktuellen JUnit-Ergebnisse. Keine fehlenden oder übersprungenen Haupttests. Weitere Prüfungen überschneiden sich mit der Sammlung und werden nicht dazuaddiert.

**Unterbrochene Erstversuche.** Drei parallele Gruppen endeten durch Prozessabbruch mit Status 137. Die genaue Ursache ist nicht zweifelsfrei belegt. Auf HA 2026.11.3 fehlte zunächst g0-0. Die unvollständige Abdeckung betrug 90,94 % und 93,51 % in den drei Pflichtdateien. Auf 2026.12.2 fehlten g1-2 und g2-2. Der Zwischenwert von 90,23 % und 100 % war ebenfalls unvollständig. Alle drei Gruppen wurden mit exakt denselben Testdateien nacheinander wiederholt. Jede bestand 96/96. Die Tabelle verwendet erst den vollständigen Nachweis über jeweils 21 Gruppen. Die [Aufzeichnungen](PRUEFLAEUFE-v0.2.2-32.json) führen Erstversuche und Wiederholungen getrennt.

### Weitere Prüfungen

Ruff, Mypy für das Datenmodell, Paketprüfung, DE/EN-Schlüssel und Platzhalter sowie Chromium einschließlich der 390-Pixel-Ansicht bestanden. Die Zusatzversionen 2026.11.0 und 2026.12.0b7 bestanden je 58 ausgewählte Fälle mit den übrigen Paketen der stabilen Monatsumgebung. Diese Auswahlen sind keine vollständigen Versionsläufe. Die GitHub-Dienste, eine öffentliche HACS-Prüfung und das Hochladen waren nicht Bestandteil dieses lokalen Durchlaufs.

Beim ersten Vorarchiv verhinderte der Abgleich auf beiden Versionen den Start, weil der inzwischen geschriebene Nachprüfungsbericht noch fehlte. Ein vollständiges neues Zwischenarchiv mit identischen Komponenten bestand anschließend den [Installationstest](../tools/check_upgrade.py) auf beiden Versionen. Geprüft wurden Neuinstallation, Update vom festgelegten ZIP 0.2.1, Neustart sowie vollständige Wiederherstellung in getrennten temporären HA-Konfigurationen. Die Shell-Blöcke der Docker-Anleitung wurden auf Syntax geprüft. Testdateien wurden bei simulierter Containersteuerung tatsächlich archiviert, ausgetauscht und wiederhergestellt. Der Starter wurde außerdem mit nachgebildeten Docker-Aufrufen auf Versionsprüfung, Ablehnung der laufenden Wohnungsinstanz und Fehlerweitergabe geprüft. Docker-Build, ARM64 und reale Hardware sind offen.

In den Entwicklungsproben bleibt die ursprüngliche Abnahme getrennt sichtbar. Der [Sprachbericht](SPRACHTEST-v0.2.2-32.md) erklärt die sechs unbestätigten Istwerte, die behobene Timeranfrage, die 25 verifizierten Abbruchbelege und die Gegenproben zu den verbleibenden 23 Abweichungen. Die deutschsprachige Gesamt- und Wissenswertung der älteren Reihe bleibt nach der Belegprüfung unter dem Ziel.

## Freigabestatus

G-CORE bleibt offen. Verbindlich sind noch die isolierten Pi-Messungen, die unabhängigen Praxisaufgaben mit echten Geräten und Modell, der Langzeittest sowie die gemeinsame Auswertung. [Einstieg](PI-DOCKER-v0.2.2-32.md).
