# FRIDAY Local v0.1.4 – Entwicklung und Abnahme

**11. Dezember 2026 · Testversion für die private Erprobung. Die vollständige P0-Freigabe steht aus.** Die Softwaretests verwenden echtes Home Assistant, synthetische Haushalte und getrennte Konten. Der Recorder schreibt in eine echte lokale SQLite-Datenbank. Das Referenztablet, der Lautsprecher und die Lampen der Referenzwohnung waren für diese Prüfung nicht angeschlossen. Ein 72-Stunden-Lauf ist offen.

## Herkunft und Lieferumfang

- Ausgangsdatei `FRIDAY-Local_0.1.3_GitHub.zip`, SHA-256 `b56073dfd95a639d24ec16d892c64e52c47da637e77b731571b5fd4f4653c9d9`. Das vollständige frühere Archiv wurde als Basis entpackt.
- Gelesener GitHub-Basiscommit von `svemmiii/jarvis-local` auf `main` war `828cfb24633290ce118433aff2359f117322befc`. Manifest, Zugriffspfad, Wissenskontext, Router und Scheduler wurden gegen den lokalen Ausgangsstand abgeglichen. Der Abgleich war eine Stichprobe.
- Ziel ist der im Auftrag vorgesehene Tag `v0.1.4` für `svemmiii/friday-local`. **Es gibt für diese ZIP keinen veröffentlichten Zielcommit oder Tag.** Es wurden weder Push, Release, Pull Request noch Katalogantrag ausgelöst. Die ZIP enthält das Quellrepository ohne lokale Git-Daten und stellt keine Git-Historie wieder her. Beim Übernehmen in den eigenen Checkout bleibt dessen Historie erhalten.
- Der aktive Integrationsordner heißt ausschließlich `custom_components/friday_local`. Alte Migrationsverweise, ursprüngliche Aufträge, der PolyForm-Originaltext und die Required Notices bleiben erhalten. Die neuen Tests verwenden künstliche Daten. Private Gesprächs- und Serverprotokolle sind nicht Teil der ZIP.
- [Auftrag mit der vollständigen Matrix](AUFTRAG-v0.1.4.md), [Bedienung](BEDIENUNG-v0.1.4.md), [Update und Rückweg](MIGRATION.md), [reproduzierbare Testbefehle](PRUEFUNG.md).

## Was aus dem Praxistest folgt

| Beleg aus v0.1.3 | Nachvollziehbare Ursache oder verbleibende Unsicherheit | Reproduktion für v0.1.4 |
| --- | --- | --- |
| Ein Gerät ließ sich direkt schalten. Bei „für fünf Sekunden“ oder „um 17:38“ ging der Zeitbezug verloren. | Der einfache Schaltpfad konnte Ziel und zeitlichen Modifikator nicht als zusammengehörigen Auftrag festhalten. Der damalige Dialog belegt keine physische Rückmeldung. | Lokale HA-Serviceaufrufe und gespeicherte Auftragszustände getrennt zählen. Ungenaue Zeiten, fehlende Bestätigung, manuelle Eingriffe und Neustart separat testen. |
| „Wie lange läuft er noch?“ wechselte zum Smalltalk. Nach der letzten Wissensfrage fehlte der Höhenvergleich. | Ein einzelnes aktuelles Thema konnte ältere, sachlich relevante Referenzen verdrängen. Im beschriebenen Wissensfall kamen keine früheren Antwortpaare am Modell an. | Timer-ID nach „Danke“, Raum- und Einheitenwechsel sowie tatsächlich versendete HTTP-Nachrichten kontrollieren. |
| Aus 14 neuen OlliteRT-POSTs folgten 13 Antworten mit HTTP 200 und ein HTTP 499. Der Beispielserver entlud bereits nach zwei Minuten. | Eine vor kurzem erfolgreiche Anfrage war kein belastbarer Beleg für ein geladenes Modell. Ein 499 zeigt den Verbindungsabbruch am Server. Er beweist für sich allein weder dessen Ursache noch den verantwortlichen Client. Die genaue damalige HA-Core-Version ist unbekannt. | Zwei lokale HTTP-Endpunkte simulieren Status und Generierung. Nach 153 s angenommener Inaktivität dauert die echte Testantwort gut 30 s bei einem Budget von 45 s. Lokaler Assist bleibt währenddessen nutzbar. |

## Stand je Auftragsabschnitt

**Bestanden** bezeichnet die ausdrücklich genannte Prüfung. **Teilweise** kennzeichnet einen messbar implementierten Teil mit offener Abnahme oder fachlicher Grenze. **Nicht durchgeführt** bezeichnet eine tatsächlich ausstehende Prüfung. Die Nummern A01 bis A45 unten nennen die Belege und dienen als Bezug zu den ursprünglichen Kriterien.

| Abschnitt | Status | Änderung und Beleg |
| --- | --- | --- |
| 0 – Basis und Lieferung | Bestanden, lokal | Vollständiger Quellstand, beide Sprachen, ein aktiver Integrationsordner und reproduzierbarer ZIP-Bau. A45. |
| 1 – Praxisregressionen | Teilweise | Zeitverlust, falscher Timerbezug, Modellannahme sowie lokale Zustands- und Wissensfragen sind als Regressionen abgebildet. Der erneute Test in der Referenzwohnung fehlt. A14–A32. |
| 2 – Identität und Rechte | Teilweise | Einmalige Einwilligung, alte Rechte, laufende HA-Prüfungen und getrennte Companion-Zuordnung. Bei mehrdeutigen persönlichen Geräten erfolgt die konkrete Auswahl über die bestehenden Einstellungen. A01–A07. |
| 3 – Oberfläche | Teilweise | Sieben Verwaltungsbereiche, getrennte persönliche Ansicht, zugängliche Bedienelemente und mobile Gruppendarstellung. Chromium läuft mit Testdaten. Tests auf einem physischen Telefon und mit Screenreader fehlen. A08. |
| 4 – Geräte und Messgrößen | Teilweise | Lokale Funktionen für Beleuchtung, Schalter, Komfortlüfter, Medien, Raumwerte und Zählungen. Unbekannte oder nicht implementierte zusammengesetzte Anforderungen bleiben gesperrt. A09–A18. |
| 5 – Dialog | Teilweise | Typisierte Referenzen und HA-ChatLog bewahren Timer, Raum, letzte Antwort und Fehler. Die geprüften Dialoge funktionieren. Freie Paraphrasen außerhalb der Auflösung haben keine allgemeine Erfolgsgarantie. A14–A24. |
| 6 – Zeitgesteuerte Aktionen | Teilweise | Persistente Einmalaufträge, Rechte vor Ausführung, Erkennung sichtbarer Bedienung und Behandlung verpasster Termine. Laufzeit mit realer Uhr am Servicebus gemessen. Die physische Lampe fehlt. A25–A28. |
| 7 – Timer und Erinnerungen | Teilweise | Aktive, pausierte und beendete eigene Timer, lokaler Betrieb ohne private Benachrichtigung, vorhandene Zustellbelege und gemeinsamer nächster Fälligkeitszeitpunkt. Gerätezustellung offen. A22–A24, A34. |
| 8 – Modell und Energie | Teilweise | Automatischer Budgetpfad, Prüfung nur bei Bedarf, kein zusätzlicher FRIDAY-Warmup. Tests für offline, entladen, warm und Serverstart. Keine Energiemessung oder Inferenz auf dem Galaxy-Tablet. A29–A32. |
| 9 – Assist und Diagnose | Teilweise | Separates Fortschrittssignal bei unterstütztem Stream, eine Endantwort, begrenzter Diagnosepuffer. Frontend und TTS können solche Ereignisse unterschiedlich darstellen. A33, A42, A44. |
| 10 – Gedächtnis und Rückblicke | Teilweise | Persönliche bestätigte Einträge und Recorder-Abfragen sind implementiert und nach Neustart nutzbar. Bestehende Gerätezuordnungen bleiben in ihrer alten Berechtigung und werden in der Admin-Gedächtnisansicht zusammengeführt. Keine Langzeitstatistiken oder automatisch erlernten Gewohnheiten. A35–A40. |
| 11 – Sicherheit und Ressourcen | Teilweise | Berechtigungs- und Grenzwerttests, Linux-Prozessmessung sowie Last mit bis zu 10.000 berechtigten Entitäten. Pi-Abnahme und Dauerbetrieb fehlen. A41–A44. |
| 12 – Abnahmematrix | Teilweise | Einzelstatus unten. Hardwarefälle sind ausdrücklich offen. |
| 13 – Übergabe | Bestanden, lokal | Versionsnummern, Lizenz, Bedienung, Upgrade, Rückweg und Roadmap liegen bei. Kein entfernter Workflow wurde ausgelöst. A45. |

## Abnahmematrix A01 bis A45

Die genannten Python-Dateien stehen unter `tests/`. „HTTP-Test“ bedeutet eine echte lokale HTTP-Verbindung zu einem kontrollierten Server. Die simulierten Geräte bestätigen Zustände über Home Assistant. Tests zum Zugriff verwenden HA-Benutzerkontexte und für das Panel auch echte authentifizierte WebSocket-Verbindungen.

| ID | Status | Umsetzung und reproduzierbarer Nachweis |
| --- | --- | --- |
| A01 | Bestanden im Labor | `test_v014_console.py::test_authenticated_setup_and_legacy_consent` prüft den vorausgewählten Zugriff im Setup mit authentifiziertem Admin. Erst das Absenden speichert die Auswahl. Fehlender vertrauenswürdiger Kontext liefert diese Vorgabe nicht. Der Modellschritt bleibt optional. |
| A02 | Bestanden im Labor | `test_defaults_and_restrictions` und `test_personal_socket` nutzen ein zweites echtes HA-Konto ohne zusätzliche FRIDAY-Anlage. Eigener Name, Lesebereich, sicherer Lichtbefehl und Besitzbindung werden geprüft. |
| A03 | Bestanden im Labor | Sperren für Konto und Gruppe, inaktiver Nutzer und Löschereignis werden durch `test_v014_console.py`, `test_policy_lifecycle.py` und `test_v014_edges.py` geprüft. Aufträge prüfen den Autor erneut und persönliche Daten werden beim Entfernen des Kontos bereinigt. |
| A04 | Bestanden im Labor | `tools/test_migration_ha.py --base <v0.1.3-Quellordner>` startet das alte HA-Setup und aktualisiert auf v0.1.4. Beides mit alter Kaltstartoption an und aus, danach erneuter Neustart. Jeweils 412 gespeicherte Freigabe-/Sperreinträge, Profile und Aufträge. Getrennte Tests prüfen die einmalige Zustimmung und zweifelhafte alte Geräte. |
| A05 | Bestanden im Labor | Entitätsidentität, neue nach dem Stichtag registrierte Leuchte, Gruppenfreigabe und ausdrückliche Sperre in `test_household.py`, `test_grants.py` und `test_v014_console.py`. Eine Metadatenänderung kann erneut Klärung erfordern. |
| A06 | Bestanden für den Zugriffsweg | Kanal, gebundener Satellit und authentifizierter Benutzer bestimmen die Rechte in `test_boundaries.py`, `test_household.py` und `test_v013_accounts.py`. Ein fremder übermittelter Gerätebezeichner ist kein verifizierter Sprecher. |
| A07 | Teilweise | `test_personal_associations` prüft eindeutige Companion-Registrierung, passende Prozenteinheit und verwechselbare Ziele. Fehlende Zuordnung kann im Profil korrigiert werden. Die Zuordnung mit echten Registrierungen des Tablets und Handys steht aus. |
| A08 | Teilweise | `tests/ui/rights.cjs` prüft Chromium, 1.000 Entitäten, Suche, Paginierung, Detaildialog, 390 px, Licht-/Dunkeldarstellung mit Theme-Variablen, Tastaturfokus und eine nichtadministrative Ansicht. Echte HA-WebSocket-Autorisierung separat in `test_websocket.py` und `test_v014_console.py`. Keine vollständige Barrierefreiheitsprüfung. |
| A09 | Bestanden im Labor | `test_lamp_capabilities` prüft Helligkeit, Farbe, Kelvin, relative Anpassung, Gerätebereiche und eine nicht unterstützte Fähigkeit. Die Integration liest den aktuellen Zustand vor dem Dienstaufruf. |
| A10 | Bestanden im Labor | Einfacher Schalter mit bestätigtem Zweck Beleuchtung und Ein/Aus-Lampe ohne Dimmfähigkeiten. `test_switch_purpose_and_confirmation` und `test_lamp_capabilities` prüfen Zustandsrückmeldung und ausbleibende Ersatzaktion. |
| A11 | Teilweise | Gerätemodi, Quellen, Lautstärke und Medienaktionen durch `test_media_and_fan` und `test_media_step_fallback_known_remote`. Erlaubte Android-TV-Befehle sind eingegrenzt. Echte Receiver, Fernseher und Fernbedienung fehlen. |
| A12 | Bestanden im Labor | `test_grants.py`, `test_dispatch_storage_edges.py`, `test_v014_edges.py` und `test_defaults_and_restrictions` prüfen Austausch, vor dem Aufruf geänderte Metadaten, Sperre sowie eine Richtlinienänderung während einer laufenden Suche. |
| A13 | Bestanden für die geprüften Befehle | `test_ambiguity_and_missing_feedback`, `test_semantic.py` und `test_natural_controls.py` prüfen Rückfragen, fehlende Fähigkeiten und verbotene Ziele. Ausgeführte Serviceaufrufe werden gezählt. |
| A14 | Bestanden im Labor | `test_local_references` und `test_manual_follow_isolation_and_revoke` prüfen Schalten, erneute Ausschaltanweisung und Rückfrage nach dem aktuellen Zustand desselben Geräts ohne KI. |
| A15 | Bestanden im Labor | Schweigender Gerätedienst in `test_ambiguity_and_missing_feedback`. FRIDAY meldet die Unsicherheit, schaltet einmal und erzeugt keinen späteren blinden Ausschaltauftrag. |
| A16 | Bestanden in den Fixtures | `test_local_references`, `test_home_scope_and_contacts` und `test_v011_scale.py` prüfen CO₂, Innenraumtemperatur, Fenster und berechtigte Zählungen. Stations- und Gerätewerte werden gesondert behandelt. |
| A17 | Bestanden in den Fixtures | `test_interval_comparisons_and_fresh_followups` und `test_local_references` prüfen Gleichstand, Differenz, unklare Abdeckung und neue Messung für eine Bestätigungsfrage. |
| A18 | Bestanden in den Fixtures | `test_v013_measurements.py`, `test_v011_dialog.py` und `test_local_references` wechseln vom Vergleich zu Luftfeuchtigkeit im zuletzt eindeutig gemeinten Raum. |
| A19 | Bestanden | `test_public_references_and_joke` überprüft den tatsächlich versendeten Kontext und die aus den zwei bereits gemeldeten Höhen berechneten 237,86 m. Nicht ausreichend zuordenbare Zahlen werden abgewiesen. |
| A20 | Bestanden für den simulierten Modellpfad | Dieselbe HTTP-Prüfung kontrolliert die Erklärung des letzten Witzes. `test_v013_conversation.py` prüft kreative Fortsetzungen, Themenwechsel und tatsächlich ausgegebene Offline-Geschichte. Die sprachliche Qualität eines realen Gemma-Modells ist offen. |
| A21 | Bestanden für den geprüften Fehler | Nach einer ausbleibenden Schaltbestätigung erklärt „Wieso?“ den vorherigen erlaubten Fehler. `test_ambiguity_and_missing_feedback` kontrolliert auch, dass dabei keine weitere Aktion stattfindet. |
| A22 | Bestanden | `test_dialog_timers` prüft Restzeit und Pronomen auch nach „Danke“. `test_arrival_reminder_receipt_and_pruning` trennt beendete Timer von bereits zugestellten Erinnerungen. |
| A23 | Bestanden | `test_revision_timers.py`, `test_dialog_timers` und die Upgrade-Prüfung decken persistente Pause, Restzeit und Fortsetzen ab. |
| A24 | Bestanden | `test_scoped_timer_uuid_and_ordinal`, `test_v013_accounts.py` und `test_personal_socket` prüfen mehrere Timer, gleichlautende Namen und Zurückweisung einer fremden ID. |
| A25 | Bestanden im Labor | `test_timing_manual_and_delay`, `test_real_clock_p95` und `test_scheduling_limits` unterscheiden „für“, „in“ und „um“, inklusive Rohzeit und tatsächlicher Dienstaufrufe. |
| A26 | Bestanden für die geprüften Korrekturen | `test_ambiguity_and_missing_feedback` und `test_timing_manual_and_delay` ergänzen einen fehlenden Parameter, verlängern und brechen ab. Zwei konkurrierende Aufträge erfordern die bewusste Auflösung des ersten. |
| A27 | Teilweise | Externes Bedienereignis, konkurrierender Auftrag und Entzug werden in `test_timing_manual_and_delay` und `test_timing_restart_and_missed` geprüft. Eingriffe ohne beobachtbare HA-Änderung können unerkannt bleiben. |
| A28 | Bestanden im Labor | `test_scheduling_limits` prüft ungültige und doppelte lokale Uhrzeiten. `test_timing_restart_and_missed` prüft Wiederaufbau und verpasste Fälligkeit ohne nachgeholte Schaltung. |
| A29 | Bestanden am HTTP-Testserver | `test_real_auto_idle_153s`, `test_v013_http.py` und `test_v012_power.py` prüfen langsame Generierung, warme und kalte Frist, falsche Bereitannahme und ausdrücklich noch nicht angenommene Anfragen. Keine 12-s-Grenze im neuen Normalpfad. |
| A30 | Bestanden am HTTP-Testserver | Unbekannter Status, Startskript, nicht erreichbarer oder gestoppter Server, Abbruch und Überlastung in `test_v012_power.py`, `test_v013_conversation.py` und `test_provider.py`. Kein automatischer Wechsel zu kostenpflichtiger KI. |
| A31 | Teilweise | Der automatische Idle-Reload-Test zählt genau eine echte Generierung. Der Codepfad des angegebenen OlliteRT-Commits ist in [MODELLSTART.md](MODELLSTART.md) verlinkt. Eine zusätzliche FRIDAY-Testinferenz wird nicht erzeugt. Zehn reale A/B-Läufe oder ein Nutzen auf dem Galaxy sind nicht nachgewiesen. |
| A32 | Bestanden im Labor | Unabhängige lokale Anfrage während gut 30 s HTTP-Wartezeit in `test_real_auto_idle_153s`. `test_cancellation_keeps_slot` prüft gleichzeitige lokale Sensorauskunft, belegte Recorder-Slots und Abbruch. |
| A33 | Teilweise | `test_v013_conversation.py` prüft native Assist-Verarbeitung und den tatsächlich protokollierten Endtext. Der Stream nutzt ein eigenes Statusfeld. Sichtbarkeit und Zahl hörbarer Ausgaben auf Voice PE und Companion bleiben offen. |
| A34 | Teilweise | `test_delivery.py`, `test_revision_audio.py`, `test_revision_timers.py` und `test_v011_panel_delivery.py` prüfen deutsche und englische FRIDAY-Meldungen, Zustellweg, Pause und Besitzbindung. Übergabe an einen Testdienst belegt keine echte Zustellung. |
| A35 | Bestanden für persönliche Fakten im Labor | `test_memory_owner_reload`, `test_defaults_and_restrictions` und `test_profile_privacy_limits` prüfen ausdrückliche Bestätigung, Alias, Präferenz, Neustart und Bindung an die konkrete berechtigte Entität. |
| A36 | Bestanden im Labor | `test_personal_socket` prüft private WebSocket-Verwaltung, Löschung sowie getrenntes Lesen und Schreiben. `test_v014_edges.py` prüft Grenzen, fremde Einträge und gesperrte Daten. Die Legacy-Zuordnungen behalten ihre vorhandene Verwaltungsebene. |
| A37 | Bestanden im SQLite-Test | `test_actual_recorder`, `test_dates_and_offline` und `test_time_weighting_and_holes`. Ungleich lange Intervalle mit 20 und 24 °C ergeben 22,4 °C bei 100 von 120 belegten Sekunden. Einheit, Anfangszustand, Extremzeit sowie geringer Abdeckungsanteil werden geprüft. |
| A38 | Bestanden im SQLite-Test | Lichtzustände und letzter bekannter Wechsel werden aus echten Recorder-Zuständen abgefragt. Für die Binäraggregation werden unbekannte Werte ausgelassen. Es wird keine Ursache für den Wechsel behauptet. |
| A39 | Bestanden für die geprüften Schutzpfade | `test_actual_recorder`, `test_cancellation_keeps_slot` und die Identitätsprüfungen im Zugriffspfad prüfen auch Entzug während des Wartens. `test_v014_recorder_large.py` ersetzt im laufenden HA einen Sensor unter derselben Entity-ID. Selbst nach einer ausdrücklichen neuen Freigabe bleiben die älteren Daten der vorherigen Identität unerreichbar. |
| A40 | Bestanden für die implementierten Grenzen | `test_dates_and_offline` und `test_cancellation_keeps_slot` behandeln fehlenden Recorder, zu große Fenster und ausgelasteten Executor. `test_v014_recorder_large.py` schreibt zusätzlich 10.015 echte Zustandsänderungen über HA nach SQLite. Die nach oben begrenzte Abfrage lehnt die volle Seite ab und gibt keinen abgeschnittenen Höchstwert aus. |
| A41 | Bestanden für die geprüften Fälle | `test_boundaries.py`, `test_semantic.py`, `test_storage_security.py`, `test_v014_edges.py` und `test_v014_console.py` prüfen Negation, hypothetische Aufträge, unerlaubte Änderungen, Alias-/Rechtetrennung und externe Freigaben. Kein Anspruch auf Nachweis aller denkbaren Sprachvarianten. |
| A42 | Teilweise | `test_v011_panel_delivery.py`, `test_v013_http.py` und `test_v014_model.py` prüfen Fehlerphasen, Zeiten, Quellenzahl, Modellaufrufe und fehlende private Inhalte. Die benannte Leistungszeit für Geräte ist die beobachtete HA-Rückmeldung. Für nicht beobachtete Abläufe gibt es keinen Ursachenbeweis und nicht bei jeder Ablehnung eine einzelne detaillierte Ausschlusskette. |
| A43 | Teilweise | Skalierung, echte Linux-Prozesse, Migration und Reload sind unten protokolliert. Der vollständige 72-h-Lauf mit Referenzgeräten und den anderen HA-Diensten wurde nicht durchgeführt. |
| A44 | Nicht am Referenzgerät durchgeführt | Native ConversationEntity, ChatLog, Trennung der Kanäle und registrierte Zustelldienste sind im Labor geprüft. Eine echte Aufnahme über Voice PE, Parakeet, Piper und Companion einschließlich persönlicher Übergänge ist offen. |
| A45 | Bestanden für die lokale Lieferung | Deterministischer Archivbau, Prüfung jeder Datei, Lizenzvergleich, lokale Core-Matrix, Hassfest, Ruff, Typprüfung des Datenmodells und Scan des ausgepackten Archivs. Der spätere GitHub-Lauf gehört zum eigenen Upload. |

## Messwerte und Umgebung

Linux x86-64, CPython 3.14.10, pytest 9.2.0 und coverage.py 7.18.0. Zwei voneinander getrennte HA-Installationen, Core 2026.12.2 und 2026.11.3. Die [Core-Releases](https://github.com/home-assistant/core/releases) und [Paketversionen](https://pypi.org/project/homeassistant/#history) wurden zum Stand dieses Berichts geprüft. Die Workflow-Matrix verwendet diese beiden Releases. Alle hier aufgeführten Ergebnisse stammen aus lokalen Läufen.

| Core | Regression mit Zweigabdeckung | Zusätzliche Tests ohne Instrumentierung | Kombinierte Zeilen-/Zweigabdeckung | access.py, admin.py, config_flow.py |
| --- | --- | --- | --- | --- |
| 2026.12.2 | 536 bestanden | 3 Laufzeitprüfungen und 1 großer Recorder-Test, alle bestanden | 91,57 % | 100,00 % |
| 2026.11.3 | 536 bestanden | 3 Laufzeitprüfungen und 1 großer Recorder-Test, alle bestanden | 91,57 % | 100,00 % |

Es wurden keine Produktdateien von der normalen Coverage-Messung ausgeschlossen. Die Laufzeittests sind gemäß der bestehenden CI getrennt, weil Instrumentierung die Zeiten beeinflusst. Der zusätzliche Grenztest mit 10.015 Recorder-Änderungen wurde ebenfalls gesondert gegen beide Core-Reihen ausgeführt. Eine neue isolierte Ausführung aller Tests enthält diesen Fall auch bei der normalen Testentdeckung.

Ruff 0.17.6 war ohne Beanstandung. Mypy 2.4.1 prüfte gemäß CI das typisierte Datenmodell. Dies ist kein strikter Typnachweis des gesamten Integrationscodes. Das offizielle Hassfest aus Core 2026.12.2 validierte eine Integration mit null Fehlern. Chromium 158.0.8127.0 und Playwright Core 1.65.2 prüften die Frontend-Bedienung. Gitleaks 8.30.1 fand im extrahierten Archiv keine erkannten Geheimnisse. Die gesamte entfernte Git-Historie, Dependency Review, HACS und GitHub Actions wurden für diese Fassung nicht ausgeführt.

### Index und lokale Verarbeitung

Die folgende Messung verwendet jeweils zehn CO₂-Abfragen über die Conversation-API mit allen angegebenen Entitäten im erweiterten zulässigen Lesebereich. Die HA-Registry, der echte Index und die Rechteprüfung sind beteiligt. Es gab null explizite Einzel-Freigabedatensätze und null Modellaufrufe. Die Suchzeit für eine tatsächlich verwendete Quelle umfasst die Auswahl aus den berechtigten Kandidaten.

| Automatisch lesbare Entitäten | Indexaufbau 2026.12.2 | Abfrage p95 2026.12.2 | Indexaufbau 2026.11.3 | Abfrage p95 2026.11.3 |
| --- | --- | --- | --- | --- |
| 1000 | 15,80 ms | 6,16 ms | 16,29 ms | 7,23 ms |
| 3000 | 48,04 ms | 13,12 ms | 68,63 ms | 17,79 ms |
| 8000 | 156,27 ms | 39,82 ms | 493,00 ms | 57,94 ms |
| 10000 | 180,82 ms | 46,41 ms | 207,11 ms | 62,87 ms |

Bei 1.000 synthetischen Zielen mit getrennten lokalen Anfragetypen ergab sich auf 2026.12.2 ein p95 von 6,38 ms für CO₂, 6,50 ms für Raumvergleiche, 8,84 ms für Steuerung, 11,51 ms für Zustandsfragen (je 25 Anfragen, mit Coverage). Der zusätzliche Mehrbenutzertest mit 411 lesbaren Entitäten und 2 Konten erreichte 2,98 ms p95. Die getrennte Reihe mit 84 explizit lesbaren Einträgen prüft dieselben Indexgrößen.

Die Zusatzlatenz einer im Test mitlaufenden HA-Automation (Differenz der p95-Werte, je 48 Stichproben pro Modus) betrug 1,143 ms auf 2026.12.2 und 2,163 ms auf 2026.11.3. Das Ziel von höchstens 50 ms wurde in diesem Aufbau eingehalten. Messungen auf dem Pi können abweichen.

### Ressourcen pro HA-Prozess

60 Sekunden Leerlauf je Modus mit 2.921 indizierten Entitäten und 84 Freigaben. Der separate Basisprozess lief unter denselben Bedingungen. Es wurden keine vorhandenen HA-Integrationen für den Vergleich gezielt abgeschaltet. In dieser isolierten Umgebung konnten Analytics und Marketplace wegen der fehlenden Multicast-Netzwerkschnittstelle in beiden Prozessen nicht vollständig starten. Diese Einschränkung sowie die kurze Stichprobe begrenzen die Übertragbarkeit.

| Messgröße | Gemessener Zusatzbedarf | Auftragsgrenze |
| --- | --- | --- |
| Zusätzliche Einrichtung | 105,66 ms | unter 1 s |
| Leerlauf-RSS / -PSS | 3,922 / 3,944 MiB | Idle-RAM unter 30 MB |
| Normaler RSS / abgetastete RSS-Spitze | 3,561 / 3,914 MiB | unter 60 / 100 MB |
| Leerlauf-CPU | 0,0370 Prozentpunkte. HA mit FRIDAY insgesamt 0,0591 % eines Kerns | zusätzlich unter 0,5 % eines Kerns |
| Eigener Datenspeicher im Leerlauf | 19972 Bytes | unter 50 MB |
| Modellaufrufe im Leerlauf | 0 | 0 |
| Integrationsordner ohne Bytecode | 1153960 Bytes | höchstens 15 MB |

Diese Differenzen unabhängiger Prozessläufe sind Schätzungen. Ein Speichermaximum zwischen zwei Abtastungen bleibt unbekannt. Die Zahlen sind keine Messung des Pi, seiner Datenbank oder eines physischen Tablets.

### Zeitaufträge, Modell und Historie

| Test | 2026.12.2 | 2026.11.3 | Aussage |
| --- | --- | --- | --- |
| Ein-Sekunden-Dauerauftrag | 8,36 ms | 14,93 ms | Größte absolute Abweichung über fünf Aufträge, einschließlich HA-Rückmeldung und Abschluss der Buchung. Im Test zehn Serviceaufrufe. Ziel höchstens 250 ms, keine physische Funkmessung. |
| Modell nach 153 s angenommener Inaktivität | 30,35 s | 30,37 s | Tatsächlich verstrichene Zeit im Loopback-Test. Eine Statusabfrage und eine Generierung. Restbudget von rund 45 s bei Generierungsbeginn. Das Tablet war nicht beteiligt. |
| Begrenzte Recorder-Abfrage über 10.015 Änderungen | 62,67 ms | 40,16 ms | Zeit bis zur sicheren Ablehnung der zu großen Abfrage. SQLite, HA-Recorder-Executor, keine Ausgabe einer Teilstatistik. |

**Prüfkennung des gelieferten Integrationsordners** `e8214e04c7686986b2a80aac77e4e7262178df7e7604d8d112c724cc5fa81256` (SHA-256). Sortiert nach dem relativen POSIX-Dateinamen werden pro Datei der UTF-8-Name, ein Nullbyte und die 32 binären Bytes des Datei-SHA-256 an den Gesamthash übergeben. Erzeugter Bytecode ist ausgenommen. Damit lässt sich der Zielcode bereits vor dem eigenen GitHub-Commit eindeutig vergleichen.

## Reproduktion und praktische Abnahme

Die Befehle aus [PRUEFUNG.md](PRUEFUNG.md) in getrennten Python-Umgebungen für beide Core-Versionen ausführen. Für die Migration wird der unveränderte Quellordner der dokumentierten Vorgängerversion benötigt. `python tools/bench_idle.py --seconds 60` startet zwei frische HA-Prozesse mit identischem künstlichem Haushalt. `python tools/check_package.py --build /tmp/FRIDAY-Local_0.1.4_GitHub.zip` erstellt eine neue ZIP und prüft ihren Inhalt. Ein erneuter Bau an anderem, noch nicht vorhandenem Pfad ist byteweise vergleichbar.

Für die noch offene Geräteabnahme Home Assistant mit den bisherigen Integrationen und unveränderten Hintergrundprozessen betreiben. Erst im Textchat sichere Raumwerte, die bekannte Sperre und einen kurzen Timer prüfen. Dann eine harmlose beaufsichtigte Lampe für fünf Sekunden einschalten, einmal während der Frist manuell bedienen und einmal einen Neustart zwischen Anlage und Fälligkeit durchführen. Zeitpunkt und tatsächlich beobachteten Lampenzustand gesondert erfassen.

Am Tablet je zehn warme und nach der eingestellten Inaktivität entladene Anfragen ausführen, anschließend vollständig beendeten Server und unerreichbares Tablet testen. In den letzten beiden Fällen muss FRIDAY weiterhin lokale Aufgaben ausführen. Über Companion und Voice PE getrennt anmelden bzw. das gemeinsame Sprachgerät verwenden. Eine längere Modellantwort, deren Endausgabe und einen benannten Timer auf dem tatsächlichen Ziel beobachten. Für den Dauerlauf zusätzlich die Ressourcen des Pi, aktive Hörer und laufende Aufträge zu Beginn und nach 72 Stunden vergleichen. Diese Schritte sind Prüfvorschläge für die Referenzwohnung.
