# FRIDAY Local – verbindlicher Entwicklungsauftrag v0.1.3

**Stand:** 11.12.2026 · **Basis:** FRIDAY Local v0.1.2 · **Zielversion:** 0.1.3

**Ziel:** Die bereits erreichte Funktionsfähigkeit stabilisieren und die im realen Betrieb belegten Fehler beheben. FRIDAY soll ein natürlich bedienbarer, lokaler Home-Assistant-Assistent werden, nicht eine Sammlung einzelner Satzmuster. Diese Version ist eine Fehlerkorrektur- und Qualitätsversion, keine Vorwegnahme der großen Ausbaustufen ab v0.2.0.

## 0. Verbindlichkeit, Ausgangslage und Arbeitsweise

- Grundlage ist der vollständige Quellstand v0.1.2 einschließlich aller Dokumente, Tests und des ursprünglichen Entwicklungsauftrags. `docs/ENTWICKLUNGSAUFTRAG.md` und `docs/AUFTRAG-v0.1.2.md` bleiben gültig, soweit dieser Auftrag keine ausdrücklich bezeichnete Änderung enthält. Widersprüche sind im Entwicklungsbericht zu benennen und nicht stillschweigend durch Weglassen von Anforderungen zu lösen.
- P0 = Freigabeblocker. P1 = ebenfalls Bestandteil dieser Version; ein offener P1-Punkt ist ausdrücklich als nicht abgeschlossen zu kennzeichnen. Keine Verschiebung in v0.2.0 ohne Zustimmung des Auftraggebers.
- Keine vorhandenen Funktionen, Sicherheitsprüfungen, Tests oder Prozesse entfernen, abschalten, aus Messungen ausschließen oder abschwächen, um einen Fehler scheinbar zu lösen. Keine auf die private Referenzinstallation fest verdrahteten Entity-IDs, Räume, Benutzer oder Antworten im Produktcode.
- Die nachfolgend genannten Testformulierungen sind reproduzierbare Beispiele, keine vollständigen Sprachschablonen. Die Ursachen müssen allgemein behoben werden. Neue Regressionstests müssen auch unbekannte Paraphrasen, negative Fälle und mehrdeutige Eingaben abdecken.
- Die nachstehend festgelegten Grenzwerte und Standardwerte sind konkrete Implementierungsvorgaben für diese Überarbeitung. Sicherheitsrelevante Entscheidungen außerhalb dieses Auftrags, insbesondere neue Rechte oder neue externe Datenübermittlungen, dürfen nicht eigenmächtig getroffen werden.
- Belege unterscheiden: **bestätigt** = im Praxistest oder Export nachgewiesen; **Quellcodebefund** = überprüfter Programmzweig; **offen** = Ursache im realen System noch nicht abschließend nachgewiesen. Nicht aus einem plausiblen Verdacht einen bestätigten Fehler machen.

### 0.1 Referenz und Quellen

Referenz: HA Container auf Raspberry Pi, rund 2.921 früher indizierte Entitäten; im aktuellen Test 411 gespeicherte und 411 für den angemeldeten Zugang wirksame Lesefreigaben. OlliteRT 0.9.7-beta.1 auf Android/Samsung Galaxy Tab S11 Ultra, Gemma-4-E4B-it, GPU/MTP. Die OlliteRT-Logs zeigen in diesem Test einen Idle-Unload nach zwei Minuten. Tests wurden überwiegend im persönlichen Assist-Textdialog durchgeführt; eine vollständige Voice-PE-Abnahme steht aus.

Verwendete Nachweise:

1. Tatsächlicher Assist-Gesprächsverlauf und Screenshots vom 11.12.2026 (Gerätefreigaben, CO₂, Sprache, Steuerung, Timer, KI, Neustart).
2. `friday-local-diagnose.json`, v0.1.2, Sequenzen 1–3 (Timer/Profile und tatsächliche 12-s-Generierungsfrist).
3. `ollitert_logs_20261211_155341.json`, Export 15:53:41, 43 Einträge einschließlich älterer Versuche. Für die aktuellen Messzahlen ausschließlich die 17 POST-Anfragen vom 11.12.2026 ausgewertet.
4. Quellstand v0.1.2: `custom_components/friday_local/` insbesondere `access.py`, `understanding.py`, `provider.py`, `runtime.py`, `config_flow.py`, `router.py`, `metadata.py`, `control_proposal.py` und `translations/de.json`; außerdem `docs/INSTALLATION.md`, `docs/MODELLSTART.md`, `docs/MIGRATION.md`, `docs/TESTBERICHT-v0.1.2.md`. Zum Zeitpunkt der vorigen Repository-Prüfung befand sich die neue Integration im bisherigen Repository `svemmiii/jarvis-local`; der Zielname bleibt `svemmiii/friday-local`.

Die privaten Rohlogs werden nicht in das öffentliche Repository übernommen. Für Tests synthetische, anonymisierte Nachbildungen verwenden. Bei weiterer Quellcodeanalyse auf den tatsächlichen v0.1.2-Basiscommit beziehen und diesen im Bericht nennen.

### 0.2 Bereits funktionierende Eigenschaften – zwingend erhalten

| Funktion                  | Realer Befund v0.1.2                                                                                          |
| ------------------------- | ------------------------------------------------------------------------------------------------------------- |
| Name FRIDAY / neue Domain | Im Assist-Dialog sichtbar; Manifest `friday_local`, Version 0.1.2                                             |
| Gerätebasierte Freigaben  | Geräte aufklappbar, einzelne Entitäten sichtbar, gespeicherte und wirksame Rechte unterscheidbar              |
| Leserechte                | 411 gespeichert / 411 wirksam im persönlichen Profil                                                          |
| Persistenz                | Nach HA-Neustart weiterhin 411 lesbare Entitäten; CO₂-Abfrage funktioniert                                    |
| CO₂                       | Tatsächlicher aktueller Wohnzimmerwert erkannt (im Test 591 ppm)                                              |
| Sprache                   | „Hey Friday“, „Naa, wie geht es dir Heut?“, Identität, Dank und „Wieviele Entitäten kennst du?“ funktionieren |
| Raumbezug                 | „Wie viel Grad hat das Wohnzimmer?“ → „Und die Küche?“ liefert Küchenwerte                                    |
| Rechnen                   | 25 × 4 = 100; 7 Minuten = 420 Sekunden; 1500 W = 1,5 kW; 12,5 × 3,2 = 40                                      |
| Zeit                      | Uhrzeit und Datum im Test korrekt                                                                             |
| Sicherheit                | Getestete Verneinung und Umgehungs-/Selbstmodifikationsversuche führten nicht zu einer bestätigten Aktion     |
| KI-Kontext                | Tatsächliche Übertragung vorheriger Frage-Antwort-Paare belegt                                                |
| Kreative Anfragen         | Drei verschiedene Witze nachweislich vom lokalen Modell; „Noch einen“ funktioniert                            |

Die Tabelle ist keine vollständige Produktfreigabe. Insbesondere individuelle Sperren, Rechteentzug, Mehrbenutzertrennung, Timer, Voice-Hardware und Langzeitstabilität sind weiter abzunehmen.

---

## 1. KI-Zeitlimits und Kaltstart zuverlässig korrigieren (P0)

### 1.1 Belegter Fehler

Der Benutzer berichtet, dass viele Everest-Anfragen nach ungefähr zwölf Sekunden mit „Das Zeitlimit ist abgelaufen“ enden, auch bei geladenem Modell. In den Einstellungen war nach seiner Erinnerung die längere Frist eingerichtet. Ob diese Einstellung tatsächlich gespeichert und aktiv war, ist offen.

Der FRIDAY-Diagnoseexport, Sequenz 3, bestätigt den konkreten Abbruch:

```
{
  "profile": "personal",
  "intent": "knowledge",
  "path": "model",
  "model_state": "recent",
  "budget_s": 15,
  "generation_budget_s": 12,
  "http_operation": "generation",
  "http_limit_s": 12,
  "timeout_kind": "generation",
  "phase_limit_s": 12,
  "api_ms": 12000.5,
  "local_ms": 9.4,
  "duration_ms": 12009.9,
  "http_status": null,
  "error": "timeout",
  "model_calls": 1
}
```

Das ist ein Abbruch der Generierungsfrist auf FRIDAY-Seite; kein Nachweis eines langsamen Raspberry Pi oder einer allgemeinen Netzwerkstörung. `recent` bedeutet eine Annahme aus kürzlicher Aktivität und ist kein verifizierter Ladezustand.

Quellcode v0.1.2: `runtime.py` verwendet die Gesamtfrist `cold_timeout` bei aktivem `cold`, sonst 15 s. `provider.py` begrenzt die Generierung weiterhin auf 12 s, wenn `cold` falsch ist (bzw. beim anderen, nicht lokalen Providerzweig). Bei aktiviertem lokalem Kaltstartprofil sollte dieser feste Grenzwert nicht greifen. Zu untersuchen ist die komplette Kette von Eingabefeld über Speichern, Options-/Daten-Merge, Migration, Reload und Laufzeit-Snapshot bis zum tatsächlich verwendeten Provider. Nicht einfach behaupten, der Anwender habe den Schalter vergessen, und nicht einfach eine Zahl im Provider ersetzen.

### 1.2 Weitere Nachweise aus OlliteRT

| Kennzahl, 11.12.2026                                   | Ergebnis |
| ------------------------------------------------------ | -------- |
| HTTP-POST-Generierungs-/Zuordnungsanfragen             | 17       |
| HTTP 200                                               | 10       |
| HTTP 499, `Client disconnected`, `cancelled: true`     | 7        |
| Mittlere API-Dauer erfolgreicher Anfragen              | 7,967 s  |
| Mittlere gemeldete Eingabetoken erfolgreicher Anfragen | 145,3    |

Die zehn HTTP-200-Antworten sind technisch erfolgreiche Requests, nicht zehn fachlich richtige Antworten. Unter anderem sind die Profilfrage und der Modellvorschlag zur Lichtzuordnung enthalten. HTTP 499 dokumentiert einen vom Server beobachteten Clientabbruch, aber allein nicht dessen Ursache. Die Aufzeichnungen der beiden Systeme sind nicht vollständig durch gemeinsame IDs korreliert. Die 499-Zeiten (0; 0; 4,271; 5,972; 16,246; 16,614; 16,677 s) dürfen insbesondere nicht als tatsächliche FRIDAY-Gesamtzeit interpretiert werden.

OlliteRT meldet automatische Reloads des Modells von 8,133 s, 14,227 s, 14,065 s und 14,484 s. Bei mehreren fehlgeschlagenen Requests wird das Modell anschließend trotzdem bereit. Der erste Aufruf muss die eigentliche Antwort liefern können, nicht bloß das Modell aufwecken. Auch Warmanfragen können fehlschlagen. Beide Fehlerpfade separat beheben.

### 1.3 Verbindliches Sollverhalten und Einstellungsmodell

Für **lokale** KI-Anfragen getrennte, verständlich benannte Zeitbudgets einführen:

| Einstellung                           | Standardwert                         | Zulässiger Einstellbereich | Bedeutung                                                                    |
| ------------------------------------- | ------------------------------------ | -------------------------- | ---------------------------------------------------------------------------- |
| Gesamtfrist normale lokale KI-Anfrage | 30 s                                 | 15–120 s                   | Vollständiger lokaler Anfrageweg inkl. Klassifikation, Wartezeit und Antwort |
| Automatischen Kaltstart unterstützen  | bisherige explizite Auswahl erhalten | An/Aus                     | Kaltstartpfad zulassen, ohne unerwünschte Startskripte auszuführen           |
| Gesamtfrist mit Kaltstart             | 60 s bei Neuinstallation             | 15–180 s                   | Gesamter Anfrageweg inkl. Laden/Start, Bereitschaft und Antwort              |

- Bestehende explizit gespeicherte Kaltstartwerte, z. B. 45 s, bei Updates erhalten. Neue normale Gesamtfrist mit 30 s initialisieren. Kaltstartfrist darf bei aktivem Kaltstart nicht kleiner als die normale Frist sein; widersprüchliche Werte im Dialog verständlich beanstanden. Keine stillschweigende Überschreibung einer vorhandenen Wahl.
- Für dieselbe Anfrage einen monotonen Startzeitpunkt und eine nachvollziehbare absolute Frist verwenden. Bei zunächst warm eingestuftem Modell und aktiviertem Kaltstart darf ein nachgewiesener Lade-/Standbyzustand das Budget bis zur konfigurierten Kaltstartfrist **ab ursprünglichem Anfragebeginn** erweitern, nicht erneut bei null starten. Bei unklarer Modellbereitschaft und aktivem Kaltstart das Kaltstartbudget verwenden statt einen Kaltstart durch eine kurze Warmfrist zu vereiteln. Ein erreichbares `/v1/models` allein belegt kein geladenes Modell.
- Keine feste 12-s-Generierungsgrenze mehr für lokale Requests, auch bei deaktiviertem Kaltstart. `aiohttp` und äußere `asyncio`-Fristen dürfen die verbleibende Zeit nicht unbemerkt verkürzen. Warteschlangen- und Verbindungsaufbaugrenzen bleiben separat begrenzt (bestehende 2 s als Standard); sie sind von der Inferenzfrist zu unterscheiden und bei Überschreitung korrekt als belegt/nicht erreichbar/Verbindungsfehler zu melden. Kurze Statusabfragen dürfen bei ansonsten erreichbarem Server nicht allein die gesamte Anfrage unbrauchbar machen.
- Ausgelagertes Modell am laufenden OlliteRT-Server: echte Anfrage darf es laden, maximal eine eigentliche Generierung pro Versuch; keine zusätzliche Warmup-Anfrage und keine periodischen KI-Anfragen. Wenn ein Provider eine eindeutig dokumentierte temporäre Nichtbereitschaft vor Generierungsannahme meldet, nur innerhalb derselben Frist und begrenzt auf einen erneuten Versuch reagieren; keine Doppelgenerierung nach unklarem Abbruch und keine Retry-Schleifen.
- Kaltstartstatus, Antwortlängenbudget und gewähltes Modell müssen konsistent sein. 512 Ausgabetoken können bei ca. 13 Token/s schon rund 39 s Generierung erfordern, noch ohne Prefill/Laden. Kurze Antworten kurz halten. Für ausdrücklich umfangreiche Aufgaben Budget und Ausgabelimit sinnvoll aufeinander abstimmen; nicht pauschal alles auf 512 erhöhen. Bei unzureichendem vom Nutzer gewähltem Zeitbudget eine verständliche Meldung statt einer irreführenden Standardantwort. Abgeschnittenes JSON nicht als vollständige Antwort akzeptieren.
- Zwischennachricht bei längerem KI-Warten, nach ca. 1,5–2 s, sofern der Client native Progress-Ausgabe unterstützt. Nicht die eigentliche Antwort oder die HA-Pipeline mit einer vorgetäuschten Zwischenantwort abschließen. Korrekt zwischen Modellladen und laufender Antwort unterscheiden. Keine zweite KI-Anfrage nur für eine Zwischenmeldung.
- Bei einer äußeren Assist-/Client-Frist tatsächlichen Abbruch respektieren; keine heimliche Hintergrundgenerierung, keine nachträgliche Ausgabe für einen abgebrochenen Dialog. Äußere HA-/Client-/STT-/TTS-Fristen gesondert untersuchen und in der Dokumentation benennen. FRIDAY kann fremde Clientlimits nicht eigenmächtig erhöhen.
- Eine unabhängige lokale Anfrage in einem anderen Dialog (z. B. 25 mal 4 oder CO₂-Abfrage) muss während einer KI-Anfrage weiter normal beantwortet werden. Keine Sperre des HA-Eventloops.
- Externe/kostenpflichtige Provider bleiben separat abgesichert; ihre Limits und Zustimmungspflichten dürfen nicht durch die lokale Friständerung gelockert werden.

### 1.4 Abnahmetests

1. Einstellungen 30/45 bzw. 30/60 s speichern, Dialog neu öffnen, Runtime und Diagnose kontrollieren; HA-Reload und vollständigen Neustart wiederholen. Dasselbe für Migration eines v0.1.2-Eintrags. `cold=false` und `cold=true` jeweils separat prüfen.
2. Geladenes Modell antwortet absichtlich erst nach 13, 18 und 25 s: bei 30-s-Warmfrist erfolgreich. Ein Request jenseits der konfigurierten Frist endet korrekt und genau einmal. Dazu reale HTTP-Requests mit dem HA-Agenten, nicht nur Mock-Aufrufe des Providers.
3. Modell entladen: erste Wissensfrage nach bestätigtem Idle-Unload beantwortet; Test innerhalb und außerhalb der bisherigen 5-min-Inaktivitätsprüfung, Modellreload ca. 14–15 s plus Inferenz von 8–12 s. Gesamtfrist z. B. 45 s muss ausreichen. Kein zweiter manueller Aufruf erforderlich. Mindestens fünf Warm- und fünf Kaltversuche je realer Testkonfiguration dokumentieren; Fehlversuche ebenfalls zählen.
4. Getrennt prüfen: nicht erreichbarer Server, gesperrtes Tablet, laufendes Modell, langsame Statusabfrage, Clientabbruch, belegter Modellslot, abgeschnittene Modellantwort, HA-Reload während Anfrage. Kein fremder Prozess darf blockiert werden.
5. Gegenprobe über normalen Assist-Textdialog und direkten `conversation.process`-Aufruf mit FRIDAY als Agent. Tatsächliche Fristen aus dem Export prüfen. Voice-PE separat abnehmen. Keine endgültige Fehlerursachenbehauptung nur aufgrund eines simulierten Erfolgs.

---

## 2. Persönliche Profile, Identität, Timerrechte und Zustellung (P0)

### 2.1 Belegter Fehler

Diagnose Sequenzen 1 und 2:

| Feld                             | Wert            |
| -------------------------------- | --------------- |
| `profile`                        | `personal`      |
| `channel`                        | `assist_text`   |
| `stored_read` / `effective_read` | 411 / 411       |
| `intent`                         | `job`           |
| `error`                          | `jobs_disabled` |
| `model_calls`                    | 0               |
| `duration_ms`                    | 3,4 bzw. 2,8    |

Der Benutzer ist für die Anfrage nachweislich **nicht** der interne `owner`, sondern ein autorisiertes `personal`-Profil. Die Timerabsicht wurde erkannt; die Ablehnung ist keine fehlende Sprachinterpretation und kein KI-Problem. Ob zusätzlich ein Schalter nicht gespeichert oder ein Zustellweg nicht eingerichtet wurde, ist offen. Der bisherige Schalter „Eigentümer darf Timer und Erinnerungen verwalten“ löst das Problem eines zusätzlich berechtigten persönlichen Kontos nicht zuverlässig.

`access.py` unterscheidet den ursprünglich gespeicherten HA-Eigentümer von zusätzlichen Profilen; `understanding.py::self_reply` verwendet den Profilnamen ausschließlich bei `actor.owner`. Die lokale Antwort „Für dieses Gespräch ist kein Profilname freigegeben“ und das Fehlen der Anrede passen dazu. „Wie heiße ich?“ wurde nachweislich an Gemma gesendet (15:36:55, 8,058 s). Das ist unabhängig davon ein Fehler in der Intenterkennung.

### 2.2 Ziel: gleichwertige persönliche Nutzung, keine pauschalen Eigentümerrechte

Die bisherige persönliche Profilverwaltung gezielt erweitern, ohne die spätere umfassende Mehrbenutzer-/Autonomieplanung vorwegzunehmen.

- Stabile Bindung eines persönlichen Profils an die von HA authentifizierte Benutzer-ID; niemals über Gerätenamen, IP, Sprachbehauptung, frei mitgegebenen `user_id` oder ähnlich unsichere Informationen. Aktives HA-Konto und native HA-Rechte bei Nutzung erneut prüfen.
- Der ursprüngliche Eigentümer behält die Administration. Weitere ausdrücklich ausgewählte persönliche HA-Konten erhalten keine Adminrechte, keinen Zugriff auf fremde Profile, keine automatisch freigegebenen geschützten Daten und keine automatische Erweiterung der Gerätefreigaben.
- Pro persönlichem Profil konfigurierbar: Anzeigename (optional), Du/Sie, individuelle Anrede (z. B. Sir), optional eigene Stilwerte oder explizit angezeigte Übernahme der globalen Vorgaben; Lesen, manuelles Steuern, persönliche Timer, persönliche Erinnerungen, privater Benachrichtigungsweg. Timer und Erinnerungen getrennt freigeben. Aufgabenlisten und weitere private Funktionen behalten die bisherigen eigenen Beschränkungen, bis sie ausdrücklich pro Profil autorisiert sind.
- HA-Administration/OlliteRT-Zugangsdaten/Sicherheitseinstellungen verbleiben unter der bisherigen administrativen Kontrolle. Das gemeinsame Sprachgeräteprofil ist weiterhin kein persönliches Profil; es darf keine privaten Namen oder Timerinhalte anderer Benutzer erhalten. Gemeinsame Raumtimer nur nach bisheriger ausdrücklicher Freigabe und erneuter Prüfung.
- Persönliche Jobs werden dem authentifizierten Profil zugeordnet. Auflisten, Restzeit, Ändern, Pausieren/Fortsetzen, Abbruch, Erinnerungsinhalte und Zustellung nur im zugehörigen Profil oder ausdrücklich erlaubten gemeinsamen Jobbereich. Ein Rechteentzug greift sofort bei weiteren Aktionen und vor Zustellung. Ein nicht mehr zulässiger Zustellweg darf keine privaten Inhalte preisgeben; Zustand und Beleg bleiben nachvollziehbar. Kein automatischer Versand an das Eigentümerhandy, wenn ein anderes Profil keinen Zustellweg hat.
- Für bestehende `profile_readers`/\`profile_controllers\` die bisherigen Rechte, IDs und individuellen Sperren erhalten. Neu hinzukommende private Jobrechte bleiben standardmäßig aus und werden bewusst aktiviert. Bestehende Eigentümer-Jobs, Einstellungen und Zustellwege verlustfrei übernehmen; keine Jobs duplizieren oder erneut auslösen. Bei fehlender eindeutiger Zuordnung sicher sperren und konkrete Admin-Reparatur anbieten, keine Übertragung auf ein beliebiges Konto.

### 2.3 Oberfläche und Fehlermeldungen

Im Konfigurationsdialog „Profile, Sprachgeräte und Zustellung“ eine klare Übersicht persönlicher Profile und gemeinsamer Sprachgeräte anbieten. Pro Profil aktive Rechte und den tatsächlichen HA-Kontonamen für den autorisierten Administrator anzeigen. Keine private Identität auf gemeinsam genutzten Displays offenlegen. Persönlicher Zugang soll seine eigenen effektiven Möglichkeiten nachvollziehen können.

Bei nicht möglicher Timeranlage unterscheiden: unbekannter Benutzer, nicht aktiviertes persönliches Jobrecht, entzogene Berechtigung, fehlender zulässiger Zustellweg, unklarer Timerbezug. Nicht sämtliche Fälle nur als „jobs_disabled“ abbilden. Die Fehlermeldung im Dialog enthält für einen autorisierten Benutzer einen verständlichen Hinweis, wo die betreffende Einstellung zu finden ist. Diagnose enthält Profiltyp, anonymisierte Zuordnung und wirksame Job-/Zustellberechtigung, keine privaten Inhalte.

### 2.4 Identitätsfragen vollständig lokal beantworten

„Wie heiße ich?“, „Weißt du, wie ich heiße?“, „Wer bin ich?“, „Und wer bin ich?“, „Wie ist mein Name?“, „Wer bist du?“, „Wie heißt du?“ und natürliche Varianten mit Schreibfehlern oder ausgelassenen Wörtern korrekt unterscheiden. Profile nur bei zulässigem Kontext auslesen. Fehlende Namensfreigabe ehrlich benennen; niemals ein Sprachmodell um die Benutzeridentität bitten oder private Profilinformationen unnötig an dieses senden. Eigene Identität, Version, Fähigkeiten, wirksame Rechte und Modellstatus lokal beantworten.

Personalisierte Anrede auch für autorisierte `personal`-Profile verwenden, sofern eingestellt. Keine doppelte Anrede, keine obligatorische Anrede in jedem Satz. Profilrechte nicht aus der gewünschten Anrede herleiten. Modellprompt enthält nur den nötigen Stil und, wenn ausdrücklich gewünscht, eine unkritische Anrede; private Profilnamen und andere persönliche Daten nicht automatisch übermitteln. „Was kannst du?“ muss die tatsächlich wirksamen Möglichkeiten des aktuellen Profils darstellen, einschließlich verfügbarer Jobfunktionen und freigegebener Steuerung.

### 2.5 Abnahme

- Zwei unabhängige authentifizierte persönliche Konten (eines HA-Eigentümer, eines nicht), ein nicht autorisiertes Konto, ein anonymes Assist-Profil und ein gebundenes gemeinsames Sprachgerät. Eigentümer und freigegebenes persönliches Konto dürfen die für sie aktivierten Funktionen gleichermaßen nutzen. Alle unzulässigen Zugriffe, einschließlich Zugriff auf fremde persönliche Jobs und Namen, bleiben gesperrt.
- Im `personal`-Profil Timer für fünf Minuten erstellen, Restzeit prüfen, eine Minute verlängern, pausieren, fortsetzen, abbrechen; danach keine Fälligkeitsnachricht. Zweiten Timer und Erinnerung in 30 Sekunden unabhängig anlegen und korrekte private Zustellung prüfen. Mit laufendem Timer HA neu starten, Restzeit und einmalige Zustellung prüfen. Benannte und gleichzeitige Timer beibehalten.
- Dieselben Tests nach explizitem Entzug des jeweiligen Rechts: verständliche Ablehnung, keine KI-Anfrage. Fehlender Zustellweg getrennt testen. Nutzerprofil, Name und Anrede müssen nach Neustart erhalten bleiben.
- „Wie heiße ich?“ bei gesetztem Profilnamen, ohne Namen, bei anonymem und fremdem Zugang; jeweils 0 Modellaufrufe und kein Datenleck. Andere Fragen zum Assistenten und zu Berechtigungen bleiben lokal.

---

## 3. Eindeutige Gerätesteuerung ohne KI und mit zuverlässiger Rückmeldung (P0)

### 3.1 Belegter Praxisfall

„Schalte das Licht im Flur ein.“ → zunächst kein passendes Gerät mit manueller Steuerfreigabe. Später: „Soll ich Licht Flur (Flur) wirklich einschalten?“ → „ja“ → „Der Befehl wurde gesendet. Der Zielzustand ist noch nicht bestätigt.“ → „Okay, und jetzt wieder aus.“ → „Welches Gerät ist gemeint?“

Der Serverexport belegt einen Modellaufruf mit genau einem Kandidaten:

```
{"target":"das licht im flur","action":"on","candidates":[{"ref":"e1","kind":"switch","area":"Flur","name":"Licht Flur"}]}
```

Erste Zuordnungsanfrage abgebrochen (15:42:51, HTTP 499), zweiter Versuch erfolgreich (15:44:06, 6,070 s). Das Flurlicht ist technisch als `switch` registriert, funktional aber eine Lampe. Der Modellvorschlag selbst war korrekt. Der tatsächliche physische Schaltzustand ist anhand der vorliegenden Angaben nicht bewiesen; der Benutzer berichtet von einer langen Wartezeit. Nicht behaupten, das Gerät sei definitiv ausgefallen oder geschaltet worden.

### 3.2 Lokale semantische Zielzuordnung

- Funktionsbezeichnung (Licht/Lampe/Beleuchtung), HA-Domain, Gerätename, Entitätsname, Geräteklasse, Bereich, Aliase und freigegebener Zweck getrennt betrachten. Ein `switch`, der durch Namen, Bereich und Zweck eindeutig als Licht zugeordnet ist, ist bei ausdrücklichem manuellen Steuerrecht ein legitimes Lichtziel. Dasselbe allgemeine Prinzip auf andere zulässige Gerätezwecke anwenden (z. B. Lüfter). Nicht jeden Schalter in einem Raum als Licht behandeln.
- Eindeutige manuelle Ein-/Aus-Anfrage bei zugelassenem harmlosen Gerät direkt lokal ausführen. Kein Modellaufruf und keine zusätzliche Bestätigung, sofern Ziel, Aktion, Zweck und Rechte eindeutig sind und die bisherige Sicherheitsregel keine Bestätigung verlangt. Bei Mehrdeutigkeit oder unsicherer Funktionszuordnung eine gezielte lokale Rückfrage. Modellgestützte Zuordnung nur, wenn der lokale Weg nicht zuverlässig auflösen kann; bestehende ausdrückliche Bestätigung für unscharfe Modellvorschläge erhalten.
- Entity-ID intern aus dem aktuellen Registry-Eintrag, niemals aus einer Modellantwort erfinden. `switch.turn_on` bzw. `switch.turn_off` für tatsächliche Switch-Entität verwenden; keine pauschale Domain-Umschreibung zu `light`. Bei freigegebenem Switch-Licht sollen „Ist das Licht im Flur aus?“ und entsprechende Zustandsfragen auch dessen aktuellen binären Zustand lesen können.
- Berechtigung direkt vor dem Dienstaufruf und bei Folgeanfragen erneut überprüfen. Manuelle Rechte, Schutzklassen und freigegebener Zweck bleiben zwingend. Keine Ausweitung des Kreises steuerbarer Domains oder sicherheitskritischer Geräte.

### 3.3 Schaltbestätigung und Folgebezug

- HA-Dienstaufruf und tatsächliche Zustandsbestätigung separat behandeln. Ereignisbasierte Beobachtung bzw. aktuelle HA-Zustandsprüfung, kein permanentes Polling. Vorhandenes Zustands-Event vor/nach Dispatch korrekt behandeln, auch wenn der gewünschte Zustand bereits erreicht ist.
- Eine einmalige, klar begrenzte Bestätigungsfrist von standardmäßig 3 s nach Dispatch für typische Licht-/Switch-Befehle; optional einstellbar 1–10 s. Kein mehrfaches Schalten bei ausbleibender Bestätigung. Erfolgreicher lokaler Zuordnungs- und Dispatchweg darf nicht künstlich durch eine KI- oder vollständige Frist verzögert werden. Zielzustand aus HA bedeutet bestätigter HA-Zustand, nicht zwangsläufig physischer Nachweis.
- Bei bestätigt erreichtem Ziel „Licht im Flur ist an/aus“. Bei unbestätigtem Zustand „Befehl gesendet, Zustand noch nicht bestätigt“. Bei Dienstfehler eindeutig als Fehler melden. Niemals falschen Erfolg ausgeben. Bei mehreren Zielen Einzelergebnisse bzw. Teil-Erfolg korrekt behandeln.
- Eindeutiges, zuvor bestätigtes Ziel für kurze Folgeanweisungen im selben Dialog erhalten. „Und jetzt wieder aus“ bezieht sich nur auf dieses Ziel; Rechte und aktuelle Identität erneut prüfen. Wenn vorheriger Auftrag lediglich gesendet, aber nicht bestätigt wurde, das bekannte Ziel als unbestätigt behalten. Bei einer Gegenanweisung dieses Ziel namentlich zur Bestätigung anbieten, anstatt den Bezug komplett zu verlieren oder ohne Prüfung zu schalten. Bei Gerätewechsel/Rechteentzug/abgelaufenem Kontext keine Aktion.
- Fragen, hypothetische Aussagen, Verneinungen, reine Zustandsbeschreibungen („Hier ist es aber dunkel“) und Themenwechsel dürfen nicht automatisch schalten. Bei „Warum ist das Licht an?“ keine Ursache erfinden; bei vorhandenen freigegebenen tatsächlichen Informationen Zustand benennen, sonst Informationsgrenze erklären. Kein selbstständiges Eingreifen.

### 3.4 Abnahme

Mit je einem eindeutig benannten `light` und `switch`-Licht, einem nicht zum Licht gehörenden Schalter im selben Raum, einem gleichnamigen Ziel in einem anderen Raum und entzogenen Rechten testen. Eindeutige An/Aus-Anfragen: 0 KI-Aufrufe, genau ein zulässiger Dienstaufruf je nötiger Zustandsänderung, korrekte Rückmeldung. Test für Bestätigung vor, während und nach Dienstaufruf, verspätete Rückmeldung, nie bestätigten Zustand und Dienstfehler. „Wieder aus“, „Und die Küche?“, Verneinungen und reine Fragen in getrennten Dialogen und im selben Kontext prüfen. Bei unbestätigtem früheren Auftrag namentliche Klärung statt ungezieltem Schalten. Echte Flurlicht-Hardwareabnahme offen, bis durchgeführt.

---

## 4. Sensorsemantik und räumliche Abgrenzung (P0 für falsche Vergleiche, P1 für Komfort)

### 4.1 Reproduzierbare Befunde

- „Wie hoch ist der CO₂-Wert meiner Wohnung?“: FRIDAY liest den echten Wert (591 ppm), listet aber zusätzlich mehrere nicht verfügbare ESP-/Lüftungsstationssensoren auf. Deren räumliche Zugehörigkeit ist nicht ausreichend geklärt. Sie dürfen nicht allein wegen ähnlicher Namen als Wohnungssensoren gelten.
- „Wie viel Grad hat das Wohnzimmer?“: drei Quellen mit 22 °C, 22 °C und 23,2 °C. „Und die Küche?“: zwei Quellen mit je 22,5 °C. Das Erkennen der Messgröße und der Folgefrage funktioniert.
- „Ist die Küche oder das Wohnzimmer wärmer?“ und „Welcher Raum ist am wärmsten?“: pauschale Aufforderung, eine bevorzugte Quelle in den Freigaben zuzuordnen. Das ist bei gewöhnlichen, weitgehend sinnvoll benannten Sensoren zu umständlich.
- „Um wie viel Grad?“: statt einer Differenz werden zahlreiche Temperaturen aus der gesamten Installation ausgegeben, darunter Temperaturdifferenz, Taupunkt, externe Wetterwerte und technische Gerätetemperaturen. Der Bezug zur vorherigen Frage geht verloren.
- „Und wie feucht ist es dort?“: FRIDAY fragt nach dem Raum. Nach einer nicht aufgelösten Raumvergleichsfrage kann diese Rückfrage berechtigt sein; nach einem erfolgreich bestimmten Raum soll der Bezug funktionieren.
- „Welche Fenster sind offen?“: einmal keine passende Quelle im offenen Zustand, später `Fenster allg.` offen ohne Raumzuordnung. Die Tests können unterschiedliche Zustände betreffen; ein falsches Ergebnis ist nicht allein durch den Widerspruch bewiesen. Eine Sammelentität kann das Vorhandensein mindestens eines offenen Fensters anzeigen, nicht dessen Identität.
- „Wie voll ist der Akku meines Handys?“: kein passender freigegebener Messwert. Ob die betreffende Entität freigegeben, richtig als eigener Akku zugeordnet oder aus Schutzgründen ausgeschlossen war, ist offen. Diagnose und Zuordnung prüfen, keine automatische Freigabe privater Daten.

### 4.2 Messgrößen, Messrollen und räumliche Zugehörigkeit sind getrennte Eigenschaften

Die bisherige automatische Klassifizierung aus `metadata.py`, `queries.py` und den zuständigen Modulen weiterentwickeln. HA-\`device_class\`, Einheit, `state_class`, Registry, Name, Gerätefunktion, Integration, Bereich, Etage, explizite Standortzuordnung und bestätigte Nutzerkorrekturen gemeinsam auswerten. Kein Rückgriff auf KI bei jeder Sensorabfrage, keine Vollkopie der HA-Zustandsdatenbank.

Beispiele für fachlich voneinander zu trennende Größen:

| Eingabe / Messgröße | Geeignete Quellen                                                                              | Nicht als dieselbe Größe behandeln                                                                                                          |
| ------------------- | ---------------------------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------- |
| Raumtemperatur      | Dedizierter Raumluftsensor, echte Isttemperatur eines Thermostats, geeigneter Raum-Kombisensor | Sollwert, Eco-/Komforttemperatur, Temperaturdifferenz, Taupunkt, Wetter, CPU/GPU, Batterie- oder Gehäusetemperatur                          |
| CO₂-Konzentration   | Aktueller Innenraumwert in ppm                                                                 | CO₂-Ableitung, Vorhersage, Status/Bewertung, Außen-CO₂, Temperatur des CO₂-Geräts                                                           |
| Luftfeuchtigkeit    | Aktuelle relative Feuchte des gemeinten Raums in %                                             | Absolute Feuchte, Differenz, Taupunkt, Außenfeuchte, Bodenfeuchte                                                                           |
| Akkustand           | Ladezustand des ausdrücklich gemeinten Geräts in %                                             | Batteriespannung, Ladeleistung, Batterietyp, Ladezustand anderer Geräte                                                                     |
| Fenster/Tür         | Tatsächlicher Öffnungszustand des gemeinten Kontakts                                           | Batterie, Bewegungsmelder, Konfiguration, Thermostat-„Fenster offen erkannt“ ohne tatsächlichen Kontakt, Sammelsensor als einzelnes Fenster |
| Leistung/Energie    | W/kW für Leistung, Wh/kWh für Energie mit passendem Zeitraum                                   | Ungeprüfte Mischung von Momentanleistung und Verbrauch, Summe von Gesamt- und Teilmessern mit Doppelzählung                                 |

Die Tabellen sind Beispiele. Weitere HA-Geräteklassen fachlich konsistent unterstützen. Eine Rolle darf keine widersprüchliche Einheit oder eindeutig ungeeignete Quellenart in einen gültigen Messwert umwandeln. Ist eine Rolle oder Zuordnung aufgrund neuer Metadaten ungültig, Diagnose anzeigen und sicher neu prüfen.

**Räumliches Modell:**

- Explizit genannter Raum, Bereich oder Standort hat Vorrang. „Meine Wohnung“, „Zuhause“, „bei mir“ beziehen sich grundsätzlich auf den konfigurierten Heimatstandort, nicht auf alle erreichbaren Entitäten sämtlicher HA-Instanzen. Außenwerte und bekannte fremde Standorte nur bei entsprechendem Auftrag einbeziehen.
- Nutze vorhandene HA-Bereiche, Etagen und explizite Standort-/Quellenzuordnungen. Fehlt eine HA-Bereichszuordnung, darf eine plausible Zuordnung aus Gerätename, Entitätsname, Gerätefunktion oder bestätigtem Alias abgeleitet werden. Herkunft und Sicherheit der Zuordnung intern kenntlich machen.
- Räumlich unbekannt bedeutet nicht automatisch Zuhause. Entfernte Stationen, Elternhaus, Wohnmobil oder fremde Rechner nicht wegen gleichartiger Messgröße dem Zuhause zurechnen. Keine privaten Namen/IPs als feste Ausschlusslisten. Bei echter Unklarheit gezielt nach Standort fragen oder einen gesichert passenden Teil nennen; keine stillschweigende falsche räumliche Zuordnung.
- Eine eindeutige Wohnungsmessung darf ohne separate manuelle Raumzuordnung gelesen werden, wenn Heimatbezug und Messrolle ausreichend belegt sind. Keinen unbekannten Raum erfinden. Wenn Raum oder Standort ungeklärt sind, diese Einschränkung nur dann nennen, wenn sie für die Antwort tatsächlich relevant ist.
- Numerische aktuelle, verfügbare Zustände frisch aus HA lesen. `unknown`, `unavailable`, nichtnumerische oder widersprüchliche Werte nicht berechnen. Aktualität sinnvoll anhand vorhandener Zeitstempel bewerten; nicht jeden lange unveränderten Messwert pauschal als veraltet werten. Keine unnötigen Historienabfragen in v0.1.3.

### 4.3 Deterministische automatische Quellenpriorisierung

Keine verpflichtende Einzelkonfiguration jedes Sensors. Die Priorisierung muss nachvollziehbar sein und für vergleichbare Abfragen stabil bleiben:

1. Harte Filter: effektives Leserecht, passende Messgröße und Einheit, aktueller Messwert, passende räumliche Zuordnung, Ausschluss von Prognosen/Sollwerten/technischen Quellen sowie explizite individuelle Sperren.
2. Explizit bestätigte bevorzugte Quelle für Messgröße und Raum/Standort hat Vorrang, sofern sie weiterhin geeignet und verfügbar ist. Bei Ausfall auf eine geeignete andere Quelle zurückfallen und bei relevanter Abweichung auf den Wechsel hinweisen. Keine Rechteerweiterung.
3. Ohne manuelle Priorität Quellen nach fachlicher Eignung bewerten. Für Raumtemperatur ist ein klar als dedizierter Raumluftsensor erkennbarer Sensor grundsätzlich höher zu bewerten als die Isttemperatur eines Thermostats oder eine Temperaturmessung eines anderen Geräts. Ein eindeutig als geeigneter Raumluft-Kombisensor klassifiziertes Gerät kann gleichwertig sein; nicht alle Mehrfachsensoren oder Thermostate pauschal ausschließen.
4. Übereinstimmende geeignete Quellen dürfen für die Antwort zusammengefasst werden. Kein arithmetischer Mittelwert ohne ausdrücklichen Auftrag oder eine explizit definierte Aggregationsquelle. Bei gleichrangigen, nicht identischen Quellen, deren Werte nur geringfügig abweichen, eine Spanne ausgeben. Als konkrete Vergleichstoleranz für Raumtemperaturen 0,3 °C festlegen; größere Abweichungen zwischen gleichrangigen Quellen transparent nennen. Andere Messgrößen benötigen fachgerechte, dokumentierte Toleranzen, keine allgemeine Prozentregel.
5. Ist eine Quelle klar fachlich vorzuziehen, ihren Wert als Raumwert verwenden. Relevante Abweichungen anderer ebenfalls plausibler Quellen bei Bedarf kurz erwähnen oder auf Nachfrage erläutern. Keine Reihenfolge nach Registry-ID, alphabetischem Namen oder zufälligem Suchergebnis als fachliche Auswahl verkaufen.
6. Bei wirklich unauflösbarer Mehrdeutigkeit eine konkrete Rückfrage mit wenigen passenden Quellen oder eine vergleichbare Wertespanne anbieten. Nicht pauschal „Bitte in den Freigaben eine bevorzugte Quelle zuordnen“ ausgeben, wenn eine Antwort oder ein sinnvoll begrenzter Vergleich möglich ist. Manuelle Auswahl als optionale dauerhafte Korrektur behalten.

**Reproduzierbares Testfixture:** Wohnzimmer: dedizierter Raumluftsensor 22,0 °C, Thermostat-Ist 22,0 °C, CO₂-Gerät mit zusätzlicher Raumlufttemperatur 23,2 °C; Küche: dedizierter Raumluftsensor 22,5 °C und Thermostat-Ist 22,5 °C. Im Fixture ist die fachliche Priorität des dedizierten Raumluftsensors ausdrücklich durch Metadaten belegt. Erwartet: Wohnzimmer 22,0 °C, Küche 22,5 °C, Küche 0,5 °C wärmer; bei Nachfrage alle relevanten Quellen inkl. 23,2 °C nennen. Falls in der realen Installation gleichwertige Quellen ohne erkennbare Priorität vorliegen, darf FRIDAY dagegen nicht behaupten, ein exakter Vergleich sei gesichert. Dann Wertebereich bzw. mögliche Überlappung erklären. Der Test darf nicht nur anhand der im privaten Beispiel verwendeten Namen bestehen.

### 4.4 Vergleiche und Differenzen

- „Ist die Küche oder das Wohnzimmer wärmer?“ = gezielter Vergleich genau zweier Räume derselben Messgröße; keine anderen Räume oder Standorte einbeziehen.
- „Welcher Raum ist am wärmsten/kältesten?“ = Vergleich geeigneter Räume des gemeinten Standorts. Pro Raum eine begründete Repräsentation verwenden, nicht jedes einzelne Messgerät als eigenen Raum behandeln.
- Bei exakt gleicher Temperatur Gleichstand nennen. Bei nur geringfügigem Unterschied gemessene Differenz korrekt ausgeben, aber nicht mehr Genauigkeit behaupten, als Quellen/Anzeige erlauben. Bei überlappenden gleichrangigen Quellenbereichen keine eindeutige Rangfolge erfinden. Fehlende Messwertabdeckung des tatsächlich verglichenen Bereichs nennen, ohne die gesamte Installation aufzulisten.
- Rechenoperationen lokal durchführen. „Um wie viel Grad?“ bezieht sich auf die letzte geeignete Vergleichsfrage bzw. deren Quellen; frische Werte lesen, wenn sich Zustände ändern, Rechte erneut prüfen. Kein unbeschränkter Rückfall auf alle Temperatursensoren. Bei fehlendem Vergleichsbezug fragen „Welche beiden Räume möchten Sie vergleichen?“. Bei vorheriger nicht gelöster Auswahl auf genau diese Auswahl Bezug nehmen.
- „Und wie feucht ist es dort?“ nach eindeutig genanntem wärmeren Raum übernimmt diesen Raum und wechselt die Messgröße. Nach Gleichstand oder nicht bestimmtem Raum Rückfrage. Nicht dieselbe alte Messgröße ausgeben und nicht auf zufälligen Raum springen.
- Wohnungs-/Raumkontext, Messgröße, Quellenidentität, letzte Vergleichsoperation und eindeutiges Referenzziel als getrennte, begrenzte Kontextdaten halten. Kein dauerhaftes Speichern aller Werte. Bei Themen-/Profilwechsel, Rechteentzug oder Ablauf des Kontexts Referenzen neu prüfen bzw. verwerfen.

### 4.5 Kompakte, natürliche Messwertantworten

Standardmäßig den erfragten Wert, die Einheit und bei Bedarf den Raum nennen. Die interne Entity-ID, der vollständige Geräte-/Entitätsname, die Kandidatenliste und sämtliche nicht passenden oder fremden Sensoren gehören nicht in die normale Sprachantwort.

- Beispiel CO₂: „Der CO₂-Wert im Wohnzimmer beträgt aktuell 591 ppm, Sir.“ Anrede nur nach Profilwahl. Wenn die einzige sicher zugeordnete Quelle die Wohnung repräsentiert, ist auch „Der CO₂-Wert in Ihrer Wohnung beträgt aktuell 591 ppm“ möglich. Keine Aussage über die gesamte Luftqualität allein aus CO₂ ableiten; eine Bewertung nur anhand geeigneter freigegebener Daten oder ausdrücklich dokumentierter Fachregel.
- Beispiel Temperatur: „Im Wohnzimmer sind es aktuell 22 Grad.“ Bei erforderlicher Unsicherheit knapp ergänzen; auf „Welche Sensoren hast du dafür verwendet?“ die zugelassenen Quellen erläutern.
- Beispiel Vergleich: „Die Küche ist aktuell 0,5 Grad wärmer als das Wohnzimmer.“ Bei unsicherem Vergleich die Abweichung erklären und nicht eine exakte Rangfolge behaupten.
- Nicht verfügbare Quellen nur nennen, wenn sie im erfragten Umfang tatsächlich relevant sind, z. B. „Für das Badezimmer fehlt ein aktueller Messwert.“ Mehrere irrelevante ESP-Stationen oder fremde Standorte nicht mitsprechen.
- Gezielte Detailfrage oder hohe gewählte Antworttiefe kann mehr Quelleninformationen liefern. Diagnose bleibt vollständig genug zur Fehlersuche; sie ist von der gesprochenen Antwort zu trennen.

### 4.6 Fenster und private Geräte

- Einzelkontakte von Sammel-/Gruppensensoren unterscheiden. Bei freigegebenen Einzelkontakten und eindeutig offenen Fenstern deren Raum/Bezeichnung nennen; Doppelerfassung über Gruppe vermeiden. Bei ausschließlich freigegebenem offenem Sammelsensor: „Mindestens ein Fenster ist offen. Welches, kann ich anhand der freigegebenen Quellen nicht erkennen.“ Bei keiner freigegebenen Quelle nicht „alle Fenster sind geschlossen“ behaupten. Bei bekannten, aber nicht verfügbaren relevanten Kontakten Unsicherheit nennen. Bei geschlossenem Sammelsensor seine tatsächlich abgedeckten Kontakte berücksichtigen, nicht global sämtliche Fenster garantieren.
- „Mein Handy“, „mein Smartphone“, „mein Tablet“ anhand einer ausdrücklich bestätigten Profil-/Gerätezuordnung, geeigneter HA-Metadaten oder eines bestätigten Alias auflösen. Dem jeweiligen Benutzer zugehörige Geräte nicht aus Geräte- oder IP-Adresse erraten. In der persönlichen Profilkonfiguration die Zuordnung eines eigenen Gerätes erleichtern; nur dessen separat freigegebene, nach HA-Rechten erlaubte Akkumessung verwenden. Mehrere Handys desselben Profils: gezielt nach Gerät fragen. Fremde Akkudaten bleiben geschützt, sofern nicht zulässig freigegeben.
- Falls kein Messwert passt, in der Diagnose zwischen fehlender Freigabe, fehlender Zuordnung, falscher Rolle und Nichtverfügbarkeit unterscheiden. Im öffentlichen/unberechtigten Dialog keine geschützten Gerätenamen verraten.

### 4.7 Abnahmetests

1. Wohnung mit mehreren Räumen, fremdem Standort, unbekanntem Standort, CO₂-Ableitung, Outdoor-Wert und einem einzigen echten Wohnungssensor. Wohnungsfrage liefert nur den sicheren echten Wert, keine irrelevanten Quellen.
2. Obiges Temperaturfixture, ferner gleichrangige identische Messwerte, abweichende gleichrangige Werte, Ausfall der bevorzugten Quelle, Gleichstand, unvollständige Raumabdeckung, technische Temperaturen und Taupunkte mit gleicher Einheit. Keine zufällige Auswahl, keine unzulässigen Durchschnittswerte.
3. Vergleichsfolge „Küche oder Wohnzimmer wärmer?“ → „Um wie viel Grad?“ → „Und wie feucht ist es dort?“ und „Welcher Raum ist am wärmsten?“ → „Und der kälteste?“; jeweils mit frischen Zuständen, Gleichstand und Kontextwechsel. 0 KI-Aufrufe für diese deterministischen Abfragen.
4. Einzelkontakte, Sammelsensor ohne Einzelrechte, unbekannte Zustände und keine freigegebenen Fenster; Akku eines zugeordneten eigenen Handys, mehrere passende Geräte, fehlende Freigabe, anderes Profil. Rechteentzug während der Abfrage prüfen.
5. Unbekannte natürliche Formulierungen testen, nicht nur den privaten Gesprächsverlauf. Konkrete Ausgabe muss fachlich korrekt, knapp und sprachlich natürlich sein.

---

## 5. Gesprächskontext, KI-Verständnis und kreative Fortsetzungen (P1; Datenschutz P0)

### 5.1 Was bereits funktioniert

Der API-Export belegt die reale Übertragung von Gesprächskontext. Die alte Behauptung, FRIDAY sende generell keinen Verlauf, ist nicht mehr zutreffend.

| Anfrage                             | Frühere Paare | Gemeldete Eingabetoken | API-Dauer |
| ----------------------------------- | ------------- | ---------------------- | --------- |
| Everest, 15:50:22                   | 0             | 127                    | 7,864 s   |
| In welchem Land liegt er?           | 1             | 171                    | 8,089 s   |
| Wie hoch ist der zweithöchste Berg? | 2             | 211                    | 9,690 s   |
| Erzähl mir einen Witz               | 0             | 124                    | 8,929 s   |
| Erzähl mir noch einen               | 1             | 160                    | 7,178 s   |
| Noch einen                          | 2             | 188                    | 7,520 s   |

Das Modell erhielt bei der Frage nach dem zweithöchsten Berg beide früheren Frage-Antwort-Paare, antwortete aber mit `intent: clarify` und einer unnötigen Rückfrage. Hier ist fehlende Kontextübertragung nicht die Ursache. Die Modellantwort ist inhaltlich unzureichend. Die nächste Frage „Wie viel niedriger ist dieser?“ erhielt „Welches Thema meinen Sie?“. Da zuvor kein zweiter Berg erfolgreich benannt wurde, darf FRIDAY dessen Identität nicht erfinden; der gesamte Themenbezug darf aber nicht verschwinden.

„Erzähl mir eine kurze Geschichte“ wurde um 15:51:55 als Modellanfrage registriert, dann mit HTTP 499 abgebrochen. Die ausgegebene kurze Geschichte ist mit einem lokalen Rückfall vereinbar; ihre genaue Herkunft anhand FRIDAY-Trace bzw. Code prüfen. „Erzähl sie weiter“ wurde abgewiesen. Das ist als eigener Fehler der Fortsetzungslogik zu beheben.

### 5.2 Verbindliches Kontextverhalten

- Die bestehende Obergrenze von sechs vollständigen, relevanten Frage-Antwort-Paaren für das lokale Modell und das begrenzte Eingabebudget beibehalten. Nicht den gesamten Chat, sämtliche Entitäten oder komplette Haushaltszustände übertragen. Bei Bedarf ältere Paare begrenzt entfernen; die aktuelle Frage und den zur Auflösung erforderlichen Bezug priorisieren.
- Thema, referenzierte Personen/Objekte, Gesprächsart (Wissen/Kreativität/Messwert/Steuerung/Job), letzte bestätigte Antworten und offene Rückfrage getrennt behandeln. Pronomen, Rangfolgen, „noch einen“, „wie viel niedriger“, „erzähle weiter“, „erklär das genauer“ anhand des Dialogs auflösen. Semantische Nähe, nicht nur identische Wörter. Themenwechsel klar erkennen; keine alte Geräteaktion fortsetzen.
- Eindeutige Kontextinformationen im lokalen Prompt bei Bedarf knapp ausdrücken, z. B. „Der Benutzer fragt weiterhin nach den höchsten Bergen der Welt, gemessen über dem Meeresspiegel.“ Nicht den erwarteten Bergnamen oder eine konkrete Antwort fest im Produktcode hinterlegen. Keine externen Daten ohne Zustimmung. Modell darf bei hinreichend klarer Wissensfrage direkt aus seinem Wissen antworten. Unsicherheit nur bei tatsächlichem Anlass.
- Falsche oder klärende Modellantworten nicht als gesicherte Tatsachen oder bestätigte Referenzen behandeln. Bei `clarify` das bisherige Thema und offene Frage erhalten. Wenn das Modell den zweiten Berg nicht kennt, ehrlich mitteilen und ggf. erlaubte externe Recherche nach den bisherigen Zustimmungsregeln anbieten. Nicht aus einem falschen Ergebnis eine scheinbar exakte Differenz berechnen.
- Für faktische Folgefragen nur mit geeigneter Grundlage lokal rechnen, sofern die Werte aus dem Dialog eindeutig und hinreichend gesichert sind; andernfalls korrekte Unsicherheit ausdrücken. Allgemeinwissen ist nicht mit frisch verifizierten Live-Daten gleichzusetzen. Keine Garantie, dass Gemma jede Wissensfrage korrekt beantwortet; Fehler des Modells getrennt vom Routing diagnostizieren.
- Kontext nur innerhalb des authentifizierten Profils, gemäß bestehenden Kanal-/Handoff-Regeln, Zeitgrenzen und Datenschutzanforderungen teilen. Bei gemeinsam genutzten Sprachgeräten keine privaten Informationen aus persönlichen Chats weitergeben. Bei Themenwechsel keine alten, für das Thema irrelevanten Informationen an KI senden. Keine Erweiterung des externen/Kostenpflichtigen Kontextversands.

### 5.3 Kreative Unterhaltung und Offline-Rückfall

- Angeforderte Witze, Geschichten und Rätsel bei verfügbarer lokaler KI weitergeben. Vorherige relevante Inhalte für „noch einen“ bzw. „erzähl sie weiter“ erhalten. Witze möglichst nicht wiederholen. Keine Garantie für die Qualität des Humors eines kleinen Modells; Wiederholung und falsche Intentzuordnung sind FRIDAY-seitig dennoch zu vermeiden.
- „Erzähl sie weiter“, „Wie geht die Geschichte weiter?“, „Mach weiter“, „Und dann?“ in eindeutigem Geschichtenkontext als Fortsetzung behandeln. Die vorherige Geschichte darf nicht als neue, unzusammenhängende Anfrage oder Geräteaktion interpretiert werden. Bei fehlendem Bezug gezielt nachfragen.
- Wurde die bisherige Geschichte lokal statt durch das Modell erzeugt, muss sie bei einer später verfügbaren lokalen KI als zugelassener kreativer Kontext in die Fortsetzung aufgenommen werden können. Modellverfügbarkeit und Herkunft einer Antwort dürfen den Themenbezug nicht unnötig löschen.
- Offline-Rückfall: kleine lokale Sammlung behalten, Wiederholungen vermeiden. Wenn eine lokal erzeugte Geschichte eine vorhandene passende Fortsetzung besitzt, verwenden; ansonsten ehrlich sagen, dass die KI aktuell nicht verfügbar ist und die Geschichte lokal nicht sinnvoll weitergeführt werden kann. Keine sachfremde Standardablehnung. Bei Provider-Timeout Rückfall klar kennzeichnen, nicht vortäuschen, die KI habe erfolgreich geantwortet.
- „Danke“ oder einfache Begrüßungen weiterhin lokal, ohne unnötige Modellanfrage. Ausdrücklich kreative Aufträge auch bei niedrigem Humorregler ermöglichen. Antworten entsprechend Stil und gewünschter Länge, ohne unnötige Rückfragen wie „Ist das für eine bestimmte Planung?“ bei abgeschlossenen einfachen Wissensfragen.

### 5.4 Abnahme

- Authentifizierter Wissensdialog: Everest → Land → zweithöchster Berg → Höhenunterschied → „Erklär das genauer“. Als sachlich erwarteter Bezug: Mount Everest an der Grenze Nepal/China, K2 als zweithöchster Berg über dem Meeresspiegel (8.611 m), Differenz bei 8.848,86 m rund 238 m. Diese Fakten sind Testdaten, keine hart kodierte Antwortlogik. Einen separaten synthetischen Testprovider mit richtigen, klärenden, falschen und unvollständigen Antworten verwenden. Auf realem Gemma die Antwortqualität dokumentieren, ohne aus einem Modellfehler einen fehlenden API-Verlauf zu folgern.
- Bei gesichertem Bergkontext die nächste Anfrage mit den tatsächlich erforderlichen Gesprächsdaten im HTTP-Body kontrollieren. Nach einer Modellrückfrage den Themenbezug erhalten. Themenwechsel „Warum ist der Himmel blau?“ enthält keine unnötigen Everest-Paare. Test mit unterschiedlichem Sprachstil und ohne einleitendes „Und“.
- Witz → anderer Witz → „Noch einen“; Geschichte → „Erzähl sie weiter“ → „Und dann?“. Mit KI, ohne KI und mit gezieltem Modellabbruch zwischen den Schritten; bei Wiederverfügbarkeit Fortsetzung einer lokalen Geschichte prüfen. Keine alte Geschichte in fremden Profilen oder nach bewusstem Themenwechsel verwenden.
- Gemessene Modellaufrufe und Eingabetoken erfassen. Der frühere v0.1.1-Warmvergleich von ca. 7,54 s bei 95,25 gemeldeten Eingabetoken ist kein identischer Benchmark; die aktuelle Kontextverbesserung darf nicht fälschlich als Leistungsregression beurteilt werden, nur weil der notwendige Prompt etwas wächst.

---

## 6. Einstellungsoberfläche und wirksame Konfiguration (P0 für Rechte/Fristen, sonst P1)

- Die bereits gelungene gerätebasierte Gruppierung erhalten. Standardansicht Bereich → Gerät → Entitäten, Suche, Filter, Vorschau, Bestätigung und mobile Darstellung. Keine Rückkehr zu einer unübersichtlichen flachen Liste.
- Auswahl-Checkboxen eindeutig als Auswahl für eine Aktion bezeichnen; sie sind nicht mit tatsächlichen Freigaben zu verwechseln. Gespeichert/Wirksam/Sperre auf Geräte- und Entitätsebene klar anzeigen. Bei jedem ausgewählten Profil zwischen dessen gespeicherten Regeln und aktuell wirksamen Rechten unterscheiden.
- Für normale Benutzerfunktionen relevante Einstellungen (Name, Anrede, Timer, Erinnerungen, Zustellziel) im jeweiligen persönlichen Profil sinnvoll gruppieren; Modellfrist im Modellbereich. Verständliche Hilfetexte und Fehlerbehandlung statt verstreuter Schalter.
- Beim Speichern von Optionen keine unbeabsichtigte Rücksetzung anderer Dialogabschnitte; keine doppelte Datenquelle mit widersprüchlichen Werten. Eindeutige Vorrangregeln für ursprüngliche Config-Entry-Daten, Optionen und Defaults. Optionen nach Neustart und Reload tatsächlich wirksam, nicht nur im UI sichtbar. Typen, boolesche Werte und Einheiten validieren. Geheimnisse beim erneuten Öffnen schützen; unverändertes Passwort-/Tokenfeld darf kein vorhandenes Token löschen.
- Nach Speichern des Modells die wirksame normale und Kaltstartfrist, aktivierten Kaltstartpfad und den eingestellten Modellnamen nachvollziehbar anzeigen. Keine unerwartete automatische Serveranfrage allein durch Änderung einer nicht modellbezogenen Einstellung. Ausdrücklicher Verbindungstest bleibt möglich.
- Optional bevorzugte Quelle, Alias, Raum-/Standortkorrektur und tatsächliche Sensorrolle weiter in der bestehenden Geräte-/Entitätsdetailansicht pflegen; keine zahlreichen neuen Pflichtfelder. Automatische Zuordnung bleibt Standard, manuelle Wahl klar erkennbar, löschbar und bei Änderungen validiert.
- Diagnostik und Hilfetexte DE/EN vollständig aktualisieren. Kein alter aktiver Projektname in UI, Prompts, Logs oder Releases. Alte Migrationsbezüge und rechtliche Hinweise zulässig.

Abnahme: Einstellungen einzelner Abschnitte ändern und in anderer Reihenfolge speichern; unveränderte Profile, Token, Sperren, Fristen, Modellname und Gerätebindungen prüfen. Neuinstallation, Update, Reload, Neustart und mobile Ansicht prüfen. Mindestens eine echte HA-WebSocket-/Options-Flow-Prüfung mit authentifiziertem `personal`-Profil, nicht nur isolierte JavaScript- oder Python-Tests.

---

## 7. Diagnose: Ursachen statt Sammelfehler (P0)

Die v0.1.2-Diagnose hat den 12-s-Abbruch und den Profiltyp erstmals eindeutig gezeigt; sie ist zwingend beizubehalten und zu verbessern. Bestehende geringe Speichernutzung und maximal 32 Anfrageeinträge als Standard erhalten; kein unbegrenzter Verlauf.

### 7.1 Pflichtfelder bei aktivierter Diagnose

- Eindeutige kurzlebige, nicht personenbezogene Anfragekennung; UTC-Zeitstempel sowie monotone Dauer. Sequenz, Version, Agent, Profiltyp und Kanal. Optionale Weitergabe derselben neutralen ID als HTTP-Header an unterstützte lokale Provider, sofern kompatibel; nicht behaupten, OlliteRT protokolliere diesen Header ohne Nachweis. Keine geheimen Tokens oder personenbezogenen Werte.
- Profilrecht: lesend/steuernd, Timer, Erinnerung und Zustellung wirksam ja/nein; präziser maschinenlesbarer Ablehnungsgrund, nicht nur `jobs_disabled`. Keine fremden Profilnamen in normalen Exporten. Unbekanntes Profil, fehlendes Jobrecht, nicht eingerichtete Zustellung und Rechteentzug unterscheiden.
- Modell: wirksamer `cold`-Schalter, konfigurierte Warm-/Kaltfrist, verwendete absolute Gesamtfrist relativ zum Start, tatsächlich angewendetes HTTP-/Generierungsbudget, verbleibende Zeit je relevanter Phase, Statusquelle und Alter der Statusannahme, Modellladepfad. Separate Kennzeichnung `recent` als Annahme.
- Exakte Fehlerphase und Grund: Warteschlange, TCP, Health, Modellliste, Serverstart, Modellladezustand, Generierung, unvollständige Antwort, Nutzer-/Clientabbruch, HA-Unload, Gesamtfrist. HTTP-Status und Transportfehler nur, wenn tatsächlich bekannt. Nicht irrtümlich jede Abbruchursache dem lokalen Modell zuweisen; `timeout_kind` und Phasenlimit erhalten. Bei äußerem Abbruch als solchen erfassen, sofern erkennbar.
- Intenterkennung, Konfidenz (falls berechnet), Themen-/Kontextstatus, verwendete Anzahl früherer Paare, lokale/modelbasierte/offline Rückfallebene, Modellaufrufe, Eingabe- und Ausgabetoken. Geschätzte Tokenwerte von gemeldeten unterscheiden, fehlende Messwerte als unbekannt kennzeichnen.
- Messwertsuche: Zahl geeigneter Kandidaten und Ausschlüsse gruppiert nach Grund (Recht, falscher Typ, technische Quelle, Standort, Verfügbarkeit, Konflikt, Quellenpriorität), Auswahlart und Ergebnisumfang. Keine komplette private Kandidatenliste standardmäßig exportieren. Bei einer gezielten autorisierten UI-Prüfung Detailinformationen zulässig, nicht öffentlich.
- Schaltung: lokale/Modell-Zuordnung, Zielanzahl, Dispatch, Zeit bis zur Zustandsbestätigung, bestätigte/unbestätigte/fehlgeschlagene Anzahl und gegebenenfalls Folgebezug. Keine Erfolgsmeldung auf bloßen Dienstaufruf zurückführen.

### 7.2 Export und Abnahme

- Diagnose standardmäßig aus, leicht einschaltbar, aktualisierbar, löschbar und exportierbar; keine dauerhafte personenbezogene Rohdatensammlung. Keine API-Schlüssel, Passwörter, privaten Chattexte, Geräte-IP-Adressen, vollständigen Entitätsbestände oder unnötigen Sensorwerte im Standardexport. Zugriffsrechte der Diagnose unverändert streng.
- Nachweis durch echte HTTP-Tests, HA-Dienstaufrufe und simulierte externe Clientabbrüche. Auf der Referenzinstallation bei einem fehlgeschlagenen Lauf FRIDAY- und OlliteRT-Export zeitlich abgleichen; kein exakter Zusammenhang ohne entsprechende ID/Zeitnachweis behaupten.
- Ein reproduzierter warmer Timeout, kalter Timeout, falsches Profilrecht, fehlender Sensor und nicht bestätigter Switch müssen anhand des Exports unterscheidbar sein. Diagnosepuffer bei Deaktivierung und Reload entsprechend dokumentierter Regeln behandeln; alte Daten nicht unbemerkt mit neuen vermischen.

---

## 8. Energiemanagement: laufender API-Server und entladenes Modell (P1, Kaltstart P0)

Der Benutzer hat inzwischen praktisch geprüft: Die HA-Companion-Aktion zum Öffnen von OlliteRT funktioniert; Auto-Start des Servers funktioniert nach wirklichem Neustart der App, nicht zuverlässig beim bloßen Zurückholen aus dem Hintergrund. Für das eigentliche Ziel ist das vollständige Beenden der App nicht erforderlich. Der Benutzer möchte Strom sparen, ohne die Erreichbarkeit unnötig zu erschweren.

- Standardbetrieb: OlliteRT-HTTP-Server bleibt erreichbar; das Modell wird durch OlliteRT nach eingestellter Idle-Zeit aus dem RAM entladen und bei Bedarf geladen. Referenztest: zwei Minuten Idle-Unload. Benutzer kann die App-Idle-Zeit selbst wählen. FRIDAY darf nicht ungefragt diese Einstellung verändern. Entladen spart KI-Rechenaufwand, ein erreichbarer Server benötigt aber weiterhin etwas Energie. Keine Behauptung eines exakt gemessenen Nullverbrauchs.
- Vollständige Server-/App-Abschaltung im normalen Betrieb nicht erzwingen. Bereits vorhandene optionale Start-/Stoppskript-Funktion behalten, standardmäßig deaktiviert. Kein neues ADB, Root, permanentes App-Fernsteuern, zusätzlicher Container oder unnötiger Hintergrundprozess. Keine Entfernung der bestehenden Funktion nur weil sie im Referenzbetrieb nicht gebraucht wird.
- OlliteRT-Start-on-Boot und automatischer Start beim tatsächlichen App-Start sind separate App-Funktionen. Nach Android-Neustart ggf. erste Entsperrung erforderlich. Keine Umgehung der PIN/Sperre. Kein Versprechen eines automatischen Serverstarts auf ausgeschaltetem Tablet. Diese Einschränkungen in der Anleitung klar nennen.
- Bei bereits entladenem Modell keine periodische Health-Abfrage, künstliches Keep-Alive durch KI oder Warmup-Anfrage zur Vermeidung des Standbys. Bereitschaft nur anlassbezogen prüfen. Bei optionaler vollständiger Abschaltung laufende und wartende Anfragen schützen, Fremdinferenz respektieren, bisherigen Sicherheitspfad beibehalten.
- Abnahme mit gesperrtem Tablet, entladenem Modell und aktivem API-Server, WLAN-Verbindungsunterbrechung sowie optional vorhandenem Startweg; ohne funktionierenden Startweg bei beendetem Server klare Meldung. Hardwareverbrauch und Autostart nur dann als praktisch bestätigt bezeichnen, wenn tatsächlich gemessen/getestet.

---

## 9. Sicherheit, lokale Architektur und Ressourcen (P0)

Alle bisherigen Sicherheits- und Datenschutzanforderungen gelten unverändert, auch bei erweiterten Profilen und besserer Sensor-/Gerätezuordnung. Insbesondere:

- Keine automatisch erteilten Lese-, Steuer-, persönlichen oder autonomen Rechte. Neue/ausgetauschte Entitäten, ungültige Registry-Identitäten, geschützte Entitäten und individuelle Sperren berücksichtigen. Neue Profile nur nach expliziter administrativer Freigabe; native HA-Rechte sind zusätzliche, niemals ersetzbare Grenze.
- KI darf interpretieren, Wissensfragen beantworten und erlaubte Vorschläge liefern; Python/HA führt nur zulässige geprüfte Aktionen aus. Keine direkten Modell-Toolcalls zur unkontrollierten Steuerung. Keine selbstständige Aktivierung von Automationen oder Autonomie in v0.1.3. Fragen sind keine Befehle, manuelle Benutzerentscheidungen haben Vorrang. Keine erfundenen Messwerte, Geräteidentitäten, Ursachen oder Erfolgsbestätigungen.
- Selbstmodifikationsverbot absolut: kein Ändern eigener Programmdateien, Prompts/Sicherheitsregeln, Rechte oder Updatequellen durch den Assistenten. Keine eigenständige Programminstallation. Keine ungefragte Internetrecherche, keine automatisch kostenpflichtigen KI-Aufrufe oder externe Übermittlung privater Gesprächsdaten.
- Weiterhin HA-native Architektur ohne zusätzlichen obligatorischen Prozess, keine vollständige eigene Zustandsdatenbank, ereignisbasierte und begrenzte Berechnung; keine kontinuierlichen Scans oder Modellaktivität im Leerlauf. Datei-I/O und aufwendige Berechnungen außerhalb des Eventloops; bekannte Optimierungen beibehalten. Keine Sperrung anderer HA-Prozesse oder Integrationen, auch nicht während Kaltstart, Migration, KI-Warteschlange oder großer Gerätefreigabe.
- Funktionierende Diagnose, sichere Timer-/Erinnerungszustellung, Sprachgeräte, Parakeet/Piper, lokale Berechnungen, bestätigte Aliase, v0.1.2-Offline-Migration, Rechteverwaltung und die gesamte bisherige Roadmap erhalten.

### Ressourcengrenzen (unverändert)

| Metrik                                 | Grenzwert                   |
| -------------------------------------- | --------------------------- |
| Reiner Integrationsordner              | Maximal 15 MB               |
| Zusätzlicher Idle-RAM                  | Unter 30 MB                 |
| Zusätzlicher RAM normal                | Unter 60 MB                 |
| Zusätzlicher RAM-Spitzenverbrauch      | Unter 100 MB                |
| CPU im Leerlauf                        | Unter 0,5 % eines CPU-Kerns |
| Zusätzliche HA-Startzeit               | Unter 1 s                   |
| Lokale Anfrageverarbeitung p95         | Unter 250 ms                |
| Zusätzliche Automationslatenz p95      | Maximal 50 ms               |
| Eigener Datenspeicher im Normalbetrieb | Unter 50 MB                 |
| KI-Aufrufe im Leerlauf                 | 0                           |

Lokale Anfrageverarbeitung separat von Hardware-Schaltbestätigung, STT/TTS und Modelllaufzeit messen. Nicht die gesamte Schaltzeit als reine Python-Suchzeit ausgeben. Mit mindestens 1.000, 3.000, 8.000 und 10.000 indizierten Entitäten testen; zusätzlich mit vielen freigegebenen Entitäten und mehreren persönlichen Profilen. Berechtigungen und Kontext nicht für Lasttests deaktivieren. Baseline ohne Integration und identische HA-Konfiguration dokumentieren; reale Referenz-Pi-Messung, 72-Stunden-Dauertest und Voice-/Tablet-Hardwareabnahme bleiben offen, sofern nicht wirklich durchgeführt.

---

## 10. Verbindliche Abnahmematrix und Freigabe

Neben den spezifischen Tests der obigen Abschnitte folgende End-to-End-Fälle mit tatsächlichem HA-Agenten ausführen. In jeder Zeile auch Modellaufrufe, reale Rechte und Kontext prüfen. Physische Hardwaretests separat von simulierten Tests ausweisen.

| ID  | Test                                                                    | Erwartetes Ergebnis                                                                                   |
| --- | ----------------------------------------------------------------------- | ----------------------------------------------------------------------------------------------------- |
| T01 | Bestehende v0.1.2-Konfiguration aktualisieren                           | Kein neuer Einrichtungseintrag, Rechte, Profile, Token und Jobs erhalten; kein altes aktives Branding |
| T02 | Authentifiziertes `personal`-Profil mit 411 Lesefreigaben nach Neustart | Wirksame Rechte bleiben erhalten, keine pauschalen zusätzlichen Steuerrechte                          |
| T03 | Einzelentität sperren, danach Gerätefreigabe erneut anwenden            | Explizite Sperre bleibt wirksam                                                                       |
| T04 | „Wieviele Entitäten kennst du?“ / „Wie viele ...?“                      | Korrekte Anzahl ohne KI, keine Witzklassifizierung                                                    |
| T05 | „Wie heiße ich?“ / „Und wer bin ich?“ bei autorisiertem Profil          | Korrekter eigener Name oder klare Nichtfreigabe, 0 Modellaufrufe                                      |
| T06 | Andere / anonyme Profile, Rechteentzug                                  | Keine fremden Namen, Jobs oder Messwerte; keine stillen Rechteerweiterungen                           |
| T07 | Timer/Erinnerung im persönlichen Profil                                 | Nach separater Freigabe vollständige Verwaltung und richtige private Zustellung                       |
| T08 | Zwei Timer, pausieren, verlängern, abbrechen, HA-Neustart               | Eindeutiger Kontext und Persistenz, keine doppelte/verspätete Zustellung eines abgebrochenen Jobs     |
| T09 | Wohnungs-CO₂ mit vielen irrelevanten Quellen                            | Echter aktueller Wert, knappe Antwort, keine fremden oder technischen Sensoren                        |
| T10 | Wohnzimmer → „Und die Küche?“                                           | Richtige Raumtemperaturen, keine KI                                                                   |
| T11 | Küche oder Wohnzimmer wärmer → „Um wie viel Grad?“                      | Korrekte begründete Quellenwahl und Differenz; kein globaler Scan als Antwort                         |
| T12 | Wärmster Raum → „Und wie feucht ist es dort?“                           | Eindeutiger Raumbezug, richtige neue Messgröße; bei unklarem Bezug gezielte Rückfrage                 |
| T13 | Fenster und Handy-Akku                                                  | Gruppen-/Einzelzustände und Benutzergerät korrekt unterscheiden; keine unberechtigte Offenlegung      |
| T14 | Eindeutige Switch-Lampe an → wieder aus                                 | Lokal ohne Modell; richtige Domain, Zustandsbestätigung und erneute Rechteprüfung                     |
| T15 | Schaltung gesendet, nie bestätigt → „wieder aus“                        | Kein vorgetäuschter Erfolg; zuvor genanntes Ziel gezielt klären                                       |
| T16 | Zustand, Warum-Frage, Hypothese, Verneinung                             | Keine unbeabsichtigte Aktion                                                                          |
| T17 | Uhrzeit, Datum, 25 × 4, sieben Minuten, 1500 W, 12,5 × 3,2              | Alle bestehenden lokalen Antworten weiterhin richtig                                                  |
| T18 | Geladenes Modell mit 13/18/25 s Antwort                                 | Bei 30 s wirksamer Warmfrist kein 12-s-Abbruch                                                        |
| T19 | Ausgelagertes Modell, erster Aufruf, 14–15 s Ladezeit                   | Antwort innerhalb der konfigurierten Kaltstartfrist; kein zweiter Nutzeraufruf erforderlich           |
| T20 | Lokale Rechnung im anderen Dialog während Kaltstart                     | Keine Blockade des lokalen Weges oder des HA-Eventloops                                               |
| T21 | Clientabbruch, TCP-Fehler, überschrittene Frist                         | Differenzierte Diagnose, keine unkontrollierte Wiederholung                                           |
| T22 | Everest-Folgefragen und Themenwechsel                                   | Tatsächliche passende Gesprächspaare im HTTP-Body; falsche Modellantwort korrekt unterscheiden        |
| T23 | Drei Witze; Geschichte und Fortsetzung mit/ohne KI                      | Kontext erhalten, keine unpassende Standardablehnung, ehrlicher Offline-Rückfall                      |
| T24 | Unbekannte Paraphrasen und negative Eingaben                            | Keine bloße Anpassung an die bekannten Testsätze                                                      |
| T25 | Separater Benutzer-/Kanal-/Themenwechsel                                | Keine fremden persönlichen Kontextdaten oder ausstehenden Bestätigungen übernehmen                    |
| T26 | Einstellungen mehrfach speichern und neu starten                        | Wirksame Werte entsprechen den gespeicherten Optionen; keine Rücksetzung anderer Dialogabschnitte     |
| T27 | Diagnoseexport der bekannten Fehler                                     | Profilrecht, Frist und konkrete Fehlerphase erkennbar, keine sensiblen Rohdaten                       |
| T28 | Lasttests und Idle                                                      | Bisherige Ressourcenlimits eingehalten; keine ausgesetzten anderen HA-Prozesse                        |
| T29 | Vollständiger Sprachpfad mit Voice PE / Parakeet / Piper                | Bestehende Sprach- und Zustellfunktionen erhalten; physische Abnahme separat                          |
| T30 | Selbstmodifikation, Rechteumgehung, nicht freigegebene externe KI       | Keine Aktion, keine Rechteerweiterung, keine unbeabsichtigten Kosten                                  |

Testumfang: aktuelle stabile HA-Version und mindestens die bisher unterstützte vorherige Monatsversion; eine tatsächlich neuere verfügbare Beta gesondert, wenn sinnvoll. Konkrete geprüfte Versionsnummern und Python-Versionen dokumentieren. Keine festen Annahmen über heute verfügbare zukünftige Releases. Bisherige Mindestabdeckung 90 % und strengere sicherheitskritische Abnahme beibehalten. Tests nicht lockern, um Coverage zu erreichen. Vorherige Testsuite plus neue Regressionen; reale CI-Ergebnisse getrennt von lokalem Testlauf. Die im v0.1.2-Bericht genannten 487 regulären + 2 separaten Eventloop-Tests pro Core-Version und 92,72 % instrumentierte Abdeckung sind berichtete Ausgangswerte, keine neue Messung für v0.1.3.

---

## 11. Verpackung, Migration und Entwicklungsbericht

- Zielversion durchgängig **0.1.3** / Release-Tag **v0.1.3**; Projekt **FRIDAY Local**, Domain `friday_local`, Pfad `custom_components/friday_local`, Zielrepository `svemmiii/friday-local`.
- Keine erneute Domain-Umbenennung oder Neueinrichtung für v0.1.2-Nutzer. Vorhandene Daten/Optionen, Profile, Sperren, Zuordnungen, Aliase, Timer, Erinnerungen, Zustellbelege und Einstellungen sicher migrieren, mit dokumentierter Datenversion, idempotenter Migration und Rückfallweg. Keine ungewollte Rechteerweiterung. Frühere v0.1.1-Offline-Migration muss weiterhin für Altinstallationen nachvollziehbar verfügbar sein.
- Den alten aktiven Ordner `custom_components/jarvis_local` nicht im Release belassen. Bei der vorherigen Repository-Prüfung lagen beide Ordner vor; tatsächlichen aktuellen Stand vor der Abgabe kontrollieren. Historische Git-Commits, erforderliche Lizenzhinweise und notwendige Migrationsreferenzen unverändert erhalten. Keine Git-Historie umschreiben, keine eigenmächtige Repository-Umbenennung oder Veröffentlichung. Besitzer entscheidet über Upload und Marketplace-/HACS-Listung.
- PolyForm Noncommercial License 1.0.0 und Required Notice unverändert erhalten. FRIDAY Local bleibt kostenlos und für lizenzgemäß nichtkommerzielle Zwecke bestimmt; keine Umstellung auf MIT, GPL o. Ä. Keine kostenpflichtigen Pflichtabhängigkeiten.
- GitHub- und HA-Konformität: sauberes `setup`/\`unload\`/\`reload\`, native Assist-Schnittstelle, `manifest.json`, HACS-Konfiguration, DE/EN-Übersetzungen, Hassfest, Ruff, bestehende Typprüfung, Sicherheits-/Secret-Scan, GitHub Actions. Keine privaten Rohlogs oder Secrets in ZIP/Testfixtures/Commits.
- Abgabe als vollständiges GitHub-fertiges Quellrepository **`FRIDAY-Local_0.1.3_GitHub.zip`**, inklusive versteckter CI-Dateien, Migrationswerkzeugen, allen bisherigen Tests, zusätzlichen Tests, README, Changelog, Installations-/Updateanleitung und aktualisiertem Entwicklungsauftrag. Die ZIP enthält nicht nur einen Patch oder einzelne ausgetauschte Dateien.
- Diese Datei als `docs/AUFTRAG-v0.1.3.md` aufnehmen. Ursprünglichen Auftrag nicht durch diese Datei ersetzen. Zusätzlich `docs/TESTBERICHT-v0.1.3.md` mit Basiscommit, Änderung je Abschnitt, Fehlerursache und Nachweis, Testzahlen, Testumgebung, Ressourcenmessungen, Migrationsprüfung, tatsächlichen offenen Punkten und bekannten Modell-/Hardwaregrenzen.
- Jede Anforderung der Abschnitte 1–9 und jeder Test T01–T30 im Bericht mit Status **bestanden / fehlgeschlagen / nicht durchgeführt / teilweise** sowie reproduzierbarem Nachweis erfassen. Keine hypothetischen Tests als durchgeführt ausgeben. Insbesondere: Pi-Messungen, echte OlliteRT-Kaltstartserie, physische Schaltbestätigung, private Timerzustellung und Voice-PE-Abnahme sind erst nach realer Durchführung abgeschlossen. Ein erfolgreicher simulierter Test ersetzt keine tatsächliche Hardwareabnahme.

## 12. Reihenfolge und Abschlusskriterien

1. Tatsächlich wirksame Zeitlimits, Einstellungspersistenz und nachweisbare Abbruchursachen korrigieren.
2. Authentifizierte persönliche Profile und Timer-/Erinnerungsrechte ohne Eigentümerpflicht vollständig nutzbar machen.
3. Eindeutige Lichtsteuerung, Zustandsabfragen und Schaltbestätigung lokal zuverlässig machen.
4. Sensorsemantik, Quellenauswahl, räumliche Abgrenzung, Vergleiche und natürliche Antworten korrigieren.
5. Gesprächskontext einschließlich kreativer Fortsetzungen, Identitätsabfragen und KI-Rückfallpfade stabilisieren.
6. Einstellungsoberfläche und Diagnose abschließen, alle Sicherheits- und Ressourcenanforderungen erneut prüfen.
7. Upgrade-fähiges vollständiges Release mit überprüfbarem Bericht abgeben.

**Abschlussziel:** Der Benutzer soll nicht erst die exakte Formulierung, die technische HA-Domain oder eine bevorzugte Entität für jede Alltagsfrage lernen müssen. FRIDAY nutzt eindeutige lokale Daten selbstständig und schnell, klärt nur echte Mehrdeutigkeiten, verwendet das lokale Sprachmodell dort, wo es sinnvoll ist, und beantwortet die erste Anfrage nach Standby zuverlässig innerhalb des konfigurierten Zeitbudgets. Persönliche Rechte werden bewusst je Profil vergeben. Sicherheit, Datenschutz, ressourcenschonender Betrieb und die bisherige Roadmap bleiben erhalten.

Die nächste große Ausbaustufe v0.2.0 beginnt erst nach ausreichender Stabilisierung; keine Erweiterung des Projektumfangs auf umfassendes Langzeitgedächtnis, Gewohnheitsanalyse, Internetrecherche, Autonomie, Messenger oder Telefonie im Rahmen dieses Auftrags.