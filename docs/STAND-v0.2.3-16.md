# FRIDAY Local v0.2.3 · Arbeitsstand 16

14. Dezember 2026 · Interner Teststand für eine getrennte Umgebung. **Keine öffentliche Freigabe.**

## Praxisänderungen

„Den brauche ich nicht mehr lösch ihn bitte“ funktioniert im geprüften Kontext auch ohne Satzzeichen. Wenn Timer und Schaltauftrag gleichzeitig bestehen, zählt der eindeutige aktuelle Bezug. Eine offene oder unklare Reaktion ist keine Abbruchbestätigung. In diesem Fall beide Listen kontrollieren. Für eine mehrdeutig formulierte Lichtanweisung kann FRIDAY bei einer eindeutig zugeordneten einzelnen Lampe nach der Richtung fragen. „Ja“ schaltet dann nichts.

Bei Fragen zu eigenen Mobilgeräten fragt FRIDAY gezielter nach dem Gerät. Bei einer Verlaufsfrage mit eindeutig genanntem Tag erfragt es den fehlenden Messwert und den Raum. Eine gerade gegebene Wissensantwort kann auf Deutsch vertieft werden.

[Sprachauswertung](SPRACHE-v0.2.3-16.md) · [Einzelfälle](FAELLE-v0.2.3-16.md) · [Rohprotokolle mit maskierten Pfaden](LABOR-v0.2.3-16.txt) · [Green und Rückweg](GREEN-v0.2.3-16.md) · [Docker und Wiederherstellung](SPEICHERN-v0.2.3-11.md)

## Quellstand und Nachweise

Die erste und die ausgelieferte Fassung lagen getrennt vor. Die zweite ergänzt im Router die drei Änderungen für Mobilgeräte, Tagesangaben und Wissensfragen. Die Tests liefen auf Linux x86_64 mit Python 3.14.10 in künstlichen HA-Installationen. Die beiden Hauptläufe je Fassung stammen aus getrennten entpackten Kopien. Die Zeitmessungen sind wie in der CI getrennt. Es wurden keine Grenzwerte angepasst.

| Prüfung | HA Core 2026.12.2 | HA Core 2026.11.3 |
|---|---:|---:|
| Erste Fassung, Hauptsuite | 3.313 bestanden | 3.313 bestanden |
| Erste Fassung, Abdeckung inkl. Verzweigungen | 91,39 % | 91,40 % |
| Erste Fassung, access, admin, config_flow | 100 % | 100 % |
| Erste Fassung, Abbruch und Gegenprobe | 96/96 | 96/96 |
| Erste Fassung, neue Lichtrückfragen | 61/86 | 61/86 |
| Erste Fassung, HTTP-Testserver mit Modellrollen | 45/45 | 45/45 |
| Auslieferung, Hauptsuite | 3.313 bestanden | 3.313 bestanden |
| Auslieferung, Abdeckung mit Verzweigungen | 91,30 % | 91,28 % |
| Auslieferung, access, admin, config_flow | 100 % | 100 % |
| Auslieferung, gemischte Zusatzprobe | 40/40 | 40/40 |

Die Hauptsuite enthält 66 zusätzliche Fälle zu Abbrüchen und 64 zu Lichtdialogen. Die ursprüngliche Wertung der 11.000 generierten Fälle der ersten Fassung bleibt bei 10.914 erfüllten Erwartungen. Ihre vier Reihen sowie die neue Richtungsprobe sind weiterhin rot. Die ergänzenden Ergebnisse der ersten Fassung gelten nur für diese Fassung. Der erneute vollständige Lauf der Zusatzreihen auf dem abschließenden Router steht noch aus.

## Getrennte Laufzeitprüfungen auf x86_64

Größte zusätzliche p95-Verzögerung über die drei Messkanäle in Millisekunden. Die Kontrolle wiederholt die Referenz ohne FRIDAY. Beide Werte bleiben getrennt. Unveränderte Grenze 50 ms.

| Core | FRIDAY | Kontrolle | Prüfung |
|---|---:|---:|---|
| 2026.12 | 771,57 | -488,84 | fehlgeschlagen, siehe Protokoll |
| 2026.11 | -59,38 | -73,15 | 4/4 |

**Die Zeitprüfung ist nicht bestanden.** Unter Core 2026.12.2 lag die Differenz der Automation bei +771,568 ms. Im getrennten Kontrollversuch ohne aktive Integration lag bereits die Referenz bei 501,301 ms und der zweite Messabschnitt bei 12,462 ms. Die stark schwankende Referenz erschwert die Interpretation. Daraus lässt sich weder ein konkreter Fehler in der Integration ableiten noch ihre Beteiligung ausschließen. Die Fehler des Test-Core bei Analytics und Marketplace sind im Rohprotokoll enthalten. Keine Änderungen an Grenzwerten oder Laufzeitcode. Vor einer Bewertung die Messungen mit frischen Prozessen und Kontrollversuchen auf getrenntem System wiederholen.

## Weitere Prüfungen

- Das Panel der ersten Fassung bestand auf beiden Cores die echte Chromium-Prüfung bei 390 und 980 Pixeln einschließlich Vorschau, Schreiben, Neustart und Auslesen der sieben Stilwerte und der Gedächtniseinstellung. Die Ansprache blieb unverändert.
- Neuinstallation, Upgrade von 0.2.2, Neustart und vollständige Rücksicherung auf 0.2.2 bestanden auf der Auslieferungsfassung. Die bestehende Präferenz blieb erhalten, der gelöschte Eintrag blieb entfernt. Es gab keine unerwartete Zustellung. Ruff und die projektübliche Mypy-Prüfung von model.py bestanden.
- Im seriellen Vorlauf der ersten Fassung bestanden im entpackten Green-Paket auf x86_64 alle 1.535 Prüfungen und der Reload-Test. Das ausgelieferte separate Green-Archiv bestand die Integritätsprüfung vor und nach dem Reload-Test sowie den Reload-Test selbst. Alle 1.535 gesammelten Prüfkennungen des Green-Vortests sind in der Hauptsuite enthalten. Die serielle Vorprüfung mit der letzten Routeränderung und der echte ARM64-Lauf bleiben offen.
- Unverändert offen sind unter anderem die reale Gemma-Interpretation, unbekannte deutsche Sprache, reale Freigaben, Kontakte und Geräte, das physische Green samt Ressourcenmessung und Langzeitprofil sowie die GitHub-Laufzeit. Der [bisherige Abnahmekatalog](MATRIX-v0.2.3-15.md) bleibt zusammen mit den Nachweisen oben maßgeblich. Das Labor prüft keinen produktiven Haushalt.

## Zuordnung der Protokolle

core12 und core11 gehören zur ersten Fassung, pilot12 und pilot11 zur ausgelieferten. Die dazugehörigen Abdeckungsprüfungen stehen unter finalgates und othergates beziehungsweise final12 und final11. wider1 enthält sechs offene Fälle. wider_pilot und wider11 prüfen die letzte Routerfassung. scope11 und scope12 sind die unveränderte Zusatzprobe aus Stand 15. clarify15 ist die Vergleichsmessung zu clarify16 und clarify11. Die vier last-Protokolle behalten sämtliche Fehlfälle bei.

stt1 zeigte eine noch nicht aufgelöste Formulierung zum Zeitauftrag. light1 verwendete für drei Entzugsprüfungen ungeeignete Ausgangsdaten. Die Lesefreigabe ließ bereits erteilte Steuerrechte bestehen, ein unveränderter Katalog stellte keinen Identitätswechsel dar. Die korrigierten Tests setzen reinen Lesezugriff oder eine tatsächlich geänderte Identität ein und prüfen zusätzlich den unveränderten Fall. testmatrix erfasste zunächst auch drei separat auszuführende Laufzeitfälle und verglich die Gesamtzahl mit der kleineren Hauptsuite. testmatrix_final verwendet die Dateiauswahl der Hauptsuite. Beide Vergleiche fanden null fehlende Green-Prüfkennungen.

## Paketidentität

- Integration in der ersten Fassung (SHA-256) `f4594db90a4311553e6df5538fd628b37e127b88effcc6ec7c7c406ab17a1a92`
- Integration in der Auslieferung (SHA-256) `81be9535372d8db5428ad13bf5a8840ea6981a4a65ac246df5f7376e7f9f688f`
- Green-ZIP der Auslieferung (SHA-256) `0f2090431819661bd3124b61d0ab7b608d550a51df56ce1e5d031140c48bfd3c`

Die Dokumentation und die separate Richtungsprobe ergänzen die geprüfte Quell-ZIP. Für die spätere Testinstallation vorher eine externe vollständige Sicherung erstellen. Bei gestopptem Test-Core den gesamten Integrationsordner ersetzen. Beim Rückweg Code und zugehörigen Datenstand gemeinsam wiederherstellen. Keine Lasttests auf einem benutzten System.
