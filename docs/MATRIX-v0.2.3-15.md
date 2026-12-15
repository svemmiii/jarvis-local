# FRIDAY Local v0.2.3 · Ergänzung zur Abnahme, Stand 15

14. Dezember 2026 · [Alle 20 Reparaturbereiche und 32 Abnahmegruppen](MATRIX-v0.2.3-12.md) · [Ergänzung 13](MATRIX-v0.2.3-13.md) · [Ergänzung 14](MATRIX-v0.2.3-14.md) · [Prüfbericht](STAND-v0.2.3-15.md)

Diese Ergänzung aktualisiert die nachstehenden Einzelbefunde. Die übrigen Anforderungen und offenen Praxisnachweise der vorherigen Matrix gelten weiter.

| Anforderungen | Nachweis in diesem Stand | Offener Punkt |
|---|---|---|
| R23-01, R23-17, A23-02, A23-29, A23-30 | [Getrennte Auswertung für reale und simulierte Endpunkte](GEMMA-v0.2.3-15.md). Die neue Auswertung hat 33 eigene Prüfungen. Die geprüften 45 Modellaufgaben liefen auf beiden Cores mit künstlichen Antworten. | Referenzmodell, echte Inferenz, unbekannte Anfragen und belastbare Trennung von App-Start und Modellnachladen. |
| R23-02, R23-03, R23-10, A23-17 bis A23-19 | [40 Integrationstests und 96 weitere Gespräche](SPRACHE-v0.2.3-15.md). Die Trennung von Timer und Schaltauftrag funktioniert in den geprüften Situationen ohne falsche Löschung. | 14 verpasste Abbrüche. Im separaten Satz mit konkurrierenden Aufträgen gelangen 10 der 24 gewünschten Abbrüche. A23-18 bleibt fachlich offen. |
| R23-10, A23-20 | Abbruchbeleg, Wiederherstellung, simulierte Fälligkeit, kein nachträglicher Testdienst und keine unerwartete Zustellung im Updateversuch. | Echte Benachrichtigung, Uhrzeit und Verlauf nach Fälligkeit an realen Geräten. |
| R23-11, R23-19 | Speichern und Rücklesen im Browser auf beiden HA-Versionen. Portübergabe nur in der Testumgebung korrigiert. | Reale Installation und persönliche Anrede im konkreten Profil. |
| R23-18, A23-31 | Beide Hauptläufe, gesonderte Laufzeitprüfungen und 1.405 Vorprüfungen sowie Neuladetest des Green-Pakets im x86-Labor. | Messungen mit echtem Home Assistant Green, Lastprofilen, Ressourcen und mehrtägiger Kontrolle. |
| R23-20, A23-32 | Die [Fallliste](FAELLE-v0.2.3-15.md) enthält den Vergleich der 96 Gespräche und sämtliche 86 verfehlten Schritte der bekannten generierten Reihen. | Die unabhängige deutsche Erstversuchsquote und die echte Erkennung gesprochener Eingaben sind offen. |

**G-CORE-23 bleibt offen.** Keine allgemeine Freigabe, keine neuen Autonomiefunktionen und keine Änderung der bisherigen Grenzwerte. Für die englische Basis gelten die bisherigen Regressionstests.
