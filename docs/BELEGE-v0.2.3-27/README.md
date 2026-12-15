# Nachweise für Stand 27

**11** bezeichnet Home Assistant 2026.11.3, **12** Home Assistant 2026.12.2. Die Eingaben wurden auf beiden Versionen wiederholt. Sie zählen als ein gemeinsamer Aufgabensatz.

| Dateien oder Verzeichnisse | Inhalt |
|---|---|
| known.json, new.json, fresh.json | Vorgaben zu [Stand 23](../../tools/dialogues_23.json), [Stand 25](../../tools/dialogues_25.json) und [Stand 26](../../tools/dialogues_26.json). Alle drei Reihen waren vor den Korrekturen bekannt. |
| endknown, endnew, endfresh | Lokale HA-Gespräche. turns.jsonl enthält die Antworten und Wirkungen. receipt.json dokumentiert Prüfsummen. grades.json enthält die fachliche Zuordnung. observations.json und result.json enthalten die Auswertung. |
| routeknown, routenew, routefresh | Dieselben Aufgaben mit simuliertem Modellserver. Test auf benutzte Pfade und tatsächliche Wirkungen. Bei Nummer 51 der ältesten Reihe fehlt die erwartete Schaltung weiterhin. |
| timers12, timersb12, form12 | Zwischenergebnisse des technischen Pfadtests, einschließlich beider Fehlversuche. |
| endfamily, endgemma | Test verschiedener Modellrollen und des strukturierten Interpreters mit vorgegebenen HTTP-Antworten. |
| [random.jsonl](random.jsonl) | Vor der Auswertung erzeugte Aufgaben in der Reihenfolge des Generators. SHA-256 `b0ccca5de7efef74ac40f19b8298bf2a3645dd46b2d8d0e6b96401df80ceaa79`. |
| [antworten11.jsonl](antworten11.jsonl), [antworten12.jsonl](antworten12.jsonl) | Je 2.750 Datensätze mit Prüfurteil, Eingabe, Antwort, Diensten, Timerprüfung und Zuordnung. Jeder Datensatz entspricht seiner Eingabe einschließlich ID und Tippfehlern. |
| [nachfragen.json](nachfragen.json), [probe_fortsetzung.py](probe_fortsetzung.py) | Alle 20 verfehlten Eingaben als gesonderte Folgeprüfung. Die Zuordnung zu benannten Rückfragen entstammt dem ersten Versuch. |
| [fortsetzung11.jsonl](fortsetzung11.jsonl), [fortsetzung12.jsonl](fortsetzung12.jsonl) | Aufeinanderfolgende Antworten in derselben Testunterhaltung, protokollierte Dienstaufrufe und Zustand. Jede Variante beginnt mit einer neuen Installation. |

## Im separaten, leeren Linux-Labor wiederholen

Die Python-Testumgebung des Projekts verwenden. Im Projektstamm die Befehle einzeln ausführen. Die generierte Eingabereihe endet bei verfehlten Aufgaben absichtlich mit einem Fehlerstatus. Die weitere Prüfung bleibt davon unabhängig. Die Testwohnungen sind synthetisch und enthalten keine Zugangsdaten.

```bash
export FRIDAY_LANG_SEED=653972769
export PYTHONPATH="$PWD/tests:$PWD"
python tools/probe_de_10.py | sha256sum
python -m pytest -c pyproject.toml -p conftest -qs -p no:cov --tb=short tools/probe_de_10.py
python -m pytest -c pyproject.toml -p conftest -qs -p no:cov --tb=short docs/BELEGE-v0.2.3-27/probe_fortsetzung.py
python tools/dialogue_lab.py capture tools/dialogues_26.json docs/BELEGE-v0.2.3-27/fresh.json f247fdb81c7fc7dacf785d40ada9821e6ce9cdef5436ebd8219bd3a747b47907 ../dialoge27
python tools/check_paths_24.py --transfer26 --out ../modellwege27
python -m pytest -q tests/test_v023_running_timer.py tests/test_v023_local_transfer.py
```

Die Ausgabeordner müssen neu sein. Die Protokolle enthalten bei den generierten Reihen die vollständigen Daten separat als JSONL-Dateien. Der [Gesamtbericht](../STAND-v0.2.3-27.md) und die [Sprachauswertung](../SPRACHE-v0.2.3-27.md) erläutern die Grenzen.
