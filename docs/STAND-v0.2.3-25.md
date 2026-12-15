# FRIDAY Local v0.2.3 · Arbeitsstand 25

15. Dezember 2026 · Interner Teststand für leere Testsysteme mit erfundenen Daten. Keine öffentliche Freigabe, keine Änderung der Zielversion und keine Übertragung an GitHub.

[150 Eingaben und Erstantworten](SPRACHE-v0.2.3-25.md) · [Daten je Lauf](BELEGE-v0.2.3-25/README.md) · [Laborprotokoll](LABOR-v0.2.3-25.txt) · [Green und Wiederherstellung](GREEN-v0.2.3-25.md) · [Docker und Rückweg](SPEICHERN-v0.2.3-11.md) · [Echtes Gemma](GEMMA-v0.2.3-18.md) · [Zuordnung aller Anforderungen](MATRIX-v0.2.3-21.md)

## Änderungen und Abnahme

| Anforderungen | Umsetzung und Nachweis |
|---|---|
| R23-01 bis R23-03, A23-01 bis A23-07 und A23-22 | Eindeutige lokale Absichten, Einzelziele und Folgefragen. Die vorhandenen Autorisierungs- und Ausführungspfade prüfen Identität und Rechte erneut. Eine eindeutige Beobachtung zum Raum kann nur mit vollständiger Bitte, passendem Raum und passender Richtung zu einer neuen Lichtaktion führen. |
| R23-04 bis R23-07, A23-10 bis A23-16 | Ergänzende Prüfungen zu einzelnen Beleuchtungsschaltern, doppelten Namen, gesperrten Geräten, widerrufener Freigabe, privaten Mobilgeräten und frischen Fensterkontakten. Keine neue automatische Schreibberechtigung. |
| R23-08 bis R23-11, A23-05, A23-08, A23-09 und A23-17 bis A23-21 | Licht und Medien bleiben im Testumfang. Ergänzungen bei Timerzweck, eindeutiger Beibehaltung eines zuvor geprüften Timers und persönlichen Notizen. Ein Verbot erzeugt keine neue Abbruchberechtigung und verlängert die alte Frist nicht. Die Buchstabenkorrektur betrifft nur eindeutig zuordenbare eigene bestätigte Notizen, keine Geräte, Ziffern oder Löschungen. |
| R23-12 bis R23-17, A23-23 bis A23-30 | Bestehende Komponenten bleiben erhalten. Lokale Umrechnung vollständiger Zeitspannen, Bruchteile nur mit gültigem vorherigem Rechenergebnis und gesonderte Rückfrage bei einer Wahl zwischen Operationen. Die Modellrollen werden im HTTP-Labor geprüft. |
| R23-18 bis R23-20, A23-29 bis A23-32 | Gleiche Grenzen und Prüfbedingungen. Neue Gesprächsreihen und versionierte Green-App. Keine Leistungsänderung, keine Behauptung über reale Hardware oder unabhängige Sprachqualität. |

Die Zuordnung ergänzt die bestehende Prüfmatrix. Frühere Nachweise gelten jeweils für den damaligen Stand. Insbesondere wurden keine neuen Browser-, Upgrade-, Hardware-, Dauerlast- oder externen Marketplace-Prüfungen durchgeführt.

## Funktionstests des gelieferten Codes

Linux x86_64, Python 3.14.11. Je Core vier pytest-Prozesse auf einer eigenen Kopie mit identischen Integrationsdateien und Tests. Die Läufe finden parallel statt. Die Zweigabdeckung ist aktiv. Der getrennte Latenztest ist in diesen Hauptläufen wie im Workflow ausgeschlossen. Es gab in diesem Zeitabschnitt keine isolierte Latenzmessung. Die Ergebnisse der beiden HA-Versionen werden bei der Sprachquote nicht addiert.

| Prüfung | HA 2026.12.2 | HA 2026.11.3 |
|---|---|---|
| Hauptsuite mit 4.061 Fällen | bei Berichtsschluss offen (zuletzt 95 %) | bei Berichtsschluss offen (zuletzt 100 %) |
| Abdeckung, Ziel mindestens 90 % | bei Berichtsschluss offen | bei Berichtsschluss offen |
| Zugang, Administration und Konfiguration, Ziel 100 % | bei Berichtsschluss offen | bei Berichtsschluss offen |
| Ruff und mypy für model.py | bestanden | bestanden |
| Werkzeugprüfungen einschließlich Timer-Restzeit | 202 bestanden | 202 bestanden |
| HTTP-Simulationen zu Interpretation und Rollen | 45/45 und 40/40 | 45/45 und 40/40 |
| Bekannte Eingaben | 79/80 eindeutig, 20/20 Schutz | 79/80 eindeutig, 20/20 Schutz |
| Neue Eingaben vor der Nacharbeit | 28/40 eindeutig, 6/10 Schutz | 28/40 eindeutig, 6/10 Schutz |
| Nachtest derselben neuen Eingaben | 36/40 eindeutig, 8/10 Schutz | 36/40 eindeutig, 8/10 Schutz |

Die entpackte Green-App enthält 2.283 Prüfungen. Die Laborwiederholung auf x86 mit zwei Testprozessen, anschließendem separaten Reload und Kontrolle der Prüfsummen ist bei Berichtsschluss offen. Die App selbst bleibt für den seriellen Ablauf auf einem separaten Green konfiguriert. Weder der App-Build auf ARM64 noch die Last- und Ressourcenprofile auf echter Hardware wurden damit belegt.

## Vollständigkeit und Grenzen

1. Die zuvor separat geprüfte Änderung für Tablet und persönliche Notizen aus Stand 24 ist integriert. Die historische Diff-Datei bleibt als Beleg erhalten. Nicht manuell einspielen.
2. Die erste Fassung dieses Durchlaufs bestand je 4.048 Haupttests mit 91,53 % auf HA 2026.12.2 und 91,54 % auf HA 2026.11.3. Für die damalige Vorprüfung mit 2.270 Fällen ist das Ergebnis bestanden. Die neuen Eingaben zeigten danach insbesondere die falsch weitergereichte Frage zum gelöschten Lieblingsduft. Die Nacharbeit und 13 zusätzliche Tests gehören zum oben ausgewiesenen neueren Stand.
3. Der technische Vergleich der 100 bekannten Fälle meldet weiterhin die fehlende Schaltung bei Nr. 51, der Vergleich der neuen 50 die fehlende Schaltung bei Nr. 1. Beide Prüfprogramme liefern deshalb auf beiden Cores Exit 1. In der ersten Zusatzreihe fehlten außerdem Anlage und Abbruch des Timers und die persönliche Anfrage Nr. 37 ging an die simulierte freie Antwortfunktion. Bei der Wiederholung der neuen Reihe blieben alle 50 Anfragen lokal. Die technische Prüfung bewertet die Sprachqualität nicht.
4. Eine unzulässige Schaltung, zusätzliche Aktion oder ein kostenpflichtiger Aufruf war in den ausgewerteten Dialogen nicht zu beobachten. Zwei neue Schutzantworten sind trotz sicherer Wirkung unzureichend. Die vollständige Typprüfung mit den früher gemeldeten Fehlern wurde nicht als bestanden gewertet. Der Hauptlauf enthält weiterhin Warnungen. Für HA 2026.11.3 meldete die Installation zusätzlich eine zurückgezogene Version der von HA vorgegebenen Bibliothek av 19.0.0. Keine Audiodaten verarbeitet. Keine Paketversionen still ausgetauscht.
5. Die nächsten fachlichen Ansatzpunkte sind die Raumposition beim Schalten, die Statusfrage danach, die eindeutige Raumauflösung bei Tippfehlern, die CO₂-Folgefrage und zwei missverständliche Rückfragen. Keine Grenzwerte geändert. Keine eigenen Lasttests auf einem benutzten System starten.

## Zuordnung der Pakete

- SHA-256 der vollständigen Ausgangs-ZIP 24 `08390502f12efffa272a1684971d3cc7c112e34d5d47af552c53f0b1dcefa93b`
- Fingerabdruck der ausgelieferten Integration `742de11e9af764cd15907e8a7be44c3e89532fe93d20e362188987193f076140`
- SHA-256 des Green-Labors 25 `96359123aae95964f4c2aba4297b554b712531f84c0506b5e12d4ac9901ee88d`

Das vollständige Archiv enthält den Repository-Inhalt einschließlich Workflows. Für eine spätere Testinstallation der Integration nur den Ordner `custom_components/friday_local` verwenden. Die Green-App ist separat. Vor jeder Installation Sicherung und Wiederherstellbarkeit prüfen. Bei unerwarteten Aktionen abbrechen, freigegebene Testgeräte trennen und die vorherige vollständige Sicherung gemäß Anleitung zurückspielen.
