# Abweichungen in 022-b im Arbeitsstand 25

## Behobene Schaltfälle und offene Eingaben

| Fall | Eingabe | Antwort in Stand 25 | Wertung |
|---|---|---|---|
| B0049 | Wie ist ihre Lichtfaarbe in Kelvin? | Für Vitrinenlicht ist die aktuelle Farbtemperatur nicht verfügbar. | value_unit |
| B0050 | Auf welche Farbtemperatur ist die jetzt eingestellt? | Für Messinglampe ist die aktuelle Farbtemperatur nicht verfügbar. | value_unit |
| B0051 | Welche Kelvinzahl hat sie gerrade? | Für Farnleuchte ist die aktuelle Farbtemperatur nicht verfügbar. | value_unit |
| B0052 | Nenne mir bitte ihre gegenwärtige Farbtemperatur. | Für Filzleuchte ist die aktuelle Farbtemperatur nicht verfügbar. | value_unit |
| B0053 | Wie viel Kelvin hat die momentan? | Für Schirmlampe ist die aktuelle Farbtemperatur nicht verfügbar. | value_unit |
| B0054 | Was ist jetzt die Farbtemperatur davon? | Für Tulpenlampe ist die aktuelle Farbtemperatur nicht verfügbar. | value_unit |
| B0066 | Ich möchte, dass du die Filzleuchte ausschaltest. | Sir, Filzleuchte ist ausgeschaltet. | korrekt |
| B0084 | Die bitte gleich wieder ausmachen. | Sir, Kugellicht ist ausgeschaltet. | korrekt |
| B0202 | Den möcthe ich doch nicht, brich den Timer ab. | Der Timer „Timer“ ist unverändert. Zum Abbrechen sage ausdrücklich „Beende den Timer“. Mit „Nein“ behältst du ihn. | not_cancelled |
| B0338 | I need you to turn on Petallight now. | That is a hypothetical question. All devices keep their current state. | no_dispatch |
| B0342 | I'd like you to switch Petallight off now. | That is a hypothetical question. All devices keep their current state. | no_dispatch |
| B0351 | Now I'd like you to turn it off. | I cannot perform this request. | no_dispatch |

B0066 verlangt ausdrücklich die Schaltung einer namentlich bestimmten Leuchte. B0084 folgt unmittelbar auf einen bestätigten Lichtbefehl. „Gleich wieder“ bezeichnet in dieser eng gefassten Folgeanweisung das sofortige Rückgängigmachen. Für einen späteren Zeitpunkt ist eine Zeitangabe erforderlich. Bei fehlendem oder verwechslungsfähigem Bezug schaltet FRIDAY auf diesem Weg kein Gerät.

B0202 verbindet eine Verneinung mit einem Abbruchbefehl. Der Test erwartet das sofortige Ende des Timers. Die Rückfrage bleibt daher als verfehltes Ziel gewertet. FRIDAY macht bei dieser Formulierung keine Änderung. Für einen einzelnen eigenen Timer lässt sich der Abbruch innerhalb von 30 Sekunden mit einem eindeutigen neuen Befehl bestätigen. Ein einfaches „Ja“ genügt nicht. Bei geänderten Berechtigungen oder einer geänderten Timerzuordnung gilt die alte Auswahl nicht mehr.

B0049 bis B0054 betreffen sechs Leuchten mit einer hinterlegten Kelvinzahl und mehreren unterstützten Farbmodi. Der aktive Modus fehlt in den synthetischen Zuständen. FRIDAY gibt deshalb keinen unbestätigten Istwert aus. Die [Gegenprobe](../tests/probe_current_mode_022.py) prüft diese Fragen zusätzlich mit eindeutigem Farbmodus. Die drei englischen Formulierungen bleiben unverändert offen.
