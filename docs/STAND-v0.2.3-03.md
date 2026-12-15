# FRIDAY Local · Arbeitsstand 03 · 14. Dezember 2026

[Green einrichten, messen und wiederherstellen](GREEN-v0.2.3-03.md) · [Vorheriger Bericht](STAND-v0.2.3-02.md)

**Testfassung. Keine öffentliche Freigabe.** Die Hardwarevorgabe wechselt auf Home Assistant Green. Pi 5 und Docker bleiben als optionale Vergleichsplattform erhalten. Keine allgemeinen Performanceänderungen oder geänderten Berechtigungen.

## Tatsächliche Prüfergebnisse unter Linux x86-64

HA Core 2026.12.2, Python 3.14.10. Funktionstests liefen teilweise gleichzeitig in getrennten Testwohnungen. Die Gruppen überschneiden sich. Sie dürfen weder summiert noch als Leistungsnachweis gewertet werden.

| Prüfung | Resultat |
|---|---|
| Hauptlauf auf unverändertem Stand 02 ohne separate Reaktionsmessung | 2.043 bestanden, 2 fehlgeschlagen, 91,32 % Abdeckung. Die gesonderte Prüfung von access, admin und config_flow erreichte 100 %. |
| Gezielte Nachprüfung auf Stand 03 | 376 bestanden, einschließlich beider Fehler, Rechte, Dialoge und Lichtwerte |
| Vorprüfung aus entpacktem App-Paket | 282 bestanden. Zusätzlicher Test mit zehn Reloads bestanden. Dateiprüfung vor und nach dem Durchgang bestanden. |
| Kapazität im entpackten Testsystem | 30 von 30 bestanden |
| Green-Prüflogik und bisherige Berichtstests | 32 bestanden |
| Verkürzte Ressourcen- und Neustartprobe | Referenz und FRIDAY mit je 1.000 Testentitäten, zehn Reloads und zwei kurze FRIDAY-Abschnitte mit erhaltenem Pausentimer bestanden. Ausdrücklich keine Zeitabnahme. |
| ARM64 | Abhängigkeitsauflösung für 135 Pakete im Trockenlauf. Kein Image-Bau oder Green-Lauf. |

`test_personal_socket` scheiterte bei Pause wegen des fehlenden Pflichtarguments `actor`. Das Panel übergibt jetzt den ermittelten Akteur zur erneuten Autorisierungsprüfung. Bei `test_measured_after_switch` wurde „sie jetzt genau“ als Gerätename interpretiert. Die bestehende Prüfung für Rückfragen hat nun Vorrang bei passender Formulierung ohne explizites Ziel. Keine zusätzliche Gerätefreigabe.

Bei der App-Entwicklung fehlte zuerst der eingefrorene Testkatalog im Paket. Er ist ergänzt. Die Neustartprobe deckte eine falsche Modellattrappe und die erstmalige Registrierung von HAs SessionCleanup auf. Beide Abschnitte verwenden nun dieselbe Aufwärmfrage vor der strengen Zählung. Der Netzfilter blockierte Multicast-Versuche des Test-Core. Die Netzbegrenzung blieb aktiv.

## Nachvollziehen

Im entpackten Projekt mit eingerichteter Testumgebung ausführen.

~~~bash
python tools/package_green.py --build ../Green-neu.zip
python tools/package_green.py --archive ../Green-neu.zip
python -m pytest -q -p no:cov tests/test_v023_green.py tests/test_v022_pi_report.py
~~~

Komponentenfingerabdruck nach dem projektinternen Verfahren von `tools/check_pi.py`

`bdf2c13732aee640782c168937a47c26c0ed19fc8dcd5e64f15158936a7eb6d8`

Offen bleiben der vollständige Hauptlauf nach beiden Reparaturen, native HAOS-Prüfung, Vergleichsreihen, Langzeitmessungen, echte Geräte, Gemma und die weiteren Sprachaufgaben aus Stand 02. Das 95-%-Ziel ist noch nicht nachgewiesen.
