# Belege aus synthetischen Testwohnungen

Die Endungen 11 und 12 stehen für HA 2026.11.3 und 2026.12.2. Die Antworten und eingetragenen Notizen sind ausschließlich Testdaten. Die Ordner mit einem Beleg enthalten die unveränderten Aufzeichnungen, den Fingerabdruck des Codes und die Zeitmessungen. Die Antwortbeurteilungen stammen aus der Entwicklung. Die jeweiligen Ergebnisdateien zeigen auch fehlende Nachweise und die nicht erreichten formalen Abnahmekriterien.

| Präfix | Inhalt |
|---|---|
| before | Nur der Entwurf aus Stand 24 in der Integration. Fünf erwartete Schaltungen fehlen. |
| order | Erste Überprüfung der erweiterten Schaltererkennung vor der Formatierung. |
| known, new | Erster vollständiger Durchlauf der bekannten bzw. neuen Texte, ohne Modell. |
| routes, extra | Getrennte HTTP-Simulation vor der Nacharbeit mit allen festgestellten Fehlern. |
| tune, tune2 | Zwei Zwischenprüfungen der neuen Texte auf Core 2026.12.2. |
| nowknown, nownew | Abschließende lokale Läufe auf dem gelieferten Integrationscode. |
| httpknown, httpnew | Technische Prüfung derselben Dialoge mit simuliertem Modellserver. |
| family, gemma | 40 Rollenprüfungen und 45 Interpreterprüfungen mit fest vorgegebenen Testantworten. |

Für eine Wiederholung im separaten, leeren Labor den Python-Testaufbau aus dem Workflow verwenden. Die 100 bekannten Aufgaben laufen ohne zusätzliches Argument in der Pfadprüfung. Für die neueren 50 Eingaben gelten diese Aufrufe ab der Projektwurzel.

```bash
python tools/check_paths_24.py --transfer25 --out ../modellwege25
python tools/dialogue_lab.py capture tools/dialogues_25.json docs/BELEGE-v0.2.3-25/new.json 2e13427cb3e4d9d76964bab201b65a9900ab66b1eb0506153e0e10f37e88f471 ../antworten25
```

Der erste Aufruf liefert bei einer fehlenden oder unzulässigen Wirkung einen Fehlerstatus. Der zweite erfasst die Antworten. Für neue Antworten ist eine neue inhaltliche Beurteilung notwendig. Die vorhandenen Bewertungen nicht übernehmen. Der Auswerter verlangt für einen vollständigen Abnahmeerfolg wesentlich mehr Aufgaben. Die zugehörigen Grenzwerte stehen in der unveränderten Datei `tools/score_dialogs.py`.
