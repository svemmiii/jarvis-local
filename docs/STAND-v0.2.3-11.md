# FRIDAY Local v0.2.3 · Arbeitsstand 11

14. Dezember 2026 · Interne Testversion · [Bedienung und Wiederherstellung](SPEICHERN-v0.2.3-11.md) · [Sprachprüfung](SPRACHE-v0.2.3-11.md) · [Abnahmematrix](MATRIX-v0.2.3-11.md) · [Prüfprotokolle](LABOR-v0.2.3-11.txt) · [Green-Labor](GREEN-v0.2.3-11.md)

## Einstellungen

Unter **Persönlichkeit & Lernen** kann ein Administrator den Stil dauerhaft speichern. Die Stilvorschau bleibt separat. Für **Stil speichern** gelten eine feste Liste aus sieben Feldern, ganze Prozentwerte in Fünferschritten von 0 bis 100, ein boolesches Feld und zwei Texte mit maximal 30 Zeichen. Die Prüfung umfasst das aktuelle Konto, den laufenden Integrationseintrag und den Stand der geöffneten Ansicht. Die Optionen werden in einem Schritt mit den vorhandenen HA-Optionen zusammengeführt. Bei einem Konflikt erfolgt kein automatischer zweiter Versuch.

In [console.py](../custom_components/friday_local/console.py) geben Stil und Gedächtnis eine aktualisierte Versionskennung zurück. [rights.js](../custom_components/friday_local/www/rights.js) übernimmt nur den bestätigten Abschnitt. Die sieben Stilangaben sind allgemeine Vorgaben. Die Gedächtnisfreigabe gilt für das aktuelle Konto. Andere Entwürfe werden beim Neuladen einer Formularseite berücksichtigt. Geschützte Änderungen brauchen weiter die bisherige Prüfung und Bestätigung.

## Prüfergebnisse

Linux x86-64, Python 3.14.10, künstliche Testwohnungen. Die Funktionsreihen liefen zum Teil parallel und überschneiden sich. Die Reaktionsmessungen folgten einzeln nach den übrigen Prüfläufen.

| Prüfung | Beobachtung |
|---|---|
| Hauptlauf 2026.12.2 mit sechs Prozessen | 2.836 bestanden, 2.210 Warnungen, 343,34 s, Reaktionsprüfung separat. |
| Abdeckung einschließlich Zweigen | 91,23 % bei mindestens 90 %. Für access.py, admin.py und config_flow.py jeweils 100 %. |
| Auswahl 2026.11.3 mit zwei Prozessen | 1.054 bestanden, 971 Warnungen, 189,63 s. Alle test_v023-Dateien, probe_personal_023, test_v022_job_dialog, test_v022_final, test_v022_admin_revision, test_personality und test_v014_console. Kein zweiter vollständiger Hauptlauf. |
| Oberfläche mit simulierten Antworten | Chromium 158, 1.000 und 10.000 Entitäten, Deutsch und Englisch, 390 Pixel Breite, Tastatur, Konflikt, getrennte Entwürfe und erneutes Laden bestanden. |
| Browser mit echter HA-Schnittstelle | 2026.12.2 und 2026.11.3 bestanden. Jeweils 390 Pixel beim Speichern und 980 Pixel beim Lesen nach vollständigem Prozessneustart. Zwei Schreibvorgänge für Stil und Gedächtnis, keiner beim Wiederöffnen. |
| Bekannte Nachprobe und Modelladapter | Je HA-Version 25 bestandene Nachtests und 45 bestandene Adaptertests mit lokalem HTTP-Testserver. Keine echte Gemma-Inferenz. |
| Generierte Sprachaufgaben | 76 offene Schritte in drei Reihen à 2.750. Kein beobachteter Verstoß gegen die geprüften Sicherheitsbedingungen. Die generierten Reihen sind zusätzlich zur Hauptsuite ausgeführt worden. |
| Green-Paket im x86-Labor | 1.058 von 1.058 Vorprüfungen und 1 von 1 gesonderten Reload-Prüfungen. Der zweite Test umfasst zehn Neuladungen. Fingerabdruck vor und nach dem Durchlauf geprüft. Keine Ausführung auf ARM64. |
| Installation und Rückweg | Test von v0.2.2 über v0.2.3 mit Neustart, Rücksicherung und Neuinstallation bestanden. Keine unerwartete Sendung. |
| Statisch und Auswertung | Ruff, Mypy für model.py, DE/EN-Katalogvergleich und 26 Prüfungen der Sprachauswertung bestanden. |

Die Browserprobe [probe_panel_11.py](../tools/probe_panel_11.py) startet eine Testinstallation in einem temporären Verzeichnis. Das [Browserskript](../tools/panel_save_11.cjs) ersetzt lediglich die umgebende Browserseite und den HA-Frontend-Adapter. Es lädt die tatsächlichen Paneldateien von HA, meldet sich mit dem erzeugten Testkonto am lokalen WebSocket an und prüft nach einem zweiten Prozessstart dieselben Einstellungen. Es wurde kein privates HA-System verwendet. Zum Wiederholen in der HA-Testumgebung Playwright Core und Chromium wie für die vorhandenen UI-Tests bereitstellen und `python tools/probe_panel_11.py` ausführen. Für ein abweichendes lokales Chromium kann `CHROMIUM_PATH` gesetzt werden.

## Reaktionszeiten

Jeder Vergleich enthält 240 Zeitgeberereignisse, 240 Zustandsereignisse und 48 Automationsereignisse je Phase. Die Tabelle zeigt das größte der drei p95-Differenzergebnisse in Millisekunden. Bei der Kontrolle sind beide Phasen Referenzläufe. Ein negativer Wert bedeutet eine langsamere erste Phase. Für jede Differenz gilt weiterhin höchstens 50 ms.

| Reihenfolge | Core | Mit FRIDAY | Kontrolle | Ergebnis der vier Tests |
|---|---|---:|---:|---|
| 1 | 2026.12.2 | 316,282 | 104,737 | 2 fehlgeschlagen, 2 bestanden |
| 2 | 2026.11.3 | −137,931 | −1,108 | 4 bestanden |
| 3 | 2026.11.3 | −12,709 | 0,006 | 4 bestanden |
| 4 | 2026.12.2 | 4,336 | 0,144 | 4 bestanden |
| 5 | 2026.12.2 | 3,233 | 6,128 | 4 bestanden |
| 6 | 2026.11.3 | −0,516 | −0,004 | 4 bestanden |

Im ersten Durchlauf von 2026.12.2 lag der p95 der Automationsverzögerung bei 1,732 ms in der Referenz und 318,014 ms in der FRIDAY-Phase. Auch der Kontrollvergleich ohne FRIDAY überschritt die Grenze. Die erste Referenz auf 2026.11.3 war ebenfalls auffällig langsam. Aus diesen Läufen lässt sich der Anteil von FRIDAY am Ausreißer nicht sicher bestimmen. Die ersten Ergebnisse behalten ihren Status. Nach dem ersten Paar wurden zwei weitere Paare mit wechselnder Reihenfolge festgelegt und vollständig protokolliert. Es gab weder eine Lockerung der Grenze noch einen Umbau der Leistungspfade.

Reproduktion mit `FRIDAY_LATENCY_AA=1 python -m pytest -qs -p no:cov tests/test_responsiveness.py`. Die Protokolle enthalten Messwerte und Fehler einschließlich der Kontrollläufe. Diese Prüfung ersetzt weder die 2.600-Anfragen-Spitzenlast noch die 72-Stunden-Prüfung. Beides wurde in diesem Abschnitt nicht erneut durchgeführt.

## Frühere Versuche und Paketstand

- Die 67 neuen Sprachtests ergaben zunächst 34, danach 51 Erfolge. Unter anderem war die Prüflampe bei den Einschaltfällen schon eingeschaltet. Der korrigierte Aufbau beginnt dafür im Zustand aus. Die Anforderung eines einzelnen passenden Dienstaufrufs blieb erhalten. Höfliche Fragen behalten ihre Befehlsform. Der nächste gezielte Lauf bestand alle 213 Tests einschließlich der beiden bisherigen Sprachdateien.
- Der lokale Standardpfad für Chromium war unvollständig. Die Browserläufe mit dem vorhandenen Chromium-Paket gelangen. In der ersten Neustartprobe wartete der Testclient auf dem neu vorgeschlagenen Port. Beim Neustart hatte HA den zuvor gespeicherten Port übernommen. Der Testclient liest jetzt die tatsächlich verwendete Portnummer von HA. Beide Wiederholungen bestanden.
- Eine Archivprüfung stoppte vor dem Upgrade, weil das erste Testarchiv die nachträglich ergänzten Browserwerkzeuge noch nicht enthielt. Die aktualisierten Archive bestanden den vollständigen Upgrade- und Rücksicherungslauf. Nach den Haupttests kamen nur externe Prüfwerkzeuge und Dokumentation hinzu. Die geprüfte Integration blieb unverändert.
- Basis ist die vollständige Stand-10-ZIP mit SHA-256 `54b1bd034ee8ae06b17b3dd26c4f9571c823b9d89e385a56952e25ec5517ba86`. Der Komponentenfingerabdruck nach check_pi.py lautet `a1b7d89f66b3c3c0a70ebf7a877f4b1c2403fc19e79e3700b3af79c34f884f66`. Manifest 0.2.3, Green-App 0.2.3-11.

Keine Freigabe zur Veröffentlichung oder für v0.3.0. Offen bleiben insbesondere das physische Green, reale Geräte, echte Modellantworten, unbekannte deutsche Sprache und die praktische Bewertung der Anrede.
