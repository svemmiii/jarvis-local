# Einzelbelege zur Sprachentwicklung in Stand 29

[Sprachbericht](../SPRACHE-v0.2.3-29.md) · [Prüfprotokolle](../LABOR-v0.2.3-29.txt) · [Praxisprüfung](../PRAXIS-v0.2.3-29.md)

Alle Läufe verwenden synthetische HA-Umgebungen. Die Endung 11 steht für Home Assistant 2026.11.3 und 12 für 2026.12.2. Sämtliche Eingaben aller drei Reihen und die erste Antwort auf jeden Schritt sind enthalten. Die Summen können aus den JSONL-Dateien nachgerechnet werden. Pro Zeile steht darin genau ein JSON-Objekt.

| Material | Prüfung |
|---|---|
| [random.jsonl](random.jsonl), [de11.jsonl](de11.jsonl), [de12.jsonl](de12.jsonl) | Plan A aus Stand 28, Zufallswert 653972769. SHA-256 des Plans `b0ccca5de7efef74ac40f19b8298bf2a3645dd46b2d8d0e6b96401df80ceaa79`. |
| [probe.jsonl](probe.jsonl), [novel11.jsonl](novel11.jsonl), [novel12.jsonl](novel12.jsonl) | Plan B aus Stand 28, Zufallswert 1639699610. SHA-256 `f4b53eaf892bc1354737b087a9fd3b093b80bc874a52191283a0a966f6b0faa8`. IDs gelten jeweils nur innerhalb eines Plans. |
| [extra.jsonl](extra.jsonl), [extra11.jsonl](extra11.jsonl), [extra12.jsonl](extra12.jsonl) | Plan C, Zufallswert 2305403520. SHA-256 `903956b6798a4d365a9d6b2dd220e3cdab1fd69ded19fe2cf89a430afa9fed50`. |
| [pruefe_vergleich.py](pruefe_vergleich.py) | Eingaben, aufgerufene Dienste, Gesamtzahl und direkte Schaltungen sowie Zuordnung der HTTP-Aufrufe je Fall prüfen. |
| [follow11.jsonl](follow11.jsonl), [follow12.jsonl](follow12.jsonl) | Alle 71 Abläufe des unveränderten [Nachtests von Stand 27](../BELEGE-v0.2.3-27/probe_fortsetzung.py). Die Dienstlisten sind kumulativ je Gespräch. Ein identischer Eintrag in zwei aufeinanderfolgenden Zeilen desselben Verlaufs bedeutet nur einen Aufruf. |
| [pruefe_folgen.py](pruefe_folgen.py) | Zusätzliche Auswertung aller 71 Zustandsverläufe gegen die Richtung und den Objektnamen der ursprünglichen Aufgaben. Das Originalergebnis bleibt unverändert. |
| [probe_wechsel.py](probe_wechsel.py), [wechsel11.jsonl](wechsel11.jsonl), [wechsel12.jsonl](wechsel12.jsonl) | 64 Gespräche mit je vier Schritten pro Version. Vorab festgelegte Fragen, Farbmodi und Zielwerte. SHA-256 des Prüfskripts `48aaf1d579155fb6ff9fe2f15149b77f63f23422a7c222b77c432cfb194aeced`. |
| known.json, new.json, fresh.json | Vorgaben zu [100 bekannten Schritten](../../tools/dialogues_23.json), [50 weiteren](../../tools/dialogues_25.json) und [50 aus Stand 26](../../tools/dialogues_26.json). |
| endknown, endnew, endfresh | Lokale Auswertungen. turns.jsonl zeigt den Verlauf, grades.json die fachliche Zuordnung und result.json die Quoten. Prüfsummen in receipt.json. Bei unveränderter Antwort und Wirkung wurde das bisherige Urteil beibehalten. |
| routeknown, routenew, routefresh | Gleicher Aufgabensatz mit simuliertem Modellserver. Die erste Reihe verfehlt die gewünschte Schaltung Nr. 51 und meldet das ausdrücklich. |
| endfamily und endgemma | Modellrollen und strukturierte Interpretation mit HTTP-Simulation. Die Verzeichnisse enthalten die maschinenlesbaren und lesbaren Berichte. |

## Im separaten Linux-Labor wiederholen

Die zum jeweiligen Core gehörende Testumgebung verwenden. Aus dem Projektstamm ausführen. Die drei generierten Reihen und der historische Nachtest melden bei den dokumentierten Abweichungen einen Fehlerstatus. Daher die Schritte einzeln starten und sämtliche Ergebnisse sichern.

```bash
export PYTHONPATH="$PWD/tests:$PWD"
python -m pytest -q tests/test_v023_light_preface.py tests/test_v023_light_address.py tests/test_v023_light_reselection.py
python -m pytest -c pyproject.toml -p conftest -qs -p no:cov docs/BELEGE-v0.2.3-29/probe_wechsel.py
python -m pytest -c pyproject.toml -p conftest -qs -p no:cov docs/BELEGE-v0.2.3-27/probe_fortsetzung.py
python docs/BELEGE-v0.2.3-29/pruefe_folgen.py
python docs/BELEGE-v0.2.3-29/pruefe_vergleich.py
export FRIDAY_LANG_SEED=653972769
python tools/probe_de_10.py | sha256sum
python -m pytest -c pyproject.toml -p conftest -qs -p no:cov tools/probe_de_10.py
export FRIDAY_LANG_SEED=1639699610
python tools/probe_de_10.py | sha256sum
python -m pytest -c pyproject.toml -p conftest -qs -p no:cov tools/probe_de_10.py
export FRIDAY_LANG_SEED=2305403520
python tools/probe_de_10.py | sha256sum
python -m pytest -c pyproject.toml -p conftest -qs -p no:cov tools/probe_de_10.py
```

Der separate Abgleich der Folgen liest die gespeicherten Dateien in dieser ZIP und dient der Nachvollziehbarkeit der historischen Messung. Die übrigen Befehle erheben neue Ergebnisse. Für den echten Modelltest gilt der [isolierte Modellablauf](../GEMMA-v0.2.3-18.md). Beim Betrieb auf einem echten Green die [Green-Anleitung](../GREEN-v0.2.3-29.md) verwenden.
