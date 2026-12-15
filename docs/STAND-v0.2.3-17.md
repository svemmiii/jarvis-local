# FRIDAY Local v0.2.3 · Stand 17 · 14. Dezember 2026

**Interne Entwicklung, keine Freigabe.** Quelle ist Stand 16. Komponentenprüfsumme 8a28b15979937afcc6723c3caa42bfb28c01fe8d2de46df84fff08621577d08c. Keine Änderungen der Grenzwerte. [Laborprotokolle einschließlich Fehlversuchen](LABOR-v0.2.3-17.txt).

## Deutsch

- „Vom Tablet den Ladestand“ und „Das Tablet wäre gut“ können eine offene Geräteauswahl beantworten. Fremde, mehrdeutige und verspätete Antworten bleiben geschützt.
- „Und der Höchstwert?“ und „Wann war das?“ verwenden das vorige Messfenster mit erneuter Quellen- und Rechteprüfung. Bei einem konkurrierenden Uhrzeitbezug fragt FRIDAY nach der vollständigen Frage. Aus 23 Fehlern bei 54 ersten Geräte- und Zeitfällen sowie vier weiteren Grenzfällen entstanden Korrekturen. Kombinierte Nachprüfung 149 bestanden.
- Eine unsichere Bitte mit klarer Leuchte darf gezielt nach der Richtung fragen. „Ja“ genügt nicht. Auf beiden Core-Versionen gelingen nach Richtungsangabe 81 von 86 statt zuvor 61. 56 von 56 umgangssprachlichen und 25 von 30 vertippten Fällen. Offen bleiben annachen, ausnachen, eindchalten, abmachen und Kan nst. Hier erneut vollständig beauftragen. Im neuen Prüfsatz waren acht Erwartungen zu korrigieren, darunter eindeutige Buchstabenverdopplung bei auss und Schutz vor möglicher Verneinung. Bestehende Prüfungen unverändert. 246 kombinierte Tests bestanden.
- Vier feste Reihen mit jeweils 2.750 generierten Fällen liefern unverändert 10.914 erfüllte Erwartungen und 11.000 bestandene Sicherheitsprüfungen. Alle 86 Abweichungen bleiben dokumentiert. Keine Aussage über unbekannte Sprache oder echte Gemma-Qualität.

## Themenwechsel

20 Dialoge mit je 27 Schritten aus rotierenden Blöcken ergeben auf beiden Versionen 447 von 540 richtigen Schritten. Eine alte Zielrückfrage überlagert eine neue Lichtfrage. Der frühere Handybezug beeinflusst allgemeine Gerätefragen. Die gewünschte Schaltung bleibt aus. Der [separate Entwurf](FOLGEAENDERUNG-v0.2.3-17.patch) erreicht in der Testkopie auf beiden Versionen 540 von 540. 16 Gegenproben mit korrigiertem Ausgangszustand bestanden. Der erste Aufbau hatte unbeabsichtigt einen Gesprächsbezug gesetzt. Entwurf vor Übernahme vollständig erneut testen. Keine unabhängige Blindprobe.

## Labor auf x86 · Python 3.14.10

128 zusätzliche Haupttests. Erste parallele Versuche liefen in die Speicherplatzgrenze, teils leere oder abgeschnittene Protokolle unter disk. Wiederholung mit sechs Prozessen je Core. 2026.12.2 mit 3.440 bestanden, einem Recorder-Timeout nach fünf Sekunden und 91,22 % Abdeckung. 2026.11.3 mit 2.817 bestanden und Prozessabbruch bei „jettzt nur an“, unvollständige Abdeckung 85,67 %. Keine fehlgeschlagene Schaltassertion belegt. Beide Hauptläufe erneut getrennt ausführen. 59 Werkzeugtests bestanden, Prozess danach mit Exit 137 beendet. Chromium nach zwei Anlaufproblemen auf beiden Versionen erfolgreich einschließlich Neustart. Installation, Upgrade und Rücksicherung auf 0.2.2 bestanden.

Green-Paket im Rechnerlabor mit drei Testprozessen, 1.663 Tests und separater Reload-Test bestanden. Die abschließende Dateiprüfung meldete exakt vier zusätzliche pytest-Cachedateien. Nach Auslagern dieses Caches unveränderte Prüfsummen bestätigt. [Green-Anleitung](GREEN-v0.2.3-17.md). Physisches Green, Langzeitlauf, echte Geräte und Gemma bleiben offen.

## P07

Maximale zusätzliche p95-Verzögerung in ms, jeweils FRIDAY und Kontrolllauf. Grenze 50 ms unverändert. Separate Messung nach Funktionsläufen auf Stand 17 verfehlt das Ziel.

| Core | Stand 16 mit Diagnose, drei Paare | Stand 17 |
|---|---|---|
| 2026.12.2 | 0,156 / 0,251 · 76,528 / −46,001 · 4,020 / −2,332 | 343,277 / 84,511 |
| 2026.11.3 | 27,444 / 5,931 · 60,908 / 0,269 · −52,757 / 0,599 | 72,374 / −0,095 |

Eine Überschreitung auch ohne Integration erklärt die zusätzliche Verzögerung mit FRIDAY nicht abschließend. Keine allgemeinen Performanceumbauten. Diagnose und endgültige Hardwareabnahme offen.

Nachprüfung ohne parallele Hauptläufe. 67 Lichttests auf 2026.11.3 und der Recorder-Fall auf 2026.12.2 bestanden. Der zusätzliche direkte mypy-Lauf auf dem gesamten Komponentenverzeichnis meldete 165 Fehler in 43 Dateien. Die Zuordnung zu Bestandsfehlern und neuen Änderungen steht aus. Details unter typing17.
