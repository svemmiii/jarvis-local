# Lokale KI und Tablet-Standby

Unter **Einstellungen → Geräte & Dienste → FRIDAY Local → Konfigurieren → Lokales Sprachmodell** die private Basisadresse und die Modell-ID eintragen. Für den Tablet-Betrieb den API-Server laufen lassen und in OlliteRT das Modell bei längerer Pause entladen lassen. Im automatischen Modus prüft FRIDAY den Modellstatus bei einer echten Anfrage. Der Start eines vollständig beendeten Servers benötigt einen ausdrücklich gebundenen Startweg.

| Lokale Option | Vorgabe | Wirkung |
| --- | --- | --- |
| Automatisches Zeitmanagement | An | Bei genau bestätigter Modell-ID normale Frist. Bei unbekanntem Status oder entladenem Modell die längere Frist, im Automatikmodus höchstens 120 s. |
| Normale Gesamtfrist | 30 s | Manuell zwischen 15 und 120 s einstellbar. |
| Gesamtfrist mit Kaltstart | 60 s | Der erweiterte manuelle Modus erlaubt 15 bis 180 s. Eine bereits gespeicherte Frist wie 45 s bleibt erhalten. |

Alle Phasen teilen sich dieselbe monotone Gesamtfrist. Letzte Aktivität und eine erfolgreiche Modellliste allein beweisen keine Ladebereitschaft. Lokale Gerätebefehle müssen keine Modellwarteschlange durchlaufen. Der Server erhält keine Statusabfrage im Leerlauf. Bei kompakt beantwortbaren Fragen wird die Ausgabe begrenzt. 512 Ausgabetoken können bei 13 Token/s schon rund 39 Sekunden benötigen.

Der [initiale Lader von OlliteRT](https://github.com/NightMean/OlliteRT/blob/b49ca661/Android/src/app/src/main/java/com/ollitert/llm/server/service/ServerModelLoader.kt) kann eine eigene Testinferenz ausführen. Der [Ladepfad nach Idle-Unload](https://github.com/NightMean/OlliteRT/blob/b49ca661/Android/src/app/src/main/java/com/ollitert/llm/server/service/inference/ModelLifecycle.kt) initialisiert das Modell neu. FRIDAY verwendet danach den echten Auftrag. Eine zusätzliche FRIDAY-Testinferenz ist deaktiviert und wird in dieser Version nicht angeboten. Es liegt kein Messnachweis für einen Vorteil auf dem Referenztablet vor.

## Drei unterschiedliche Zustände

| Zustand bei der Frage | Verhalten |
| --- | --- |
| Server und Modell bereit | Ein positiver Status für genau das ausgewählte Modell erlaubt die normale Frist. Eine kürzlich eingegangene Antwort (`recent`) ist lediglich ein Hinweis. Bei unklarer Bereitschaft gilt mit aktivem Kaltstart die längere Frist. |
| Server erreichbar, Modell entladen | Die erste echte Frage darf das Modell laden. FRIDAY schickt eine Generierung. Ein zusätzliches Aufwärmprompt entfällt. |
| Server vollständig beendet | Mit gebundenem Startskript darf ein autorisierter Aufruf den Server starten. FRIDAY prüft die Bereitschaft während dieser Anfrage. Ohne nutzbaren Startweg meldet es die fehlende Erreichbarkeit. |

Eine langsame TCP-Verbindung, eine ausgelagerte Modelldatei und ein ausgeschaltetes Tablet haben unterschiedliche Folgen. Der Bereitschaftstest fragt bei Bedarf `/health?metrics=true` ab. Beim Fehlen dieser Erweiterung kann `/v1/models` den erreichbaren Server bestätigen. Eine erfolgreiche Modellliste allein belegt kein geladenes Modell. Nur eine ausdrückliche 503-Ablehnung vor Annahme der Generierung wegen Modellladung kann bei aktiviertem Kaltstart und unterstütztem Statusabruf zu genau einem weiteren Versuch führen. Die Frist läuft dabei weiter. Ein unklarer Abbruch löst keine Wiederholung aus. [OlliteRT-API](https://github.com/NightMean/OlliteRT/blob/main/docs/api/API.md) · [OlliteRT und Idle-Unload](https://github.com/NightMean/OlliteRT/blob/main/docs/FAQ.md)

## Zeitlimits und Diagnose

| Abschnitt | Verhalten |
| --- | --- |
| Gesamte Agentenanfrage | Die Frist beginnt vor der Benutzerprüfung. Vorgaben sind 30 s normal und 60 s mit Kaltstart. Beide werden vom selben monotonen Beginn an gerechnet. Aufwecken, Statusprüfung, eventuelle Wartezeit und Generierung teilen diese Zeit. |
| Derselbe Dialog bzw. Modellwarteschlange | Maximal 2 s auf den jeweiligen freien Platz. Der Modellpfad begrenzt zusätzlich die Anzahl der Wartenden. Bei Überlastung meldet FRIDAY die belegte Ressource. |
| TCP-Verbindung und Bereitschaft | Verbindungsaufbau bis 2 s, ein Gesundheitstest bis 2 s, Modellliste bis 3 s. Nach dem eigenen Startskript frühestens alle 2 s prüfen, nur bis zum Ende der laufenden Anfrage. Starts sind auf einen Versuch je 60 s begrenzt. |
| Antwortgenerierung | Für lokale Modelle zählt die verbleibende Gesamtzeit. Eine abgeschnittene Modellantwort (`finish_reason=length`) wird als solche gemeldet. Die gesonderten Grenzen und die Zustimmung für kostenpflichtige Anfragen bleiben unverändert. |
| Zwischenmeldung | Bei längerer Wartezeit sendet FRIDAY nach etwa 1,5 s einen Fortschrittshinweis als separates Assist-Statusfeld. Er gelangt nicht in den endgültigen Antworttext. Die Ausgabe hängt von der Streaming-Unterstützung des Clients ab. Ein einfacher Serviceaufruf erhält die Endantwort. |
| Äußere Assist-Pipeline | Ein Client kann den Lauf vor der Frist des Agenten abbrechen. HA Core 2026.12.2 verwendet für die WebSocket-Pipeline standardmäßig 300 s und akzeptiert ein clientseitiges Limit. STT, TTS und Geräteverbindungen haben eine eigene Laufzeit. |

Unter **FRIDAY Local → Diagnose** den Puffer einschalten, die Frage einmal stellen und aktualisieren. Der Export enthält für FRIDAY-Anfragen Verarbeitungsphase, Frist, beobachteten Modellstatus, Fehlercode und Zeiten. Token stehen zur Verfügung, wenn der Server sie meldet. Bei einem Clientabbruch bleibt das Fremdgerät die Quelle für den konkreten Abbruchgrund. [Home-Assistant-Pipeline](https://github.com/home-assistant/core/blob/2026.12.2/homeassistant/components/assist_pipeline/websocket_api.py)

**Auswertung.** Im Assist-Textdialog und über `conversation.process` jeweils denselben Agenten auswählen. `budget_s` beschreibt die Gesamtfrist, `generation_budget_s` die Restzeit für die Antwort. `error_phase`, `timeout_kind` und `phase_limit_s` trennen eine belegte Warteschlange von einem Zeitablauf bei der Generierung. Eine vom Server gemeldete 499 bezeichnet eine geschlossene Clientverbindung. Für die Ursachenanalyse die Uhrzeiten und, sofern der Server sie protokolliert, die Anfrage-IDs vergleichen. Eine gestoppte Anfrage kann am Tablet bereits einen Ladevorgang ausgelöst haben.

## Optionale Start- und Stoppskripte

Unter **Konfigurieren → Sprachgeräte und Modellstart** lässt sich ein bestehendes HA-Skript zum Starten binden. Es muss den Server über einen auf deinem Tablet funktionierenden Mechanismus starten. Der authentifizierte Eigentümer und ausdrücklich zum Start berechtigte lokale Sprachgeräte können diesen Weg auslösen. Eine neue IP, ein ausgetauschtes Skript oder ein anderes Sprachgerät erfordern eine erneute bewusste Bindung.

Unter **Erweitert** ist ein separates Stoppskript optional. Ohne Stoppskript kann der bestätigte lokale OlliteRT-Server den eigenen Stoppbefehl empfangen. Die Wartezeit von **0 Minuten** deaktiviert den Stopp. Zusätzlich muss das Eigentümerkonto den Kaltstart konfigurieren und die exklusive automatische Wartung, den real getesteten Wiederanlauf und das Beenden in **KI & Sprache** freigeben. Änderungen am lokalen Ziel, Modell, Token oder Startweg erfordern eine neue Bestätigung.

Nach erfolgreicher Nutzung setzt FRIDAY einen einmaligen Timer. Ein Stopp setzt genau ein aktives menschliches HA-Konto, eine freigegebene GPS-Quelle mit eindeutigem Abwesenheitsstatus und freie Auftragswarteschlangen voraus. Ein laufender Timer oder eine aktive Anfrage verhindert ihn. Ein bloßer Schlafhinweis reicht nicht. Bei mehreren Konten bleibt der Server erreichbar. Das Stoppskript darf höchstens zehn Sekunden laufen. Ein angenommener Stoppbefehl belegt keinen physischen Gerätezustand. Eine neue autorisierte Modellfrage darf den gebundenen Startweg einmal innerhalb von 60 Sekunden auslösen.

### Unterstütztes Wartungsprotokoll

Der Adapter folgt dem [OlliteRT-Quellstand b49ca661](https://github.com/NightMean/OlliteRT/blob/b49ca661/Android/src/app/src/main/java/com/ollitert/llm/server/service/http/ServerControlHandler.kt#L95-L109) und der [Integrationsbeschreibung](https://github.com/NightMean/OlliteRT/blob/b49ca661/docs/integrations/HOME_ASSISTANT.md). FRIDAY prüft `GET /health?metrics=true` am konfigurierten lokalen Server. Nur ein übereinstimmender Modellname und ausdrücklich bestätigter Leerlauf erlauben die Verwaltung. `POST /v1/server/reload` beziehungsweise `POST /v1/server/stop` verwenden den vorhandenen Zugang und einen leeren Body mit `Content-Length: 0`. Umleitungen werden abgelehnt. Nach einem Reload prüft FRIDAY frühestens alle zwei Sekunden und maximal 60 Sekunden lang den Status. Es erwartet eine Ladephase oder zurückgesetzte Laufzeit und eine abschließende Bestätigung für dasselbe Modell. Eine sehr schnelle Wartung ohne erkennbaren Wechsel kann daher unbestätigt bleiben.

Die Statusprüfung sperrt fremde Apps nicht. Bei geteilter Nutzung bleibt die Automatik aus. Für einen manuellen Versuch müssen auch andere Nutzer ihre Anfragen beendet haben. Ein Wartungsvorgang ändert weder die App-Optionen noch das persönliche FRIDAY-Gedächtnis. Eine Energieeinsparung wurde nicht gemessen.

Für die Referenzprobe in OlliteRT zwei Minuten Inaktivität bis zum Entladen wählen. FRIDAY verändert diese App-Einstellung nicht. Auch ein erreichbarer Server im Leerlauf braucht Energie. Die Startoption beim Hochfahren von Android und der Serverstart beim tatsächlichen Öffnen der App sind getrennte Funktionen. Das Zurückholen einer bereits laufenden App in den Vordergrund genügt unter Umständen nicht. Nach einem Neustart kann die erste Entsperrung erforderlich sein. Ein ausgeschaltetes Tablet ist auf diesem Weg nicht erreichbar.

Ein gesperrtes Galaxy-Tablet ist ein eigener Hardwaretest. Die Companion-App kann den Bildschirm einschalten. Die eingerichtete Bildschirmsperre bleibt wirksam. Android beschränkt außerdem App-Starts aus dem Hintergrund. Ob dein Startskript OlliteRT bei gesperrtem Display tatsächlich erreicht, hängt von den installierten Apps, Berechtigungen und dem Energiemanagement des Geräts ab. OlliteRT unterstützt als einfacheren Betriebszustand einen laufenden Server mit automatisch entladenem Modell. [Companion-Befehl für den Bildschirm](https://companion.home-assistant.io/docs/notifications/notification-commands/#screen-on) · [Android-Hintergrundstarts](https://developer.android.com/guide/components/activities/background-starts)
