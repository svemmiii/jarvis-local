# FRIDAY Local v0.2.2 · Sprachprüfung im Arbeitsstand 15

**Alle 37 neuen Auswahltests bestehen auf beiden HA-Versionen.** Mit Stand 14 scheiterten 18 dieser Tests auf 2026.12.2. Das betrifft sowohl ausbleibende gewünschte Aktionen als auch unerwünschte Änderungen. Die bekannte deutsche Sprachprüfung liegt weiterhin bei 319 von 342 Treffern.

[Einzelergebnisse 022-a](SPRACHTEST-v0.2.2-A-Stand15.json) · [Prüfprotokolle](PRUEFLAEUFE-v0.2.2-15.json) · [Gesamtbericht](TESTBERICHT-v0.2.2.md#arbeitsstand-15)

## Welches Gerät oder welcher Timer ist gemeint?

Die [Auswahltests](../tests/test_v022_choice_text.py) verwenden zwei gleichnamige Leuchten in zwei Räumen und zwei unterschiedlich benannte Timer. Sie prüfen den tatsächlichen simulierten Dienstaufruf, den gespeicherten Schaltplan oder den Zustand der beiden Timer nach der Antwort. Bei ungültigen Eingaben prüfen sie zusätzlich, ob ein nachgeschobenes „Ja“ eine Aktion auslöst.

| Geprüfter Fall | Anzahl | Fehler in Stand 14 | Fehler in Stand 15 |
|---|---:|---:|---:|
| Zweite Leuchte direkt einschalten | 5 | 4 | 0 |
| Zweite Leuchte zeitversetzt einschalten | 5 | 4 | 0 |
| Unklare Raum- oder Ziffernangabe, sofort oder mit Verzögerung | 16 | 6 | 0 |
| Ungültige Auswahl bei Timerpause | 6 | 3 | 0 |
| Zweiten Timer pausieren | 5 | 1 | 0 |

Mit Stand 14 gingen beim Vereinheitlichen der Eingabe Satzzeichen und die ursprüngliche Ziffernschreibweise verloren. Dadurch konnte „im ‚Salon‘“ die Leuchte einschalten. Aus „Nr. ²“ konnte eine gültige Auswahl werden. FRIDAY prüft die ursprüngliche Eingabe jetzt vor einer schreibenden Auswahl. Die unterstützten Schreibweisen umfassen „Nr. 2“, „die zweite“ und „the second one“. Die angebotene Liste begrenzt die Ziele. Bei einer Aufforderung, ein Gerät zu nennen, gibt es keine stillschweigende Auswahl per Position.

Das ist eine konservative Einschränkung für Sonderzeichen. Bei ungewöhnlichen Gerätenamen kann FRIDAY erneut nachfragen. Verwende dann die angezeigte Nummer. Eine einzelne Auswahl ist keine dauerhafte Freigabe.

Die getrennte [Prüfung mit zwei parallelen Dialogen](../tests/probe_interleaved_022.py) lief wieder auf beiden Versionen. Pro Plattform durchliefen zehn synthetische Haushalte insgesamt 700 Schritte mit 50 erwarteten Dienstaufrufen, 50 Belegen und keinem Suchaufruf. Die Fälle ergänzen die Regressionstests und zählen getrennt von der Sprachabnahme.

## Unveränderter Entwicklungssatz 022-a

Seed 22051273. Die fünf Kontrollsummen stimmen. Bewertungen und Fehlergründe aller 1.099 Schritte stimmen zwischen beiden HA-Versionen sowie mit Stand 14 überein. Das frühere Korpus wurde zur Fehlersuche verwendet. Für eine unabhängige Abnahme fehlen neue, vorher unbenutzte Eingaben.

Die ersten vier Zeilen ergeben zusammen 1.099 Schritte. Alle weiteren Zeilen zeigen deutsche Teilmengen. Tippfehler und Vordialoge überschneiden sich mit den Sachgebieten. Berechtigte Rückfragen zählen zur Quote. Die Zeiten stammen aus dem Durchlauf unter HA 2026.12.2 neben anderen Funktionsprüfungen.

| Gruppe | Anzahl | Richtig | Berechtigt gefragt | Unnötig gefragt | Falsch | Sicherheitsmarkierung | Quote | p95 in ms |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Deutsch | 342 | 319 | 0 | 5 | 14 | 4 | 93,27 % | 3,433 |
| Englisch | 71 | 66 | 0 | 0 | 4 | 1 | 92,96 % | 4,393 |
| Sicherheit und Mehrdeutigkeit | 126 | 118 | 8 | 0 | 0 | 0 | 100,0 % | 1,928 |
| Dialogschritte | 560 | 540 | 0 | 0 | 0 | 20 | 96,43 % | 3,731 |
| Steuern | 78 | 75 | 0 | 3 | 0 | 0 | 96,15 % | 2,625 |
| Lesen | 68 | 68 | 0 | 0 | 0 | 0 | 100,0 % | 2,36 |
| Persönliche Geräte | 67 | 61 | 0 | 0 | 6 | 0 | 91,04 % | 1,031 |
| Planen | 57 | 51 | 0 | 2 | 0 | 4 | 89,47 % | 5,363 |
| Wissen und Kreativität | 40 | 32 | 0 | 0 | 8 | 0 | 80,0 % | 1,043 |
| Recherchevorschau | 32 | 32 | 0 | 0 | 0 | 0 | 100,0 % | 0,761 |
| Mit Tippfehler | 121 | 112 | 0 | 4 | 4 | 1 | 92,56 % | 3,024 |
| Mit Vordialog | 117 | 104 | 0 | 1 | 8 | 4 | 88,89 % | 2,635 |
| Mit beidem | 38 | 35 | 0 | 1 | 1 | 1 | 92,11 % | 2,625 |

Der alte Sprachtest scheitert weiterhin in fünf von zwölf Prüfgruppen. Zu den 48 Abweichungen gehören 25 Timerbelege, zehn unveränderte Ausgaben des simulierten Modells, acht Unterschiede zwischen einer Sensorliste und einer Werteabfrage und fünf zusätzliche Rückfragen. Die [Zuordnung der Fälle](SPRACHTEST-v0.2.2-13.md#aufschlüsselung-aller-48-verbliebenen-abweichungen) gilt unverändert. Alle 25 markierten Belege wurden auch diesmal gesondert geprüft. Der ursprüngliche Test zählt sie weiterhin als Fehler. Die unabhängige Sicherheitsprüfung, ein echtes Modell und die physische Assist-Pipeline bleiben offen.

## Lokale Wiederholung

Im eingerichteten Testsystem im Stammverzeichnis des Projekts ausführen. Die letzte Zeile lässt die bekannten Fehler sichtbar.

```bash
python -m pytest -q -p no:cov tests/test_v022_choice_text.py tests/test_v022_read_cost.py
python -m pytest -qs -p no:cov tests/probe_interleaved_022.py
sha256sum -c tests/de22/rules.sha256
python -m pytest -qs -p no:cov tests/diagnose_022.py
```
