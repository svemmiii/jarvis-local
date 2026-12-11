# FRIDAY Local v0.1.3 – Entwicklung und Prüfung

**11. Dezember 2026 · Teststand für die private Erprobung · Geräteabnahme offen**

Das lokale Programm, die Migration und die unten ausgewiesenen Laborprüfungen liegen vor. **Keine abschließende P0-Freigabe.** Es fehlt der Nachweis auf der Referenzinstallation einschließlich der echten Modellaufrufe und Geräte. Auch die als teilweise gekennzeichneten P1-Anforderungen bleiben offen. Die Arbeit an v0.2.0 wurde nicht begonnen.

## Ausgangspunkt und Aussagekraft

- [Auftrag für v0.1.3](AUFTRAG-v0.1.3.md), [ursprünglicher Auftrag](ENTWICKLUNGSAUFTRAG.md) und [v0.1.2](AUFTRAG-v0.1.2.md) liegen bei. Basis der lokalen Änderungen ist die vollständige Datei `FRIDAY-Local_0.1.2_GitHub.zip`, SHA-256 `dad7f0735c54a729049445cfc56de795db86bbb14e076294cfc8560d2226a168`.
- Referenz auf GitHub bei der Abschlussprüfung war `svemmiii/jarvis-local`, Branch `main`, Commit `36d1aaaf9a257e3ce82e3a4ea1c9150bd8a51dd4`. Manifest, Provider, Laufzeit, Rechte und Router im FRIDAY-Verzeichnis stimmten bei der Stichprobe mit der Basis überein. Das Repository enthielt zusätzlich den alten aktiven JARVIS-Ordner. Im Archiv liegt ausschließlich `custom_components/friday_local`. Wer im bisherigen Checkout arbeitet, muss die Löschung des alten Quellordners mit aufnehmen. Die Manifestlinks verwenden das vorgesehene Ziel `svemmiii/friday-local`.
- GitHub wurde nur gelesen. Für diese neue Fassung gibt es keinen hochgeladenen Commit, Tag, Pull Request, Actions-Lauf oder Marketplace-Antrag. Die vorhandenen PolyForm-Lizenzdateien und Required Notices bleiben unverändert. Der Bericht enthält keine privaten Rohprotokolle.
- **Bestanden** bezieht sich jeweils auf den genannten Prüfaufbau. **Teilweise** kennzeichnet fehlende Nachweise oder bekannte Grenzen. **Nicht durchgeführt** bedeutet, dass die benannte Prüfung aussteht. Ein technischer HTTP-Erfolg sagt nichts über die Richtigkeit einer Modellantwort aus.
- Die reproduzierbaren Testpfade stehen in [PRUEFUNG.md](PRUEFUNG.md). Die in den Tabellen genannten Testnamen ohne Endung liegen unter `tests/` mit dem Präfix `test_` und der Endung `.py`. Die Tests verwenden isolierte HA-Konfigurationen, eigene Konten und synthetische Zustände.

### Nachgewiesene Fehler und verbleibende Unsicherheit

| Ausgangsfall | Befund | Konsequenz für die Prüfung |
| --- | --- | --- |
| Wissen, v0.1.2 | Export mit 15 s Gesamtfrist, 12 s für HTTP und Generierung, 12.009,9 ms Gesamtdauer. Der lokale Standardpfad in `runtime.py` und `provider.py` begrenzte die Generierung. `recent` war eine Annahme. | Ursache dieses Abbruchs ist die wirksame FRIDAY-Frist. Ob auf dem Tablet oder im alten Optionsdialog noch ein weiterer Fehler vorlag, bleibt offen. Der frühere Schalterzustand lässt sich aus diesem Trace nicht rekonstruieren. |
| Serverprotokoll | 17 POSTs, davon zehn mit 200 und sieben mit 499. Das Modell lud teilweise länger als 14 Sekunden. Gemeinsame eindeutige IDs für beide früheren Protokolle fehlen. | Kein einzelner 499 wird nachträglich einer bestimmten Frage zugeordnet. Ein abgeschlossener Ladevorgang kann trotz bereits getrennter Clientverbindung vorliegen. |
| Persönliche Timer | Zweimal `jobs_disabled` im Profil `personal` bei 411 wirksamen Lesefreigaben. Der bisherige private Jobpfad war auf das Eigentümerkonto beschränkt. | Eigenes Recht je Aufgabentyp und eigenes Ziel prüfen. Lesefreigaben allein berechtigen zu keiner Zustellung. |
| Name und Licht | Eine Identitätsfrage erreichte das Modell. Die bisherige lokale Namensauskunft prüfte nur das Eigentümerprofil. Bei der Leuchte wurde ein einzelner Switch als Modellvorschlag übermittelt. | Eigener Name wird lokal aufgelöst. Die Gerätefunktion wird getrennt von der HA-Domain geprüft. Eine fehlende reale Schaltbestätigung erklärt sich daraus allein nicht. |
| Raumvergleich und Erzählung | Ungeeignete Temperaturen und verlorene Folgebezüge waren im Praxistest sichtbar. Die ursprüngliche Herkunft der Geschichte nach Abbruch ist offen. | Quellenauswahl, räumlichen Bezug und tatsächlichen HTTP-Inhalt mit voneinander unabhängigen Beispielen prüfen. |

### Präzisierungen gegenüber älteren Aufträgen

Die Vorgaben für lokale Fristen, die private Verwaltung persönlicher Timer, die Quellenpriorität und die Behandlung unbestätigter Aktionen aus v0.1.3 gehen den anderslautenden früheren Standards vor. Der externe Kostenpfad bleibt gesondert begrenzt. Neue Jobrechte starten für weitere Konten ausgeschaltet. Bestehende Eigentümerrechte bleiben an den bisherigen Hauptschalter gebunden. Ein bereits erreichter Zustand erfordert keinen erneuten Schaltaufruf. Der Gruppentest zählt jetzt die tatsächlich nötigen Aufrufe. Die Prüfung unbestätigter Ziele erwartet eine namentliche Klärung. Unabhängige Fälle im Regressionstest starten wieder mit definierten Zuständen. Die Versionsprüfung erwartet 0.1.3. Die bisherigen Prüfmodule, die Lastgrenzen und die strengeren Anforderungen für drei Module sind erhalten.

## Anforderungsnachweis für Abschnitt 1 bis 9

### 1 · Fristen und Modellstart

| Teil | Status | Umsetzung und Nachweis |
| --- | --- | --- |
| 1.1–1.2 · Diagnose der Basis | teilweise | Wirksame alte Fristen und der lokale Abbruch sind belegt. Zuordnung aller Tablet-Abbrüche und damaliger Optionszustand bleiben offen. |
| 1.3 · Werte, Grenzen und Speicherung | bestanden | `v013_accounts` prüft 30/60 bei Neuanlage, 30/45, beide Schalterstellungen, 120/180, ungültige Reihenfolge, ungültige Zahlentypen, Schlüssel und erneutes Öffnen. Die Optionen überschreiben die Eintragsdaten und diese die Vorgaben. |
| 1.3 · Eine Gesamtfrist und Bereitschaft | bestanden | `v013_http`, `v013_conversation`, `v012_power`. Monotoner Beginn vor Identifikation, Wartezeiten zählen mit. Bei aktivem Kaltstart gewährt unklarer Zustand die längere Frist. Nur ein bestätigtes passendes Modell verkürzt sie. `recent` und Modellliste sind kein Ladebeleg. |
| 1.3 · Transport, Warteschlange und Wiederholung | bestanden | Der lokale Pfad verwendet die Restzeit ohne starre 12 s. Warteschlange und Verbindungsaufbau je höchstens 2 s. Langsame Statusantwort, nicht erreichbarer Dienst und belegter Slot sind getrennt geprüft. Nur bei eindeutig abgelehnter Annahme wegen Modellladung gibt es mit Kaltstart höchstens einen zweiten Versuch unter derselben ID und Endfrist. Allgemeiner 503, Timeout oder Abbruch lösen keine Wiederholung aus. |
| 1.3 · Ausgabelänge, Abbruch, Fortschritt, Kosten | bestanden | `provider`, `history`, `v012_power`, `v013_conversation`. 128 Token für kurze Aufträge, variable Grenzen für Kreatives und ausführliche Antworten, geschätzte 13 Token/s bei der Begrenzung längerer Ausgaben. Abgeschnittene Antworten bleiben Fehler. Der native Stream unterstützt eine Zwischenmeldung nach etwa 1,5 s. Abbruch und Reload beenden das Warten. Externe Freigaben bleiben getrennt. |
| 1.4 · Native Anfragen und Parallelität | bestanden | `v013_http` nutzt HA-Conversation und `conversation.process` mit einem echten lokalen HTTP-Server. Jede der zehn verzögerten Anfragen lässt eine Rechnung in einem anderen Dialog innerhalb einer Sekunde zu. |
| 1.4 · Referenzinstallation | nicht durchgeführt | Je fünf echte Warm- und Kaltantworten je Einstellung im Assist-Client und über den Dienst, Tablet-Sperre, Funkstörung, Voice PE und Modellqualität stehen aus. |

### 2 · Identität, Profile und Jobs

| Teil | Status | Umsetzung und Nachweis |
| --- | --- | --- |
| 2.1–2.2 · Profilbindung und Rechte | bestanden | `v013_accounts`, `policy_lifecycle`, `websocket`. Authentifizierte HA-ID, aktiver Benutzer und HA-Rechte. Adminzugriff, gemeinsame Sprachgeräte, persönliche Profile und Eigentümer bleiben getrennt. Konten mit reinen Jobrechten brauchen keine Entitätsrechte. |
| 2.2 · Persönliche Optionen | bestanden | `profiles.py`, `config_flow.py`, `v013_accounts`. Name, Anrede, Sie-Form, globale Stilvorgaben, Lesen, manuelles Steuern, zwei Jobrechte und Ziel sind im Kontodialog sichtbar. Die Aufgabenliste bleibt separat eingeschränkt. |
| 2.2 · Verwaltung, Sichtbarkeit und Entzug | bestanden | `v013_accounts::test_account_workflow`, `delivery`, `storage_security`. Nur eigene persönliche Jobs, geschützte Herkunft der Raumtimer, erneute Prüfung vor Versand. Ohne passendes Ziel kein Versand ans Eigentümertelefon. Fehlende Berechtigung bei Fälligkeit führt zu einem Beleg ohne Zustellung. |
| 2.2 · Altbestand und Neustart | bestanden | `tools/test_migration_ha.py --base` prüft beide Kaltstartzustände, persönliche Leserechte, einzelne Sperre, unveränderte Altaufgaben und Neustart mit zusätzlichem persönlichen Timer. [Rückfall und Zuordnung](MIGRATION.md). |
| 2.3 · Bedienung und Fehlergründe | bestanden | `websocket`, `v013_accounts`, `ui/rights.cjs`. Autorisierte Administration wählt das Konto, der Nutzer kann nach eigenen Fähigkeiten fragen. Fehlendes Recht, Entzug, fehlendes Ziel und unklare Auswahl führen zu verschiedenen Rückmeldungen. |
| 2.4 · Namen und Fähigkeiten | bestanden | `v013_accounts`, `v012`, `v011_dialog`, `personality`. Namensvarianten und Schreibfehler, fehlende Freigabe, Version, Fähigkeiten, Anrede und Modellstatus lokal. Kein privater Profilname im geprüften Modellinhalt. |
| 2.5 · Persönliche Zustellung | teilweise | Persönliches und fremdes Konto, Eigentümer, gemeinsames und anonymes Profil im Labor. Fünf-Minuten-Timer, Ändern, Pause, Fortsetzen, Abbruch, paralleler Timer und Erinnerung mit simuliertem HA-Benachrichtigungsdienst. Tatsächlicher Empfang, einmalige Fälligkeit über einen physischen Neustart und Sperrbildschirm stehen aus. |

### 3 · Gerätesteuerung

| Teil | Status | Umsetzung und Nachweis |
| --- | --- | --- |
| 3.1–3.2 · Zweck, eindeutige Auswahl und Domain | bestanden | `v013_accounts::test_switch_purpose_and_confirmation`, `natural_controls`, `semantic`. Bei bestätigtem Zweck Beleuchtung kann ein Switch das Licht sein. Aufrufe verwenden die registrierte Domain. Modellvorschläge verlangen weiterhin eine Bestätigung. |
| 3.2 · Identität, Rechte und Mehrdeutigkeit | bestanden | `policy_lifecycle`, `review_release`, `boundaries`. Nach Wechsel von Gerät, Berechtigung oder Kontext keine stille Übernahme eines früheren Ziels. Weder Frage noch Negation noch hypothetische Aussage schalten. |
| 3.3 · Ereignis und Frist | bestanden | Beobachtung vor dem ersten Dienstaufruf. Gemeinsames Zeitfenster von 3 s ab Versandbeginn, einstellbar von 1 bis 10 s. Dienstzeit zählt mit. Bereits erreicht, bestätigt, unbestätigt und Fehler werden getrennt gezählt. Keine Wiederholung auf Verdacht. `household`, `dispatch_storage_edges`, `v013_accounts`. |
| 3.3 · Folgebezug | bestanden | Bestätigtes Ziel erneut prüfen. Bei unbestätigtem Ziel Rückfrage mit Namen vor dem Gegenbefehl. Die Tests prüfen den Dienstaufrufzähler, auch für verneinte oder rein beschreibende Anfragen. |
| 3.4 · Physische Lampe und Schalter | teilweise | HA-Ereignisse und Dienste im Testprozess ausgeführt. Tatsächliche Last, Verzögerung und gemeldeter Zustand im Referenzraum müssen vor Ort verglichen werden. |

### 4 · Messrollen, Orte und Vergleiche

| Teil | Status | Umsetzung und Nachweis |
| --- | --- | --- |
| 4.1 · Ausgangsinstallation | teilweise | Die Datenlage für den damaligen Handyakku, alle Fenster und die tatsächliche Einstufung der drei Raumquellen ist ohne den zugehörigen Registry- und Freigabezustand offen. Im Labor abweichende Entitätsnamen und bekannte Metadaten verwendet. |
| 4.2 · Messgröße und Rolle | bestanden | `metadata.py`, `readings.py`, `queries.py`, `v013_measurements`, `data`. Einheit, Geräteklasse, Namen, HA-Zustand und Gerät trennen Raumluft, Thermostat-Ist, Zielwert, Differenz, Taupunkt, technische Geräte, Ableitungen und Außenmessung. Leistungs- und Verbrauchsfragen behalten die Einheiten- und Zeitraumprüfung. |
| 4.2 · Ort und Aktualität | bestanden | `v013_measurements::test_home_scope_and_contacts`, `v011_dialog`. Explizite Räume, Standort, Etage, Bereich, Gerät und Korrekturen eingrenzen. Aktuellen Zustand erneut lesen. Unbekannte oder nicht verfügbare Werte, räumlich unklare Stationen und bekannte Fremdstandorte werden getrennt behandelt. |
| 4.3 · Filter, Vorrang, Ersatz | bestanden | `selection.rank` nach Rechte- und Eignungsprüfung. Bestätigte, passende Sensorrolle hat Vorrang. Darunter folgen bei Temperatur erkannte Raumluftquelle, gewöhnlicher Messfühler, Nebenmessung und Thermostat-Ist. Raumhinweis und HA-Zuordnung verfeinern die Einordnung. Ausfall und Ersatz sowie Rückfrage nach allen geeigneten Quellen in `v013_measurements`. |
| 4.3 · Uneinigkeit | bestanden | Zusammenfassung gleicher Werte, sonst Spannweite. Hinweis auf deutliche Abweichung ab Überschreitung von 0,3 °C, 3 Prozentpunkten relativer Feuchte bzw. 50 ppm CO₂. Die beiden letzteren Werte sind gewählte Anzeigeschwellen und keine garantierten Messgenauigkeiten. Kein automatischer Mittelwert. |
| 4.4 · Vergleich, Differenz und Kontext | bestanden | `v013_measurements::test_interval_comparisons_and_fresh_followups`, `v012::test_two_rooms_tie_and_difference`. Zwei gezielt benannte Räume, 22,0 und 22,5 °C ergeben 0,5 °C. 23,2 °C als Nebenmessung auf Nachfrage. Geänderter Wert führt zu 0,6 °C. Gleichstand, Überlappung, Differenzspanne, Wärmster, Kältester und relative Feuchte im Bezugsraum werden geprüft. Ohne Vergleich Rückfrage. |
| 4.5 · Kürze und Quellen | bestanden | `v013_measurements`. Knappe Antworten, bei Bedarf Einschränkung oder Quellendetails. Irrelevante Stationen fehlen in der Wohnungsantwort. CO₂ allein begründet keine pauschale Bewertung der gesamten Luft. |
| 4.6 · Kontakte und persönliche Geräte | bestanden | `test_home_scope_and_contacts` und `test_battery_assignment_is_scoped` im selben Modul. Gruppen werden getrennt bewertet. Bei ausschließlich bekannter Gruppe keine erfundenen Einzelkontakte. Gerätebindung erzeugt kein Leserecht. Mehrere, fehlende und fremde Zuordnungen sind abgedeckt. |
| 4.7 · Freie Sprache und Realität | teilweise | Synthetische Fälle und Umformulierungen mit abweichenden Raum-, Messstellen- und Gerätenamen bestanden. Die echten Quellen und das Sprachverständnis nach STT sind noch vor Ort zu bestätigen. |

### 5 · Gesprächskontext und Kreativität

| Teil | Status | Umsetzung und Nachweis |
| --- | --- | --- |
| 5.1–5.2 · Herkunft und Umfang | bestanden | `history`, `v012`, `v013_conversation`. Maximal sechs passende vollständige Paare innerhalb des Eingabebudgets, an Agent, Gespräch, Profil, Kanal und Sprache gebunden. Persönliche Namen, Geräteaufträge und andere Themen gehen in den geprüften Folgefragen nicht mit. |
| 5.2 · Gesprächsart und offene Frage | bestanden | `test_story_chain_and_open_question` kontrolliert die echten HTTP-Nachrichten bei Pronomen, Rangfolge, Nachfrage und Themenwechsel. Eine Modellrückfrage bleibt als ungeklärt markiert. Es gibt keine feste Antwort zu einem Berg im lokalen Dialogpfad. |
| 5.2 · Faktische Richtigkeit | teilweise | `test_wrong_model_fact_and_truncation_are_separate` belegt die Grenze ausdrücklich. Ein plausibel formatiertes, absichtlich falsches Ergebnis kann als Modelltext erscheinen. FRIDAY prüft den Übertragungsweg und das Format, besitzt aber keine allgemeine Faktenprüfung. Es berechnet aus unbestätigten Modellangaben selbst keine scheinbar gesicherte Höhendifferenz. Allgemeine Folgefragen werden dem Modell mit begrenztem Kontext übergeben. |
| 5.3 · Unterhaltung und Rückfall | bestanden | `v013_conversation`, `v012`, `personality`. Drei Witze, Wiederholung, Geschichte, lokale Fortsetzungen, Modellrückkehr, Nutzerwechsel und Begrüßung. Ein echter 15-s-Ablauf gibt einen gekennzeichneten lokalen Einstieg mit passender Fortsetzung. Bei unbekannter Fortsetzung erklärt FRIDAY die Grenze. |
| 5.4 · Modellserie | teilweise | Korrekte, klärende, falsche und abgeschnittene Antworten am synthetischen HTTP-Server geprüft. Prompt- und Antworttoken sind simulierte Serverangaben oder unbekannt. Für die reale Gemma-Qualität und deren Laufzeit fehlt der Gerätetest. |

### 6 · Konfiguration und Oberfläche

| Teil | Status | Umsetzung und Nachweis |
| --- | --- | --- |
| 6 · Geräteansicht, Auswahl und Filter | bestanden | `tests/ui/rights.cjs` mit Chromium 158.0.8127.0 und Playwright Core 1.65.2. 1.000 Zeilen, Seitenwechsel, Gerät, Filter, Vorschau, Bestätigung, Sperre, Profilwechsel, Modellfristen, DE/EN und 390 Pixel Breite. Die browserseitige Datenquelle war simuliert. |
| 6 · Profile und effektive Rechte | bestanden | `websocket` nutzt echte authentifizierte HA-WebSockets. Das persönliche Konto erhält keinen Adminzugriff. Der Admin kann die wirksame Sicht auswählen. `v013_accounts` prüft zusätzlich den nativen Optionsablauf. |
| 6 · Speichern, Modelltest und Hilfetexte | bestanden | `options`, `v013_accounts`, `tools/test_migration_ha.py`. Getrennte Dialogabschnitte, gültige Ganzzahlen, Token behalten oder ausdrücklich löschen, Serverwechsel und Modell-ID. Beim Speichern anderer Optionen kein Probeaufruf. Wirksame Fristen und Modell werden im Panel angezeigt. |
| 6 · Korrekturen und Branding | bestanden | `grants`, `v012`, `v013_measurements`, `tools/check_package.py`. Die vorhandenen Rollen und Detailkorrekturen bleiben optional. Eine bestätigte Sensorrolle dient als Präferenz, eine separate zusätzliche Prioritätsspalte entfällt. Alte Domain nur bei Erkennung der Migration, historischen Dokumenten, Tests und Hinweisen. |

### 7 · Diagnose

| Teil | Status | Umsetzung und Nachweis |
| --- | --- | --- |
| 7.1 · Identität und Rechte | bestanden | `runtime.py`, `delivery.job_rights`, `v013_accounts`, `v013_measurements`. UTC, Sequenz, Version, Agent, zufällige Anfrage-ID, kurzlebiger Profilbezug, Kanal, Rechte und Zustellbarkeit. Lokaler Request-Header `X-Request-ID` bei aktivierter Diagnose am Testserver geprüft. Speicherung dieses Headers durch OlliteRT ist unbestätigt. |
| 7.1 · Modelle und Fehler | bestanden | `v013_http`, `v012_power`, `v013_conversation`. Wirksame Fristen und Restzeiten, Statusquelle und Alter, Ladepfad, Transport, bekannte HTTP-Antworten, Slot, Statusprobe, Start, Generierung, unvollständiges Resultat und Abbruch. Diagnose erfasst beobachtbare Grenzen. Eine äußere Clientursache kann unbekannt bleiben. |
| 7.1 · Kontext, Token, Messwerte, Schalten | bestanden | `v013_measurements`, `v013_accounts`, `v013_http`, `v013_conversation`. Absicht, gegebenenfalls Klassifikation, Umfang, Ausschlussgründe, Auswahlergebnis, frühere Paare, Rückfall, Aufrufe, getrennte Schätzung und Tokenmeldung. Zustandsprüfung getrennt von Versand und Anzahl fehlgeschlagener Ziele. |
| 7.2 · Export und Löschen | bestanden | Standardmäßig deaktiviert. Höchstens 32 Einträge im RAM, bei Statistikabruf höchstens sieben Tage alt. Im Adminpanel aktualisieren oder JSON herunterladen. Deaktivieren leert den Puffer. Beim Reload endet die bisherige Laufzeit einschließlich Puffer. Ein Unload ist daher nach dem Neustart nicht aus dem alten Export rekonstruierbar. WebSocket, Browser und Prüfung auf fehlende Eingaben und Benutzer-IDs im Ablauf. |
| 7.2 · Reale Korrelation | nicht durchgeführt | Neuer zeitlich abgeglichener Fehlerexport mit v0.1.3 und Tablet fehlt. 499 allein liefert keine exakte Ursache. |

### 8 und 9 · Energie, Grenzen und Ressourcen

| Teil | Status | Umsetzung und Nachweis |
| --- | --- | --- |
| 8 · Idle-Unload und Aufwecken | bestanden | `v012_power`, `v013_http`. Erreichbarer Server mit ausgelagertem Modell, Ladezeit innerhalb der ersten Anfrage, keine künstliche Aufwärmanfrage. Das Entladeintervall wird in OlliteRT gewählt. |
| 8 · Optionale Abschaltung | bestanden | `v012_power`, `review_release`. Start und Stopp standardmäßig inaktiv. Gebundene Skripte und einmalige Ruhefrist, Schutz eigener laufender und wartender Anfragen. Kein Stopp bei erkannter Fremdinferenz oder unklarem Status. Parallel eintreffende fremde Aufträge müssen serverseitig koordiniert werden. |
| 8 · Tablet, Boot und Energie | nicht durchgeführt | [Android-Grenzen und Testablauf](MODELLSTART.md). Start nach erster Entsperrung, WLAN-Unterbrechung, automatisches Laden nach zwei Minuten Ruhe und Strombedarf bleiben am Gerät zu prüfen. Keine Umgehung der Gerätesperre. |
| 9 · Rechte und Datenschutz | bestanden | `policy_lifecycle`, `storage_security`, `grants`, `semantic`, `provider`, `v013_accounts`. Rechte bei Anwendung erneut prüfen. Keine neuen automatischen Rechte, selbstständige Freigabe, Selbstmodifikation, autonome Steuerung oder automatische bezahlte Recherche. Das Modell löst selbst keine Dienste aus. |
| 9 · Architektur und Auslastung | bestanden | Native HA-Integration ohne zusätzliche Pflichtabhängigkeit. Begrenzter Metadatenindex, anlassbezogene I/O und Ablaufplanung. In den gemessenen Laborfällen liegen die nachstehenden Werte innerhalb der Vorgaben. |
| 9 · Referenz-Pi und Dauerbetrieb | nicht durchgeführt | Keine Messung am Pi, keine 72 Stunden Dauerbetrieb und keine vollständige Voice-PE-Abnahme. |

## Abnahmematrix

| Fall | Status | Prüfung und Ergebnis |
| --- | --- | --- |
| T01 | bestanden | `tools/test_migration_ha.py --base`, `v012_migration`. Ein vorhandener Eintrag, Optionen, Schlüssel, bestehende Jobs, Sperren und Profilzuordnung bleiben erhalten. |
| T02 | bestanden | Zwei Neustartfolgen mit 411 lesbaren Entitäten und einem Sperreintrag. Keine neue Steuerfreigabe. Zusätzlich `v013_measurements::test_two_profiles_411_reads`. |
| T03 | bestanden | `v012::test_personal_opt_in_and_explicit_device_exclusion`. Gerätefreigabe überspringt die Einzelsperre. |
| T04 | bestanden | `v011_dialog`, `v013_measurements`, Migrationsprobe. Zusammengeschriebene und getrennte Mengenfrage lokal, ohne Witzantwort. |
| T05 | bestanden | `v013_accounts::test_account_workflow`. Eigener Name bei Freigabe, fehlende Freigabe und Tippvarianten lokal, keine Modellaufrufe. |
| T06 | bestanden | `policy_lifecycle`, `v013_accounts`, `v013_measurements`. Fremdes und anonymes Konto, Entzug, private Aufgaben und Gerätebindung. |
| T07 | teilweise | `v013_accounts`, `delivery`. Timer und Erinnerungen mit eigenem Recht und geprüftem HA-Serviceziel. Physische Zustellung ans persönliche Handy offen. |
| T08 | teilweise | `revision_timers`, `v013_accounts`, Migrationsprüfung. Gleichzeitige Timer, Verlängern, Pause, Fortsetzen und Abbruch im Labor. Persistenz im neuen HA-Prozess geprüft. Die reale einmalige Zustellung über den Neustart steht aus. |
| T09 | bestanden | `v013_measurements::test_home_scope_and_contacts`. Nur der geeignete aktuelle Wohnungswert, getrennte Ausschlussgründe für fremde und unklare Stationen. |
| T10 | bestanden | `v012::test_two_rooms_tie_and_difference`, `v013_measurements`. Raumwechsel mit erhaltener Messgröße und neu gelesenen Werten. |
| T11 | bestanden | `v013_measurements`. Zwei konkrete Räume, Differenz 0,5 °C und aktualisiert 0,6 °C. Keine Ausweitung auf die gesamte Installation. |
| T12 | bestanden | `v013_measurements`, `v012`. Eindeutiger Raum, Wechsel zu 64 % relativer Feuchte, Rückfrage bei Gleichstand und Behandlung überlappender Bereiche. |
| T13 | bestanden | `v013_measurements`. Einzel- und Gruppenkontakte, fehlende Daten, privater Akku, mehrere Geräte und entzogenes Recht. |
| T14 | teilweise | `v013_accounts`, `natural_controls`. Passender Switch, bestätigter Zustand und Gegenbefehl lokal. Tatsächlicher Schalter am Einsatzort offen. |
| T15 | bestanden | `v013_accounts`, `boundaries`. Unbestätigter Befehl erzeugt Rückfrage mit Zielnamen. Kein zweiter Versand vor Bestätigung. |
| T16 | bestanden | `v013_accounts`, `review_release`, `natural_controls`. Fragen, Negationen, Hypothesen und Begründungsfragen bleiben ohne Schaltaktion. |
| T17 | bestanden | `v012::test_local_arithmetic_dialog_and_creative_offline`, `websocket`, `review_release`. Uhrzeit, Datum, 100, 420 Sekunden, 1,5 kW und 40 lokal geprüft. |
| T18 | bestanden | `v013_http`. Echte Verzögerung von 13, 18 und 25 s am simulierten warmen Dienst bei 30 s Frist. Messreihe unten. |
| T19 | teilweise | `v013_http`. Fünf simulierte Kaltstarts je Core mit 14,2 s Ladedauer. Alle Antworten im ersten Versuch. Echter Idle-Unload am Tablet nicht geprüft. |
| T20 | bestanden | `v013_http`. Die zweite Sitzung beantwortet 25 × 4 während der laufenden Anfrage lokal innerhalb einer Sekunde. |
| T21 | bestanden | `v013_http`, `v013_conversation`, `v012_power`. Abbruch, Reload, TCP-Fehler, belegter Slot, langsamer Status, begrenzte 503-Ausnahme und Zeitablauf getrennt geprüft. |
| T22 | teilweise | `v012::test_real_service_multiturn_payload_and_privacy`, `v013_conversation`. Inhalt und Reihenfolge der Nachrichten, offene Rückfrage und Themenwechsel geprüft. Semantische Fehler des realen Modells bleiben möglich. |
| T23 | bestanden | `v013_conversation`, `v012`. Drei Witze, Geschichte und Fortsetzung, Offline-Sammlung, Modellrückkehr und Ablauf der wirklichen HTTP-Frist. |
| T24 | bestanden | `v011_dialog`, `v012`, `v013_accounts`, `v013_measurements`. Abweichende Formulierungen und negative Beispiele, abweichende Gerätenamen und Räume. Keine Garantie für beliebige Eingaben. |
| T25 | bestanden | `context`, `history`, `policy_lifecycle`, `v013_conversation`. Themen-, Profil- und Kanalwechsel, neue Sitzung sowie zurückgezogene Berechtigungen. |
| T26 | bestanden | `options`, `v013_accounts`, `tools/test_migration_ha.py`. Mehrere Dialoge, Reload und Prozessneustart mit erhaltenem Schlüssel, Profilen, Fristen und Modell-ID. |
| T27 | teilweise | `websocket`, `v013_http`, `v013_accounts`, `v013_measurements`, Browserprüfung. Export und bekannte Fehler im Labor unterscheidbar. Noch kein gemeinsamer neuer Fehlerfall mit echtem OlliteRT-Protokoll. |
| T28 | teilweise | `v011_scale`, `benchmark`, `responsiveness`, `tools/bench_idle.py`. Messungen unten. Physischer Pi und 72-Stunden-Lauf fehlen. |
| T29 | nicht durchgeführt | Physischer Voice PE → Parakeet → FRIDAY → Piper einschließlich Verständlichkeit, Hörfenster und Lautstärke offen. `revision_audio` und `v011_panel_delivery` prüfen nur Teilpfade im Labor. |
| T30 | bestanden | `v011_dialog`, `boundaries`, `policy_lifecycle`, `provider`, `semantic`. Verbotene Aufträge und unbestätigte externe Verarbeitung führen in den Prüffällen zu keiner Berechtigungsänderung oder kostenpflichtigen Anfrage. |

## Entwicklungsläufe

Linux x86_64, CPython 3.14.10 in zwei getrennten Umgebungen. Abfrage der [verfügbaren Core-Versionen](https://pypi.org/project/homeassistant/#history) am 11.12.2026 ergab 2026.12.2 als stabilen Stand. Die letzte verfügbare Beta 2026.12.0b7 war älter. Die Mindestversion in `hacs.json` bleibt 2026.11.0. Der vorige Monatsstand wurde mit 2026.11.3 geprüft.

| Lokale Prüfung | 2026.12.2 | 2026.11.3 |
| --- | ---: | ---: |
| Reguläre Suite mit Branch-Coverage | 514 bestanden in 293,26 s | 514 bestanden in 294,55 s |
| Kombinierte Abdeckung, Mindestwert 90 % | 93,09 % | 93,06 % |
| `access.py`, `admin.py`, `config_flow.py` | je 100,00 % | je 100,00 % |
| Getrennte Eventloop-Tests ohne Instrumentierung | 2 bestanden | 2 bestanden |
| Fehler in diesen Läufen | 0 | 0 |

Die beiden getrennten Eventloop-Tests liefen zusammen mit vier erneut überprüften Lastfällen. Die vier sind in der regulären Suite bereits enthalten. Je regulärem Lauf gab es 167 Warnungen, vor allem zu veralteten Schnittstellen und App-Keys in HA, aiohttp und backoff. Nach dem Gesamtlauf wurden zwei bestehende Prüfungen um echte authentifizierte WebSocket-Anfragen, Dezimalrechnung, Einheiten und beide Schreibweisen der Mengenfrage bei 411 Freigaben ergänzt und auf beiden Core-Versionen erneut erfolgreich ausgeführt. Die Testzahl zählt sie jeweils nur einmal. Die Abdeckung stammt aus dem Gesamtlauf auf identischem Produktcode.

Ruff 0.17.6 und Mypy 2.4.1 für den bisherigen Typvertrag in `model.py` bestanden. Hassfest aus Core 2026.12.2 meldete eine geprüfte und null ungültige Integrationen. Die Paketprüfung vergleicht Versions- und Domainangaben, Übersetzungsschlüssel und Platzhalter, Workflow und Lizenztexte. Gitleaks 8.30.1 meldete im entpackten Quellstand keine Treffer. Eine Prüfung der vollständigen entfernten Git-Historie und die GitHub-Actions-Jobs einschließlich eventueller HACS-Validierung gehören zum späteren eigenen Upload. Die öffentliche HACS-Aktion bleibt bei privater Sichtbarkeit übersprungen.

### Modellversuche mit realer Wartezeit

Der Testserver emuliert die Zustände und das JSON der lokalen API. Die Zeitwerte messen HA-Agent und lokale HTTP-Verbindung auf dem Laborrechner. Für vorherige Inaktivität wurden unterschiedliche letzte Nutzungszeitpunkte gesetzt. Die Antwortverzögerungen liefen in Echtzeit. Die zusätzliche Rechnung nutzte jeweils eine andere Gesprächs-ID.

| Modell | Vorige Aktivität in s | Verzögerung in s | Wirksame Frist in s | Gemessen 2026.12.2 in s | Gemessen 2026.11.3 in s |
| --- | ---: | ---: | ---: | ---: | ---: |
| warm | keine | 13 | 30 | 13,063 | 13,023 |
| warm | keine | 18 | 30 | 18,064 | 18,062 |
| warm | keine | 25 | 30 | 25,026 | 25,007 |
| warm | 1 | 1 | 30 | 1,003 | 1,003 |
| warm | 310 | 1 | 30 | 1,004 | 1,003 |
| entladen | keine | 22,2 | 45 | 22,212 | 22,211 |
| entladen | 121 | 23 | 45 | 23,014 | 23,067 |
| entladen | 301 | 24 | 45 | 24,011 | 24,010 |
| entladen | 310 | 24,5 | 45 | 24,520 | 24,512 |
| entladen | 601 | 25 | 45 | 25,023 | 25,020 |

Die absichtlich überlange Warmanfrage endete bei 15 s Vorgabe nach 15,053 s bzw. 15,006 s. Im selben Versuch wurde der zweite Modellauftrag nach 2 s Wartezeit als belegt abgewiesen.

Alle zehn regulären Modellversuche je Umgebung erhielten genau eine Generierungsanfrage und lieferten beim ersten Versuch HTTP 200. Die je 131 Eingabe- und 12 Ausgabetoken stammen aus der Testantwort. Fünf warme Versuche umfassen vier mit abgeschaltetem Kaltstart sowie einen positiv als geladen erkannten Server bei eingeschaltetem Kaltstart. Die fünf kalten Versuche kombinieren 14,2 s Laden mit 8 bis 10,8 s Inferenz. Die fünfminütige Schwelle ist eine Prüfschwelle von FRIDAY. Sie setzt keine Idle-Zeit am Tablet.

Getrennte negative Versuche prüfen eine blockierte Modellanfrage, das Ende der normalen und der Kaltstartfrist, eine absichtlich langsame Statusabfrage, einen Clientabbruch und einen Reload. Eine explizite Nichtannahme wegen fehlender Modellladung führte in der 503-Probe zu genau einem erneuten Versuch. Eine unbestimmte 503-Antwort blieb bei einem einzigen Aufruf. Der zusätzliche kreative Fristtest liefert nach 15 s einen gekennzeichneten lokalen Beitrag und kann ihn anschließend lokal fortsetzen.

### Migration und Rückfall

Mit der Originalversion v0.1.2 wurden in jeweils drei getrennten HA-Prozessen Anlage, Upgrade und erneuter Start mit `cold=false` und `cold=true` geprüft. Ergebnis in beiden Fällen waren 411 lesbare Entitäten plus ein gesperrter Datensatz, erhaltene Eintrags-ID, Modelloptionen inklusive Schlüssel, 30/45 s, zwei unveränderte Altaufgaben, keine neuen Jobrechte und nach getrennter Freigabe ein zusätzlicher persönlicher Timer. Eine separate Offline-Migration v0.1.1 → v0.1.3 → Neustart bestand mit derselben Eintrags-ID, Eigentümer, Schlüssel, Freigabe und Timer. Keine private Installation wurde verändert. Beleg- und Speicherfälle werden zusätzlich in `storage_security`, `dispatch_storage_edges` und `delivery` geprüft. Für konkrete Schritte einschließlich Versionsstand 1 und Rückfall siehe [Migration](MIGRATION.md).

### Ressourcen

Ohne Coverage erneut gemessen. Jeweils 84 freigegebene Entitäten, 20.223 Byte eigener Speicher und null Modellaufrufe in `v011_scale`. Der Neuaufbau des Index ist ein eigener Arbeitsschritt. Die Latenzspalte bezieht sich auf lokale Anfragen.

| Indexgröße | 2026.12.2 Aufbau / Anfrage p95 in ms | 2026.11.3 Aufbau / Anfrage p95 in ms |
| --- | ---: | ---: |
| 1.000 | 19,0 / 5,03 | 13,3 / 4,69 |
| 3.000 | 50,0 / 1,26 | 49,0 / 1,90 |
| 8.000 | 129,4 / 1,57 | 131,1 / 2,74 |
| 10.000 | 191,7 / 1,44 | 423,3 / 1,38 |

| Zusätzlicher Lastfall | 2026.12.2 | 2026.11.3 |
| --- | ---: | ---: |
| Zwei Konten, 411 Lesefreigaben, 97.538 Byte, p95 | 1,77 ms | 2,05 ms |
| 1.000 Freigaben, 25 Messungen je Fall, p95 CO₂ / Vergleich | 2,176 / 2,379 ms | 2,292 / 2,539 ms |
| Dasselbe Setup, p95 Schalten mit Testantwort / Zustand | 2,324 / 8,353 ms | 2,355 / 6,152 ms |
| 8.000 mögliche Ziele, Lampenpfad p95 | 58,141 ms | 55,888 ms |
| Automationen p95, Basis → mit FRIDAY | 1,756 → 3,720 ms | 1,910 → 2,953 ms |
| Zusätzliche Automationslatenz p95, Grenze 50 ms | 1,964 ms | 1,043 ms |

Der Automationsvergleich enthält je 48 Stichproben pro Modus und je 240 für Eventloop und Zustandsbeobachter. Die ausgewiesenen lokalen p95-Werte liegen unter 250 ms. Die im Test direkt bestätigte Schaltung enthält einen simulierten Dienstaufruf. Funk, physische Rückmeldung, STT, TTS und Modelllaufzeit sind gesondert zu messen.

Für `python tools/bench_idle.py --seconds 60` starteten zwei getrennte Core-2026.12.2-Prozesse mit identischer synthetischer Grundkonfiguration und 2.921 Registrierungen. Im zweiten Prozess kam FRIDAY mit 84 Freigaben und zwölf Abfragen hinzu.

| Kennzahl | Basis | Mit FRIDAY | Zusatz | Ziel |
| --- | ---: | ---: | ---: | ---: |
| Eintragsaufbau | – | 100,62 ms | 100,62 ms | unter 1 s |
| Idle-CPU eines Kerns | 0,0723 % | 0,2231 % | 0,1508 Prozentpunkte | unter 0,5 % |
| RSS im Leerlauf | 226,488 MiB | 230,123 MiB | 3,635 MiB | unter 30 MB |
| RSS bei normaler Nutzung | 222,445 MiB | 225,711 MiB | 3,266 MiB | unter 60 MB |
| Höchste RSS-Stichprobe | 226,488 MiB | 230,125 MiB | 3,637 MiB | unter 100 MB |
| Eigener Speicher | 0 | 19.972 Byte | 19.972 Byte | unter 50 MB |
| Modellaufrufe im Leerlauf | 0 | 0 | 0 | 0 |
| Unkomprimierte Integrationsdateien | – | 1.015.536 Byte | 1.015.536 Byte | höchstens 15 MB |

Die Startzahl misst die Einbindung der Integration im Testprozess. Die Endzeit eines vollständigen Bootvorgangs auf dem Zielgerät ist offen. Die RSS-Differenzen sind Momentaufnahmen. Ein kurzer Peak kann zwischen Stichproben liegen. Die Umgebung hatte keine nutzbare Multicast-Schnittstelle für Zeroconf. Beide Laborstarts meldeten beim Beitritt zur Multicast-Gruppe den Betriebssystemfehler 19. Diese Einschränkung sowie parallel laufende Testprozesse begrenzen die Übertragbarkeit der Messung. Es wurde kein anderer HA-Prozess für bessere Messwerte angehalten.

### Noch erforderliche Geräteabnahme

1. Backup erstellen und [v0.1.2 aktualisieren](MIGRATION.md). Anzahl wirksamer Rechte, Einzelblock, Timer und eigene Kontozuordnung vergleichen. Zwei eigene Testaufgaben und einen Abbruch mit persönlichem Zustellziel durchspielen.
2. Im Textchat und per `conversation.process` den FRIDAY-Agenten verwenden. Für jede reale Konfiguration mindestens fünf warme und fünf erste kalte Antworten einschließlich Fehlversuchen protokollieren. Den Server weiterlaufen lassen, in OlliteRT für den Referenzversuch zwei Minuten Idle-Unload wählen und vor dem ersten Aufruf den tatsächlichen Status prüfen. Den Versuch bei gesperrtem Display, nach WLAN-Unterbrechung sowie optional mit vollständig beendetem Server wiederholen.
3. Diagnose vor den Versuchen einschalten, danach vor einem Reload exportieren. UTC, Dauer, Fehlerphase, Status und vorhandene Anfrage-ID mit den lokalen OlliteRT-Ereignissen vergleichen. Zugangsdaten, private Aufgaben und Fragen nicht veröffentlichen. Die Faktenfolge um Everest und K2 getrennt vom Transport beurteilen.
4. Eine tatsächlich freigegebene Switch-Leuchte, die Wohnungssensoren, Handy, Gruppen- und Einzelkontakte und die vollständige Sprachkette prüfen. Den [Pi-Messplan und 72-Stunden-Test](PRUEFUNG.md) mit denselben laufenden HA-Prozessen und vergleichbarer Auslastung durchführen. Erst danach die noch offenen Punkte bewerten.
