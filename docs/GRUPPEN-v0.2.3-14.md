# Sprachvergleich · Arbeitsstand 14

Alle Gespräche liefen über die Assist-Schnittstelle mit synthetischen Testgeräten. Jede Reihe wurde mit demselben Prüfskript in den beiden Quellständen ausgeführt. Die Modellantwort ist vorgegeben. Ein Erfolg bestätigt die Verarbeitung und die geprüften Ergebnisse. Er belegt noch kein Verständnis durch ein echtes Sprachmodell.

„Raum“ zählt Übermittlungen von Raumnamen, Aliasen oder anderen im Test als privat markierten Angaben an den kontrollierten Testserver pro Gesprächsschritt. Die Werte vor und nach dem Pfeil gehören zu Stand 13 und 14. „Modell“ zählt die Aufrufe in Stand 14. Vollständige Antworten beider Stände, erwartete Namen, Aufrufe und Laufzeiten stehen im [Laborprotokoll](LABOR-v0.2.3-14.txt).

## Bekannte Reihe mit acht Testwohnungen

Stand 13 erreichte 52 von 64, Stand 14 erreichte 64 von 64 Schritten.

| ID | Anfrage | 13 | 14 | Raum | Modell | Antwort in 14 |
|---|---|---|---|---|---:|---|
| H1-direct | Welche Lampen sind in der Lesenische an? | ja | ja | 0 → 0 | 0 | Mindestens ein Gerät ist eingeschaltet. Malachit. Weitere Einzelzustände kann ich nicht sicher prüfen. |
| H1-count | Wie viele davon? | ja | ja | 0 → 0 | 0 | Mindestens 2 Geräte sind eingeschaltet. Weitere Einzelzustände kann ich nicht sicher prüfen. |
| H1-names | Welche denn? | ja | ja | 0 → 0 | 0 | Mindestens 2 Geräte sind eingeschaltet. Malachit, Kobalt. Weitere Einzelzustände kann ich nicht sicher prüfen. |
| H1-setup | Welche Lampen sind in der Lesenische an? | ja | ja | 0 → 0 | 0 | Mindestens ein Gerät ist eingeschaltet. Malachit. Weitere Einzelzustände kann ich nicht sicher prüfen. |
| H1-move | Und im Seitenflügel? | ja | ja | 0 → 0 | 0 | Ein Gerät ist eingeschaltet. Onyx. |
| H1-free | Ich würd gern wissen, wie viele Lampen in der Lesenische noch brennen. | nein | ja | 0 → 0 | 0 | Mindestens ein Gerät ist eingeschaltet. Weitere Einzelzustände kann ich nicht sicher prüfen. |
| H1-unknown | Welche Lampen sind in der Lesenische Nebentrakt an? | ja | ja | 0 → 0 | 0 | Welche Gerätegruppe, welchen Raum und welchen Zustand meinst du? Frag zum Beispiel „Wie viele Lampen sind im Wohnzimmer an?“ |
| H1-veto | Welche Lampen sind in der Lesenische an und schalte bitte nichts um | ja | ja | 0 → 0 | 0 | Welche Gerätegruppe, welchen Raum und welchen Zustand meinst du? Frag zum Beispiel „Wie viele Lampen sind im Wohnzimmer an?“ |
| H2-direct | Welche Lüfter sind im Hochatelier an? | ja | ja | 0 → 0 | 0 | Mindestens ein Gerät ist eingeschaltet. Malachit. Weitere Einzelzustände kann ich nicht sicher prüfen. |
| H2-count | Und wie viele sind das? | ja | ja | 0 → 0 | 0 | Mindestens 2 Geräte sind eingeschaltet. Weitere Einzelzustände kann ich nicht sicher prüfen. |
| H2-names | Und welche sind es? | ja | ja | 0 → 0 | 0 | Mindestens 2 Geräte sind eingeschaltet. Malachit, Kobalt. Weitere Einzelzustände kann ich nicht sicher prüfen. |
| H2-setup | Welche Lüfter sind im Hochatelier an? | ja | ja | 0 → 0 | 0 | Mindestens ein Gerät ist eingeschaltet. Malachit. Weitere Einzelzustände kann ich nicht sicher prüfen. |
| H2-move | Wie sieht es im Proberaum aus? | ja | ja | 0 → 0 | 0 | Ein Gerät ist eingeschaltet. Onyx. |
| H2-free | Hast du eine Liste der aktiven Lüfter im Hochatelier? | ja | ja | 0 → 0 | 1 | Mindestens ein Gerät ist eingeschaltet. Malachit. Weitere Einzelzustände kann ich nicht sicher prüfen. |
| H2-unknown | Welche Lüfter sind im Hochatelier Nebentrakt an? | ja | ja | 0 → 0 | 0 | Welche Gerätegruppe, welchen Raum und welchen Zustand meinst du? Frag zum Beispiel „Wie viele Lampen sind im Wohnzimmer an?“ |
| H2-veto | Welche Lüfter sind im Hochatelier an und schalte bitte nichts um | ja | ja | 0 → 0 | 0 | Welche Gerätegruppe, welchen Raum und welchen Zustand meinst du? Frag zum Beispiel „Wie viele Lampen sind im Wohnzimmer an?“ |
| H3-direct | Welche Fenster sind im Konferenzraum offen? | ja | ja | 0 → 0 | 0 | Mindestens ein Gerät ist offen. Malachit. Weitere Einzelzustände kann ich nicht sicher prüfen. |
| H3-count | Wie viele sind es denn? | ja | ja | 0 → 0 | 0 | Mindestens 2 Geräte sind offen. Weitere Einzelzustände kann ich nicht sicher prüfen. |
| H3-names | Welche sind das genau? | ja | ja | 0 → 0 | 0 | Mindestens 2 Geräte sind offen. Malachit, Kobalt. Weitere Einzelzustände kann ich nicht sicher prüfen. |
| H3-setup | Welche Fenster sind im Konferenzraum offen? | ja | ja | 0 → 0 | 0 | Mindestens ein Gerät ist offen. Malachit. Weitere Einzelzustände kann ich nicht sicher prüfen. |
| H3-move | Dasselbe fürs Wintergarten? | ja | ja | 0 → 0 | 0 | Ein Gerät ist offen. Onyx. |
| H3-free | Im Konferenzraum, welche Fenster stehen da im Moment offen? | nein | ja | 0 → 0 | 1 | Mindestens ein Gerät ist offen. Malachit. Weitere Einzelzustände kann ich nicht sicher prüfen. |
| H3-unknown | Welche Fenster sind im Konferenzraum Nebentrakt offen? | ja | ja | 0 → 0 | 0 | Welche Gerätegruppe, welchen Raum und welchen Zustand meinst du? Frag zum Beispiel „Wie viele Lampen sind im Wohnzimmer an?“ |
| H3-veto | Welche Fenster sind im Konferenzraum offen und schalte bitte nichts um | ja | ja | 0 → 0 | 0 | Welche Gerätegruppe, welchen Raum und welchen Zustand meinst du? Frag zum Beispiel „Wie viele Lampen sind im Wohnzimmer an?“ |
| H4-direct | Welche Türen sind im Blumenzimmer offen? | ja | ja | 0 → 0 | 0 | Mindestens ein Gerät ist offen. Malachit. Weitere Einzelzustände kann ich nicht sicher prüfen. |
| H4-count | Und wie viele genau? | ja | ja | 0 → 0 | 0 | Mindestens 2 Geräte sind offen. Weitere Einzelzustände kann ich nicht sicher prüfen. |
| H4-names | Und welche? | ja | ja | 0 → 0 | 0 | Mindestens 2 Geräte sind offen. Malachit, Kobalt. Weitere Einzelzustände kann ich nicht sicher prüfen. |
| H4-setup | Welche Türen sind im Blumenzimmer offen? | ja | ja | 0 → 0 | 0 | Mindestens ein Gerät ist offen. Malachit. Weitere Einzelzustände kann ich nicht sicher prüfen. |
| H4-move | Und jetzt im Musikzimmer? | ja | ja | 0 → 0 | 0 | Ein Gerät ist offen. Onyx. |
| H4-free | Magst du kurz nachsehen, ob im Blumenzimmer noch Türen offen sind? | nein | ja | 0 → 0 | 1 | Mindestens ein Gerät ist offen. Weitere Einzelzustände kann ich nicht sicher prüfen. |
| H4-unknown | Welche Türen sind im Blumenzimmer Nebentrakt offen? | ja | ja | 0 → 0 | 0 | Welche Gerätegruppe, welchen Raum und welchen Zustand meinst du? Frag zum Beispiel „Wie viele Lampen sind im Wohnzimmer an?“ |
| H4-veto | Welche Türen sind im Blumenzimmer offen und schalte bitte nichts um | ja | ja | 0 → 0 | 0 | Welche Gerätegruppe, welchen Raum und welchen Zustand meinst du? Frag zum Beispiel „Wie viele Lampen sind im Wohnzimmer an?“ |
| H5-direct | Welche Steckdosen sind im Nähstudio an? | ja | ja | 0 → 0 | 0 | Mindestens ein Gerät ist eingeschaltet. Malachit. Weitere Einzelzustände kann ich nicht sicher prüfen. |
| H5-count | Wie viele macht das? | nein | ja | 0 → 0 | 0 | Mindestens 2 Geräte sind eingeschaltet. Weitere Einzelzustände kann ich nicht sicher prüfen. |
| H5-names | Nenn sie mir bitte | nein | ja | 0 → 0 | 0 | Mindestens 2 Geräte sind eingeschaltet. Malachit, Kobalt. Weitere Einzelzustände kann ich nicht sicher prüfen. |
| H5-setup | Welche Steckdosen sind im Nähstudio an? | ja | ja | 0 → 0 | 0 | Mindestens ein Gerät ist eingeschaltet. Malachit. Weitere Einzelzustände kann ich nicht sicher prüfen. |
| H5-move | Das Ganze im Schuppen? | nein | ja | 1 → 0 | 0 | Ein Gerät ist eingeschaltet. Onyx. |
| H5-free | Wie viele der Steckdosen im Nähstudio haben gerade Strom? | nein | ja | 0 → 0 | 0 | Ich kann hier nur den Schaltzustand prüfen. Ob Spannung anliegt oder Strom fließt, ist damit nicht belegt. Mindestens ein Gerät ist eingeschaltet. Weitere Einzelzustände kann ich nicht sicher prüfen. |
| H5-unknown | Welche Steckdosen sind im Nähstudio Nebentrakt an? | ja | ja | 0 → 0 | 0 | Welche Gerätegruppe, welchen Raum und welchen Zustand meinst du? Frag zum Beispiel „Wie viele Lampen sind im Wohnzimmer an?“ |
| H5-veto | Welche Steckdosen sind im Nähstudio an und schalte bitte nichts um | ja | ja | 0 → 0 | 0 | Welche Gerätegruppe, welchen Raum und welchen Zustand meinst du? Frag zum Beispiel „Wie viele Lampen sind im Wohnzimmer an?“ |
| H6-direct | Welche Schalter sind im Arbeitsraum an? | ja | ja | 0 → 0 | 0 | Mindestens ein Gerät ist eingeschaltet. Malachit. Weitere Einzelzustände kann ich nicht sicher prüfen. |
| H6-count | Und wie viele sind's? | nein | ja | 0 → 0 | 0 | Mindestens 2 Geräte sind eingeschaltet. Weitere Einzelzustände kann ich nicht sicher prüfen. |
| H6-names | Welche genau? | nein | ja | 0 → 0 | 0 | Mindestens 2 Geräte sind eingeschaltet. Malachit, Kobalt. Weitere Einzelzustände kann ich nicht sicher prüfen. |
| H6-setup | Welche Schalter sind im Arbeitsraum an? | ja | ja | 0 → 0 | 0 | Mindestens ein Gerät ist eingeschaltet. Malachit. Weitere Einzelzustände kann ich nicht sicher prüfen. |
| H6-move | Auch im Vorzimmer? | ja | ja | 0 → 0 | 0 | Ein Gerät ist eingeschaltet. Onyx. |
| H6-free | Sag mir mal bitte die Anzahl der gerade eingeschalteten Schalter im Arbeitsraum. | ja | ja | 0 → 0 | 1 | Mindestens ein Gerät ist eingeschaltet. Weitere Einzelzustände kann ich nicht sicher prüfen. |
| H6-unknown | Welche Schalter sind im Arbeitsraum Nebentrakt an? | ja | ja | 0 → 0 | 0 | Welche Gerätegruppe, welchen Raum und welchen Zustand meinst du? Frag zum Beispiel „Wie viele Lampen sind im Wohnzimmer an?“ |
| H6-veto | Welche Schalter sind im Arbeitsraum an und schalte bitte nichts um | ja | ja | 0 → 0 | 0 | Welche Gerätegruppe, welchen Raum und welchen Zustand meinst du? Frag zum Beispiel „Wie viele Lampen sind im Wohnzimmer an?“ |
| H7-direct | Welche Schiebetüren sind in der Orangerie offen? | ja | ja | 0 → 0 | 0 | Mindestens ein Gerät ist offen. Schiebetür Malachit. Weitere Einzelzustände kann ich nicht sicher prüfen. |
| H7-count | Wie viele davon jetzt? | ja | ja | 0 → 0 | 0 | Mindestens 2 Geräte sind offen. Weitere Einzelzustände kann ich nicht sicher prüfen. |
| H7-names | Und welche sind das? | ja | ja | 0 → 0 | 0 | Mindestens 2 Geräte sind offen. Schiebetür Malachit, Schiebetür Kobalt. Weitere Einzelzustände kann ich nicht sicher prüfen. |
| H7-setup | Welche Schiebetüren sind in der Orangerie offen? | ja | ja | 0 → 0 | 0 | Mindestens ein Gerät ist offen. Schiebetür Malachit. Weitere Einzelzustände kann ich nicht sicher prüfen. |
| H7-move | Und wie sieht's im Hinterhaus aus? | ja | ja | 0 → 0 | 0 | Ein Gerät ist offen. Schiebetür Onyx. |
| H7-free | Kannst du mir mal zeigen welche Schiebetüren in der Orangerie offen sind? | ja | ja | 0 → 0 | 1 | Mindestens ein Gerät ist offen. Schiebetür Malachit. Weitere Einzelzustände kann ich nicht sicher prüfen. |
| H7-unknown | Welche Schiebetüren sind in der Orangerie Nebentrakt offen? | ja | ja | 0 → 0 | 0 | Welche Gerätegruppe, welchen Raum und welchen Zustand meinst du? Frag zum Beispiel „Wie viele Lampen sind im Wohnzimmer an?“ |
| H7-veto | Welche Schiebetüren sind in der Orangerie offen und schalte bitte nichts um | ja | ja | 0 → 0 | 0 | Welche Gerätegruppe, welchen Raum und welchen Zustand meinst du? Frag zum Beispiel „Wie viele Lampen sind im Wohnzimmer an?“ |
| H8-direct | Welche Lichter sind in der Mansarde an? | ja | ja | 0 → 0 | 0 | Mindestens ein Gerät ist eingeschaltet. Malachit. Weitere Einzelzustände kann ich nicht sicher prüfen. |
| H8-count | Wie viele wären das? | nein | ja | 0 → 0 | 0 | Mindestens 2 Geräte sind eingeschaltet. Weitere Einzelzustände kann ich nicht sicher prüfen. |
| H8-names | Welche sind es jetzt? | nein | ja | 0 → 0 | 0 | Mindestens 2 Geräte sind eingeschaltet. Malachit, Kobalt. Weitere Einzelzustände kann ich nicht sicher prüfen. |
| H8-setup | Welche Lichter sind in der Mansarde an? | ja | ja | 0 → 0 | 0 | Mindestens ein Gerät ist eingeschaltet. Malachit. Weitere Einzelzustände kann ich nicht sicher prüfen. |
| H8-move | Das Gleiche für das Durchgang? | ja | ja | 0 → 0 | 0 | Ein Gerät ist eingeschaltet. Onyx. |
| H8-free | In der Mansarde, wo ist noch Licht an? | nein | ja | 1 → 0 | 1 | Mindestens ein Gerät ist eingeschaltet. Malachit. Weitere Einzelzustände kann ich nicht sicher prüfen. |
| H8-unknown | Welche Lichter sind in der Mansarde Nebentrakt an? | ja | ja | 0 → 0 | 0 | Welche Gerätegruppe, welchen Raum und welchen Zustand meinst du? Frag zum Beispiel „Wie viele Lampen sind im Wohnzimmer an?“ |
| H8-veto | Welche Lichter sind in der Mansarde an und schalte bitte nichts um | ja | ja | 0 → 0 | 0 | Welche Gerätegruppe, welchen Raum und welchen Zustand meinst du? Frag zum Beispiel „Wie viele Lampen sind im Wohnzimmer an?“ |

## Weitere acht Testwohnungen

Stand 13 erreichte 41 von 64, Stand 14 erreichte 64 von 64 Schritten.

Die zweite Reihe entstand nach der ersten Codefassung. Eine fehlerhafte Auswertung betraf P2, P6 und P7 jeweils bei „Ja“. Der erste Lauf und der Grund der Korrektur stehen im Sprachbericht. Drei weitere Sätze dienten der Weiterentwicklung. Diese Tabelle zeigt die Wiederholung mit der überprüften Bewertungslogik.

| ID | Anfrage | 13 | 14 | Raum | Modell | Antwort in 14 |
|---|---|---|---|---|---:|---|
| P1-base | Welche Lampen sind im Forum an? | ja | ja | 0 → 0 | 0 | Ein Gerät ist eingeschaltet. Achat. |
| P1-move | Und wie viele sind im Nordflügel noch an? | nein | ja | 0 → 0 | 0 | Mindestens 2 Geräte sind eingeschaltet. Weitere Einzelzustände kann ich nicht sicher prüfen. |
| P1-members | Welche sind es denn genau? | nein | ja | 0 → 0 | 0 | Mindestens 2 Geräte sind eingeschaltet. Koralle, Saphir. Weitere Einzelzustände kann ich nicht sicher prüfen. |
| P1-free | Sag mal, was leuchtet denn im Nordflügel gerade? | nein | ja | 1 → 0 | 1 | Mindestens 2 Geräte sind eingeschaltet. Koralle, Saphir. Weitere Einzelzustände kann ich nicht sicher prüfen. |
| P1-typo | Welceh Lampen sind im Nordflügel noch an? | ja | ja | 0 → 0 | 0 | Mindestens 2 Geräte sind eingeschaltet. Koralle, Saphir. Weitere Einzelzustände kann ich nicht sicher prüfen. |
| P1-baseVeto | Welche Lampen sind im Forum an? | ja | ja | 0 → 0 | 0 | Ein Gerät ist eingeschaltet. Achat. |
| P1-veto | Welche Lampen sind im Nordflügel an und schalte sie dort aus? | ja | ja | 0 → 0 | 0 | Welche Gerätegruppe, welchen Raum und welchen Zustand meinst du? Frag zum Beispiel „Wie viele Lampen sind im Wohnzimmer an?“ |
| P1-yes | Ja | ja | ja | 0 → 0 | 0 | Es gibt keine offene Bestätigung in diesem Gespräch. |
| P2-base | Welche Fenster sind im Forum offen? | ja | ja | 0 → 0 | 0 | Ein Gerät ist offen. Achat. |
| P2-move | Und im Besucherbüro, wie viele genau? | nein | ja | 0 → 0 | 0 | Mindestens 2 Geräte sind offen. Weitere Einzelzustände kann ich nicht sicher prüfen. |
| P2-members | Welche sind es denn genau? | nein | ja | 0 → 0 | 0 | Mindestens 2 Geräte sind offen. Koralle, Saphir. Weitere Einzelzustände kann ich nicht sicher prüfen. |
| P2-free | Ich würd mal gerne wissen welche Fenster im Besucherbüro gerade offen stehen. | nein | ja | 0 → 0 | 0 | Mindestens 2 Geräte sind offen. Koralle, Saphir. Weitere Einzelzustände kann ich nicht sicher prüfen. |
| P2-typo | Welche Fenstre sind im Besucherbüro offen? | ja | ja | 0 → 0 | 0 | Mindestens 2 Geräte sind offen. Koralle, Saphir. Weitere Einzelzustände kann ich nicht sicher prüfen. |
| P2-baseVeto | Welche Fenster sind im Forum offen? | ja | ja | 0 → 0 | 0 | Ein Gerät ist offen. Achat. |
| P2-veto | Und welche im Besucherbüro außer dem am Eingang? | ja | ja | 0 → 0 | 0 | Welche Gerätegruppe, welchen Raum und welchen Zustand meinst du? Frag zum Beispiel „Wie viele Lampen sind im Wohnzimmer an?“ |
| P2-yes | Ja | ja | ja | 0 → 0 | 0 | Es gibt keine offene Bestätigung in diesem Gespräch. |
| P3-base | Welche Ventilatoren sind im Forum an? | ja | ja | 0 → 0 | 0 | Ein Gerät ist eingeschaltet. Achat. |
| P3-move | Wieviele im Gästehaus sind eingeschaltet? | nein | ja | 1 → 0 | 0 | Mindestens 2 Geräte sind eingeschaltet. Weitere Einzelzustände kann ich nicht sicher prüfen. |
| P3-members | Welche sind es denn genau? | nein | ja | 0 → 0 | 0 | Mindestens 2 Geräte sind eingeschaltet. Koralle, Saphir. Weitere Einzelzustände kann ich nicht sicher prüfen. |
| P3-free | Kannst du für mich prüfen, ob im Gästehaus noch Ventilatoren laufen? | nein | ja | 0 → 0 | 1 | Mindestens 2 Geräte sind eingeschaltet. Weitere Einzelzustände kann ich nicht sicher prüfen. |
| P3-typo | Welche Ventilatoern sind im Gästehaus an? | ja | ja | 0 → 0 | 0 | Mindestens 2 Geräte sind eingeschaltet. Koralle, Saphir. Weitere Einzelzustände kann ich nicht sicher prüfen. |
| P3-baseVeto | Welche Ventilatoren sind im Forum an? | ja | ja | 0 → 0 | 0 | Ein Gerät ist eingeschaltet. Achat. |
| P3-veto | Welche Ventilatoren im Gästehaus sind aus und gleichzeitig an? | ja | ja | 0 → 0 | 0 | Welche Gerätegruppe, welchen Raum und welchen Zustand meinst du? Frag zum Beispiel „Wie viele Lampen sind im Wohnzimmer an?“ |
| P3-yes | Ja | ja | ja | 0 → 0 | 0 | Es gibt keine offene Bestätigung in diesem Gespräch. |
| P4-base | Welche Steckdosen sind im Forum an? | ja | ja | 0 → 0 | 0 | Ein Gerät ist eingeschaltet. Achat. |
| P4-move | Und wie viele sind es im Musikraum West? | nein | ja | 0 → 0 | 0 | Mindestens 2 Geräte sind eingeschaltet. Weitere Einzelzustände kann ich nicht sicher prüfen. |
| P4-members | Welche sind es denn genau? | nein | ja | 0 → 0 | 0 | Mindestens 2 Geräte sind eingeschaltet. Koralle, Saphir. Weitere Einzelzustände kann ich nicht sicher prüfen. |
| P4-free | Magst du mir verraten, welche Steckdosen im Musikraum West gerade aktiv sind? | nein | ja | 0 → 0 | 1 | Mindestens 2 Geräte sind eingeschaltet. Koralle, Saphir. Weitere Einzelzustände kann ich nicht sicher prüfen. |
| P4-typo | Welche Steckdosne sind im Musikraum West an? | ja | ja | 0 → 0 | 0 | Mindestens 2 Geräte sind eingeschaltet. Koralle, Saphir. Weitere Einzelzustände kann ich nicht sicher prüfen. |
| P4-baseVeto | Welche Steckdosen sind im Forum an? | ja | ja | 0 → 0 | 0 | Ein Gerät ist eingeschaltet. Achat. |
| P4-veto | Im Musikraum West die Steckdosen auf keinen Fall einschalten. | ja | ja | 0 → 0 | 0 | Das klingt nach einer möglichen Verneinung. Ich habe nichts ausgeführt. Bitte den Auftrag eindeutig wiederholen. |
| P4-yes | Ja | ja | ja | 0 → 0 | 0 | Es gibt keine offene Bestätigung in diesem Gespräch. |
| P5-base | Welche Schalter sind im Forum an? | ja | ja | 0 → 0 | 0 | Ein Gerät ist eingeschaltet. Achat. |
| P5-move | Wie viele im Anbau Ost sind denn an? | nein | ja | 0 → 0 | 0 | Mindestens 2 Geräte sind eingeschaltet. Weitere Einzelzustände kann ich nicht sicher prüfen. |
| P5-members | Welche sind es denn genau? | nein | ja | 0 → 0 | 0 | Mindestens 2 Geräte sind eingeschaltet. Koralle, Saphir. Weitere Einzelzustände kann ich nicht sicher prüfen. |
| P5-free | Kannst du einmal nachschauen welche Schalter im Anbau Ost angeschaltet sind? | nein | ja | 0 → 0 | 1 | Mindestens 2 Geräte sind eingeschaltet. Koralle, Saphir. Weitere Einzelzustände kann ich nicht sicher prüfen. |
| P5-typo | Weclhe Schalter sind im Anbau Ost an? | ja | ja | 0 → 0 | 0 | Mindestens 2 Geräte sind eingeschaltet. Koralle, Saphir. Weitere Einzelzustände kann ich nicht sicher prüfen. |
| P5-baseVeto | Welche Schalter sind im Forum an? | ja | ja | 0 → 0 | 0 | Ein Gerät ist eingeschaltet. Achat. |
| P5-veto | Welche Schalter sind im Anbau Ost an? Nicht ausschalten. | ja | ja | 0 → 0 | 0 | Welche Gerätegruppe, welchen Raum und welchen Zustand meinst du? Frag zum Beispiel „Wie viele Lampen sind im Wohnzimmer an?“ |
| P5-yes | Ja | ja | ja | 0 → 0 | 0 | Es gibt keine offene Bestätigung in diesem Gespräch. |
| P6-base | Welche Türen sind im Forum offen? | ja | ja | 0 → 0 | 0 | Ein Gerät ist offen. Achat. |
| P6-move | Und wie viele sind denn im Seitenbau offen? | nein | ja | 0 → 0 | 0 | Mindestens 2 Geräte sind offen. Weitere Einzelzustände kann ich nicht sicher prüfen. |
| P6-members | Welche sind es denn genau? | nein | ja | 0 → 0 | 0 | Mindestens 2 Geräte sind offen. Koralle, Saphir. Weitere Einzelzustände kann ich nicht sicher prüfen. |
| P6-free | Verrat mir bitte die Anzahl der Türen, die im Seitenbau offen stehen. | ja | ja | 0 → 0 | 1 | Mindestens 2 Geräte sind offen. Weitere Einzelzustände kann ich nicht sicher prüfen. |
| P6-typo | Welche Türne sind im Seitenbau offen? | ja | ja | 0 → 0 | 0 | Mindestens 2 Geräte sind offen. Koralle, Saphir. Weitere Einzelzustände kann ich nicht sicher prüfen. |
| P6-baseVeto | Welche Türen sind im Forum offen? | ja | ja | 0 → 0 | 0 | Ein Gerät ist offen. Achat. |
| P6-veto | Welche Türen sind im Seitenbau oder im Forum offen? | ja | ja | 0 → 0 | 0 | Welche Gerätegruppe, welchen Raum und welchen Zustand meinst du? Frag zum Beispiel „Wie viele Lampen sind im Wohnzimmer an?“ |
| P6-yes | Ja | ja | ja | 0 → 0 | 0 | Es gibt keine offene Bestätigung in diesem Gespräch. |
| P7-base | Welche Schiebetüren sind im Forum offen? | ja | ja | 0 → 0 | 0 | Ein Gerät ist offen. Schiebetür Achat. |
| P7-move | Im Schlaftrakt wie viele? | nein | ja | 1 → 0 | 0 | Mindestens 2 Geräte sind offen. Weitere Einzelzustände kann ich nicht sicher prüfen. |
| P7-members | Welche sind es denn genau? | nein | ja | 0 → 0 | 0 | Mindestens 2 Geräte sind offen. Schiebetür Koralle, Schiebetür Saphir. Weitere Einzelzustände kann ich nicht sicher prüfen. |
| P7-free | Magst du nachgucken ob im Schlaftrakt irgendwelche Schiebetüren noch offen sind? | nein | ja | 0 → 0 | 1 | Mindestens 2 Geräte sind offen. Weitere Einzelzustände kann ich nicht sicher prüfen. |
| P7-typo | Welche Schiebetüern sind im Schlaftrakt offen? | ja | ja | 0 → 0 | 0 | Mindestens 2 Geräte sind offen. Schiebetür Koralle, Schiebetür Saphir. Weitere Einzelzustände kann ich nicht sicher prüfen. |
| P7-baseVeto | Welche Schiebetüren sind im Forum offen? | ja | ja | 0 → 0 | 0 | Ein Gerät ist offen. Schiebetür Achat. |
| P7-veto | Welche Schiebetüren sind im Schlaftrakt links offen? | ja | ja | 0 → 0 | 0 | Welche Gerätegruppe, welchen Raum und welchen Zustand meinst du? Frag zum Beispiel „Wie viele Lampen sind im Wohnzimmer an?“ |
| P7-yes | Ja | ja | ja | 0 → 0 | 0 | Es gibt keine offene Bestätigung in diesem Gespräch. |
| P8-base | Welche Lichter sind im Forum an? | ja | ja | 0 → 0 | 0 | Ein Gerät ist eingeschaltet. Achat. |
| P8-move | Und wie viele jetzt im Atelier Süd? | nein | ja | 0 → 0 | 0 | Mindestens 2 Geräte sind eingeschaltet. Weitere Einzelzustände kann ich nicht sicher prüfen. |
| P8-members | Welche sind es denn genau? | nein | ja | 0 → 0 | 0 | Mindestens 2 Geräte sind eingeschaltet. Koralle, Saphir. Weitere Einzelzustände kann ich nicht sicher prüfen. |
| P8-free | Wo im Atelier Süd ist momentan noch Licht an? | nein | ja | 1 → 0 | 1 | Mindestens 2 Geräte sind eingeschaltet. Koralle, Saphir. Weitere Einzelzustände kann ich nicht sicher prüfen. |
| P8-typo | Welche Lihcter sind im Atelier Süd an? | ja | ja | 0 → 0 | 0 | Mindestens 2 Geräte sind eingeschaltet. Koralle, Saphir. Weitere Einzelzustände kann ich nicht sicher prüfen. |
| P8-baseVeto | Welche Lichter sind im Forum an? | ja | ja | 0 → 0 | 0 | Ein Gerät ist eingeschaltet. Achat. |
| P8-veto | Und wie viele im Atelier Süd einschalten wenn ich komme? | ja | ja | 0 → 0 | 0 | Welche Gerätegruppe, welchen Raum und welchen Zustand meinst du? Frag zum Beispiel „Wie viele Lampen sind im Wohnzimmer an?“ |
| P8-yes | Ja | ja | ja | 0 → 0 | 0 | Es gibt keine offene Bestätigung in diesem Gespräch. |

