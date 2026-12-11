# Aufbau

Der Config Entry hält eine Runtime mit Metadatenindex, Rechteverwaltung, getrennten Gesprächssitzungen, Datenquellen, Modellclients, Fälligkeitsverwaltung und Profilbewertung. HA bleibt für STT, TTS, das Wake Word und den normalen Gerätebetrieb zuständig.

| Baustein | Verantwortung |
| --- | --- |
| `conversation.py`, `runtime.py`, `context.py` | Native ConversationEntity und ChatLog, Sprache, Identität, Isolation nach Kanal und Sitzung, Abbruch, Fristen, begrenzte Wiederholungserkennung. |
| `catalog.py`, `model.py` | Registry-Metadaten, Anzeigenamen, Geräte, Bereiche und Klassen. Registry-Änderungen lösen zusammengefasste Aktualisierungen aus. |
| `access.py`, `profiles.py`, `admin.py`, `www/` | Aktuelle HA-Rechte, getrennte Eigentümer-, Konto- und Satellitenfreigaben, serverseitig gebundene Änderungsvorschau und administratives Panel. |
| `intents.py`, `router.py`, `actions.py` | DE/EN-Satzauflösung, Rückfragen, Wiederaufnahme exakter Ziele, Zustandsprüfung nach explizitem Geräteauftrag. |
| `readings.py`, `presence.py` | Aktuelle Messwerte, Einheiten, Vergleich, Wetter, quellengebundene Anwesenheits- und Ruhebewertung. |
| `bindings.py`, `tts.py` | An die Registry gebundene Geräte, Ortsquellen und Startskripte. Optionale lokale Sprachausgabe mit begrenzten PCM-Daten pro Antwort und pro Ruhepegel getrenntem HA-Cache. |
| `provider.py`, `history.py`, `public_questions.py` | Begrenzter HTTP-Client für das konfigurierte Modell, Kostenschätzung, Nutzungszähler, Warteschlange, Antwortschema und Fehlerbehandlung. |
| `storage.py`, `durations.py`, `schedule.py`, `delivery.py` | Versionierter HA Store, Prüfung kritischer Schreibvorgänge, persönliche und gerätegebundene Termine in UTC, ein nächster Fälligkeitscallback und Zustellbelege. |
| `translations/`, `speech/`, `diagnostics.py` | HA-Oberfläche und gesprochene Antworten in Deutsch und Englisch, zusammengefasste Diagnosedaten. |

Die maximale Entitätenzahl beträgt 10.000, die Größe einer Steuergruppe 24. Pro Eintrag gibt es bis zu 32 aktive Dialogsitzungen. Der Kontext für Folgeaufträge gilt standardmäßig 120 Sekunden. Für KI-Anfragen gelten standardmäßig eine laufende Generierung pro Provider und höchstens vier Wartende. Überlastung, fehlende Rechte und unbekannte Ziele haben eigene Rückmeldungen. Modellserver erhalten im Leerlauf keine Warmhalteanfragen.

Die direkte Gerätebedienung und die semantische Zuordnung verwenden dieselbe lokale Rechteprüfung. Die KI erhält höchstens sechs Zielbeschreibungen. Ein neu vorgeschlagenes Schaltziel verlangt ein zeitlich begrenztes Ja im ursprünglichen Dialog. Für allgemeine Folgefragen liest FRIDAY passende, dem aktuellen Agenten, der Sitzung, Sprache und dem nachgewiesenen Profil sowie Kanal zugeordnete Gesprächspaare aus dem HA-ChatLog. Die externe KI erhält ausschließlich einzeln freigegebene Sachfragen.
