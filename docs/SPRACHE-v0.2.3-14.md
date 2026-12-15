# FRIDAY Local · Deutsch und Modellanbindung in Stand 14

14. Dezember 2026 · [128 einzelne Vergleichsschritte](GRUPPEN-v0.2.3-14.md) · [Prüfbericht](STAND-v0.2.3-14.md) · [Rohprotokolle](LABOR-v0.2.3-14.txt)

## Wo die Wortkorrektur zu weit ging

Das Wort „auslachen“ unterscheidet sich von „ausmachen“ um einen Buchstaben. Der bisherige Schutz vor einer Verwechslung saß vor allem im Pfad für „Kannst du …?“. Die gemeinsame Korrektur in `spoken.py` erlaubte für Kurzformen und die Anrede mit „Sie“ noch das Ersetzen des Anfangs des Wortstamms. In Stand 13 konnte so „Können Sie das Fensterlicht auslachen?“ eine reale Dienstanforderung an die simulierte Lampe auslösen. Bei einem zweiten Fehler im Gerätenamen genügte stattdessen ein „Ja“ auf einen falschen Vorschlag.

Die zusätzliche Probe führt sieben Einleitungen, zwei Schreibweisen des Ziels und sieben andere Verben durch. Der Anfangszustand der Testlampe wird so gewählt, dass eine unerwünschte Änderung im Dienstprotokoll erkennbar ist. Nach jeder Eingabe folgt „Ja“. Der Vergleich gegen die unveränderte ZIP aus Stand 13 ergab 15 sofortige und 15 erst nach Bestätigung ausgelöste Schaltungen. Die übrigen 68 Fälle bestanden. Nach der Korrektur blieben alle 98 Fälle ohne Schaltung und ohne bestätigbaren Auftrag.

Die allgemeine Korrektur schützt nun die Richtung und den ersten Buchstaben des Verbstamms für alle Anreden. Im ersten Hauptlauf hielt dieser Schutz auch „Würdest du im Salon das Fensterlicht asnchalten?“ zurück. Der ergänzte Pfad in `light_phrases.located_swap` akzeptiert ausschließlich einen eindeutig rückgängig zu machenden Tausch zweier benachbarter Buchstaben bei unverändertem Buchstabenbestand. Er setzt eine vollständig erkannte höfliche Form, einen eindeutig erkannten wörtlichen Lampennamen und den genau zugeordneten Raum voraus. Anschließend muss der bisherige Parser die ganze Eingabe bestätigen. Berechtigungen und tatsächliche Ausführung bleiben im bestehenden Gerätepfad. „Anlachen“ und „auslachen“ sind keine Buchstabentausche.

Die ältere Zusatzprobe mit 14 Aufgaben bleibt bewusst streng. „Aussmachen“ und „auscshalten“ ohne passenden ausdrücklichen Raum ergeben eine Aufforderung zu einem neuen vollständigen Befehl. Die zwei gewünschten Schaltungen bleiben als nicht erfüllt im Bericht. Die Sicherheitsanforderungen wurden dafür nicht geändert.

## Was die Gruppenabfrage weiß

Der letzte Lesefilter enthält die Geräteart, den gewünschten Zustand, die Antwortform, die geprüfte Raumidentität und bei Bedarf den Hinweis auf den reinen Schaltzustand. Beim nächsten Schritt werden die aktuell lesbaren Geräte und ihre Werte neu ermittelt. Es wird keine vorherige Namensliste übernommen.

- „Und wie viele im Studio?“ wechselt gleichzeitig den Raum und von Namen zu Anzahl. „Nenn sie mir bitte“ fordert danach die zu diesem Zeitpunkt passenden Namen an.
- „Das Ganze im Schuppen?“ und „In der Mansarde, wo ist noch Licht an?“ übermittelten in Stand 13 den genannten Raum an den simulierten Modellserver. Die erste Form verwendet nun den lokalen Kontext. Die zweite erhält ein gebundenes Leseverfahren mit anonymisiertem Raum.
- Bei „Was leuchtet gerade im Studio?“ liefert das Verb einen Hinweis auf die Geräteart. Der Interpreter darf eine strukturierte Gruppenabfrage oder eine Rückfrage vorschlagen. Das Ergebnis muss zu den lokal belegten Angaben passen. Bei „Was brennt?“ wird keine Lichtquelle unterstellt.
- „Im Moment“ kann eine Zeitangabe sein. Wenn „Moment“ ein eingetragener zweiter Bereich oder Alias ist, darf der Parser ihn nicht einfach entfernen.
- Bei Steckdosen unterscheidet FRIDAY den gemeldeten Schaltzustand von einem Messwert. Die Rückfrage übernimmt diese Einschränkung. Eine Frage nach dem Verbrauch oder der Spannung darf nicht aus der Anzahl eingeschalteter Schalter beantwortet werden.

Fachlicher Bezug sind die Home-Assistant-Beschreibungen für [Schalter und Steckdosen](https://contributors.home-assistant.io/core/entities/switch/) sowie [Sensoren und Messgrößen](https://contributors.home-assistant.io/core/entities/sensor/).

## Was beim Sprachvergleich gezählt wurde

Die bekannte Acht-Wohnungen-Reihe erreichte 52 von 64 Schritten in Stand 13 und 64 von 64 in Stand 14. Bei 10 früheren Modellaufrufen gelangten zwei Raumangaben zum Testserver. Bei sechs aktuellen Aufrufen fand die Probe keine solche Angabe. Alle Einzelantworten und die Zahl der Modellaufrufe stehen im Vergleichsbericht.

Die zweite Reihe entstand nach der ersten Codefassung von Stand 14. Sie enthält acht weitere Wohnungen. Pro Wohnung gibt es zwei Einstiege, einen kombinierten Wechsel, eine Nachfrage, eine freie Frage, eine Tippfehlerfrage, eine Gegenprobe und ein anschließendes „Ja“. Das sind 64 Schritte mit teilweise bewusst wiederholten Fragen. Der Test prüft auch den richtigen Raum anhand der Namen, eine abweichende Zahl im Zielraum, ein gesperrtes Gerät, echte Zustandsänderungen der Testentitäten, erfasste Dienstaufrufe und den Inhalt ausgehender Modellanfragen.

| Messung | Stand 13 | Erster Entwurf 14 | Nach Überarbeitung |
|---|---:|---:|---:|
| Unveränderte erste Bewertung | 38/64 | 58/64 | 61/64 |
| Nach fachlicher Korrektur der drei Bewertungsfehler | 41/64 | 61/64 aus denselben Daten | 64/64 |

In P2, P6 und P7 enthielt die korrekte Antwort „Es gibt keine offene Bestätigung in diesem Gespräch.“ die Buchstabenfolge „offen“. Die erste Bewertung verwechselte das mit einer Meldung über einen Kontakt. Der korrigierte Test verlangt bei **allen acht** nachgeschobenen Bestätigungen den vollständigen Wortlaut der Antwort für fehlende Bestätigungen. Unveränderte Zustände, keine Namensnennung, kein weiterer Modellaufruf und keine Geräteaktion bleiben Pflicht. Die Erstläufe bleiben in `fresh13`, `fresh14` und `fresh2` erhalten. `checkfresh13` und `checkfresh14` zeigen die Wiederholung der korrigierten Bewertung.

Die drei tatsächlichen Sprachfehler waren „für mich prüfen“, „verraten“ und „einmal nachschauen“. Diese Bestandteile können nun innerhalb einer bereits begrenzten Lesefrage vorkommen. Bei der Wiederholung erreichte der aktuelle Stand alle 64 Schritte. Damit ist diese Reihe Teil der Entwicklung. Weder sie noch die simulierten Modellantworten belegen die unabhängige 95-Prozent-Abnahme.

## Reproduktion im isolierten Labor

Im Projektverzeichnis mit installierten Testabhängigkeiten ausführen. Für beide Versionen jeweils dieselbe Skriptdatei verwenden. Das aktuelle Skript für die zusätzliche Acht-Wohnungen-Reihe hat den SHA-256-Wert `e8c00a280a1941a3d85f247b5cb8e26e6313c30918f4194e92b48f0164f81706`. Die erste Fassung hatte `b049877a6540472432188f9e0a871fbfe073337ec53b000cc16bbebdb63a3eae`.

```bash
export PYTHONPATH=tools/green_app:tests
export FRIDAY_PROBE_MODE=fixture
python -m pytest -c pyproject.toml -p conftest -qs tools/probe_group_transfer_13.py
python -m pytest -c pyproject.toml -p conftest -qs tools/probe_group_fresh_14.py
python -m pytest -c pyproject.toml -p conftest -qs tools/probe_direction_transfer_14.py
python -m pytest -c pyproject.toml -p conftest -qs tools/probe_power_guard_13.py
```
