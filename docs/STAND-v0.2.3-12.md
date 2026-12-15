# FRIDAY Local v0.2.3 · Arbeitsstand 12

14. Dezember 2026 · Interne Testversion · [Sprache](SPRACHE-v0.2.3-12.md) · [Gruppenfragen](GRUPPEN-v0.2.3-12.md) · [Abnahmematrix](MATRIX-v0.2.3-12.md) · [Protokolle](LABOR-v0.2.3-12.txt)

**Entscheidung.** Der Stand eignet sich für die weitere getrennte Erprobung. Die gemessene Überschreitung der 50-ms-Grenze, offene Sprachfälle, die unabhängige Bewertung mit unbekannten Aufgaben, das reale Gemma-Modell und die Abnahme auf einem physischen Home Assistant Green bleiben offen. Keine öffentliche Freigabe und kein Übergang zu v0.3.0.

## Änderungen

Eine abgeschlossene Gruppenfrage kann im selben Gespräch mit „Und im Studio?“ auf einen neuen Raum bezogen werden. Es werden weder Geräteziel noch Zustandswerte für eine Aktion gespeichert. Individuelle Geräte, Rechte und Rückmeldungen bleiben in Home Assistant. Ausgewählte weniger direkte Fragen können den vorhandenen Interpreter über ein stark begrenztes Leseschema erreichen. Der neue Weg ersetzt den Raum durch einen Platzhalter. Bei fünf anderen Fragen blieb der selbst genannte Bereich im Text an den bisherigen lokalen Modellweg enthalten.

Die Erkennung einfacher Tippfehler rund um einen eindeutigen Lampennamen wurde erweitert. Bei unklarer Schaltrichtung kann FRIDAY um eine vollständige Wiederholung bitten. „Ja“ allein löst dabei keinen Schaltauftrag aus. Persönlichkeit, Anrede und Freigabevorgaben blieben unverändert.

## Testergebnisse

Linux x86-64, Python 3.14.10 und künstliche HA-Installationen. Funktionsprüfungen liefen teilweise parallel, die Reaktionsmessungen danach einzeln. Viele Prüfungen überlappen sich. Die Zahlen werden deshalb nicht addiert.

| Prüfung | Ergebnis |
|---|---|
| Hauptlauf 2026.12.2, sechs Prozesse | 2.931 bestanden, 2.303 Warnungen, 315,99 s. Reaktionsprüfung separat. |
| Abdeckung mit Zweigen | 91,30 % bei mindestens 90 %. Je 100 % für access.py, admin.py und config_flow.py. |
| Auswahl 2026.11.3 | 1.149 bestanden, 1.066 Warnungen, 223,58 s. Alle test_v023-Dateien sowie probe_personal_023, test_v022_job_dialog, test_v022_final, test_v022_admin_revision, test_personality und test_v014_console. |
| Neue Funktionsfälle | 95 einschließlich Raumwechsel, Modellfehler, Rechteverlust, Verneinung und Schreibfehler im Hauptlauf und im Green-Paket. |
| Green-Paket im x86-Labor | 1.153/1.153 Vorprüfungen, 378,81 s, sowie 1/1 separater Test mit zehn Neuladungen. Prüfsumme vor und nach dem Test identisch. |
| Chromium 158 | Deutsche und englische Oberfläche, schmale Ansicht, 1.000 und 10.000 Entitäten. Die separate Browserprobe über die HA-Schnittstelle speicherte auf beiden Versionen sieben Stilwerte und die Gedächtniseinstellung. Nach Prozessneustart waren alle Werte vorhanden. |
| Installation und Rückweg | v0.2.2 → v0.2.3, Neustart, Rücksicherung und Neuinstallation bestanden. Keine unerwartete Sendung. |
| Modelladapter | Je HA-Version 45 bekannte Fälle, 25 Nachtests und 12 Gruppenfälle bestanden. HTTP-Testserver und lokale Fälle. |
| Sprache | 86 von 11.000 generierten Schritten offen. In der zusätzlichen Gruppenprobe 21/32 Aufgaben richtig. Beide Entwicklungsproben melden Fehlerstatus. |
| Statisch | Ruff, Mypy für model.py, Paketprüfung, DE/EN-Katalogvergleich und 26 Prüfungen der Sprachauswertung bestanden. |

## Zusätzliche HA-Verzögerung

Je Modus 240 Zeitgeber-, 240 Zustands- und 48 Automationsereignisse. Angegeben ist die größte p95-Differenz der drei Messarten in Millisekunden. Die Kontrolle vergleicht zwei Phasen ohne FRIDAY. Negative Werte bedeuten, dass die Referenzphase langsamer war. Sie sind kein Nachweis einer Beschleunigung.

| Reihenfolge | Core | Mit FRIDAY | Kontrolle | Prüfung |
|---|---|---:|---:|---|
| 1 | 2026.12.2 | **142,459** | 7,838 | 1 fehlgeschlagen, 3 bestanden |
| 2 | 2026.11.3 | 0,144 | 0,014 | 4 bestanden |
| 3 | 2026.11.3 | −0,179 | 0,259 | 4 bestanden |
| 4 | 2026.12.2 | −85,280 | 10,697 | 4 bestanden |
| 5 | 2026.12.2 | 34,582 | 20,467 | 4 bestanden |
| 6 | 2026.11.3 | 1,329 | 0,132 | 4 bestanden |

Im ersten Lauf stieg der p95 der Automationsverzögerung von 1,604 auf 144,063 ms. Bei den Zeitgebern betrug die Differenz 137,792 ms, bei den Zustandsereignissen 138,017 ms. Diese Überschreitung ist im Labor belegt. Die Ursache ist unbekannt. Die fünf folgenden Vergleiche lagen unter der unveränderten Grenze von 50 ms. Ein einzelner erfolgreicher Wiederholungslauf hebt den Fehler nicht auf. Es erfolgte kein allgemeiner Performanceumbau. Keine Übertragung der x86-Messwerte auf das Green.

Reproduktion im getrennten Labor mit `FRIDAY_LATENCY_AA=1 python -m pytest -qs -p no:cov tests/test_responsiveness.py`.

## Entwicklung, Herkunft und Rücksicherung

- Im ersten gemeinsamen Test der Gruppenfragen scheiterten zwei Raumwechsel. Beim Abschluss des Zuges überschrieb die Standardablage den selbst angelegten Bezug. Die Korrektur nutzt das vorhandene Feld für den Inhalt des aktuellen Gesprächsthemas.
- Im nächsten Entwicklungslauf wurde „Kan nst du“ als mögliche Verneinung gesperrt. Die erste neue Testannahme einer Schaltung wurde verworfen. Ein eigener Test verlangt jetzt das Veto. Die vorhandene generierte Sprachprobe wertet diesen Fall weiterhin als offen. Die ursprünglichen Läufe bleiben protokolliert.
- Die zusätzliche Gruppenprobe wurde nach dem Einfrieren der Komponente erstellt. Nur dieses weitere Prüfprogramm sowie die Dokumentation kamen anschließend ins Hauptpaket. Die getrennte Ursachenprobe ist nicht eingebaut.
- Grundlage ist Arbeitsstand 11 mit SHA-256 `b3171ed126405b4c61d3d62375e11f57376e0154f0b8a2f25995857e62c66041`. Fingerabdruck der getesteten Komponente nach dem Projektverfahren `325959d9ef926b83ccf62504cbf8718316f5c41a3c1d14a1e2b8882d2fd205eb`.
- [Installation und Wiederherstellung](SPEICHERN-v0.2.3-11.md) gelten weiterhin. Vor dem Austausch eine vollständige Sicherung der Testinstallation anlegen. Nur `custom_components/friday_local` ersetzen. Für die Rückkehr zur vorherigen Version den passenden vollständigen Sicherungsstand einschließlich Speicher zurückspielen.
- Die [Green-Anleitung](GREEN-v0.2.3-12.md) gehört zur separaten Labor-App. Lastprüfungen ausschließlich auf einem getrennten Testgerät. Keine Änderung oder Veröffentlichung im GitHub-Projekt.
