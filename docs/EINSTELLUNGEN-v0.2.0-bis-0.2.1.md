# Einstellungsinventar von 0.2.0

Erfasst vor dem Umbau. Die Felder in den HA-Dialogen sind nach ihrem technischen Schlüssel aufgeführt. Die letzte Spalte bezeichnet den Einstieg über das neue Panel. Bei HA-Optionen führt der Link zur Integration. Die Daten bleiben im selben Speicher.

## Erforderliche Zustimmung nach dem Update

Unter **KI & Sprache** kann ein Administrator den lokalen OlliteRT-Server für manuelle Wartung bestätigen. Tageszeit, exklusive Nutzung, erzwungenes Neuladen im Standby und vollständiger Stopp sind neu. Gespeichert wird die Wartungsfreigabe getrennt je Eintrag. Der Bereich **Sprachgeräte und Modellstart** behält die bisherigen Skripte und Wartezeiten. Auch für ein dort hinterlegtes Stoppskript ist jetzt eine neu erteilte Freigabe mit bestätigtem Wiederanlauf nötig. Die [Bedienung](BEDIENUNG-v0.2.1.md) erklärt die Auswirkung jeder Wartungsoption und die Übernahme enger Analysefreigaben.

## Einrichtung und HA-Optionen

| Dialog | Schlüssel | Wirkung in 0.2.0 | Zugriff und Speicher | Bereich in 0.2.1 |
|---|---|---|---|---|
| config / user | `name` | Anzeigename | Admin · Eintrag | Übersicht |
| config / user | `language` | Antwortsprache (auto = Assist-Sprache) | Admin · Eintrag | Übersicht |
| config / user | `use_model` | Lokales Sprachmodell einrichten | Admin · Dialogaktion | Übersicht |
| config / user | `everyday` | Empfohlene Alltagsfunktionen für persönliche HA-Konten aktivieren | Admin · Eintrag | Übersicht |
| config / provider | `local_url` | Lokale Basis-URL mit privater IP-Adresse | Admin · Eintrag | KI & Sprache |
| config / provider | `local_token` | Optionaler API-Schlüssel | Admin · Eintrag | KI & Sprache |
| config / provider | `manual_model` | Server bietet keine Modellliste. Modell-ID manuell eingeben. | Admin · Dialogaktion | KI & Sprache |
| config / model | `local_model` | Modell-ID | Admin · Eintrag | KI & Sprache |
| config / model | `test_local` | Eine kurze Testfrage an das gewählte lokale Modell senden | Admin · Dialogaktion | KI & Sprache |
| config / reconfigure | `name` | Anzeigename | Admin · Eintrag | Übersicht |
| config / reauth_confirm | `local_token` | Optionaler API-Schlüssel | Admin · Optionen | KI & Sprache |
| options / general | `language` | Antwortsprache (auto = Assist-Sprache) | Admin · Optionen | Persönlichkeit & Lernen |
| options / general | `formal` | Förmliche Anrede verwenden | Admin · Optionen | Persönlichkeit & Lernen |
| options / general | `honorific` | Anrede im Eigentümerprofil (leer = aus) | Admin · Optionen | Persönlichkeit & Lernen |
| options / general | `humor` | Humor | Admin · Optionen | Persönlichkeit & Lernen |
| options / general | `length` | Antwortumfang | Admin · Optionen | Persönlichkeit & Lernen |
| options / general | `formality` | Förmlichkeit | Admin · Optionen | Persönlichkeit & Lernen |
| options / general | `initiative` | Gesprächsinitiative | Admin · Optionen | Persönlichkeit & Lernen |
| options / general | `context_ttl` | Gültigkeit von Folgeanweisungen in Sekunden | Admin · Optionen | System & Diagnose |
| options / general | `profile_name` | Name des Eigentümers (optional) | Admin · Optionen | Persönlichkeit & Lernen |
| options / general | `preview` | Stil mit Beispieldaten vor dem Speichern anhören bzw. lesen | Admin · Dialogaktion | Persönlichkeit & Lernen |
| options / general | `diagnostic_trace` | Letzte 32 Anfragen ohne Inhalte im lokalen Diagnosepuffer erfassen | Admin · Optionen | System & Diagnose |
| options / general | `resource_guard` | Systemreserven vor optionalen Modellaufrufen prüfen (RAM, CPU und Platz am Konfigurationsspeicher) | Admin · Optionen | System & Diagnose |
| options / general | `confirmation_seconds` | Schaltbestätigung in Sekunden (1–10) | Admin · Optionen | System & Diagnose |
| options / general | `trace_count` | Diagnoseeinträge (16–128) | Admin · Optionen | System & Diagnose |
| options / general | `history_days` | Maximaler Rückblick in Tagen (1–30) | Admin · Optionen | System & Diagnose |
| options / profiles | `satellite` | Gemeinsames Sprachgerät | Admin · Optionen | Geräte & Zugriff |
| options / profiles | `guest_user` | Eingeschränktes HA-Benutzerkonto für den Satelliten | Admin · Optionen | Geräte & Zugriff |
| options / profiles | `private_notify` | Privates Handy für fällige Timer und Erinnerungen | Admin · Optionen | Geräte & Zugriff |
| options / profiles | `jobs` | Eigentümer darf Timer und Erinnerungen verwalten | Admin · Optionen | Geräte & Zugriff |
| options / profiles | `todo_write` | Eigentümer darf Einträge zur zugeordneten Aufgabenliste hinzufügen | Admin · Optionen | Geräte & Zugriff |
| options / profiles | `presence_enabled` | Anwesenheits- und Ruhebewertung für den Eigentümer aktivieren | Admin · Optionen | Geräte & Zugriff |
| options / profiles | `quiet_start` | Ruhefenster ab (HH:MM, leer = aus) | Admin · Optionen | Geräte & Zugriff |
| options / profiles | `quiet_end` | Ruhefenster bis (HH:MM) | Admin · Optionen | Geräte & Zugriff |
| options / profiles | `shared_timers` | Gemeinsame Timer auf dem zugeordneten Sprachgerät erlauben (privates Handy als Ausweichziel) | Admin · Optionen | Geräte & Zugriff |
| options / profiles | `voice_delivery` | Ansagen auf gebundenen Sprachgeräten zulassen. Persönliche Erinnerungen erfordern bestätigte Anwesenheit. Für gemeinsame Timer kann ein frischer Geräte- oder Anwesenheitshinweis genügen. | Admin · Optionen | Geräte & Zugriff |
| options / profiles | `private_voice` | Persönliche Erinnerungstexte auf dem zugeordneten Sprachgerät laut zulassen | Admin · Optionen | Geräte & Zugriff |
| options / profiles | `quiet_player` | Lautsprecher desselben Sprachgeräts für leise Timerclips | Admin · Optionen | Geräte & Zugriff |
| options / profiles | `quiet_timer_level` | Vor Ort geprüfter leiser Timerclip (0 = aus; Signalamplitude in % der Referenz, kein garantierter Raumpegel) | Admin · Optionen | Geräte & Zugriff |
| options / profiles | `profile_readers` | Weitere persönliche HA-Konten mit Leserechten | Admin · Optionen | Geräte & Zugriff |
| options / profiles | `profile_controllers` | Davon auch für manuelle Steuerung zulassen | Admin · Optionen | Geräte & Zugriff |
| options / profiles | `edit_profile` | Persönliches Konto bearbeiten oder hinzufügen | Admin · Dialogaktion | Geräte & Zugriff |
| options / profiles | `owner_timer` | Davon Timer erlauben | Admin · Optionen | Geräte & Zugriff |
| options / profiles | `owner_reminder` | Davon Erinnerungen erlauben | Admin · Optionen | Geräte & Zugriff |
| options / profiles | `owner_phones` | Akkusensoren eigener Handys (Eigentümer) | Admin · Optionen | Geräte & Zugriff |
| options / profiles | `owner_tablets` | Akkusensoren eigener Tablets (Eigentümer) | Admin · Optionen | Geräte & Zugriff |
| options / model | `local_url` | Lokale Basis-URL mit privater IP-Adresse | Admin · Optionen | KI & Sprache |
| options / model | `local_model` | Modell-ID | Admin · Optionen | KI & Sprache |
| options / model | `local_token` | Optionaler API-Schlüssel | Admin · Optionen | KI & Sprache |
| options / model | `cold` | Manuell das Kaltstartbudget erlauben | Admin · Optionen | KI & Sprache |
| options / model | `test` | Modellliste beim Speichern prüfen | Admin · Dialogaktion | KI & Sprache |
| options / model | `cold_timeout` | Gesamtfrist mit Kaltstart in Sekunden (15–180) | Admin · Optionen | KI & Sprache |
| options / model | `cold_idle_minutes` | Inaktivitätsfrist für bedarfsbezogene Prüfung in Minuten | Admin · Optionen | KI & Sprache |
| options / model | `complex_model` | Lokales Modell für ausdrücklich komplexe Fragen (leer = Standardmodell) | Admin · Optionen | KI & Sprache |
| options / model | `local_context_limit` | Verfügbares Kontextfenster des lokalen Modells in Token | Admin · Optionen | KI & Sprache |
| options / model | `warm_timeout` | Normale lokale Gesamtfrist in Sekunden (15–120) | Admin · Optionen | KI & Sprache |
| options / model | `clear_token` | Gespeicherten Schlüssel löschen | Admin · Dialogaktion | KI & Sprache |
| options / model | `auto_model` | Automatisch den Ladezustand prüfen (empfohlen) | Admin · Optionen | KI & Sprache |
| options / paid | `paid_model` | OpenAI-Modell-ID (leer = aus) | Admin · Optionen | KI & Sprache |
| options / paid | `paid_token` | OpenAI-API-Schlüssel | Admin · Optionen | KI & Sprache |
| options / paid | `paid_input_price` | Obergrenze USD pro Million Eingabetoken | Admin · Optionen | KI & Sprache |
| options / paid | `paid_output_price` | Obergrenze USD pro Million Ausgabetoken | Admin · Optionen | KI & Sprache |
| options / paid | `paid_budget` | Budget in USD pro bestätigter Frage | Admin · Optionen | KI & Sprache |
| options / paid | `clear_token` | Gespeicherten Schlüssel löschen | Admin · Dialogaktion | KI & Sprache |
| options / general_preview | `apply` | Einstellungen speichern (abgewählt = weiter bearbeiten) | Admin · Dialogaktion | Persönlichkeit & Lernen |
| options / devices | `extra_satellites` | Weitere gemeinsame Assist-Satelliten | Admin · Optionen | KI & Sprache |
| options / devices | `extra_players` | Zugehörige Lautsprecher für leise Timer | Admin · Optionen | KI & Sprache |
| options / devices | `voice_followup` | Natürliche Folgegespräche auf gebundenen Geräten mit geprüftem Hörfenster zulassen | Admin · Optionen | KI & Sprache |
| options / devices | `followup_seconds` | Anschlussfrist ab Agentenantwort (5–20 s). Das Mikrofonfenster stellt das Gerät ein. | Admin · Optionen | KI & Sprache |
| options / devices | `room_timers` | Neue gemeinsame Raumtimer auf allen hier gebundenen Geräten verwalten | Admin · Optionen | KI & Sprache |
| options / devices | `handoff` | Eindeutigen Gesprächsbezug des Eigentümers auf seinem nächsten persönlichen Gerät fortsetzen | Admin · Optionen | KI & Sprache |
| options / devices | `reply_gain` | Leiser Pegel der Piper-Ausgabe in Prozent (1–20) | Admin · Optionen | KI & Sprache |
| options / devices | `source_tts` | Lokale Wyoming-TTS-Entität für die eigene Assist-Ausgabe | Admin · Optionen | KI & Sprache |
| options / devices | `wake_devices` | Gebundene Sprachgeräte, die das Startskript auf Modellanfrage auslösen dürfen | Admin · Optionen | KI & Sprache |
| options / devices | `start_script` | Festes HA-Skript zum Starten des lokalen Modellservers | Admin · Optionen | KI & Sprache |
| options / devices | `stop_script` | Skript zum Beenden des lokalen KI-Servers | Admin · Optionen | KI & Sprache |
| options / devices | `stop_idle_minutes` | Server nach Inaktivität stoppen (Minuten, 0 = aus) | Admin · Optionen | KI & Sprache |
| options / weather | `zone` | HA-Zone, deren Zuordnung bearbeitet wird | Admin · Optionen | Geräte & Zugriff |
| options / weather | `source_weather` | Wetterquelle dieser Zone (leer löscht die Zuordnung) | Admin · Optionen | Geräte & Zugriff |
| options / weather | `gps_tracker` | Eigener Standorttracker mit FRIDAY-Leserecht und GPS-Rolle | Admin · Optionen | Geräte & Zugriff |
| options / account | `enabled` | Profil aktiv | Admin · Optionen | Geräte & Zugriff |
| options / account | `profile_name` | Anzeigename | Admin · Optionen | Geräte & Zugriff |
| options / account | `formal` | Sie statt Du | Admin · Optionen | Geräte & Zugriff |
| options / account | `honorific` | Anrede | Admin · Optionen | Geräte & Zugriff |
| options / account | `read` | Lesen | Admin · Optionen | Geräte & Zugriff |
| options / account | `control` | Manuell steuern | Admin · Optionen | Geräte & Zugriff |
| options / account | `timer` | Timer | Admin · Optionen | Geräte & Zugriff |
| options / account | `reminder` | Erinnerungen | Admin · Optionen | Geräte & Zugriff |
| options / account | `private_notify` | Privates Handy | Admin · Optionen | Geräte & Zugriff |
| options / account | `phones` | Akkusensoren eigener Handys | Admin · Optionen | Geräte & Zugriff |
| options / account | `tablets` | Akkusensoren eigener Tablets | Admin · Optionen | Geräte & Zugriff |

## Seitenleiste

| Alter Reiter | Einstellungen und Wirkung | Zugriff | Speicher | Neuer Bereich |
|---|---|---|---|---|
| Übersicht | Status, Fähigkeitszahlen und offene Aufgaben | Eigenes Konto, Summen für Admin | Laufzeit | Übersicht |
| Geräte | Suche, Filter, Sortierung, Auswahl und Vorschau | Admin | Laufzeit | Geräte & Zugriff |
| Geräte | Lesen, Steuern, nur lesen, vererben, blockieren, entziehen, Sprachgerät lesen oder steuern lassen und sperren | Admin | Rechte je Registry-Identität | Geräte & Zugriff |
| Geräte | Gerätefunktion, Alias, Raum, Messrolle und Frischefrist | Admin | Rechte und Korrekturen | Geräte & Zugriff |
| Personen | Typ, Primärgerät und Zustellziel | Eigenes Konto | Persönliche Einstellungen | Geräte & Zugriff |
| Beziehungen | Gruppe, Mitglieder, Versorgung, separate Erlaubnis, Wartezeit und Löschen | Admin | Persönlicher Speicher des Eigentümers und Optionen | Geräte & Zugriff |
| Gedächtnis | Lesen, Schreiben, Einträge anzeigen und löschen | Eigenes Konto | Persönliche Einstellungen und Fakten | Persönlichkeit & Lernen |
| Gewohnheiten | Ankunft, Beleuchtung und Laufzeit begrenzen | Admin | Optionen | Persönlichkeit & Lernen |
| Gewohnheiten | Einwilligung, Ausnahmetage, Ergebnisse anzeigen und löschen | Eigenes Konto | Persönliche Einstellungen | Persönlichkeit & Lernen |
| KI | Modellstatus und Verbindung | Admin | Optionen und Laufzeit | KI & Sprache |
| Rechte | Alltagsregel, Bestand, zusätzliche Sensoren | Admin | Optionen | Geräte & Zugriff |
| Rechte | Konto, Gruppe, Gerät, Entität, Domäne und Funktion sperren, nur Lesen und Steuerverbot | Admin | Optionen | Geräte & Zugriff |
| Rechte | Öffentliche Recherche zulassen | Admin | Optionen | KI & Sprache |
| Aufgaben | Timer, Erinnerungen, Zeitaufträge, Pause, Fortsetzen und Abbrechen | Eigenes Konto | Aufträge und Belege | Timer & Aufgaben |
| Erweitert | Stilvorschau, Anrede und Antwortverhalten | Admin | Vorschau und HA-Optionen | Persönlichkeit & Lernen |
| Erweitert | Diagnose, Testlauf, Leeren, Export, Ressourcen | Admin | Laufzeit und Optionen | System & Diagnose |
