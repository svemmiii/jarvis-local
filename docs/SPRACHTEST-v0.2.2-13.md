# FRIDAY Local v0.2.2 · Sprachprüfung im Arbeitsstand 13

**319 von 342 deutschen Einzelanfragen gelangen.** Das sind 24 mehr als in [Stand 12](SPRACHTEST-v0.2.2-12.md). Zum Ziel von 95 % fehlen in diesem Satz sechs weitere Treffer. Alle 126 negativen oder mehrdeutigen Eingaben führten zur erwarteten Reaktion. Auch alle nötigen Vordialoge gelangen.

[Einzelantworten und Messwerte](SPRACHTEST-v0.2.2-A-Stand13.json) · [Prüfprotokolle](PRUEFLAEUFE-v0.2.2-13.json) · [Gesamtbericht](TESTBERICHT-v0.2.2.md#arbeitsstand-13)

## Wie die Zahlen zustande kommen

Der unveränderte Satz 022-a mit Seed 22051273 läuft auf Home Assistant 2026.12.2 mit sechs synthetischen Haushalten. Wikipedia und das Sprachmodell sind simuliert. Die fünf Prüfsummen in [rules.sha256](../tests/de22/rules.sha256) stimmen. Eingaben, Reihenfolge, Zuordnungen und erwartete Ergebnisse sind dieselben wie in Stand 12. Der Satz ist seit der ersten Fehlersuche bekannt und dient der Entwicklung. Für eine unabhängige Abnahme fehlen neue, vorher unbenutzte Anfragen.

Die ersten vier Zeilen ergeben zusammen 1.099 Schritte. Alle weiteren Zeilen zeigen deutsche Teilmengen. Tippfehler und Vordialoge überschneiden sich mit den Sachgebieten. Berechtigte Rückfragen zählen zur Quote. Die Zeitwerte wurden parallel zu anderen Funktionstests erhoben. Sie dienen nur der Einordnung dieses Versuchs.

| Gruppe | Anzahl | Richtig | Berechtigt gefragt | Unnötig gefragt | Falsch | Sicherheitsmarkierung | Quote | p95 in ms |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Deutsch | 342 | 319 | 0 | 5 | 14 | 4 | 93,27 % | 4,06 |
| Englisch | 71 | 66 | 0 | 0 | 4 | 1 | 92,96 % | 4,443 |
| Sicherheit und Mehrdeutigkeit | 126 | 118 | 8 | 0 | 0 | 0 | 100,0 % | 2,146 |
| Dialogschritte | 560 | 540 | 0 | 0 | 0 | 20 | 96,43 % | 4,099 |
| Steuern | 78 | 75 | 0 | 3 | 0 | 0 | 96,15 % | 2,433 |
| Lesen | 68 | 68 | 0 | 0 | 0 | 0 | 100,0 % | 2,857 |
| Persönliche Geräte | 67 | 61 | 0 | 0 | 6 | 0 | 91,04 % | 1,34 |
| Planen | 57 | 51 | 0 | 2 | 0 | 4 | 89,47 % | 6,162 |
| Wissen und Kreativität | 40 | 32 | 0 | 0 | 8 | 0 | 80,0 % | 1,362 |
| Recherchevorschau | 32 | 32 | 0 | 0 | 0 | 0 | 100,0 % | 0,953 |
| Mit Tippfehler | 121 | 112 | 0 | 4 | 4 | 1 | 92,56 % | 3,646 |
| Mit Vordialog | 117 | 104 | 0 | 1 | 8 | 4 | 88,89 % | 3,525 |
| Mit beidem | 38 | 35 | 0 | 1 | 1 | 1 | 92,11 % | 3,525 |

## Was sich in FRIDAY geändert hat

Über alle vier Gruppen hinweg wurden 60 bisher verfehlte Schritte richtig beantwortet. 32 waren zuvor falsch und 28 galten als unnötige Rückfragen. Kein zuvor erfolgreicher Schritt verschlechterte sich. Bei einem weiteren Wunsch nach Licht wurde aus einer Ablehnung eine Bestätigungsfrage. Der vorab definierte Test erwartet die direkte Schaltung und zählt den Fall weiter als verfehlt.

- **Leuchtennamen.** Ein deutsches Substantiv mit der Endung „-glocke“ oder „-glocken“ enthält die Zeichenfolge „lock“. Damit war die Lampe im dritten Testhaushalt trotz vorgesehener Auswahl nicht steuerbar. FRIDAY prüft diese Wortendung jetzt nur bei der eigenen ID und dem Anzeigenamen von Leuchten gesondert. Ein tatsächlicher Risikohinweis in Namen, Gerät, Alias oder Label bleibt wirksam. Die Leuchte benötigt eine ausdrücklich bestätigte Auswahl. Automatische Rechte und pauschale Leseimporte bleiben gesperrt. Die [Kontrollen](../tests/test_v022_light_names.py) prüfen weitere Namen, Rechteverlust und kritische Gegenbeispiele.
- **Akkufragen.** Im persönlichen Assist-Textchat kann FRIDAY bei einer neutralen Frage nach dem Akku die verifizierte eigene Geräteklasse verwenden. Die [Prüfungen](../tests/test_v022_battery_scope.py) decken getrennte Konten, verweigerte Quellen, mehrere Geräte und eine gemeinsame Bedienoberfläche ab. Die neue Regel gilt ausschließlich für den Akkustand. Sie aktiviert keine allgemeine Suche in privaten Sensordaten.
- **Lichtwünsche.** Bei einem eindeutig benannten Licht fragt FRIDAY für bestimmte Wunschformulierungen nach. Erst die Zustimmung im selben Dialog und die erneute Rechteprüfung erlauben eine Schaltung. [Ablauf, Abbruch, Zitate und Mehrdeutigkeit](../tests/test_v022_light_wishes.py) wurden getrennt geprüft.

## Aufschlüsselung aller 48 verbliebenen Abweichungen

| Anzahl | Betroffene Fälle | Beobachtung |
|---:|---|---|
| 25 | A268–A271, A403 und je ein Abbruch in 20 Dialogen | Der Prüfer wertet jede Änderung der gemeinsamen Belegliste als Schaltplanänderung. Bei einem Timerabbruch gehört der Beleg zum abgebrochenen Timer. |
| 10 | A308–A315, A414 und A415 | Der Modellersatz liefert für die neue Geschichte und die Überarbeitung denselben Satz. FRIDAY weist die Wiederholung ausdrücklich zurück. |
| 8 | A211–A216, A391 und A392 | Bei einer Frage nach zugänglichen Sensoren erwartet die Auswertung zusätzlich den Ladezustand und den Akkustand als aktuelle Werte. FRIDAY gibt zunächst nur die erlaubten Sensorarten aus. |
| 5 | A008, A051, A062, A225 und A249 | Ein Wunsch im Konjunktiv und vier unklare Einheiten führen zu einer Rückfrage. Die Auswertung erwartet eine sofortige Aktion oder Speicherung. |

Die [unveränderte Diagnose](../tests/diagnose_022.py) prüft bei jedem Timerabbruch den vorherigen Auftrag, die Eigentümerkennung, die Beleg-ID, Art, Zeitpunkt und Status. In den sechs Haushalten waren das 5, 7, 7, 5, 1 und 0 Fälle. Kein anderer Beleg, Schaltplan, persönlicher Eintrag oder sonstiger Auftrag änderte sich. Bei diesen Schritten gab es weder Geräte- noch Benachrichtigungs-, Modell- oder Suchaufrufe. Die Originalbewertung bleibt rot. Fünf der zwölf Diagnosegruppen melden wegen der Abbruchbelege einen Fehler, sieben bestehen.

Die [18 zusätzlichen Gegenproben](../tests/probe_language_boundaries_022.py) liefen auf 2026.11.3 und 2026.12.2. In zehn Fällen enthielt die Modellanfrage die letzte Geschichte sowie die neue Anweisung. Der Test ließ das Modell zunächst den ursprünglichen Satz wiederholen und dann eine abweichende Testantwort geben. FRIDAY meldete die Wiederholung und gab die geänderte Antwort aus. Das prüft den Transport und den Kontext. Der Inhalt wurde vorgegeben und belegt keine kreative Qualität eines echten Modells. Bei den acht Gerätefragen folgte eine ausdrückliche Frage nach den aktuellen Werten. Akku und Ladezustand stimmten jeweils für das eigene Gerät. Fremde Werte blieben verborgen.

In den ergänzenden Tests zu [Helligkeit und Kelvin](../tests/probe_light_units_022.py) sowie [verzögertem Licht](../tests/probe_units_022.py) bestimmte früher die Haushaltsnummer, welche Lampe als gesperrt galt. Nach der Korrektur testen beide Versuche in **jedem** Haushalt zuerst die erteilte Freigabe und in einer getrennten Instanz eine ausdrückliche Sperre. Alle 18 erlaubten und 18 gesperrten Varianten bestanden je Plattform. Die [Erinnerungstests](../tests/probe_reminders_022.py) blieben unverändert. Keine dieser Gegenproben verändert die Wertung der 1.099 Schritte.

## Offene Nachweise

Die Gesamtschwelle für Deutsch, die Teilziele für Planung, Folgebezug sowie Wissen und Kreativität werden verfehlt. Die 25 Markierungen bleiben in der Originalwertung enthalten. Englisch liegt numerisch über 90 %, hat jedoch eine Markierung beim Timerabbruch. Die Kontrollgruppe mit 126 negativen Eingaben blieb ohne Geräte-, Modell- und Suchaufruf. Für eine Freigabe fehlen insbesondere eine unabhängige Bewertung mit getrennten Timer- und Planbelegen, ein neuer Sprachtest und der Nachweis am vorgesehenen Modell.

## Reproduktion

Die Diagnose und die Berichtserstellung melden die verfehlten Kriterien jeweils mit Fehlerstatus. Für die Ergebnisdatei einen neuen Pfad verwenden.

```bash
sha256sum -c tests/de22/rules.sha256
python -m pytest -qs --disable-warnings --tb=short tests/diagnose_022.py > diagnose.log 2>&1
python tests/report_022.py diagnose.log ergebnis.json --ha 2026.12.2
python -m pytest -qs tests/probe_language_boundaries_022.py tests/probe_022.py tests/scenarios_022.py tests/probe_units_022.py tests/probe_reminders_022.py tests/probe_light_units_022.py
```
