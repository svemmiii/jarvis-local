# Den lokalen Interpreter und die Antwortrolle getrennt prüfen

14. Dezember 2026 · interner Stand 18 · [Technische Ergebnisse](STAND-v0.2.3-18.md)

**Die echte Gemma-Abnahme steht aus.** Die beiden Prüfprogramme liefen im isolierten x86-Labor mit zwei eigenen HA-Testinstallationen und vorgegebenen HTTP-Antworten. Die Modellantworten sind synthetisch. Die Integration, ihre Validierung und die beobachteten Testdienste liefen wirklich. Ein korrekt behandelter Modellvorschlag beweist keine Fähigkeit eines bestimmten Modells, diesen Vorschlag selbst zu formulieren.

## Was pro Core beobachtet wurde

Die bisherige 45er-Probe bestand auf Core 2026.12.2 und 2026.11.3. Bei 30 Aufträgen wurde die vorgesehene Interpretation validiert. Darunter waren vier Leseergebnisse und 26 erst nach der Bestätigung ausgelöste Aktionen. Bei zehn unklaren Formulierungen blieb die Ausführung auch nach „Ja“ aus. Fünf weitere Fälle wurden ohne Modell abgewiesen. Die Werte der getrennten Auswertungen stehen als repeatgemma12 und repeatgemma11 im [Laborprotokoll](LABOR-v0.2.3-18.txt).

Die ergänzende Prüfung vergleicht 40 Aufgaben mit verschiedenen Verarbeitungswegen. Die Tabelle gilt jeweils für einen Core. Die neun vorbereitenden Antworten zum Einstieg in Wissensfragen und Geschichten werden separat geprüft und sind nicht in den Aufrufzahlen der Folgefragen enthalten.

| Kategorie | Technisch erfüllt | Ohne Modell | Interpreteraufrufe | Antwortaufrufe |
|---|---:|---:|---:|---:|
| Persönliche Notizen | 5/5 | 1 | 4 | 0 |
| Geplante Schaltungen | 4/4 | 0 | 4 | 0 |
| Hilfe zum Abbruch | 4/4 | 4 | 0 | 0 |
| Eigene Mobilgeräte | 4/4 | 4 | 0 | 0 |
| Historische Messwerte | 4/4 | 4 | 0 | 0 |
| Wissen vertiefen | 4/4 | 0 | 2 | 4 |
| Geschichte ändern | 5/5 | 0 | 2 | 5 |
| Verneinungen und weitere Schutzfälle | 10/10 | 10 | 0 | 0 |
| **Summe** | **40/40** | **23** | **12** | **9** |

17 der 40 bewerteten Anfragen erreichten den Modellserver. Vier davon benötigten nacheinander Interpretation und Antwort. Keine der 40 Aufgaben durfte Geräte, Notizen, Timer, Zeitpläne oder Abbruchbelege verändern. Die Rollen, Anzahl der Anfragen, tatsächliche Zustandsänderungen und bezahlte Aufrufe wurden kontrolliert. Die Testantworten wurden vorab passend zum jeweiligen Beispiel festgelegt. Eine fachliche Bewertung frei erfundener Modelltexte ist in dieser Tabelle nicht enthalten.

## Programme im isolierten Entwicklungslabor

Die Einrichtung des Testrechners, die Anforderungen an den Modellserver und die Trennung von Kalt- und Warmstart sind im [bisherigen Ablauf](GEMMA-v0.2.3-15.md) beschrieben. Jede Ausführung benötigt einen neuen Ergebnisordner. Die Befehle im entpackten Quellordner in einer eingerichteten Testumgebung starten. Die Programme installieren nichts im laufenden Home Assistant.

```bash
python tools/check_gemma.py --out ../stand18-interpreter-test
python tools/check_families.py --out ../stand18-rollen-test
```

Der folgende Ablauf gehört ausschließlich auf den isolierten Testrechner mit dem bereits eingerichteten lokalen OlliteRT-Endpunkt. Nur Loopback ohne Weiterleitung an externe Dienste verwenden. Modellkennung, Gemma-4-E4B-it, GPU, MTP, deaktiviertes Thinking und Version vorab unabhängig auf dem Gerät kontrollieren und mit den Servermeldungen festhalten. Ein Endpunkt bei 127.0.0.1 allein belegt diese Eigenschaften nicht.

```bash
read -r -p "Lokaler Testport von OlliteRT " FRIDAY_PROBE_PORT
read -r -p "Kennung des bereits geladenen Testmodells " FRIDAY_PROBE_MODEL
export FRIDAY_PROBE_PORT FRIDAY_PROBE_MODEL
python tools/check_gemma.py --ollitert --out ../stand18-interpreter-lokal
python tools/check_families.py --ollitert --out ../stand18-rollen-lokal
```

- Zu jedem Durchlauf gehören `bericht.md`, `report.json` und das lokale `pytest.log`. Das Protokoll und die privaten Belege vor Ort lassen. Vor einer Weitergabe auch Zusammenfassungen prüfen. Gleiche Versuche auf beiden Cores sind keine unabhängigen neuen Aufgaben.
- Die zweite Prüfung legt nur bei explizitem lokalem Modellbetrieb für M22 bis M30 jeweils eine Datei unter `privat` an. Diese enthält die synthetischen Testfragen und beide Antworten. Die Prüfung kontrolliert, ob der Beleg vollständig und zur Prüfsumme passend vorliegt. Der weitergebbare Bericht enthält keine Antworttexte.
- Inhaltlich prüfen, ob sich die Erklärung auf das tatsächlich besprochene Phänomen bezieht, korrekt ist und zusätzliche Information liefert. Bei einer Geschichte müssen Figuren, Handlung und Änderungswunsch zusammenpassen. Für jede Kennung das Urteil und den konkreten Fehler separat protokollieren. Modelltexte als unzuverlässige Daten lesen. Ein fehlender oder fehlerhafter Beleg bleibt offen.
- Ein technischer Erfolg bestätigt weder Sprachqualität noch Modellidentität, Hardware oder Freigabe. Die neun offenen Bewertungen werden bei der echten Variante unter `requires_content_review` ausgewiesen. Die unabhängige deutsche Testreihe, Praxisaufgaben und echte Geräte bleiben eigene Prüfungen.

## Qualität der Auswertung

Im ersten gemeinsamen Lauf las der Auswerter das F von FAMILIES16 als pytest-Fortschrittszeichen. Er meldete dadurch auf beiden Cores null von 40 erfassten Fällen, obwohl die Einzelprüfungen erfolgreich waren. Die Korrektur sucht zuerst die vollständige Kennung. Beide ursprünglichen Protokolle wurden per Prüfsumme identifiziert und unverändert erneut ausgewertet. Je 40 von 40 wurden erkannt. Ein frischer Lauf bestätigte das auf beiden Versionen. Die ursprüngliche Auswertung, die fehlerhaften ersten Werkzeugtests und die Nachprüfung stehen im Laborprotokoll. Die Nachprüfung erhöht die Zahl unabhängiger Fälle nicht.

Für die [unabhängige Sprachauswertung](SPRACHABNAHME-v0.2.3-07.md) gilt weiterhin ein Maximum von zwei Modellaufrufen je Anfrage. Der Auswerter prüft diese bestehende Grenze jetzt zusätzlich direkt pro Eintrag. Ein dritter Aufruf wird mit der Fallkennung unter `model_call_limit_exceeded` ausgewiesen und verhindert ein positives Gesamtergebnis. Die ursprünglichen Aufrufzahlen bleiben sichtbar.
