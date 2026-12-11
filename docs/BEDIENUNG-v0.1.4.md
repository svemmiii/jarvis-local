# FRIDAY im Alltag

## Nach dem Update

Zum ersten Test im persönlichen Assist-Textchat „Wie heiße ich?“ und „Wie viele Sensoren kennst du?“ fragen. Die Antwort bezieht sich auf das angemeldete HA-Konto und seine aktuell lesbaren Quellen. Das verbundene Zuhause oder ein Gerätename ist kein Nachweis dafür, wer in ein Mikrofon spricht. Gemeinsame Sprachgeräte werden weiterhin separat eingerichtet.

| Bereich der Seitenleiste | Wofür du ihn brauchst |
| --- | --- |
| Übersicht | Eigenes Konto, Zahl eigener Aufträge und Fakten. Administratoren sehen zusätzlich Gerätezahlen, Rechte und Modellstatus. |
| Geräte & Funktionen | Geräte nach Bereich finden, einzelne Entitäten und deren Fähigkeiten öffnen. Bei Bedarf Quellen korrigieren, sperren oder eine Gruppenfreigabe prüfen. Eine große Detailtabelle lässt sich separat scrollen. |
| Persönlichkeit & Gedächtnis | Eigene Einträge prüfen, bearbeiten oder vergessen. Abruf und neue Speicherung getrennt schalten. Der native Optionsdialog enthält weitere Profileinstellungen. |
| Sprachmodell | Wirksames Modell und Zeitmodus ansehen. Der Link führt zum HA-Integrationseintrag und dort zu **Konfigurieren → Lokales Sprachmodell**. Eine leere Modellkonfiguration lässt die lokale Steuerung weiterarbeiten. |
| Rechte & Sicherheit | Empfohlene Alltagsfunktionen, erweiterten Lesebereich und Ausnahmen prüfen. Für Änderungen Vorschau öffnen, Zahlen und betroffene Regeln lesen und bestätigen. |
| Timer & geplante Aktionen | Eigene aktive und pausierte Timer, Erinnerungen, anstehende Geräteschaltungen und Belege ansehen. Timer pausieren oder fortsetzen, einen wartenden Auftrag gezielt abbrechen. |
| Diagnose & Erweitert | Begrenzten Diagnosepuffer bei Bedarf einschalten und als JSON herunterladen. Ausgewiesen werden Verarbeitungsweg, Phase und Laufzeit. Kein Export persönlicher Notizen oder vollständiger Chattexte. |

Der persönliche Zugang zeigt Übersicht, Gedächtnis und eigene Aufträge. Die übrigen Bereiche verwalten Administratoren. Die in HA freigegebenen Assist-Entitäten werden gelesen. FRIDAY verändert die HA-Exposition nicht. Beim Upgrade bleiben bisher unklare Entitäten auch nach der Bestätigung der neuen Regel geschützt. Eine gewünschte bisher unzugeordnete Entität einmal überprüfen und bewusst einzeln freigeben. Ein Kontosperrvermerk oder eine explizite Gerätesperre hat Vorrang.

## Welche Gerätefunktionen FRIDAY bedient

| Gerät und Nachweis | Beispiele | Grenze |
| --- | --- | --- |
| Leuchte mit passenden HA-Farbmodi | „Stell das Leselicht auf 30 Prozent“, „Mach das Leselicht etwas heller“, „Stell das Leselicht auf 3000 Kelvin“ | Relativ in Schritten von 10 Prozentpunkten. Dafür muss ein aktueller eingeschalteter Zustand bekannt sein. Kelvin, Farben und Effekte brauchen passende HA-Metadaten. |
| Einfacher Schalter | Als Beleuchtung bestätigten Schalter ein- und ausschalten | Ein Schalter mit ungeklärter Last erhält keine automatische Steuerfreigabe. Ein/Aus-Schalter können weder dimmen noch Farben einstellen. |
| Bestätigter Komfortlüfter | Prozentwert, vorhandener Modus oder Oszillation | Nur bei passender Funktion, gültigem Parameter und erlaubtem Zweck. Stufen und angebotene Modi hängen vom Gerät ab. |
| Medienplayer mit erkannter Geräteklasse | Lautstärke, Stumm, Wiedergabe, Pause, Titelwechsel oder eine angebotene Quelle | Die Integration muss die Funktion melden. Quellen stammen aus der aktuellen Liste. Lautstärkeschritte brauchen ein unterstütztes Kommando oder eine bekannte Lautstärke. |
| Zugehörige Fernbedienung | Lauter/leiser bei eindeutig gebundenem zulässigem Medienziel oder bekanntem Android-TV-Remote | Keine beliebigen Tastencodes. Eine gesendete Taste ohne Zustandsnachweis gilt als unbestätigt. |
| Thermostat, Rollo, Staubsauger, Zahl- und Auswahlhelfer | Gemeldete Modi, Grenzen oder Merkmale in der Geräteansicht prüfen | Hieraus entsteht keine pauschale Steuerberechtigung. Diese Version führt keine Tür-, Tor- oder Heizungssteuerung über einen frei formulierten Modellauftrag aus. |

Durch einen Modellvorschlag werden keine HA-Dienste freigeschaltet. Eine fehlende Fähigkeit oder ein mehrdeutiges Gerät führt zu einer Ablehnung oder konkreten Rückfrage. Nicht jede freie Formulierung oder Kombination mehrerer Parameter wird verstanden.

## Dauer, Zeitpunkt und Timer

„Schalte das Flurlicht **für fünf Sekunden** ein“ plant das Ausschalten und schaltet die Lampe ein. Die Dauer zählt ab dem von HA bestätigten Einschalten. War die Leuchte bereits an, gilt der ausdrückliche Auftrag ebenfalls. „Schalte das Flurlicht **in fünf Sekunden** ein“ plant einmalig das spätere Einschalten. „Schalte das Flurlicht **um 17:38** an“ nutzt die in HA eingestellte Zeitzone. Eine unklare, vergangene oder bei der Zeitumstellung doppelte lokale Uhrzeit darf keine sofortige Schaltung auslösen.

„Ist noch etwas geplant?“ listet die eigenen Aufträge. „Mach fünf Minuten länger“ verlängert einen eindeutig bezogenen Dauerauftrag. „Brich das ab“ beendet die geplante Aktion und lässt den aktuellen Gerätezustand unverändert. Es gibt höchstens einen aktiven Auftrag je Gerät. Für eine Ersetzung den bisherigen Auftrag gezielt abbrechen und dann den neuen erteilen. Zeitgrenzen sind 1 Sekunde bis 24 Stunden für eine Dauer und höchstens 7 Tage für einen einmaligen Termin. Es gibt 8 offene Aufträge pro Konto und 32 insgesamt.

Während eines Auftrags beobachtet FRIDAY HA-Dienst- und Zustandsereignisse. Eine erkennbare externe Bedienung, ein Rechteentzug oder eine neue Geräteidentität entwertet den alten Auftrag. Bereits beanspruchte Aufträge werden nach einem Absturz nicht erneut ausgeführt. Eine ohne HA-Ereignis vorgenommene Bedienung mit identischem Endzustand kann unerkannt bleiben. Ein ausgeschaltetes HA kann eine Lampe nicht zuverlässig zu einer garantierten Sekunde abschalten.

Ein Timer ist separat. „Timer für fünf Minuten“, „Wie lange läuft er noch?“, „Pausiere ihn“ und „Lass den Timer weiterlaufen“ beziehen sich auf die eigene Timer-ID. Ein kurzer Themenwechsel ist möglich. Bei mehreren Treffern fragt FRIDAY nach. Ohne sicheres privates Zustellziel ist im Alltagsmodus ein ausdrücklich als lokal gekennzeichneter Timer möglich. Eine Erinnerung braucht einen erlaubten Zustellweg. Ein Beleg über die Übergabe an HA bestätigt nicht den Empfang am Handy oder eine hörbare Ansage.

## Bestätigte Fakten

„Nenn mich Alex“, „Merke dir, dass ich kurze Antworten bevorzuge“ oder „Merke dir, dass ich mit Leselicht die Stehlampe meine“ erzeugen zunächst eine Rückfrage. Erst ein ausdrückliches Ja im selben persönlichen Dialog speichert den Eintrag. Der Alias bleibt an die erlaubte, konkret registrierte Entität gebunden. „Was hast du dir über mich gemerkt?“ ruft eigene Fakten ab. „Vergiss, dass ich kurze Antworten bevorzuge“ hebt die Präferenz auf. Unter **Persönlichkeit & Gedächtnis** lassen sich auch bei deaktiviertem Abruf die eigenen gespeicherten Angaben verwalten.

Es gelten maximal 200 Einträge je Konto, 1.000 insgesamt und 500 Zeichen je freier Notiz. Die bestätigten Fakten einschließlich ihrer Metadaten sind auf 1 MiB begrenzt. Für das gesamte private Journal mit Optionen, Aufträgen und Belegen gilt zusätzlich eine Obergrenze von 2 MiB. Es entsteht keine Kopie eines vollständigen Gesprächs. Notizen werden nicht an das Modell geschickt oder als Programm ausgeführt. Für Passwörter und andere Geheimnisse ist diese Funktion ungeeignet. Administrativ bestätigte Rollen, Aliase und Bereiche bleiben an der bisherigen Freigabe gespeichert. Im Gedächtnisbereich können Administratoren diese bestehenden Quellenkorrekturen aufklappen und die Entitätsdetails öffnen. Persönliche Aliase sind separat und verleihen kein Recht auf die zugrunde liegende Entität.

## Rückblicke auf aufgezeichnete Zustände

„Wie hoch war der CO₂-Wert heute maximal?“, „Wie warm war es gestern im Wohnzimmer im Durchschnitt?“ und „Wie lange war das Flurlicht heute an?“ verwenden den lokalen HA-Recorder. „Und vorgestern?“ fragt dieselbe Quelle erneut ab. „War es heute wärmer als gestern?“ vergleicht gleich lange Abschnitte. Ergebnis, Zeitfenster, Einheit und Anteil der rekonstruierbaren Zeit gehören zusammen. Bei einer niedrigen Abdeckung sind nur Aussagen über die belegten Zeiträume möglich.

FRIDAY löst für eine Anfrage eine eindeutige berechtigte Quelle auf. Das normale Rückblickfenster beträgt 7 Tage und ist bis 30 Tage einstellbar. Es gilt immer die tatsächlich verfügbare Recorder-Historie. Gelesen werden höchstens 10.000 Zeilen über alle Teilfenster, einschließlich des relevanten Anfangszustands. Es laufen höchstens zwei DB-Arbeiten pro Integration gleichzeitig. Nach fünf Sekunden endet das Warten des Agenten. Eine schon laufende DB-Arbeit behält ihren Platz bis zum tatsächlichen Ende.

Das Mittel ist zeitgewichtet. Unbekannte Zustände und Zeit vor der Anlage einer Quelle zählen nicht als gemessene Zeit. Liegt bei einem Mittel oder Vergleich für ein Fenster weniger als die Hälfte der Zeit vor, gibt FRIDAY nur die unzureichende Abdeckung an. Ein durchgehend aufgezeichneter HA-Zustand kann einen nicht protokollierten Geräteausfall nicht sichtbar machen. Es gibt keinen Rückschluss auf die Ursache eines Schaltvorgangs und keine eigene Langzeitmessdatenbank.

## Übergang zu v0.2.0

| Schritt | Anknüpfungspunkt |
| --- | --- |
| v0.1.4 | Aktuelle Funktionen aus HA-Metadaten prüfen, Datenquellen für das aktuelle Konto auflösen, begrenzte Dialogbezüge halten, einmalige Fälligkeiten speichern. Bestätigte eigene Fakten und Recorder-Aggregate sind bereits verwendbar. |
| v0.2.0 | Auf diesen Quellen, Kontorechten und löschbaren Fakten aufbauen. Weitere Verlaufsmuster und Internetrecherche mit Einzelzustimmung und Quellen sind geplant. |
| v0.3.0 | Mehrbenutzer- und Raumlogik ausbauen. Bestätigte Vorschläge, eng begrenzte Autonomie, prüfbare deaktivierte Automationsentwürfe und Discord bleiben künftige Aufgaben. |
| v0.4.0 bis v0.7.0 | Weitere Kommunikationskanäle, Telefonie und Sprechererkennung setzen gesonderte Schnittstellen- und Sicherheitsprüfungen voraus. |

[Technischer Aufbau](ARCHITEKTUR.md) · [Testbericht mit offenen Punkten](TESTBERICHT-v0.1.4.md) · [Modellstatus und Tablet-Standby](MODELLSTART.md)
