# 32 Gruppenaufgaben im Vergleich · Stand 12

14. Dezember 2026 · [Sprachbericht](SPRACHE-v0.2.3-12.md) · [Testprogramm](../tools/probe_group_range_12.py) · [Einzelbelege](LABOR-v0.2.3-12.txt)

**Stand 11 löste 8 von 32 Aufgaben, Stand 12 löste 21 von 32.** 13 Aufgaben kamen hinzu, keine zuvor bestandene entfiel. Von den vier neuen Tippfehlerfällen war keiner erfolgreich. Bei zwei von vier Raumwechseln blieb die gewünschte Antwortform erhalten.

Für diese Entwicklungsprobe wurde nach dem Festlegen des Codes ein zusätzlicher Satz Fragen erstellt. Er ist bekannt und stammt aus derselben Entwicklung. Er zählt nicht zur unabhängigen Abnahme. Jeweils drei Geräte in der Galerie und im Atrium liefern gegenläufige Zustände. Zwei Geräte passen im ersten Raum, eines im zweiten. Verlangt sind die korrekte Anzahl bzw. Aussage, die passende Auswahl und bei einer Listenfrage genau die zutreffenden Namen. Bei einer Folgefrage müssen beide Schritte stimmen. R19 und R28 lieferten einzelne richtige Messwerte, verfehlten aber die Auswahl oder die gewünschte Form.

Nur wenn die angebotene Schnittstelle eine Gruppenabsicht vorsieht, liefert der Test die richtige Bedeutung. Sonst liefert er einen Klärungsvorschlag. Die Auswertung zeigt, ob die Verarbeitung den passenden Weg erreicht und echte HA-Testzustände korrekt verwendet. Die zwölf weiteren HTTP-Fälle und die tatsächliche sprachliche Qualität von Gemma sind davon getrennt.

| Fall | Frage und gegebenenfalls Folgefrage | Stand 11 | Stand 12 | Beobachtung |
|---|---|---|---|---|
| R01 | Welche Lichter sind in der Galerie an? | richtig | richtig | Lokal |
| R02 | Wie viele Lampen sind in der Galerie eingeschaltet? | richtig | richtig | Lokal |
| R03 | Welche Fenster in der Galerie sind gerade offen? | richtig | richtig | Lokal |
| R04 | Wie viele Türen in der Galerie sind zu? | richtig | richtig | Lokal |
| R05 | Welche Lampen sind in der Galerie gerade aus? | richtig | richtig | Lokal |
| R06 | Welche Lüfter laufen in der Galerie? | richtig | richtig | Lokal |
| R07 | Welche Schalter sind in der Galerie aus? | richtig | richtig | Lokal |
| R08 | Welche Steckdosen sind in der Galerie an? | richtig | richtig | Lokal |
| R09 | Kannst du mir mal sagen wie viele Lichter in der Galerie gerade aus sind? | offen | richtig | Geprüfter Gruppenvorschlag |
| R10 | Ich möchte gerne wissen welche Lampen in der Galerie noch brennen | offen | richtig | Geprüfter Gruppenvorschlag |
| R11 | Schau kurz nach ob in der Galerie noch Fenster offen stehen | offen | richtig | Geprüfter Gruppenvorschlag |
| R12 | Verrätst du mir wie viele Fenster in der Galerie schon zu sind? | offen | richtig | Geprüfter Gruppenvorschlag |
| R13 | Hast du eine Übersicht welche Lüfter in der Galerie gerade laufen? | offen | offen | Der Einstieg mit „Hast du“ fiel aus der engeren Gruppenerkennung. |
| R14 | In der Galerie würde mich interessieren ob noch Lüfter laufen | offen | offen | „Würde mich interessieren“ führte zur Ablehnung. Die Schranke für hypothetische Aufträge blieb aktiv. |
| R15 | Kannst du nachgucken welche Türen in der Galerie offen sind? | offen | richtig | Geprüfter Gruppenvorschlag |
| R16 | Gib mir eine Liste der ausgeschalteten Steckdosen in der Galerie | offen | richtig | Geprüfter Gruppenvorschlag |
| R17 | Ich bräuchte die Anzahl der leuchtenden Lampen in der Galerie | offen | offen | Die Wendung „bräuchte die Anzahl“ und das Adjektiv „leuchtenden“ wurden nicht gebunden. |
| R18 | In der Galerie, was brennt da noch an Lampen? | offen | offen | Die umgestellte Frage mit „was brennt da noch an Lampen“ wurde nicht als Liste erkannt. |
| R19 | Steht in der Galerie noch irgendein Fenster auf? | offen | offen | Drei berechtigte Kontakte einzeln genannt, einschließlich des geschlossenen. Eine zusammenfassende Antwort fehlt. |
| R20 | Gibt es in der Galerie aktuell offene Türen? | offen | richtig | Geprüfter Gruppenvorschlag |
| R21 | Die Anzahl der aktiven Ventilatoren in der Galerie bitte | offen | richtig | Geprüfter Gruppenvorschlag |
| R22 | Weißt du wie viele Schalter in der Galerie zurzeit ausgeschaltet sind? | offen | richtig | Geprüfter Gruppenvorschlag |
| R23 | Sag kurz welche Steckdosen in der Galerie noch in Betrieb sind | offen | richtig | Geprüfter Gruppenvorschlag |
| R24 | Zeig mir mal die Liste der geschlossenen Türen in der Galerie | offen | richtig | Geprüfter Gruppenvorschlag |
| R25 | Wie veile Lichter sind in der Galerie an? | offen | offen | Zielauswahl statt Anzahl. Buchstabendreher in „veile“. |
| R26 | Welchhe Lampen sind in der Galerie gerade aus? | offen | offen | Zielauswahl statt Liste. Verdoppelung in „Welchhe“. |
| R27 | Welche Lüftre in der Galerie laufen grade? | offen | offen | Zielauswahl statt Liste. „Lüftre“ und „grade“. |
| R28 | Verrätst du mir welche Fenster in der Galerie ofen sind? | offen | offen | Ungefilterte Einzelzustände statt gewünschter Liste. „ofen“ kann ein anderes Wort sein. |
| R29 | Wie viele Lampen sind in der Galerie an? → Und im Atrium? | offen | richtig | Lokal |
| R30 | Welche Fenster in der Galerie sind zu? → Wie sieht es im Atrium aus? | offen | offen | Kein Raumwechsel. Das frühere Modellformat passte nicht zur vorgegebenen Testantwort. |
| R31 | Welche Türen sind in der Galerie offen? → Und im Atrium? | offen | richtig | Lokal |
| R32 | Welche Lüfter in der Galerie sind an? → Das Gleiche fürs Atrium bitte | offen | offen | Der Rückbezug auf die vorherige Lüfterfrage fehlte. |

## Was der simulierte Modellanbieter sehen konnte

Eine eigene Wiederholung für die Beobachtung der Nutzdaten ergab 16 simulierte Aufrufe. Bei allen elf Aufrufen des neuen Gruppenzweigs war der Bereich durch einen Platzhalter ersetzt. Bei R13, R17, R18, R30 und R32 enthielt der bisherige lokale Modellweg noch die vom Nutzer genannte Galerie bzw. das Atrium. In keinem der 16 beobachteten Aufrufe standen die synthetischen Gerätenamen, Entitätskennungen, die Benutzerkennung oder Werkzeuge. Sämtliche Antworten stammten aus Testcode. Es gab in dieser Reihe keinen Ruf eines bezahlten Anbieters, keine Geräteaktion und keinen neuen Auftrag. Diese Kontrollen belegen nur die im Test geprüften Eigenschaften.

## Getrennte Ursachenprobe

In einer Wegwerfkopie wurden nur die Ansprache „Hast du“, eine Existenzfrage mit „irgendein“ und zwei weitere Arten des Raumwechsels untersucht. Dadurch wurden R13, R19, R30 und R32 in diesem Satz richtig beantwortet. 132 bisherige Gruppen- und Kontextprüfungen bestanden dort. Die Probe ändert die Wertung der gelieferten ZIP nicht. Vor einer Übernahme müssen insbesondere mehrdeutige Bereichsnamen, unbekannte Ergänzungen, Datenschutz und Themenwechsel erneut geprüft werden. Der vollständige Lauf gilt ausschließlich für die ausgelieferte Komponente.

Die Protokolle range11 und range12 enthalten die ursprüngliche Bewertung. wirecheck enthält die zusätzliche Beobachtung, trial und scopecheck die getrennte Ursachenprobe. Zur Reproduktion für Stand 11 nur das neue Testprogramm ins entpackte Archiv unter tools kopieren und den Befehl aus dem Sprachbericht in der jeweiligen Testumgebung verwenden.
