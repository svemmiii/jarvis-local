# Aufbau

Der Config Entry hält eine Runtime mit Metadatenindex, Rechteverwaltung, getrennten Gesprächssitzungen, Datenquellen, Modellclients, Fälligkeitsverwaltung und Profilbewertung. HA bleibt für STT, TTS, das Wake Word und den normalen Gerätebetrieb zuständig.

| Baustein | Verantwortung |
| --- | --- |
| `conversation.py`, `runtime.py`, `context.py` | Native ConversationEntity und ChatLog, Sprache, Identität, Isolation nach Kanal und Sitzung, Abbruch, Fristen, begrenzte Wiederholungserkennung. |
| `catalog.py`, `model.py` | Registry-Metadaten, Anzeigenamen, Geräte, Bereiche und Klassen. Registry-Änderungen lösen zusammengefasste Aktualisierungen aus. |
| `access.py`, `profiles.py`, `admin.py`, `www/` | Aktuelle HA-Rechte, getrennte Eigentümer-, Konto- und Satellitenfreigaben, serverseitig gebundene Änderungsvorschau und HA-Verwaltung. |
| `intents.py`, `router.py`, `actions.py` | DE/EN-Satzauflösung, Rückfragen, Wiederaufnahme exakter Ziele, Zustandsprüfung nach explizitem Geräteauftrag. |
| `readings.py`, `presence.py` | Aktuelle Messwerte, Einheiten, Vergleich, Wetter, quellengebundene Anwesenheits- und Ruhebewertung. |
| `bindings.py`, `tts.py` | An die Registry gebundene Geräte, Ortsquellen und Startskripte. Optionale lokale Sprachausgabe mit begrenzten PCM-Daten pro Antwort und pro Ruhepegel getrenntem HA-Cache. |
| `provider.py`, `history.py`, `public_questions.py` | Begrenzter HTTP-Client für das konfigurierte Modell, Kostenschätzung, Nutzungszähler, Warteschlange, Antwortschema und Fehlerbehandlung. |
| `maintenance.py` | Getrennte Zustimmung am lokalen Ziel, Tagesplanung, begrenzte Wiederherstellung und Verifikation über die OlliteRT-Schnittstelle. Eine Sperre koordiniert ausschließlich den betroffenen Modellclient. |
| `storage.py`, `durations.py`, `schedule.py`, `delivery.py` | Versionierter HA Store, Prüfung kritischer Schreibvorgänge, persönliche und gerätegebundene Termine in UTC, ein nächster Fälligkeitscallback und Zustellbelege. |
| `policy.py`, `console.py` | Aus HA-Exposition und Registry abgeleitete Regeln, explizite Verbote, verifizierte Companion-Zuordnung und nach Konto getrennter WebSocket-Endpunkt. |
| `abilities.py`, `plans.py` | Aktuelle Feature-Enums und Parameterlisten, feste lokale Aktionen, einmalige persistente Zeitaufträge. Die Fälligkeiten nutzen denselben Wecker wie Timer. |
| `journal.py`, `memory.py` | Versionierter privater Store je Eintrag. Änderungsstand und Identität schützen bestätigte Notizen, Korrekturen und Aufträge. |
| `people.py` | Eigene Companion-Geräte und HA-Personen über Registry-Belege verknüpfen, Konflikte erkennen und die bestätigte Geräteauswahl je Konto prüfen. |
| `relations.py`, `correlation.py` | Bestätigte Gruppen bis 16 Zielentitäten, getrennt erlaubte Versorgungsaktionen, Abbruch bei manuellen Eingriffen und optionale Recorder-Auswertung zweier gewählter Quellen. |
| `habits.py`, `encyclopedia.py` | Persönlich aktivierte Recorder-Auswertung auf Anfrage und getrennt genehmigte, einmalige Recherche am öffentlichen Wikimedia-Endpunkt. |
| `retrospect.py` | Tagesfenster in der HA-Zeitzone, begrenzte Zustandsabfragen im Recorder-Executor und zeitgewichtete Berechnung belegter Intervalle. |
| `translations/`, `speech/`, `diagnostics.py` | HA-Oberfläche und gesprochene Antworten in Deutsch und Englisch, zusammengefasste Diagnosedaten. |

Die maximale Entitätenzahl beträgt 10.000, die Größe einer einfachen Sammelaktion 24. Für bestätigte Gerätebeziehungen gilt eine eigene Grenze von 16 Zielentitäten. Pro Eintrag gibt es bis zu 64 aktive Dialogsitzungen mit jeweils höchstens 32 typisierten Bezügen. Persönliche Textbezüge gelten standardmäßig zehn Minuten, viele Aktionsbestätigungen höchstens 30 Sekunden im selben Dialog. Die Vorschau für eine Gerätebeziehung läuft nach 60 Sekunden ab. Der kanalübergreifende Bezug bleibt für denselben verifizierten Benutzer auf 120 Sekunden begrenzt. Für KI-Anfragen gelten standardmäßig eine laufende Generierung pro Provider und höchstens vier Wartende. Überlastung, fehlende Rechte und unbekannte Ziele haben eigene Rückmeldungen. Modellserver erhalten im Leerlauf keine Warmhalteanfragen.

Die direkte Gerätebedienung und die semantische Zuordnung verwenden dieselbe lokale Rechteprüfung. Die KI erhält höchstens sechs Zielbeschreibungen. Ein neu vorgeschlagenes Schaltziel verlangt ein zeitlich begrenztes Ja im ursprünglichen Dialog. Für allgemeine Folgefragen liest FRIDAY passende, dem aktuellen Agenten, der Sitzung, Sprache und dem nachgewiesenen Profil sowie Kanal zugeordnete Gesprächspaare aus dem HA-ChatLog. Die externe KI erhält ausschließlich einzeln freigegebene Sachfragen.
