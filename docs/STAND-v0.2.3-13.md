# FRIDAY Local v0.2.3 · Arbeitsstand 13

14. Dezember 2026 · Interner Zwischenstand. Keine öffentliche Freigabe. Ausschließlich in einer getrennten Testumgebung verwenden.

FRIDAY kann im Gespräch über eine Gerätegruppe zwischen Räumen, Aufzählung und Anzahl wechseln. Ein Lesebezug speichert die Frage, keine Messwerte oder Schaltziele. Beim nächsten Schritt werden Raum, Zugehörigkeit, Berechtigungen und Zustand erneut geprüft. Bei zweifelhaften Schaltverben fordert FRIDAY einen neuen Auftrag an. Die letzten beiden Gegenproben mit verschriebenem Gerätenamen sind jetzt auch in der regulären Testsammlung.

[Sprachauswertung](SPRACHE-v0.2.3-13.md) · [64 Vergleichsschritte](GRUPPEN-v0.2.3-13.md) · [Abnahme](MATRIX-v0.2.3-13.md) · [Laborprotokoll](LABOR-v0.2.3-13.txt)

## Tests vor der letzten Korrektur des Schaltverbs

- Core 2026.12.2 mit sechs Testprozessen brach beim Installationstest nach 688 Erfolgen mit einem ausgefallenen Prozess ab. Parallel endete die Typprüfung mit Code 137. Die Ursache ist nicht zweifelsfrei belegt. Der Wiederholungslauf aus derselben Quell-ZIP mit fünf Testprozessen bestand 3.034 Tests in 327,02 s. Abdeckung 91,34 % bei 90 % Mindestwert. Die drei gesondert bewerteten Dateien erreichten 100 %. Typprüfung der Modelldatei und 26 Auswertungstests bestanden im separaten Lauf.
- Core 2026.11.3 bestand die ausgewählten 1.252 Tests. Je Core bestanden zusätzlich 45, 25 und 12 HTTP-Fälle mit vorgegebenen Antworten. Keine echte Gemma-Inferenz.
- In Chromium und mit beiden HA-Versionen wurden sieben Stilfelder und der Gedächtnisschalter gespeichert und nach Prozessneustart wieder ausgelesen. Frische Installation, Upgrade von 0.2.2, Neustart und Rücksicherung im Labor bestanden.
- Green-App auf x86_64 vorgeprüft. 1.256 Funktionstests und ein Test mit zehn Neuladungen bestanden. Das ist keine Messung auf Home Assistant Green.
- Getrennte x86_64-Messungen mit vier bestandenen Prüfungen je Core. Höchste zusätzliche p95-Verzögerung im regulären Vergleich für Core 2026.12.2 −11,592 ms, für 2026.11.3 +4,602 ms. Kontrollvergleiche +2,405 und −0,024 ms. Ein negativer Messunterschied belegt keine Beschleunigung. Sämtliche Grenzen unverändert. Kein neuer Nachweis für Dauerlast und Hardware.

## Danach geprüfter Lieferstand

In der Vorfassung ließ sich bei „Könntest du das Fernsterlicht auslachen?“ eine sachlich falsche Schaltung mit „Ja“ bestätigen. Der Schutz greift jetzt auch ohne wörtlich erkannten Gerätenamen. Im Wiederholungstest blieben Vorschlag und Schaltung aus. Die Zusatzprobe bestand 12 von 14 Erwartungen. Zwei gewünschte Schaltungen mit beschädigtem Verb werden weiterhin zurückgestellt.

Core 2026.12.2 bestand 469 gezielt erneut ausgeführte Tests und zwei zusätzliche Regressionstests. Core 2026.11.3 bestand 170 und dieselben zwei Regressionstests. Auf 2026.12.2 bestanden außerdem 32 von 32 bisherigen Gruppenaufgaben. Von 64 neuen Schritten gelangen 52. Die vollständige Suite und die Green-Vorprüfung stehen nach der letzten Korrektur erneut aus. Die Archive enthalten die Korrektur.

## Installation und Rückweg

Vor Änderungen eine vollständige Sicherung außerhalb des Testgeräts aufbewahren. Nur den Ordner `custom_components/friday_local` als Integration verwenden. Das gesonderte Green-Paket ist eine Labor-App. [Bedienung und Wiederherstellung](SPEICHERN-v0.2.3-11.md) und [Green-Ablauf](GREEN-v0.2.3-13.md) beschreiben die einzelnen Schritte. Kein Lasttest auf dem Wohnungsrechner oder einem bereits genutzten Green.
