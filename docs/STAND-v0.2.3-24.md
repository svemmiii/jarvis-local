# FRIDAY Local v0.2.3 · Arbeitsstand 24

15. Dezember 2026 · Interner Teststand · Keine öffentliche Freigabe

[Sprachbericht mit allen 100 Eingaben](SPRACHE-v0.2.3-24.md) · [Einzelprotokolle](LABOR-v0.2.3-24.txt) · [Green und Rückweg](GREEN-v0.2.3-24.md) · [Docker und Wiederherstellung](SPEICHERN-v0.2.3-11.md) · [Gemma](GEMMA-v0.2.3-18.md) · [Abnahmematrix](MATRIX-v0.2.3-21.md)

## Was jetzt aktiv ist

Der in Stand 23 getrennt geprüfte Entwurf zu Timern und Notizen ist integriert. FRIDAY versteht vorangestellte Timerzwecke und Restzeitfragen mit Füllwörtern. Bei gleichnamigen Timern und veralteten Bezügen bleibt die Auswahl geschützt. Bei höflichen Merkbitten gehört die Einleitung nicht mehr zum Notizschlüssel. Ein wörtliches „bitte“ innerhalb der Notiz bleibt erhalten.

Die vorhandene Gruppenabfrage wertet auch indirekte Fensterfragen, klar begrenzte Schreibfehler und den Wechsel zwischen Anzahl und Liste aus. Einzelkontakte werden über eindeutige Namen, aktuelle Berechtigungen und frische Zustände geprüft. Ein bestätigter Fensterkontakt mit Schiebetürrolle zählt nur einmal. Die Zuordnung in der tatsächlichen Wohnung ist offen. Die Eingabe „Und wieder aus?“ und eine widersprüchliche Richtung erzeugen eine neue Rückfrage ohne ausführbaren Auftrag. Ein anschließendes „Ja“ schaltet nichts.

Ebenfalls ergänzt wurden kurze Folgefragen zu einem einzelnen aktuellen Raumwert, begrenzte Korrekturen von Messbegriffen bei eindeutigem Raum und die Kurzform „Wird’s geladen?“ nach einem verifizierten eigenen Gerät. Die Änderungen erweitern keine Benutzerrechte. Alle Leistungs- und Ressourcengrenzen gelten weiter.

**Offen bleiben insbesondere zwei persönliche Anfragen.** Im simulierten Modellbetrieb gelangten eine Tablet-Folgefrage und eine Frage zum gelöschten Lieblingsobst an die freie Antwortfunktion. Die geprüften früheren Werte waren in den untersuchten Modellanfragen nicht enthalten. Den [Entwurf zum lokalen Umgang mit beiden Fragen](ENTWURF-v0.2.3-25.diff) habe ich nur in einer separaten Arbeitskopie geprüft. Kein manuelles Einspielen. Er besteht je neun gezielte Prüfungen und beide HTTP-Vergleiche zeigen die zwei korrigierten Wege. Eine vollständige Wiederholungsprüfung dieser Kopie steht aus. Die aktive Version bleibt auf leere Testsysteme mit erfundenen Daten beschränkt.

## Prüfstand

Labor auf Linux x86_64 mit Python 3.14.10. Die Hauptläufe verwenden getrennte Kopien derselben festgelegten Integrations- und Testdateien mit sieben pytest-Prozessen, einschließlich Abdeckung und Verzweigungen. Wie im Workflow läuft die Prüfung der Eventloop-Latenz getrennt. Es gab in diesem Abschnitt keine isolierte Wiederholung der Latenz- oder Spitzenlastmessung. Zahlen aus [Stand 23](STAND-v0.2.3-23.md) gelten nur für dessen Integrationscode.

| Prüfung | HA 2026.12.2 | HA 2026.11.3 |
|---|---:|---:|
| Hauptsuite ohne Latenztest | 3987 bestanden · 359.34 s | bei Archivierung noch offen |
| Abdeckung | 91,51 % | bei Archivierung noch offen |
| Zugang, Administration und Konfiguration | 100 % | bei Archivierung noch offen |
| Bekannte deutsche Aufgaben | 69/80 | 69/80 |
| Verneinung und Mehrdeutigkeit | 20/20 | 20/20 |
| HTTP-Simulationen zu Interpreter, Rollen, Licht | 45/45, 40/40, 16/16 | 45/45, 40/40, 16/16 |
| Neuinstallation, Upgrade von 0.2.2, Neustart und Rücksicherung im Test-Core | bestanden | bestanden |
| Sieben Stilfelder und Gedächtnis nach Speichern und Neustart | bestanden | bestanden |
| Abschließende Werkzeugprüfungen | 197 bestanden | 197 bestanden |
| Weitere Rückfragen aus Stand 16 | 81/86 | 81/86 |
| Weitere Schaltaufträge aus Stand 13 | 12/14 | 12/14 |

Die 70 neuen Haupttests umfassen 26 Fälle zu Notizen und Timern sowie 44 Fälle zu Fensterfragen, Richtungen und persönlichen oder Raumwerten. Zusatzreihen sind teilweise Teilmengen und zählen nicht doppelt. Die Prüfung von model.py mit mypy bestand auf beiden Cores. Die vollständige Typprüfung meldet weiterhin je 152 Fehler in 38 Dateien. Die fünf ausbleibenden Zuordnungen und zwei sicher abgelehnten Schaltungen der älteren Zusatzreihen bleiben offen.

Der vollständige Lauf der 2.209 Green-Vorprüfungen aus dem entpackten Paket und der anschließende Reload-Test sind beim Berichtsschluss noch nicht abschließend belegt. Der Zwischenstand ist im Laborprotokoll enthalten. Keine Hochrechnung als bestanden.

Ein echtes Green, RAM, CPU, Langzeitverhalten, das tatsächliche Modell, reale Geräte und unabhängige Formulierungen bleiben offen. Lasttests ausschließlich auf einem getrennten Testgerät. Keine Übertragung an GitHub.

## Erstfehler und Nachprüfungen

- Bei M40 („Schalte das Fensterlicht an oder aus.“) waren die Gerätezustände unverändert und die Antwort fragte nach. Der alte Auswerter verlangte bei allen zehn Fällen eine leere Absicht und beanstandete die neue Klassifikation als Rückfrage. Er meldete 39 von 40 je Core. Nur für M40 fordert er jetzt ausdrücklich die lokale Rückfrage. Die Probe belegt den exakten Rückfragetext, keine gespeicherte Aktion oder Zielbindung, keine Geräte- oder Modellaufrufe und unveränderte Daten auch nach „Ja“. Für M31 bis M39 bleibt jede belegte Absicht ein Fehler. Zehn zusätzliche Gegenproben prüfen die Bewertung. Beide vollständigen Wiederholungen bestanden.
- Die ersten Panel-Aufrufe scheiterten vor dem Browserstart an einer fehlenden Standardinstallation. Mit dem vorhandenen Chromium 158 gelangen der Rechtebereich mit 1.000 Entitäten, die mobile Ansicht, der Offline-Bogen und beide Neustartproben.
- Die ersten Aufrufe der Nachfragen aus Stand 21 und 22 wurden wegen falscher Generatorstartwerte bei der Sammlung gestoppt. Mit den vorgeschriebenen Werten 103737752 und 3151406762 bestanden auf beiden Cores 23 und 33 Prüffunktionen. Die ursprünglichen Sprachfehler bleiben erfasst.
- Der neue Auswerter der Modellwege brach bei einem künstlich fehlenden HTTP-Status zunächst mit einem Schlüsselfehler ab. Er kennzeichnet den fehlenden Nachweis jetzt als Beanstandung. Die 197 Werkzeugtests enthalten ungültige Belege, fremde Wirkungen und persönliche Fragen in der falschen Modellrolle.
- Die ersten Routenläufe unter paths erfassen die Modellwahl und die fehlenden Schaltungen. Die Läufe unter posts prüfen zusätzlich die früheren Testwerte und die beiden persönlichen Fehlleitungen. Die Reihen unter draft und privacy gehören ausschließlich zum getrennten Entwurf. Die Rückgabewerte der Einzelprüfungen stehen direkt an den jeweiligen Logabschnitten. Ein erfolgreicher Sammelprozess allein ist kein positives Testergebnis.

## Zuordnung

- Ausgangsarchiv Stand 23 mit SHA-256 723ced2bc6639cdb899183ba2c5903fe8f1d4eff5bbdbfe3226b8c4243eda85b
- Aktive Komponente e84068a5ad3c67bad3990ab9b9c939aee04623f898fb9f0717c8ee1859732a45
- Green-Labor 24 mit SHA-256 84c1ea326167b5fe6ca24f3f6f2ac14e37a66488027846a0b0695d0e44b39dfb
- Separater Entwurf 24a8026ed0893e335109057fd5b9fce6c65bbb05a174cd5bd4c84bc407762d8b
