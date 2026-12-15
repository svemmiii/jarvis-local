# FRIDAY Local v0.2.3 · Stand 20

15. Dezember 2026 · interner Teststand für eine getrennte Umgebung · keine öffentliche Freigabe

[Deutsch und Erstfehler](SPRACHE-v0.2.3-20.md) · [Modellbewertung](GEMMA-v0.2.3-20.md) · [Green und Rückweg](GREEN-v0.2.3-20.md) · [Docker und Wiederherstellung](SPEICHERN-v0.2.3-11.md) · [Laborprotokoll](LABOR-v0.2.3-20.txt)

Nach „Soll Fensterlicht an oder aus?“ ging bei „Leuchtet die noch?“ die eindeutige Referenz verloren. Der Router verwendet jetzt auch hier die bestehende Auswertung für Zustandsfragen. Die lokale Grammatik erkennt Schreibfehler und Doppelfragen. Bei Prozenten ohne eindeutige Messgröße wird nachgefragt. Für indirekte Fragen erlaubt interpreter.light_read_hint nur eine Prüfung der Lesebedeutung mit der vorherigen Leuchte. Die Referenz wird einmalig verbraucht. Obergrenze 30 Sekunden, Rechte, Geräteidentität und aktive Aufträge werden erneut kontrolliert. Kein Modellvorschlag darf hier schalten. Kein Leistungsumbau und keine Änderung der bisherigen Grenzwerte.

Grundlage Stand 19 mit SHA-256 4dcbe123843ec77d66355dd9bb0ca7ebdb21e2688b802122bfb26c4c17c5fc34. Komponentenfingerabdruck 062ee9985c6f5a12a8c70642bf113134342403195ad141544c1364d25c0a193e. Linux x86_64, Python 3.14.10, je sieben lokale pytest-Prozesse in getrennten Kopien. Die Testwerkzeuge für Timer und HTTP wurden zusätzlich zur eingefrorenen Hauptfassung geprüft. Die Integration und Haupttests blieben dabei unverändert.

## Hauptläufe und Abdeckung

- HA 2026.12.2 · 3706 passed, 3080 warnings in 314.41s (0:05:14) · Required test coverage of 90% reached. Total coverage: 91.41%
- HA 2026.11.3 · 3706 passed, 3082 warnings in 339.39s (0:05:39) · Required test coverage of 90% reached. Total coverage: 91.41%

78 neue Tests. Der erste Entwicklungsdurchlauf enthielt einen Importfehler, später scheiterten zwei der 78 Tests. Die unklare Prozentfrage wird jetzt vor der allgemeinen Messwertabfrage behandelt. Der Gerätetausch wird korrekt über die HA-Registrierung simuliert. Alle neun gezielten Nachtests bestanden. Die 1.928 Green-Funktionstests und der separate Neuladetest bestanden auf dem Laborrechner. Alle 161 Werkzeugtests bestanden je Core. Die Typprüfung der fünf relevanten Module bestand. Die vollständige Typprüfung meldet weiterhin 152 Befunde in 38 Dateien. Die Browserläufe einschließlich Speichern und Neustart sowie Upgrade und Rücksicherung auf 0.2.2 bestanden auf beiden Cores. Für die HA-Testabhängigkeit av 19.0.0 unter 2026.11.3 erschien eine Rücknahmewarnung. Keine echten Audiodaten getestet.

Die bekannten Reihen ergeben 10.914 von 11.000, die neue Reihe je Core 2.724 von 2.750. Drei neue Lesefehler mit getrennten Wörtern sind dokumentiert, 23 Schaltwünsche der Zusatzreihe blieben unerfüllt. 344 bekannte Folgegespräche je Core bestanden. Die alten separaten Richtungsproben bleiben bei 81/86 und 12/14. Alle 45, 40 und 16 Modellfälle bestanden technisch je Core mit HTTP-Simulation.

## P07

Zusätzliche p95-Verzögerung in ms nach Abschluss der Funktionstests. Grenze 50 ms. Die Kontrolle wird nicht abgezogen. Nur vollständige Läufe zählen, fehlende Läufe bleiben offen. Der erste November-Lauf überschritt den Grenzwert. Spätere Ergebnisse heben diesen Befund nicht auf. Die Ursache ist noch ungeklärt.

| Core | Lauf | Ereignisschleife | Zustand | Automation | Größtes Delta Kontrolle | Ergebnis |
|---|---|---:|---:|---:|---:|---|
| 2026.12.2 | A | 11,665 | 11,822 | 13,711 | 17,63 | bestanden |
| 2026.11.3 | A | 60,499 | 60,469 | 55,096 | -13,48 | verfehlt |
| 2026.11.3 | B | -0,025 | -0,019 | -1,222 | -0,043 | bestanden |
| 2026.12.2 | B | 3,03 | 2,925 | 2,015 | 0,207 | bestanden |
| 2026.12.2 | C | 7,231 | 11,838 | 16,133 | 0,194 | bestanden |
| 2026.11.3 | C | 0,018 | 0,03 | -0,183 | -0,018 | bestanden |

G-CORE-23 bleibt offen. [Abnahmematrix](MATRIX-v0.2.3-12.md) und [voriger Stand](STAND-v0.2.3-19.md) gelten für die übrigen Punkte. Echtes Gemma, unabhängiger deutscher Sprachtest, reales Green, Langzeitverhalten, Geräte, Benachrichtigungen und persönliche Sprachprobe sind offen. Keine Lasttests auf dem Produktivsystem. Vor dem Austausch des Komponentenordners die Installation und die zugehörigen Daten sichern und beim Rückweg gemeinsam wiederherstellen. Kein Upload zu GitHub.
