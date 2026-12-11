# Lokale KI und Tablet-Standby

Unter **Einstellungen → Geräte & Dienste → FRIDAY Local → Konfigurieren → Lokales Sprachmodell** die private Basisadresse und die Modell-ID eintragen. Das Kaltstartprofil aktivieren, wenn das Tablet Modelle auslagert. Standard sind 45 Sekunden für die gesamte Anfrage. Der einstellbare Bereich beträgt 15 bis 60 Sekunden.

## Drei unterschiedliche Zustände

| Zustand bei der Frage | Verhalten |
| --- | --- |
| Server und Modell bereit | FRIDAY nutzt die lokale Chat-Schnittstelle. Eine vorherige Antwort dient als Hinweis auf kürzliche Aktivität. Auch dann steht im Kaltstartprofil die restliche Gesamtfrist zur Verfügung. |
| Server erreichbar, Modell entladen | Die erste echte Frage darf das Modell laden. FRIDAY schickt eine Generierung. Ein zusätzliches Aufwärmprompt entfällt. |
| Server vollständig beendet | Mit gebundenem Startskript darf ein autorisierter Aufruf den Server starten. FRIDAY prüft die Bereitschaft während dieser Anfrage. Ohne nutzbaren Startweg meldet es die fehlende Erreichbarkeit. |

Eine langsame TCP-Verbindung, eine ausgelagerte Modelldatei und ein ausgeschaltetes Tablet haben unterschiedliche Folgen. Der Bereitschaftstest fragt bei Bedarf `/health?metrics=true` ab. Beim Fehlen dieser Erweiterung kann `/v1/models` den erreichbaren Server bestätigen. Eine erfolgreiche Modellliste allein belegt kein geladenes Modell. FRIDAY verschickt für die eigentliche Antwort höchstens eine Generierung pro Versuch. [OlliteRT-API](https://github.com/NightMean/OlliteRT/blob/main/docs/api/API.md) · [OlliteRT und Idle-Unload](https://github.com/NightMean/OlliteRT/blob/main/docs/FAQ.md)

## Zeitlimits und Diagnose

| Abschnitt | Verhalten |
| --- | --- |
| Gesamte Agentenanfrage | Die Frist beginnt vor der Benutzerprüfung. Normales Profil 15 s, Kaltstartprofil z. B. 45 s. Aufwecken, Statusprüfung, eventuelle Wartezeit und Generierung teilen diese Zeit. |
| Derselbe Dialog bzw. Modellwarteschlange | Maximal 2 s auf den jeweiligen freien Platz. Der Modellpfad begrenzt zusätzlich die Anzahl der Wartenden. Bei Überlastung meldet FRIDAY die belegte Ressource. |
| TCP-Verbindung und Bereitschaft | Verbindungsaufbau bis 2 s, ein Gesundheitstest bis 2 s, Modellliste bis 3 s. Nach dem eigenen Startskript frühestens alle 2 s prüfen, nur bis zum Ende der laufenden Anfrage. Starts sind auf einen Versuch je 60 s begrenzt. |
| Antwortgenerierung | Im normalen Profil höchstens 12 s. Im Kaltstartprofil zählt die noch vorhandene Gesamtzeit einschließlich Laden. Nach einem gekürzten Modellergebnis (`finish_reason=length`) erscheint eine eigene Meldung. |
| Zwischenmeldung | Bei längerer Wartezeit sendet FRIDAY nach etwa 1,5 s einen Hinweis über den nativen Assist-Stream. Die Ausgabe hängt von der Streaming-Unterstützung des Clients ab. Ein einfacher Serviceaufruf erhält die Endantwort. |
| Äußere Assist-Pipeline | Ein Client kann den Lauf vor der Frist des Agenten abbrechen. HA Core 2026.12.1 verwendet für die WebSocket-Pipeline standardmäßig 300 s und akzeptiert ein clientseitiges Limit. STT, TTS und Geräteverbindungen haben eine eigene Laufzeit. |

Unter **FRIDAY Local → Diagnose** den Puffer einschalten, die Frage einmal stellen und aktualisieren. Der Export enthält für FRIDAY-Anfragen Verarbeitungsphase, Frist, beobachteten Modellstatus, Fehlercode und Zeiten. Token stehen zur Verfügung, wenn der Server sie meldet. Bei einem Clientabbruch bleibt das Fremdgerät die Quelle für den konkreten Abbruchgrund. [Home-Assistant-Pipeline](https://github.com/home-assistant/core/blob/2026.12.1/homeassistant/components/assist_pipeline/websocket_api.py)

## Optionale Start- und Stoppskripte

Unter **Konfigurieren → Sprachgeräte und Modellstart** lässt sich ein bestehendes HA-Skript zum Starten binden. Es muss den Server über einen auf deinem Tablet funktionierenden Mechanismus starten. Der authentifizierte Eigentümer und ausdrücklich zum Start berechtigte lokale Sprachgeräte können diesen Weg auslösen. Eine neue IP, ein ausgetauschtes Skript oder ein anderes Sprachgerät erfordern eine erneute bewusste Bindung.

Für das vollständige Beenden ein **eigenes Stoppskript** wählen und die Wartezeit in Minuten einstellen. Der Standardwert **0** lässt den Server laufen. Der Abschaltpfad setzt den funktionierenden Startweg voraus. Nach erfolgreicher Nutzung setzt FRIDAY einen einmaligen Timer. Vor Ausführung prüft FRIDAY eigene laufende und wartende Anfragen, die Skriptidentität, das HA-Steuerrecht und einmalig den Serverstatus. Meldet der Server eine laufende Inferenz oder liefert er keinen belastbaren Leerlaufstatus, entfällt dieser Stopp. Eine während des Stopps eintreffende Modellanfrage wartet auf das Skript. Andere lokale Aufgaben können weiterlaufen. Bei mehreren unabhängigen KI-Clients sollte auch das Stoppskript die Beendigung atomar mit dem Server koordinieren, da fremde Clients nach der Statusprüfung noch einen Auftrag beginnen können. Der Skriptaufruf ist auf 10 s begrenzt.

Ein gesperrtes Galaxy-Tablet ist ein eigener Hardwaretest. Die Companion-App kann den Bildschirm einschalten. Die eingerichtete Bildschirmsperre bleibt wirksam. Android beschränkt außerdem App-Starts aus dem Hintergrund. Ob dein Startskript OlliteRT bei gesperrtem Display tatsächlich erreicht, hängt von den installierten Apps, Berechtigungen und dem Energiemanagement des Geräts ab. OlliteRT unterstützt als einfacheren Betriebszustand einen laufenden Server mit automatisch entladenem Modell. [Companion-Befehl für den Bildschirm](https://companion.home-assistant.io/docs/notifications/notification-commands/#screen-on) · [Android-Hintergrundstarts](https://developer.android.com/guide/components/activities/background-starts)
