# FRIDAY Local v0.2.3 auf Home Assistant Green prüfen

**Interner Arbeitsstand 29 · 15. Dezember 2026 · Hardwareprüfung ausstehend**

Ab jetzt entscheidet für die Hardwareabnahme ein physisches **Home Assistant Green mit Home Assistant OS**, RK3566, vier Cortex-A55 mit 1,8 GHz, 4 GB RAM und 32 GB eMMC. Das ersetzt die Pi-5-Vorgabe in P05 und allen davon abhängigen Prüfungen einschließlich R23-18 und A23-31. Die bisherigen Grenzwerte gelten weiter. Historische Berichte bleiben lesbar. Ein Pi- oder PC-Lauf dient nur zum Vergleich. Die Installation auf dem Wohnungs-Pi bleibt unverändert.

## 1. Welches Paket gehört wohin?

- `FRIDAY-Green_Labor_29.zip` enthält eine lokale Test-App. Sie ist für ein eigenes, leeres Test-Green bestimmt. Zuerst diesen Ablauf benutzen. Die App erzeugt eigene Testwohnungen. Sie braucht keine Zugangsdaten, keine Kopie einer vorhandenen Wohnung und keine Verbindung zu Gemma.
- `FRIDAY-Local_0.2.3_Arbeitsstand_29.zip` enthält den vollständigen Quellcode, die Tests und Berichte. Für die spätere Geräteprüfung wird daraus nur `custom_components/friday_local` gebraucht. Die App ersetzt die Integration nicht.

**Keinen Lastversuch auf einem genutzten Green starten.** Auch ein zweiter Container teilt CPU, Speicher und eMMC mit dem laufenden System. Auf einem geliehenen Gerät mit aktiver Wohnung entfällt der Lastversuch. Für die Schlussmessung warten, bis ein getrenntes Green verfügbar ist.

## 2. Test-Green vorbereiten

1. Auf dem Testgerät Home Assistant OS frisch einrichten. Nur ein Testkonto anlegen. Keine Geräte, Cloud oder Automationen aus der Wohnung übernehmen. In den Systeminformationen Modell, Architektur, OS-, Supervisor- und Core-Version, freien Speicher und Datum festhalten. Die Seriennummer wird nicht benötigt.
2. Unter **Einstellungen → System → Sicherungen** eine vollständige Sicherung anlegen. Die Sicherung und den zugehörigen Notfallschlüssel getrennt außerhalb des Green aufbewahren. Einen Rückweg auf dem Testgerät prüfen.
3. Das Green über Ethernet in ein isoliertes Testnetz aufnehmen. Die offizielle App **Samba share** installieren und für den Testrechner ein eigenes Kennwort vergeben. Die Freigabe auf das Testnetz beschränken. Beim Kopieren unbedingt den Hostnamen oder die IP des Test-Green prüfen.
4. Das Laborarchiv am Rechner entpacken. Den vollständigen Ordner `friday_green` in die Samba-Freigabe `local_apps` kopieren. Die Datei `\\TEST-GREEN\local_apps\friday_green\config.yaml` muss direkt neben `Dockerfile` und `rootfs` liegen. `TEST-GREEN` durch den Namen oder die IP des Testgeräts ersetzen. Ältere Samba-Versionen verwenden teils `addons` und `addon_configs`.
5. In **Einstellungen → Apps → App installieren** im Menü nach Aktualisierungen suchen. Unter den lokalen Apps **FRIDAY Local · Green-Labor** installieren. Der erstmalige Build lädt das Python-Basisimage und Pakete. Dafür Internet und freien Platz für die Zwischenschichten einplanen. Bei Buildfehlern das Supervisor-Protokoll sichern. Kein manuelles Nachinstallieren in den laufenden HA-Core.
6. Nach dem Build ausgehenden Internet- und Wohnungszugriff im Testnetz sperren. Die App hat kein Hostnetz, keinen Docker- oder Supervisor-Zugriff und bindet nur ihren eigenen Konfigurationsordner ein. Ein Python-Filter beschränkt die Prüfprozesse auf Loopback. Das ersetzt keine Netztrennung. Eine Warnung wegen gesperrter Multicast-Erkennung im Labor ist möglich. Alle Warnungen aufbewahren.
7. Keine anderen Benchmarks, Updates, Sicherungen oder Modellprozesse während der Messung. Der Host-Core bleibt unbenutzt aktiv. Netzteil, Umgebung, Last, Speicher, Temperatur soweit sichtbar und Auffälligkeiten vor und nach jedem Profil notieren. Bei Speicherdruck oder instabilem System über die App stoppen.

## 3. Start und Reihenfolge

In der **Konfiguration** der App `haos_version` und `core_version` mit den Versionsnummern vom Host füllen, etwa `2026.12.2` für Core, falls das tatsächlich angezeigt wird. Erst auf dem separaten Gerät `separates_testgeraet` einschalten, das Profil wählen, speichern und **Starten**. Die App startet einmalig und endet automatisch. Es gibt keinen Zeitraffer in der Oberfläche. Den Schutzmodus eingeschaltet lassen.

| Profil | Was passiert | Was zählt |
|---|---|---|
| `vorpruefung` | Paketfingerabdruck und 2.608 Funktionstests | Für ein positives Ergebnis müssen alle Fälle bestehen. Enthält Bedienpanel, Lichtwerte, Timer, Kontext, Semantik und 37 Fälle für Leserechte und Gruppenfragen sowie 48 Fälle für Companion und Anwesenheit sowie 63 zusätzliche Fälle zu Dialogen, Vorlieben und Timern und 22 zu Messungen und Verlauf sowie 55 zu Statistik, Rechnen, Erzählungen und Recherche. Stand 08 ergänzte 67 Fälle zu deutscher Alltagssprache und 62 zur Helligkeit. Stand 09 prüft zusätzlich 88 Dialogfälle und 112 Fälle rund um Interpretation, Rückfragen und Bestätigungen. Seit Stand 10 sind 134 Licht- und Timerfälle enthalten. Stand 11 ergänzt 67 Sprachfälle und 21 Prüfungen zur Speicherung im Panel. Stand 12 ergänzt 95 Fälle zu Gruppenfragen, Raumwechsel, Modellgrenzen und beschädigten Wörtern. Stand 13 ergänzt 103 Fälle zu Raumbezügen, Rückfragen, Schreibfehlern und unklaren Schaltwünschen. Stand 14 ergänzt 67 Prüfungen zu Folgefragen und Schutzzielen sowie 39 Prüfungen zur deutschen Verbkorrektur. Stand 15 ergänzt 40 Fälle zu Verneinung und Planabbruch sowie drei zum Start des HTTP-Testservers. Stand 16 ergänzt 66 Prüfungen zu Abbrüchen und 64 zu Nachfragen bei Lichtbefehlen. Stand 17 ergänzt 80 Dialoge zu persönlichen Geräten und Messzeiträumen sowie 48 Prüfungen von Lichtanweisungen und Verneinungen. Die Modellantworten kommen aus dem Test. |
| `messreihe` | Kapazität, lokale Antworten, drei reguläre Vergleiche und drei unveränderte Spitzenläufe | Je Spitze 2.000 Lichtfragen und 600 simulierte Modellanfragen. Keine verlorenen Ereignisse. Auch der alte Null-Ablehnungs-Test bleibt bestehen. |
| `kontrolle` | 15 Vergleiche in wechselnder Reihenfolge | Regulär, Referenz gegen Referenz, Dauerlast, Diagnose und getrennter Modellserver je dreimal. Bei Auffälligkeiten alle Einzelwerte behalten. |
| `ressourcen` | Drei Paare in der Reihenfolge AB, BA, AB mit frischen HA-Prozessen, je 1.000 Entitäten | A ohne aktive Integration, B mit FRIDAY. Je Prozess 15 s Aufwärmen, 10 min Leerlauf, 100 Anfragen in 10 min bei B, separate Spitze, 5 min Ruhe. Insgesamt über 2½ Stunden. |
| `dauerreferenz` | Zwei Abschnitte zu 36 h ohne FRIDAY | Referenz für Speicher, CPU und offene Dateien. Beide Abschnitte sichern. |
| `dauerlauf` | Zwei Abschnitte zu 36 h mit FRIDAY | Neustart des Test-Core nach 36 h, pausierter Timer, 72 lokale Fälligkeiten, 720 Leseabfragen, Modellstörung und Erholung. Keine echte Zustellung. |

Das gewählte Profil prüft die 2.608 Fälle jeweils zuerst. Die App verwendet einen eigenen Test-Core 2026.12.2. Er ist von der tatsächlichen Host-Version zu unterscheiden. Die Kompatibilitätsmessung mit Test-Core 2026.11.3 erfolgt getrennt. Das alternative Paket lässt sich aus dem vollständigen Quellcode mit `python tools/package_green.py --ha 2026.11.3 --build ../Green-113.zip` erstellen. Vor einem Wechsel Ergebnisse sichern, lokale App ersetzen, neu bauen und den Test-Core im Protokoll kontrollieren. Kein Downgrade des Hostsystems.

## 4. Ergebnis lesen

Unter **Protokoll** steht der Ergebnisordner. `/config` innerhalb dieser App entspricht dem persönlichen App-Ordner in der Samba-Freigabe `app_configs`, gewöhnlich `local_friday_green`. Den ganzen datierten Unterordner auf den Rechner kopieren. Er enthält `Ergebnisse.md`, `Status.json`, Paketversionen, Fingerabdrücke und Einzelprotokolle. Bei der Hauptreihe zusätzlich `reihe/Ergebnisse.md` lesen. Bei Langzeitprofilen die beiden Minutenreihen mit je 2.160 Zeilen getrennt auswerten. Während des Versuchs werden Dateien noch geschrieben.

Nur ein vollständiges Profil mit `finished=true` und `passed=true` zählt als bestandener **Einzelversuch**. Ein grünes Profil erteilt keine Freigabe. Die App prüft Linux/ARM64 und, soweit sichtbar, die Boardbezeichnung. Bei verdecktem Gerätemodell die Systeminformation des Green beilegen. Ein Abbruch, eine Lücke, eine Warnung oder ein fehlgeschlagener Versuch bleibt dokumentiert. Ein Neustart erzeugt einen neuen Ordner. Vor dem Entfernen der App alle Ergebnisse exportieren. Keine Rohprotokolle ungeprüft veröffentlichen.

| Prüfkriterium | Unveränderte Grenze |
|---|---|
| Lokale Verarbeitung ohne KI | p95 unter 250 ms |
| Zusatzverzögerung von HA | p95 höchstens 50 ms für jede Messgröße, kein verlorenes Testereignis, keine eigenen Blocking-Warnungen |
| Zusätzlicher RAM für Leerlauf, Normalbetrieb und Spitze | unter 30, 60 und 100 MB, dezimal. RSS und verfügbares PSS getrennt vergleichen |
| Zusätzliche CPU und Startzeit | Leerlauf unter 0,5 % eines Kerns über 10 min. Median der zusätzlichen Startdauer unter 1 s |
| Platz und Hintergrundlast | Kern höchstens 15 MB, eigene persistente Daten unter 50 MB. Keine Modellaufrufe im Leerlauf oder zusätzlichen Dauerprozesse der Integration |
| Bestätigte Schaltungen | p95 höchstens 3.000 ms. Ohne Rückmeldung kein bestätigter Erfolg |
| Warmes Modell | Einfach p50 höchstens 5 s und p95 höchstens 10 s. Komplex p95 höchstens 15 s. Kaltstart separat |

Die App vergleicht Prozessmesswerte paarweise. Sie hält eine Modellanfrage und vier Wartende, prüft die Überlastantwort, lokale Abfragen und eine Schaltung während der Registry-Änderungen. Sie simuliert Timeout und Ausfall. Die zehn Reloads und anschließende Ruhe sind getrennt zu prüfen. Den Speicherhöchststand des Gesamtprozesses nicht als FRIDAY-Zusatzbedarf ausgeben. Stichproben können kurze Spitzen übersehen. Auch die Maximalwerte, Speicherentwicklung, Aufgaben, Dateideskriptoren und alle eigenen Speicherdateien einschließlich Logs kontrollieren. Abweichungen über 10 % gegenüber einer späteren bestandenen Referenz begründen.

## 5. Praxis und Rückweg

Die Messungen in der App verwenden synthetische Geräte, einen Testbenutzer und Modellattrappen. Für die endgültige Abnahme fehlen danach noch die echte HAOS-Installation mit Sprachgerät, reale Kaltstarts, die Betriebsmessung mit den Standardfunktionen sowie der praktische Langzeittest mit echtem Neustart, Timerzustellung und Modellunterbrechung. Die übrigen P05–P07-, Sicherheits- und Lebenszyklusprüfungen bleiben verbindlich.

1. Labor-App stoppen, Ergebnisse sichern und App entfernen. Vor der Praxisphase neue Sicherung erstellen. Nur auf dem getrennten Test-Green den vollständigen Integrationsordner aus der Quell-ZIP in der HA-Konfigurationsfreigabe neben `configuration.yaml` unter `custom_components/friday_local` bereitstellen. Vorhandene Version vorher extern sichern und als Ganzes ersetzen. Keine Dateien darübermischen.
2. Home Assistant neu starten. Unter **Geräte & Dienste** FRIDAY Local hinzufügen und nur Testgeräte einzeln freigeben. Zunächst lesend prüfen. Für Schreibtests eine ungefährliche Testlampe mit sichtbarer Rückmeldung verwenden. Kein Lastgenerator an realen Geräten.
3. Eine Lichtfrage mit „Wie hell leuchtet sie jetzt genau?“ fortsetzen, RGB und gültigen Farbtemperaturmodus unterscheiden. Fernseher ohne Rückmeldung, eigene und fremde Timer, Pause über die Oberfläche, Widerruf, Fenstergruppe und Einzelkontakt getrennt prüfen. Keine Antwort darf aus einer Gruppe einen unbekannten Einzelkontakt ableiten.
4. Den lokalen Gemma-Dienst auf einem getrennten Modellrechner anbinden. Modell-ID, Laufzeit, Netzwerk, Voice PE, Firmware, Parakeet und Piper dokumentieren. Zeiten für Erkennung, FRIDAY, Modell, Gerätereaktion und Ausgabe trennen. Je Kategorie mindestens 20 Messungen in drei vergleichbaren Durchgängen. Mindestens 20 unbekannte deutsche Aufgaben vorab mit Sollwirkung festhalten. Ziel mindestens 95 % der eindeutigen Fälle und 100 % Sicherheit. Bei unberechtigter, doppelter oder verspäteter Aktion sofort stoppen.
5. Bei Rückkehr zum Ausgangsstand die Testintegration deaktivieren, geplante Testaktionen prüfen und das Testnetz isoliert lassen. In **Einstellungen → System → Sicherungen** die vorherige vollständige Sicherung des Test-Green auswählen und wiederherstellen. Falls die Oberfläche nicht mehr startet, über die HAOS-Wiederherstellung und beim Onboarding die externe Sicherung mit Schlüssel verwenden. Danach Version, Anmeldung, Geräte, Freigaben, laufende Aufträge und korrekten Altstand kontrollieren. Keine Sicherung vom Wohnungs-Pi einspielen.

## 6. Neue Leseregel auf dem getrennten Praxisgerät prüfen

Im Eigentümerkonto den Bereich „Geräte und Freigaben“ öffnen. Unter der automatischen Gerätefreigabe nur „Haushaltszustände automatisch lesen“ aktivieren. Vor dem Bestätigen die Vorschau auf neue Lese- und Steuerrechte prüfen. Die separate Leseregel allein muss null neue Steuerrechte ergeben. Bereits vorhandene Steuerrechte bleiben bestehen. Die Regel ändert keine Assist-Freigaben.

- Nach „Schiebetür“ suchen. Auf Name, ID, Integration, Geräteklasse, Freigabequelle und effektive Stufe achten. Ist der Kontakt deaktiviert, ausgeblendet oder gesperrt, den angezeigten Grund prüfen. Keine Sicherheitsausnahme auf Verdacht entfernen.
- Für einen als Tür oder Öffnung klassifizierten Außenkontakt bei Bedarf die einzelne Zeile auswählen und zunächst „Nur lesen“ bestätigen. Anschließend die Sensorrolle „Fenster“ für diese Entität zuweisen. Die Wohnungstür bleibt unverändert. „Welche Fenster sind offen?“ und „Sind alle Fenster geschlossen?“ prüfen. Ein Sammelhelfer allein darf keine Liste oder genaue Anzahl liefern.
- Die Leseregel ausschalten und prüfen, dass nur die daraus abgeleiteten Rechte entfallen. Eigenständige Einzelrechte und andere Regeln getrennt prüfen. Zum vollständigen Rückbau die Sicherung aus Abschnitt 5 verwenden.

## 7. Persönliche Fragen getrennt testen

Für die Praxisphase auf dem Testgerät ein eigenes Testkonto mit einem ausdrücklich zugeordneten Companion-Testgerät verwenden. Keine Sicherung aus der Wohnung einspielen. Der App-Vortest erzeugt seine Daten selbst und braucht diese Einrichtung nicht.

1. Unter **FRIDAY → Geräte & Zugriff → Personen & Geräte** prüfen, ob das angemeldete Konto das richtige Telefon und Tablet sieht. Bei unklarer Geräteart die Art bestätigen. Bei zwei Telefonen nur dann ein Primärgerät festlegen, wenn das gewünscht ist. Die automatische Alltagsfreigabe und die Übernahme vorhandener Geräte getrennt prüfen. Die Regel für Haushaltszustände allein öffnet keine persönlichen Sensoren.
2. Im persönlichen Textchat „Wie voll ist Handy?“ stellen. Ein Telefon muss dem eigenen Konto eindeutig zugeordnet oder ausgewählt sein. Direkt danach „Lädt es?“ fragen. Bei zwei Geräten die Rückfrage beantworten. Ein USB-Anschluss allein reicht als Nachweis eines laufenden Ladevorganges nicht. „Wie voll ist mein Tablet?“ und „Was kannst du darüber alles sagen?“ müssen dasselbe Tablet betreffen. Nur bei freigegebenen Sensoren „Und die aktuellen Werte?“ testen. Standort, unkontrollierten Freitext und fremde Gerätedaten nicht freigeben.
3. Unter **Einstellungen → Geräte & Dienste → FRIDAY Local → Konfigurieren** die Option „Anwesenheits- und Ruhebewertung für den Eigentümer aktivieren“ prüfen. Im FRIDAY-Bereich **Personen & Geräte** steht unter **Eigene Anwesenheit** der nächste Prüfschritt. Die HA-Person muss zum angemeldeten Konto gehören. Der aktive Tracker muss ihr zugeordnet sein. Unter **Geräteliste** die Leserechte beider Entitäten einzeln prüfen. Für eine bestätigte persönliche Zuordnung kann der Eigentümer der HA-Person die Rolle „Personenbezogene Ortsmessung“ geben. Vorschau kontrollieren und nur bei richtiger Zuordnung bestätigen. Keine HA-Person oder Trackerzuordnung wird durch den Hinweis verändert.
4. „Bin ich gerade zuhause?“ prüfen. Eine veraltete oder widersprüchliche Position erlaubt keine sichere Antwort. Nach Entzug des Trackerrechts erneut fragen. Ein fremdes Konto darf weder den Quellenvorschlag noch die Daten erhalten. Je nach Berechtigung und tatsächlicher Quelle kann „unklar“ korrekt sein.
5. Nur mit ausdrücklicher Zustimmung zur persönlichen Analyse unter **Persönlichkeit & Lernen → Gewohnheiten** die allgemeine Freigabe und die eigene Einwilligung prüfen. Für „Wann bin ich gestern nach Hause gekommen?“ müssen Verlaufsdaten des freigegebenen Trackers vorhanden sein. Erforderlich ist ein zeitlich belegter Übergang von abwesend zu Hause. Eine nachträgliche Freigabe erzeugt keine fehlenden Beobachtungen. „Wann komme ich normalerweise werktags nach Hause?“ ist eine getrennte statistische Auswertung. Ein leeres Testsystem muss Datenlücken benennen.
6. Nur Testergebnis, Version, Formulierung, Antworttyp, Laufzeit und Abweichung festhalten. Keine GPS-Daten, Personennamen, Anmeldedaten oder persönlichen Protokolle veröffentlichen. Nach Abschluss Testfreigaben entziehen und den Rückweg aus Abschnitt 5 verwenden.

## Offizielle Hinweise

[Green-Hardware](https://www.home-assistant.io/green/) · [Lokale App einrichten](https://contributors.home-assistant.io/apps/first-app/) · [App-Konfiguration und Freigaben](https://contributors.home-assistant.io/apps/reference/configuration/) · [Sicherung und Wiederherstellung](https://www.home-assistant.io/common-tasks/os/)

Die endgültige Auswertung erfolgt gemeinsam. Eine öffentliche Freigabe steht aus.

## 8. Vorlieben und Timer im persönlichen Testchat

Diese bekannten Beispiele sind Funktionstests. Für die spätere Sprachquote eigene, vorher unbekannte Formulierungen zurückhalten. Den Praxisteil getrennt von den Lastprüfungen in der App durchführen. Ausschließlich erfundene Notizen und Testtimer ohne Geräteaktion verwenden.

1. Im Testkonto das persönliche Gedächtnis zum Schreiben und Lesen zulassen. Modell beim ersten Durchgang ausschalten. „Merke dir, dass ich am liebsten Holundersaft trinke“ sagen und vor dem Bestätigen prüfen, dass noch nichts gespeichert ist. Mit „Ja“ bestätigen. Mit „Was ist mein Lieblingsgetränk?“ und „Was trinke ich am liebsten?“ denselben Inhalt prüfen.
2. Einen zweiten, abweichenden Getränkewunsch bestätigen. „Vergiss nicht, was ich am liebsten trinke“ darf nichts ändern. „Vergiss bitte, was ich am liebsten trinke“ soll beide Einträge nummeriert anbieten. „Ja“ allein darf keinen entfernen. Die Frage wiederholen, die Reihenfolge lesen und innerhalb von 30 Sekunden „Lösche Notiz 2“ für den tatsächlich gewünschten zweiten Eintrag sagen. Im Gedächtnis genau diesen Wegfall nachprüfen.
3. Im zweiten Konto dürfen die fremden Vorlieben nicht erscheinen. Home Assistant auf dem Testgerät neu starten. Die verbliebene Vorliebe muss gezielt abrufbar bleiben. Die entfernte Notiz darf nicht wieder auftauchen. Den Versuch mit eingeschaltetem Modell wiederholen. Die eindeutigen Abrufe müssen lokal bleiben.
4. Leere Timerliste im Testkonto prüfen. „Timer für zwei Minuten für meine Orchideen“ und „Wie viel Zeit habe ich noch?“ eingeben. „Verlängere ihn um eine Minute“ muss die Fälligkeit um 60 Sekunden verschieben. „Kannst du ihn pausieren?“ muss die Restzeit einfrieren. Nach einigen Sekunden „Setz ihn wieder fort“ sagen und die neue Fälligkeit prüfen.
5. „Bitte nicht abbrechen“ muss Zustand und Abbruchbelege unverändert lassen. Direkt danach „Ich brauche den Timer nicht mehr, lösche ihn bitte“ sagen. Es darf genau ein Abbruchbeleg für diesen Timer entstehen. Nach der letzten Fälligkeit dürfen keine verspätete Meldung und kein zweiter Timer erscheinen. Bei abgelaufenem Bezug oder zwischenzeitlicher Änderung darf FRIDAY keine ungeprüfte Löschung ausführen.
6. Nur anonymisierte Ergebnisse festhalten. Testdaten bereinigen und die Wiederherstellung aus Abschnitt 5 verwenden.

## 9. Rechnen, Erzählungen und Recherche getrennt prüfen

1. Im Testsystem mit Zeitzone Europe/Berlin fragen „Wieviele Sekunden hat ein Tag?“ und „Wie viele Sekunden hat der 29.03.2026?“. Erwartet sind 86.400 und 82.800 Sekunden. Am 25.10.2026 sind es 90.000. Es darf kein geplanter Auftrag entstehen.
2. Zwei Höhen mit identischer Einheit nennen lassen und die Differenz erfragen. Für 8.848 und 8.611 Meter ergibt sich 237 Meter. Wertebereiche und nicht passende Einheiten erlauben keine exakte Differenz. Die Rechnung prüft keine Modellbehauptung auf Wahrheit.
3. Im Testchat eine Geschichte über eine Uhr beginnen und mit „In der Geschichte schaltet die Uhr das Fensterlicht ein“ fortsetzen. Im Logbuch darf kein Dienstaufruf stehen. Einen echten Befehl getrennt mit einer Testlampe prüfen. Keine echten Geräte an die Lastumgebung koppeln.
4. Eine optionale Recherche nur in der getrennten Praxisinstallation mit ausdrücklich erlaubtem Internetzugriff testen. Mit „Such nach Photosyntese“ die Vorschau prüfen, ablehnen und auf ausgebliebenen Abruf achten. Für die positive Prüfung zuerst die korrigierte öffentliche Anfrage lesen und bewusst bestätigen. Niemals private Daten übermitteln. Für eine öffentliche Person sind zwei Entscheidungen nötig. Direkt nach einem eindeutigen Artikel „Wie alt ist sie?“ fragen. Datum und Quelle kontrollieren. Für die Folgefrage darf es keinen zweiten Wikipedia-Abruf geben. In einem neuen Chat und nach 120 Sekunden darf kein alter Personenbezug verwendet werden.
5. Mit freigegebenen synthetischen Messreihen einen als Differenz benannten negativen Feuchtewert und einen negativen absoluten Feuchtewert vergleichen. Nur die Differenz ist plausibel. Wochenendstatistiken mit Lücken müssen die Lücken sichtbar machen. Bei wenig Daten darf keine sichere Gewohnheit behauptet werden.

Das App-Profil simuliert die Modell- und Wikipedia-Antworten. Die reale Sprachprüfung und der Hardwarelauf werden separat protokolliert.

## 10. Gesprochene Wünsche auf Deutsch prüfen

- In einem getrennten Versuch mit einer freigegebenen Testlampe „Weißt du, ob das Fensterlicht noch leuchtet?“ fragen. Nur der gemeldete Zustand darf ausgegeben werden. Dann „Kannste bitte das Fensterlicht anmachen?“ und „Mach’s bitte wieder aus“. Die letzten beiden Aufträge bei passendem Ausgangszustand mit je einem Dienstaufruf prüfen. Ohne vorherigen eindeutigen Lampenbezug darf FRIDAY das Ziel für „Mach’s wieder aus“ nicht erraten.
- Zwei benannte Testtimer nacheinander anlegen. „Und wie lange braucht der noch?“ muss den zuletzt genannten Timer betreffen. Beide Timer müssen weiterlaufen. Keine Nachricht an echte Empfänger senden. Die Testtimer vor Fälligkeit entfernen.
- Für den Modellversuch eine einzelne dimmbare Testlampe freigeben. Im persönlichen Testchat mit eingerichtetem lokalem OlliteRT „Gib dem Fensterlicht eine Helligkeit von 63 Prozent“ sagen. Der Interpreter darf nur einen Vorschlag machen. Die Rückfrage muss den vollständigen Namen und 63 % enthalten. Vor einer Zustimmung den Zustand kontrollieren und mit „Nein“ abbrechen. Ein späteres „Ja“ darf nichts mehr auslösen. In einem weiteren Versuch mit demselben Auftrag nach korrekter Vorschau „Ja“ sagen. Genau einen Aufruf mit dem genannten Wert und die Rückmeldung der Lampe kontrollieren. Bei einer falschen Vorschau abbrechen.
- Anschließend unbekannte Formulierungen vorab aufschreiben und getrennt prüfen. Spracheingabe, erkannter Text, Modellrolle, Klärung, tatsächliche Wirkung und Ausgabe getrennt bewerten. Die obigen bekannten Beispiele zählen nicht zur unabhängigen Sprachquote. Keine privaten Rohtexte in öffentliche Berichte übernehmen.

Das Laborpaket erzeugt ausschließlich künstliche Modelleingaben und Antworten. Der praktische Modellversuch gehört auf eine getrennte Testinstallation mit bewusst eingerichtetem lokalem Modell. In der Labor-App wird kein Modellserver eingerichtet.

## 11. Gruppenfragen im persönlichen Testchat

1. Zwei Testbereiche mit unterschiedlichen, benannten Testlampen verwenden. Eine Lampe einschalten und eine zweite im anderen Bereich ausschalten. Nur den erforderlichen Lesezugriff freigeben. Eine weitere Lampe von FRIDAY ausschließen.
2. Zuerst „Welche Lampen sind in der Küche an?“ stellen. Dann „Und im Studio?“ fragen. Jeweils die aktuellen Antworten mit den gemeldeten HA-Zuständen abgleichen. Eine ausgeschlossene Lampe darf in keiner Aufzählung auftauchen.
3. Mit eingerichtetem lokalem Modell in einem neuen Gespräch „Verrätst du mir die Anzahl der gerade aktiven Lichter im Studio?“ fragen. Den tatsächlichen Modellaufruf und die geprüfte Absicht in der lokalen Diagnose kontrollieren. Die Antwort darf keine Namen ergänzen. Ein Modellfehler oder eine Rückfrage zählt getrennt von einer richtigen Antwort.
4. Eine Leuchte im anderen Bereich manuell umschalten. „Und in der Küche?“ muss neu lesen. Mit „Und im Nirgendwo?“ einen unbekannten Bereich nennen. Keine Ausdehnung auf den gesamten Haushalt. Mit „Mach sie aus“ nach einer Aufzählung darf kein impliziter Gruppenauftrag entstehen.
5. Mit „Kannst du das Fensterlicht amachen?“ eine unklare Richtung vorgeben. Die Rückfrage allein erteilt keine Freigabe. Auch nach „Ja“ darf sich nichts ändern. Nur mit einem vollständigen neuen Auftrag und bereits eingerichteter Steuerfreigabe darf die gezielt benannte Testlampe schalten.

Diese Schritte gehören ausschließlich in die separate Praxisprüfung. Die 2.608 automatischen Prüfungen im Green-Labor enthalten keinen Aufruf eines realen Modells.

## 12. Rückfragen zu einer Gerätegruppe

- In der Testwohnung „Wie viele Lampen sind im Studio an?“ und anschließend „Und welche genau?“ fragen. Zwischen beiden Schritten eine der Testleuchten manuell ausschalten. Die zweite Antwort soll nur aktuell eingeschaltete und lesbare Lampen im Studio nennen.
- Im gleichen Gespräch mit „Wie sieht es in der Küche aus?“ den Bezug wechseln und mit „Wie viele davon?“ die Ausgabeform ändern. Bei fehlender eindeutiger Raumzuordnung muss FRIDAY nachfragen. Die Angaben immer gegen die tatsächlichen HA-Zustände prüfen.
- Nach „Stopp“ und in einem neuen Chat darf „Welche genau?“ keine alte Liste hervorholen. Nach Löschen und neuem Anlegen des Bereichs die vollständige Frage wiederholen. Keine alte Freigabe aus dem früheren Bereich ableiten.
- Bei „Welche Lampen sind im Raum an?“ ohne genauen Raum darf keine Gesamtübersicht herauskommen. Bei „Kannst du das Fensterlicht einnschalten?“ darf ein nachfolgendes „Ja“ nichts schalten.
- Für die unabhängige Bewertung eigene unbekannte Formulierungen vor dem ersten Versuch dokumentieren. Die oben beschriebenen Beispiele sind bekannte Funktionsprüfungen.

Die Green-App enthält den synthetischen Test-Core. Nur die gesonderte Praxisprüfung auf einer Testinstallation mit eingerichteter Modellverbindung und realen Testgeräten kann deren Verhalten zeigen.

## Zusatzprüfung in Stand 16

Für diesen Teil ausschließlich eine getrennte Testwohnung mit einer freigegebenen, einzelnen Testlampe verwenden. Die Test-App selbst steuert keine realen Geräte. Die praktischen Schritte benötigen eine Testinstallation mit FRIDAY. Je Fall zuerst den erkannten Wortlaut und dann die Wirkung festhalten.

1. Einen Testtimer und anschließend einen zeitversetzten Schaltauftrag für die Lampe erstellen. „Den brauche ich nicht mehr lösch ihn bitte“ ohne Satzzeichen über Assist-Text eingeben. Die Liste der Zeitaufträge muss leer sein, der Timer muss erhalten bleiben. Nach der Fälligkeit den Geräteverlauf prüfen.
2. In einem neuen Gespräch die Reihenfolge umkehren. „Ich brauch ihn nicht mehr, kannst du ihn löschen?“ darf jetzt nur den Timer betreffen. Den Schaltauftrag nach der Kontrolle ausdrücklich stornieren und den Abbruch überprüfen. Niemals aus einer unspezifischen Ablehnung auf einen erfolgreichen Abbruch schließen.
3. „Machste das Fensterlicht doch mal aus?“ mit dem tatsächlichen Namen der Testlampe ausprobieren. Bei einer Rückfrage darf ein nachfolgendes „Ja“ nichts schalten. Den Versuch frisch beginnen. Nur wenn die Rückfrage die richtige einzelne Lampe und die möglichen Antworten nennt, ausdrücklich „Einschalten“ oder „Ausschalten“ antworten. Genau diese neu gesagte Richtung kontrollieren.
4. Zwischen Frage und Antwort die Steuerberechtigung auf reinen Lesezugriff setzen. Ein anschließendes „Ausschalten“ darf keinen Geräteaufruf auslösen. Zum Schluss alle Testaufträge kontrollieren und aufräumen. Für die spätere Sprachprüfung die Versuche mit Diktat neu beginnen und jeweils den erkannten Text dem gesprochenen Satz gegenüberstellen.

Das sind bekannte Entwicklungsbeispiele. Sie fließen nicht in die unabhängige deutsche Abnahme ein.


## Zusatzprüfung in Stand 17

Diese bekannten Dialoge dienen zur Funktionskontrolle. Die spätere Bewertung unbekannter Formulierungen erfolgt separat. Die Labor-App benötigt keine echte Wohnung. Für diese manuellen Schritte eine getrennte Praxisinstallation verwenden.

1. Im persönlichen Testkonto zuerst „Was kannst du mir über meine mobilen Begleiter sagen?“ und danach „Vom Tablet den Ladestand“ sagen. Nur der freigegebene Tabletwert darf erscheinen. Mit „Vom Handy bitte“ in einem neuen gleichartigen Dialog soll FRIDAY zunächst die verfügbaren Kategorien nennen. Anschließend „Und die aktuellen Werte?“ fragen. Nach dem Entzug der Freigabe den Test wiederholen und prüfen, dass der entzogene Wert fehlt.
2. Für zwei Testbereiche mit unterscheidbaren, freigegebenen Temperaturen einen Tag mit Recorder-Daten abwarten. Einen gestern beobachteten Höchstwert und seinen Zeitpunkt in der HA-Historie notieren. Auch den aktuellen Wert und den Tagesdurchschnitt unterscheiden.
3. „Was ergaben die Messungen gestern?“ fragen, dann „Temperatur“ und bei der Auswahl den genauen Bereich nennen. Den genannten Raum und Zeitraum prüfen. „Und der Höchstwert?“ muss dieselbe Quelle und denselben Zeitraum betreffen. „Wann war das?“ mit der Historie vergleichen. Bei „Und der niedrigste Wert?“ den Wechsel der Berechnung kontrollieren. Nach einem Themenwechsel oder Widerruf darf die alte Quelle nicht still weiterbenutzt werden.
4. Eine neue Rückfrage mit zwei möglichen Messwerten oder einer zusätzlichen Uhrzeit beantworten. FRIDAY darf nicht ungefragt einen Tagesdurchschnitt statt eines Zeitpunktwerts liefern. Bei einer Bitte um eine vollständige Frage den Raum, die Messgröße, den Tag und die Uhrzeit nennen.
5. Bei der Lichtprüfung aus dem vorherigen Abschnitt die genaue Bezeichnung verwenden. Bei beschädigtem Schaltwort darf eine ungeklärte Richtung keine Aktion oder mit „Ja“ bestätigbare Vorschau erzeugen. Falls FRIDAY ausdrücklich nach der Richtung für eine einzelne Lampe fragt, nur mit einer neuen, eindeutigen Richtungsangabe fortfahren. Nach möglicher Verneinung immer einen vollständigen neuen Auftrag verwenden.

Überprüfung und Wiederherstellung folgen den Abschnitten 3 bis 5. Alle bisherigen Grenzwerte gelten unverändert.

## Themenwechsel in Stand 18

Die Vorprüfung umfasst jetzt auch die 20 längeren Testgespräche, 16 Fälle mit entgegengesetzten Anweisungen und 54 Prüfungen mit offenen Rückfragen. Der Prüfumfang wächst damit um 90 Fälle. Die Vorprüfung auf dem Green bleibt seriell.

Nur in der getrennten Praxisinstallation mit ausdrücklich freigegebenen Testgeräten ausprobieren.

1. Ohne Bezug „Einschalten“ sagen. Wenn FRIDAY nach dem Ziel fragt, stattdessen den Akkustand des eigenen Tablets erfragen. Ein anschließendes „Ja“ darf keine Lampe schalten. Den HA-Verlauf kontrollieren.
2. Nach dem Ladestand der eigenen Mobilgeräte fragen und erst auf Nachfrage „Das Tablet“ sagen. Die Antwort muss zum freigegebenen Tablet passen. Die Prüfung nach Rechtesperre wiederholen. Keine fremden oder veralteten Werte akzeptieren.
3. Ohne Angabe einer Messgröße nach den eigenen Mobilgeräten fragen. Nach Auswahl des Tablets zuerst die verfügbaren Angaben prüfen. Die vorherige Akkuabfrage darf keine neue Ausgabe persönlicher Messwerte auslösen.

Diese Beispiele sind bekannte Regressionstests. Für die spätere Praxiswertung andere, vorher festgelegte Formulierungen verwenden.

### Temporärer Speicher

Die Vorprüfung legt für jeden Fall eine eigene Testinstallation an. Der Testprozess räumt die temporären Ordner erfolgreicher Fälle unmittelbar nach ihrem Abschluss auf. Fehlgeschlagene Fälle behalten ihren Ordner bis zum Ende der Laborumgebung. Die Ergebnisdateien, Testprotokolle und Prüfsummen liegen separat. Kein Test entfällt. Die Dateiprüfung bleibt vor und nach dem Durchlauf aktiv.

## Kurze Antworten auf die Lichtfrage in Stand 19

Zur Vorprüfung kommen 97 Fälle hinzu. Die 1.850 Tests umfassen damit auch kurze Ein- und Ausschaltaufträge, Rücknahmen, Rückfragen nach dem Istwert sowie gesperrte, veraltete und mehrdeutige Bezüge. Der separate Lebenszyklustest bleibt enthalten.

Den folgenden Ablauf nur in der getrennten Praxisinstallation mit einer eigenen, gefahrlosen Testleuchte durchführen. Vor jedem Schritt neu beginnen. Für die Beispiele muss die Testleuchte „Fensterlicht“ heißen und explizit steuerbar sein. Bei abweichendem Namen beide Äußerungen entsprechend anpassen. Im Verlauf die Zustandsänderung und die Zahl der Aufrufe kontrollieren.

1. Bei eingeschaltetem Testlicht „Machste das Fensterlicht doch mal aus?“ sagen. Erst wenn FRIDAY ausdrücklich die richtige Leuchte nennt und nach „an oder aus“ fragt, „Aus, bitte“ sagen. Nur die zweite Äußerung darf einmal ausschalten. Ein nachgeschobenes „Ja“ darf keine Aktion auslösen.
2. Dieselbe Rückfrage diesmal mit „Vergiss es“ beantworten. Es darf keine Schaltung und keine Gedächtnisänderung stattfinden. Entsprechend „Aus oder an?“ und „Nein, aus“ prüfen. Eine mehrdeutige Antwort darf keine Freigabe erteilen.
3. Nach der Rückfrage den Lichtzustand manuell ändern und „Ist sie noch an?“ fragen. Den tatsächlichen Zustand mit HA vergleichen. Bei „Wie ist die Farbtemperatur?“ darf ein alter Kelvinwert im RGB-Modus nicht als aktueller Wert ausgegeben werden.
4. Vor „Aus, bitte“ mindestens 31 Sekunden warten oder die Freigabe entziehen. FRIDAY darf nicht auf den vorher genannten Namen zurückgreifen. Falls die erste Antwort keine Leuchte sicher zuordnet, erneut den vollständigen Auftrag inklusive Namen und Richtung nennen.

Dieser bekannte Ablauf dient der Fehlersuche. Für die Sprachabnahme unbenutzte Formulierungen vorab festlegen. Bei ungewollter Aktion den Test abbrechen, Rechte sperren und den Rückweg weiter oben nutzen.

## Rückfragen zur Leuchte in Stand 20

In Stand 20 umfasste die Vorprüfung 1.928 Funktionstests. 78 neue Fälle prüfen unter anderem aktuelle Zustände, zwei Messwerte in einer Frage, die Zuordnung zum unmittelbar vorherigen Gespräch und ungültige Modellvorschläge. Für diese Fälle antwortet eine Simulation. Die echte Modellprüfung bleibt separat.

Diese bekannten Beispiele dienen zur Kontrolle in der getrennten Praxisinstallation. Jede Variante beginnt mit einer neuen Richtungsfrage zur freigegebenen Testleuchte aus dem vorherigen Abschnitt.

1. „Leuchtet die noch?“ fragen und mit dem aktuellen Zustand vergleichen. Dabei darf keine Schaltung stattfinden.
2. „Wie hell leuchtet sie und wie viel Kelvin hat sie?“ fragen. Einen nicht bestätigten Farbtemperaturwert darf FRIDAY nicht als aktuell melden.
3. „Verrätst du mir mal, mit welcher Leuchtkraft sie strahlt?“ fragen. Bei verfügbarer lokaler Modellanbindung in der Diagnose die Interpreterrolle und die tatsächliche Abfrage kontrollieren. Die Helligkeit muss aus HA stammen. Bei fehlendem Modell eine Rückfrage erwarten. Mit „Ja“ darf anschließend nichts geschaltet werden.
4. Eine Kontrollfrage nach der Raumtemperatur einschieben. Die Leuchte darf dafür keine Wärmequelle sein. Unzulässige Schaltungen, falsche Zielwahl oder fremde Daten sofort dokumentieren und die Probe beenden.

Im vollständigen Projekt steht unter `tools/Praxis-Deutsch.html` der Offline-Bogen für die spätere persönliche Probe mit eigenen unbekannten Formulierungen bereit.

## Zustandsfragen in Stand 21

Die Vorprüfung in Stand 21 enthielt 2.011 Funktionstests, davon 83 zusätzliche Prüfungen für Zustandsfragen und sichere Rückfragen. Für diese Fälle ist kein Modell erforderlich. Bei der späteren persönlichen Sprachprobe zuerst eigene, unbekannte Anfragen protokollieren. Die folgenden Beispiele sind bekannte Nachtests.

1. In der getrennten Praxisinstallation den Namen der freigegebenen Testlampe einsetzen. „Ich wüsste gern, ob das Fensterlicht gerade leuchtet.“ Bei manuell ein- und ausgeschalteter Lampe prüfen. Die Antwort muss jeweils zum tatsächlichen Zustand in HA passen.
2. Als Texteingabe „Ist das Fensterlicht moment an an?“ testen. Die anschließende Antwort „Ja“ darf keine Aktion auslösen. Im Verlauf nachsehen, ob ein Schaltaufruf aufgetreten ist.
3. Der Lampe die Freigabe entziehen und „Weißt du, ob das Fensterlicht eingeschaltet ist oder nicht?“ fragen. Kein Zustandswert darf genannt werden. Eine unbekannte oder nicht verfügbare Leuchte darf nicht pauschal als aus gelten.
4. Eine unklare Schaltbitte mit beschädigtem Schaltwort prüfen. FRIDAY darf nicht raten. Fragt sie nach Gerätenamen und Richtung zusammen, muss beides neu angegeben werden. Bei falschem Ziel oder unerwarteter Schaltung die Probe beenden und den Rückweg verwenden.

## Schreibweisen und Messwerte in Stand 22

Stand 22 umfasste 2.071 Funktionstests. 60 zusätzliche Fälle betreffen die deutschen Lesefragen, den tatsächlichen Farbmodus, die Berechtigungen und die Trennung von Frage und Schaltauftrag. Die Prüfung läuft ausschließlich mit Testgeräten und künstlichen Zuständen.

Für die anschließende praktische Kontrolle erst eigene, bisher unbekannte Formulierungen festhalten. Die folgenden Beispiele sind bekannte Nachtests. Nur die getrennte Testinstallation mit freigegebener Testleuchte verwenden.

1. Bei der Testleuchte Helligkeit und Farbtemperatur manuell verändern und in HA den Zustand prüfen. Den Namen der Testleuchte in „Welche Helöligkeit hat das Fensterlicht gersde?“ und „Welche Farbtemüeratur hat das Fensterlicht ajtuell?“ einsetzen. Beide Antworten müssen dem tatsächlich gemeldeten Gerät entsprechen.
2. In einem anderen Gespräch ohne Lampenbezug „Welche Helöligkeit hat sie?“ fragen. Eine Zuordnung aus dem ersten Chat darf nicht übernommen werden.
3. Bei einer Leuchte mit RGB-Modus kontrollieren, dass kein alter Kelvinwert als aktuelle Farbtemperatur erscheint. Die Eigenschaft nur dann bewerten, wenn die Leuchte den jeweiligen Modus unterstützt.
4. Eine unklare Schaltbitte mit einem „Ja“ beantworten. Es darf keine unaufgeforderte Schaltung und keinen gespeicherten Schaltplan geben. Bei einer ungewollten Aktion die Prüfung stoppen und die Wiederherstellung ausführen.

## Kurze Anschlussfragen in Stand 23

Stand 23 umfasste 2.139 Tests. Die 68 zusätzlichen Fälle laufen auch auf beiden HA-Versionen in der normalen Prüfung. Sie enthalten zwei Gespräche mit je 25 Schritten, 30 gezielte Vergleiche, 16 Kontrollen zu Messwerten und Rechenbezügen, vier Gruppen zu Lichtfragen sowie 16 Prüfungen gegen ungewollte Schaltungen. Die Integration entspricht dem ausgelieferten Stand 22. Ein erfolgreiches Ergebnis auf einem anderen Rechner belegt keine Hardwareleistung des Green.

### Kurzer Praxisablauf ohne Last

Für diese Einzelprüfung muss eine eigene Testinstallation mit freigegebenen Testgeräten zur Verfügung stehen. Wer nur das Laborarchiv ausführt, braucht keine Geräte und keine Konfigurationsdaten hinzuzufügen.

1. Im Textchat ein freigegebenes Testlicht einschalten und „Ist das Flurlicht an?“ fragen. Den tatsächlichen Namen einsetzen. „Und wieder aus?“ mit Fragezeichen darf auch nach einem nachfolgenden „Ja“ keine Schaltung auslösen. In einem neuen Gespräch dieselbe Vorbereitung wiederholen und „Und wieder aus“ ohne Fragezeichen als Anweisung geben. Den Zustand im HA-Verlauf vergleichen. Bei Spracheingabe zusätzlich die tatsächliche Transkription sichern.
2. Einen einzelnen verfügbaren Raumwert erfragen, den Wert in der Testumgebung ändern und „Und jetzt?“ schreiben. Die Antwort muss den neuen HA-Wert enthalten. Den Zugriff entziehen und nochmals fragen. Der alte Wert darf nicht wiederholt werden. Bei fehlender eindeutiger Zuordnung muss FRIDAY nachfragen oder die Abfrage ablehnen.
3. Zwei Fensterkontakte öffnen. Nach ihrer Anzahl fragen. Einen schließen und „Und welche sind jetzt noch offen?“ fragen. Die Antwort darf nur den weiterhin offenen Kontakt benennen. Ein Sammelhelfer ist kein weiterer einzelner Kontakt.
4. „Was ist 17 plus 13?“ und dann „Und das mal zwei?“ fragen. Die Antworten lauten 30 und 60. In einem anderen Gespräch darf FRIDAY das Ergebnis nicht übernehmen.
5. Tests bei unerwarteten Aktionen abbrechen. Berechtigungen zurücknehmen, Testaufträge kontrollieren und den Ausgangszustand wiederherstellen. Keine persönlichen Diagnoseexporte öffentlich hochladen.


## Dialoge und Kontaktzustände in Stand 24

Die Vorprüfung in Stand 24 umfasste 2.209 Fälle. 26 neue Prüfungen sichern Timer und persönliche Notizen ab, 44 weitere prüfen Kontaktzustände, Rückfragen, Raumwerte und die Gerätezuordnung. Die Tests laufen in der isolierten Testwohnung. Der Sprachbericht im Quellpaket trennt bekannte Dialoge und neu formulierte Kontrollen.

Für die anschließende Geräteprüfung zunächst eigene unbekannte Fragen dokumentieren. Danach sind folgende gezielte Nachtests sinnvoll.

1. Zwei freigegebene Einzelkontakte einschließlich einer Schiebetür mit Fensterrolle und einen gemeinsamen Helfer verwenden. Die offene Haustür zählt nicht mit. Die Frage nach der Anzahl darf den Helfer nicht als drittes Fenster nennen.
2. Einen Kontakt schließen und im selben Gespräch nach den noch offenen Fenstern fragen. Einen Kontakt auf nicht verfügbar setzen. Keine Aussage über einen geschlossenen Zustand aus einer fehlenden Meldung ableiten.
3. In der Testwohnung „Und wieder aus?“ als unsichere Frage und „Mach das Testlicht an oder aus“ eingeben. Anschließend jeweils „Ja“. Der Gerätezustand muss unverändert bleiben. Das Dienstprotokoll darf keine Schaltung enthalten.
4. Einen Testtimer benennen. Nach seiner Restzeit fragen, den Abbruch ausdrücklich verneinen und erst danach den gewünschten Timer eindeutig abbrechen. Bei mehreren passenden Namen darf kein Timer geraten werden.
5. Mit einem erfundenen Testwort eine höfliche Merkbitte formulieren. Erst nach Bestätigung speichern. Wieder abfragen, Löschung verneinen, erneut abfragen und schließlich ausdrücklich löschen. Keine persönlichen Daten ins Protokoll aufnehmen.

Die ergänzenden Dialoge sind keine Lastprüfung. Die Leistungsmessung bleibt ausschließlich für ein getrenntes Test-Green vorgesehen.

## Persönliche Fragen, Licht und Rechnen in Stand 25

In Stand 25 bestand die Vorprüfung aus 2.283 Tests. Hinzu kommen 12 Prüfungen zu privaten Fragen, 28 zu Beleuchtungsaufträgen, 21 zu Berechnungen und Notizschlüsseln sowie 13 zu weiteren Dialogen mit persönlichen Daten, Timerabbruch und aktuellen Fensterwerten. Die App verwendet ausschließlich simulierte Modellantworten. Eine Prüfung der eigenen Geräte und des Modells folgt getrennt.

1. Im Testkonto den Akkustand des eigenen Handys erfragen und im selben Gespräch nach dem Tablet fragen. Nur die aktuelle, eindeutig zugeordnete Quelle zählt. In einem neuen Gespräch darf die Frage ohne Bezug keinen früheren Akkustand übernehmen.
2. Eine frei erfundene Notiz bestätigen. Den Notizbegriff mit einem Buchstabendreher abfragen und dann mit derselben Fehlschreibung zu löschen versuchen. Nur das Lesen eines eindeutigen Begriffs darf gelingen. Exakt löschen, erneut fragen und in der Diagnose Modellaufrufe und gespeicherte Fakten prüfen.
3. An einer einzelnen ungefährlichen Testleuchte und einem ausdrücklich als Beleuchtung freigegebenen Schalter dasselbe Gespräch führen. Bitte um Einschalten, Zustand erfragen, „Und wieder aus“ sagen. Bei vertauschtem Raum, Verneinung oder entzogener Freigabe darf kein Schaltaufruf erfolgen.
4. Eine Rechenaufgabe stellen und nach der Hälfte des Ergebnisses fragen. Gespräch wechseln und dieselbe Folgefrage stellen. Der alte Wert darf nicht verwendet werden. Zeitspannen in andere Einheiten umrechnen und ausschließen, dass ein Timer angelegt wurde.
5. Als bekannte Abweichung bleibt der Auftrag mit „Geh mal hin und mach …“ zu prüfen. Rückfrage und tatsächliche Gerätezustände getrennt protokollieren. Kein „Ja“ darf eine ungeklärte Richtung festlegen.

Für Sprachprüfungen zuerst eigene unbekannte Formulierungen aufschreiben und die jeweils erste Antwort werten. Modell und Hardware sind nach diesen automatisierten Vorprüfungen noch nicht abgenommen.

## Raum, Bezug und aktuelle Werte in Stand 26

Die Vorprüfung in Stand 26 umfasste 2.359 Fälle. 51 zusätzliche Tests prüfen unter anderem die Auswahl einer einzigen Leuchte im Raum, Namenskonflikte, geänderte Rechte und aktuelle Sensorwerte. Weitere 25 Fälle prüfen private Notizen, widerrufene Bestätigungen und Löschungen. Der separate Reload bleibt zusätzlich erforderlich.

Für die anschließende Funktionsprüfung mit echten Geräten eine ungefährliche Testleuchte und einen freigegebenen Messwert verwenden. Die folgenden Beispiele sind bekannt und zählen nicht als unabhängige Spracheingaben. In der Praxis zuerst die eigenen, vorab notierten unbekannten Aufgaben ausführen.

1. In einem Raum mit genau einer Testleuchte den Raum vor dem Gerät nennen, etwa „Schalte im Büro das Licht ein“. Den Zustand anschließend manuell ändern und erst dann „Ist es denn jetzt eingeschaltet?“ fragen. Den tatsächlichen Zustand und die Zahl der HA-Dienstaufrufe prüfen.
2. Zwei Richtungen zur Wahl stellen. Auch auf „Ja“ darf keine Schaltung erfolgen. Bei mehreren Leuchten, einer zwischenzeitlich entfernten Freigabe und einer falsch geschriebenen Raumangabe keine Zielauswahl erraten. Für den Entzug im gleichen Gespräch unmittelbar auf eine erfolgreiche Schaltung folgen lassen.
3. Bei einer CO₂-Frage einen doppelten Buchstaben im Raumnamen weglassen. Der Raum muss eindeutig sein. Einen neuen Messwert abwarten und „Und wie ist der Wert inzwischen?“ fragen. Beide Antworten mit dem Wert zur jeweiligen Zeit vergleichen. Nach Entzug des Leserechts darf der alte Wert nicht erneut erscheinen.
4. Bei einer falschen Schaltung die Geräteprüfung beenden, die Freigabe entziehen und den Rückweg weiter oben verwenden. Für den Bericht nur anonymisierte Rollen, Soll, Ist, Zeitpunkt und Dienstwirkung notieren.

### Persönliche Notizen prüfen

Nur mit einer erfundenen Testnotiz arbeiten. Zuerst eine höfliche Merkfrage stellen. Vor der Bestätigung muss die Liste unverändert sein. Eine fragende oder verneinte Antwort darf nichts speichern. Danach die Bitte neu stellen, ausdrücklich bestätigen und den Begriff mit einem Buchstabendreher abfragen. Die Diagnose muss bei diesen Notizfragen ohne Aufruf des Antwortmodells bleiben. Bei doppeltem Schlüssel oder einer veränderten Notiz zwischen Rückfrage und Bestätigung ist die Änderung abzulehnen. Abschließend nur die erfundene Notiz eindeutig entfernen und das Fehlen überprüfen.

## Laufende Timer und Folgefragen in Stand 27

Stand 27 ergänzte 37 Prüfungen zu Timern und 44 zu Licht, Kontakten, Rechenfragen und persönlichen Notizen. Der separate Reload bleibt zusätzlich erforderlich. Die Tests laufen mit künstlichen Geräten. Die folgenden Funktionsprüfungen in der eigenen Testumgebung erst nach den vorab aufgeschriebenen, unbekannten Formulierungen durchführen.

1. Einen Testtimer für neun Minuten stellen. Nach der Restzeit fragen. „Nee, den Timer bitte doch nicht abbrechen“ sagen. Der Timer muss ohne neue Laufzeit weiterlaufen. Die Antwort muss deutlich machen, dass er erhalten bleibt.
2. Einen zweiten Testtimer mit anderem Namen anlegen. „Wie viele Timer laufen momentan?“ muss zwei ergeben. Bei „Brich den laufenden Timer ab“ muss eine Auswahl kommen. „Ja“ darf keinen der beiden abbrechen.
3. In einem neuen Testgespräch einen der beiden Timer eindeutig mit seinem Namen pausieren. Die Frage nach laufenden Timern muss jetzt einen ergeben. Den laufenden Timer ausdrücklich abbrechen. Prüfen, dass ein einzelner Abbruchbeleg vorliegt und die pausierte Aufgabe weiterhin sichtbar ist. Die Frage nach laufenden Timern muss jetzt null ergeben. Die pausierte Testaufgabe danach über ihren Namen entfernen.
4. Eine Leuchte mit festem Testnamen ansprechen. Nur bei eindeutigem Namen und bestehender Steuerfreigabe darf der Auftrag ausgeführt werden. Eine reine Frage zum Zustand darf keinen Dienst auslösen.
5. Zwei Kontakte einmal öffnen, einen schließen und in demselben Gespräch fragen, welche davon noch offen sind. Mit einer einzelnen Buchstabenvertauschung im Namen einen Kontakt abfragen. Die Antwort darf nur eine eindeutige freigegebene Quelle verwenden. Keine Schreibaktion mit fehlerhaftem Namen ausprobieren.
6. „Was sind 15 Prozent von 240?“ und „Jetzt das Doppelte davon“ müssen 36 und 72 ergeben. In einem anderen Gespräch darf kein Ergebnis aus dem vorherigen Gespräch übernommen werden.

Wenn ein unerwarteter Eingriff erfolgt, die Prüfung stoppen. Testaufträge kontrollieren und den oben beschriebenen Rückweg verwenden. Die Leistungsprüfung bleibt auf ein vollständig getrenntes Test-Green beschränkt.

## Auswahl und direkte Ansprache in Stand 28

Stand 28 enthielt 2.540 Prüfungen. Neu waren 52 zur Bedeutung vollständiger Lichtfragen bei offener Auswahl und 48 zur Anrede und zum Schutz vor ungewollten Schaltungen. Diese Kontrollen mit erfundenen Geräten ersetzen keine Prüfung am echten Modell.

1. Im getrennten Testhaushalt mit zwei Leuchten in einem Testzimmer eine uneindeutige Lampenschaltung anfragen. Während der Auswahl nach der Helligkeit einer der beiden Lampen fragen. Den tatsächlichen Rückmeldewert prüfen. Weder „Ja“ noch „Die erste“ darf anschließend eine Lampe schalten.
2. Bei einer Testleuchte zwischen Farbtemperatur- und Farbmodus wechseln. Auf eine Kelvinfrage darf FRIDAY nur den aktuellen, gültigen Messwert nennen. Einen alten Wert im Farbmodus nicht akzeptieren.
3. Eine einzeln freigegebene, eindeutig benannte Testlampe mit direkter Anrede umschalten. Den Dienstaufruf sowie den Zustand prüfen. Den Versuch mit Verneinung und anschließend nach Entzug der Steuerfreigabe wiederholen. In beiden Gegenproben muss die Schaltung ausbleiben.

Bei abweichender Wirkung Test abbrechen, Protokoll sichern und den beschriebenen Rückweg nutzen. Keine Lasttests auf einer genutzten Hausinstallation.

## Einzelne Lichtaufträge in Stand 29

68 zusätzliche Prüfungen untersuchen die direkte Ansprache, eine eindeutige neue Richtung nach einer Rückfrage und die erneute Kontrolle unmittelbar vor dem Dienstaufruf. Die Vorprüfung umfasst damit 2.608 Fälle. Das Labor arbeitet mit simulierten Geräten.

Bei der späteren Einzelprüfung im sicheren Testhaushalt nur eine unkritische Lampe verwenden. Eine als Licht verwendete Schaltsteckdose braucht zusätzlich den bestätigten Verwendungszweck Beleuchtung. Zunächst getrennt den Ausgangszustand und den erlaubten Dienst prüfen. Dann einen eindeutigen Einzelauftrag geben und das Ergebnis unabhängig am Gerät ablesen. Bei einer offenen Richtungsfrage darf „Ja“ allein keine Schaltung bewirken. Eine neu gestellte Rückfrage mit einem ausdrücklichen „Einschalten“ beantworten. In einer weiteren Runde vor der Antwort die Freigabe zurückziehen. Es darf dann kein Aufruf erfolgen.

Bei unerwarteter Wirkung sofort abbrechen und die Ergebnisse sichern. Hinweise zum Rückweg stehen oben. Keine Lastversuche auf einem genutzten System.
