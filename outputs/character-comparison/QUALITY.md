# Vergleich: 2D-Pixelgrafik und Pixel-Rendering eines 3D-Modells

Zwei bewusst neu konstruierte Vergleichsentwuerfe nach der Vorderansicht in `source-reference.png`. Keine pixelgenauen Kopien der KI-Vorlage. Die zuvor generierten inkonsistenten Seitenbilder sind keine Designautoritaet.

## Verbindlicher Aufbau

Kurzes braunes Haar, markante Augen, kleine vorstehende Nase, gruene hueftlange Jacke, cremefarbene Hose, braune Stiefel. Genau eine Tasche an der anatomisch linken Huefte; der Gurt laeuft ueber die rechte Schulter. Rueckseite, seitliche Tiefe und verdeckte Taschenteile sind Rekonstruktionen.

- 2D: vier separat aufgebaute SVG-Ansichten und native 80x112-PNGs; identische Hoehenmarken (Scheitel 9, Kinn 32, Jackensaum 69, Sohlen 105). Die symmetrische Seitenkontur nutzt gemeinsame Koordinaten; Tasche und Gurt sind seitenabhaengig gezeichnet. Es wurde kein fertiges Bild gespiegelt.
- 3D: alle vier orthografischen Kameras sehen dasselbe unveraenderte Modell; +Z oben, +Y vorne, +X anatomisch rechts. Tasche und Gurt sind weltfest modelliert. Dieselbe Kamerahoehe und orthografische Skalierung fuer alle Ansichten.
- Anatomisch linke Seite: Figur blickt im Bild nach links. Anatomisch rechte Seite: Figur blickt nach rechts. Beschriftungen visuell geprueft.
- Native Renderaufloesung 80x112, Vergroesserung ausschliesslich mit Nearest Neighbor. Flache Palette, kein Antialiasing.

## Durchgefuehrte Pruefungen

- Sichtpruefung aller acht Ansichten und Vergleich mit der Ausgangsreferenz: durchgefuehrt.
- 3D-Meshpruefung: 0 Fehler bei 56 Meshes, 896 Dreiecke. Geschlossene Einzelformen, Normalen nach aussen neu berechnet, Transformationen angewendet.
- Warnung je Mesh: keine UV-Karte; fuer die verwendeten einfarbigen Materialien beabsichtigt. Getrennte sich beruehrende/ueberlappende Formen; kein verschweisstes Animationsmesh. Rigging und Animation nicht getestet.
- GLB exportiert und in Blender erneut importiert: PASS; identische Dreieckszahl und Materialbestand, keine gemeldeten Abweichungen. Siehe `glb-verification.json`.
- Das Benutzerprojekt in einer eventuell offenen Blender-Sitzung wurde nicht bearbeitet; separater Hintergrundprozess mit Blender 5.3.0.

## Visuelle Bewertung des 3D-Entwurfs gegen die Vorlage

Silhouette/Proportionen 18/25, Identitaetsmerkmale 20/25, Form/Details 13/20, Materialien/Farben 14/15, Konsistenz der Ansichten 15/15: **80/100**. Die Bewertung ist eine dokumentierte visuelle Einschaetzung, keine automatische Messung. Geometrische Konsistenz ist erreicht; die angestrebte 90-Punkte-Fidelitaet einer final ausgearbeiteten Charakterrekonstruktion ist noch nicht erreicht. Insbesondere Kopfform, Jackenschnitt und Taschengroesse sind vereinfacht.

## Dateien

- `comparison.png`: beide Entwuerfe nebeneinander.
- `2d-sheet.png` und `2d/`: Pixel-Sheet, SVG-Quellen und Einzelansichten.
- `3d-sheet.png` und `3d/`: Pixel-Renderings und Einzelansichten.
- `courier.blend` und `courier.glb`: bearbeitbares Modell und Export.
- `design.json`, `build_2d.py`, `build_3d.py`, `pack.py`: Aufbau und reproduzierbare Quellen.

Die bestehenden Studio-Beispiele wurden in diesem Vergleichsschritt nicht ersetzt.
