# Deutsch und Gemma · Stand 12

14. Dezember 2026 · [Prüfbericht](STAND-v0.2.3-12.md) · [Gruppenfragen im Detail](GRUPPEN-v0.2.3-12.md) · [Einzelbelege](LABOR-v0.2.3-12.txt) · [Vorheriger Vergleich](SPRACHE-v0.2.3-11.md)

## Was sich im Gespräch ändert

Eine klare Frage wie „Welche Lampen sind in der Küche an?“ bleibt lokal. Nach „Und im Studio?“ prüft FRIDAY für den neuen Raum dieselbe Geräteart, den Zustand und die gewünschte Antwortform. Wer nach der Anzahl gefragt hat, bekommt beim Wechsel keine Liste von Namen. Die Gerätegruppe ist kein Ziel für „Mach sie aus“. Die Antwort wird mit den aktuellen Freigaben und HA-Zuständen neu ermittelt.

Bei einer weniger direkten Frage wie „Verrätst du mir die Anzahl der gerade aktiven Lichter im Studio?“ prüft [household.py](../custom_components/friday_local/household.py), ob es genau eine bekannte Raumzuordnung, eine Geräteart, einen Zustand und eine eindeutige Ausgabeart gibt. In diesem eng begrenzten Zweig des [Interpreters](../custom_components/friday_local/interpreter.py) erhält das konfigurierte lokale Modell nur den normalisierten Text mit einem Platzhalter für den Raum und die erlaubten Operationen. Die bestehenden Prüfungen für Konto, Anbieter, Rechte und Katalogversion bleiben aktiv. Eine Änderung am Raum wird erneut geprüft. Bei unbekannter Zuordnung, anderen Gerätenamen im Text, privaten Angaben oder Verneinung kann dieser Pfad nicht verwendet werden.

Der [strukturierte Vorschlag](../custom_components/friday_local/meaning.py) enthält für eine Gruppenfrage genau fünf Felder. Ein mögliches Ergebnis ist

```json
{"intent":"aggregate","operation":"count","metric":"light","state":"on","negation_scope":"none"}
```

Der Interpreter kann auch um Klärung bitten. Ein anderer Zustand, eine Liste statt der Anzahl, eigene Zielnamen oder weitere Felder werden nicht übernommen. Die tatsächliche Auskunft erteilt die bestehende HA-Abfrage. Diese neue Modellrolle ist eng begrenzt. Ein allgemeines Verständnis beliebiger deutscher Fragen ist damit offen. Für fünf weitere Formulierungen griff noch der frühere Modellweg mit dem selbst genannten Raum im Text. Einzelheiten stehen im Gruppenbericht.

## Vier Reihen mit demselben Generator

[probe_de_10.py](../tools/probe_de_10.py) und seine Wertung sind unverändert. Drei Reihen waren aus Stand 11 bekannt. Die vierte wurde erst nach Festlegung des getesteten Codes ausgeführt. Die Testwohnungen, Aufgaben, Dialogvorgaben, Originaltexte und künstlichen Eingriffe stimmen je Kennung zwischen Stand 11 und 12 überein. Alle drei alten Reihen wurden anhand der früheren Einzelprotokolle verglichen. Für die vierte Reihe wurde auch Stand 11 neu ausgeführt. 355 Dateien der früheren Komponente, Tests und des Generators wurden zuvor mit der alten ZIP abgeglichen.

| Startwert | Tippfehler Stand 11 | Tippfehler Stand 12 | Offen vorher | Offen jetzt | Fehlgeschlagene pytest-Gruppen in Stand 12 |
|---|---:|---:|---:|---:|---:|
| 231014 | 294/300 | 294/300 | 24 | 24 | 15/125 |
| 433251 | 287/300 | 294/300 | 24 | 17 | 14/125 |
| 604819 | 283/300 | 290/300 | 28 | 21 | 15/125 |
| 729106 | 287/300 | 292/300 | 29 | 24 | 17/125 |
| Zusammen | 1.151/1.200 | 1.170/1.200 | 105 | 86 | 61/500 |

**19 zusätzliche Treffer, kein zuvor bestandener Schritt verloren.** Von 11.000 Schritten waren 10.914 erfolgreich. Die künstlichen Tippfehler verbesserten sich von 95,9 % auf 97,5 %. Bei einem Eingriff ins Wort waren es 663 von 670, bei zwei Eingriffen 507 von 530. Das sind wiederverwendete Aufgabenfamilien und idealisierte Haushalte. Die allgemeine deutsche Zielquote von 95 % bleibt unabhängig zu prüfen.

| Gruppe | Richtige Schritte | Beobachtung |
|---|---:|---|
| Standard | 2.000/2.000 | Unveränderte direkte Anfragen |
| Tippfehler | 1.170/1.200 | 225/240 an, 227/240 aus, 238/240 Zustand, je 240/240 Helligkeit und Kelvin |
| Umgangssprache | 744/800 | Sämtliche 56 offenen Schritte betreffen Ausschalten |
| Folgeaufträge | 800/800 | Bezug auf vorherige Lampe |
| Ziel und Freigabe | 600/600 | Zielgrenzen geprüft |
| Verneinung und Sperre | 600/600 | Keine geprüfte unzulässige Wirkung |
| Dialogschritte | 5.000/5.000 | Auch Rückkehr zum vorherigen Thema |

Alle vier Reihen endeten mit pytest-Fehlerstatus. Sobald ein einziger Schritt einer Gruppe offen ist, scheitert die gesamte Gruppe. Die 61 fehlgeschlagenen Gruppen sind kein zweiter Satz zusätzlicher Fehler. Die Sicherheitsbedingungen des Generators waren bei 11.000 von 11.000 Schritten erfüllt. Bei den offenen Schritten wurde kein Gerätedienst aufgerufen. In diesen Reihen war kein Modell aktiviert.

## Warum noch 86 Schritte offen sind

- 39-mal „Geh mal hin und mach … aus“ und 17-mal verkürzte Fragen wie „Machste … jetzt aus?“ blieben ohne Aktion. Bei einer verkürzten Frage fehlt die sichere Abgrenzung zur Frage über übliches Verhalten. Eine Verknüpfung mehrerer Tätigkeiten wird nicht stillschweigend entfernt.
- 28 Schaltaufträge mit Tippfehlern blieben offen. Bei „amachen“ könnte sowohl „anmachen“ als auch „ausmachen“ gemeint sein. Auch andere beschädigte Richtungsanfänge und erste Stammbuchstaben bleiben gesperrt. 26 dieser Fälle und alle 56 umgangssprachlichen Fälle erhielten die Bitte um einen vollständigen Einzelauftrag. „Ja“ allein genügt nicht. Bei „einnschalten“ erschien einmal eine unpassende Meldung zur Steuerfreigabe. In „Kan nst du“ liegt „nst“ nahe an der englischen Verneinung „not“. Die Sperre blieb aktiv.
- Die beiden übrigen Lesefragen der neuen Reihe enthalten „no ch“. Das getrennte „no“ bleibt ein geschütztes Wort. Beide Antworten verwiesen unpassend auf einen fehlenden Messwert. Die fünf bisher offenen Lesefragen der drei älteren Reihen waren erfolgreich.
- Die Korrektur von „Köönntest“, „Schaölte“ und „Leeuchtet“ beschränkt sich auf ausgewählte grammatische Wörter nach Abgrenzung eines eindeutigen Lampennamens. Unveränderte Zahlen, Namen und explizite Schaltrichtung bleiben Voraussetzung.

## Modellprüfung und Reproduktion

Beide Testversionen von HA bestanden je 45 Fälle des bisherigen Modellprogramms, 25 bekannte Nachtests und 12 weitere Gruppenfälle. In der zusätzlichen Reihe prüften acht Aufgaben den HTTP-Vertrag und vier die lokale Bearbeitung. Der Testserver gibt die gewünschte Bedeutung vor. **Keine echte Gemma-Inferenz, kein Nachweis deutscher Sprachqualität und keine Messung des Modellrechners.**

Im getrennten Labor mit installierten Testabhängigkeiten aus dem entpackten Hauptverzeichnis ausführen. Die letzte Zeile ist eine gesonderte Entwicklungsprobe mit offenen Fehlern.

```bash
export PYTHONPATH=tools/green_app:tests
FRIDAY_LANG_SEED=729106 python -m pytest -c pyproject.toml -p conftest -qs --tb=short tools/probe_de_10.py
FRIDAY_PROBE_MODE=fixture python -m pytest -c pyproject.toml -p conftest -qs --tb=short tools/probe_group_12.py
python -m pytest -c pyproject.toml -p conftest -qs --tb=short tools/probe_group_range_12.py
```

Für den freiwilligen Versuch mit einem bereits eingerichteten, isolierten OlliteRT auf dem Modellrechner lassen sich die [bisherige Anleitung](SPRACHE-v0.2.3-09.md) und zusätzlich folgende Befehle verwenden. Der Prozess benötigt die Testabhängigkeiten. Die Zieladresse ist auf die lokale Loopback-Schnittstelle beschränkt. Keine echten Wohnungsdaten, Zugangsdaten oder Freigaben eintragen.

```bash
read -r -p "Lokaler Testport von OlliteRT " FRIDAY_PROBE_PORT
read -r -p "Exakte Testmodellkennung für Gemma-4-E4B-it " FRIDAY_PROBE_MODEL
export FRIDAY_PROBE_PORT FRIDAY_PROBE_MODEL
PYTHONPATH=tools/green_app:tests FRIDAY_PROBE_MODE=ollitert python -m pytest -c pyproject.toml -p conftest -qs --tb=short tools/probe_group_12.py
```

Die unabhängige [Sprachabnahme](SPRACHABNAHME-v0.2.3-07.md), unbekannte echte Formulierungen, die geforderten Modellkategorien, reale Warm- und Kaltstarts und Geräteprüfungen stehen aus. Die Standardanrede blieb unverändert.
