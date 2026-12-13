# Cover engine: what every piece is, and its licence

Every asset the series covers draw with, where it came from, and the terms. Nothing here is paid
for, and everything may be used commercially (printed covers for sale, ebook covers for sale).

## Typefaces (embedded in the print PDFs, painted into the ebook pictures)

| File in the store / fixtures | Face | Source | Licence |
|---|---|---|---|
| `make/fonts/regular.ttf` | EB Garamond 12 Regular | Georg Duffner, georgduffner.at | SIL Open Font License 1.1, `test/fixtures/fonts/OFL.txt` |
| `make/fonts/italic.ttf` | EB Garamond 12 Italic | Georg Duffner | SIL OFL 1.1, `OFL.txt` |
| `make/fonts/caps.ttf` | EB Garamond SC 12 | Georg Duffner | SIL OFL 1.1, `OFL.txt` |
| `make/fonts/newsreader-extrabold.ttf` | Newsreader ExtraBold (800) | Production Type, github.com/productiontype/Newsreader (static TTF from `@expo-google-fonts/newsreader` 0.4.1, as shipped in the Canceled app) | SIL OFL 1.1, `test/fixtures/fonts/OFL-Newsreader.txt` |
| `make/fonts/newsreader-bold.ttf` | Newsreader Bold (700) | as above | SIL OFL 1.1, `OFL-Newsreader.txt` |
| `make/fonts/schibsted-extrabold.ttf` | Schibsted Grotesk ExtraBold | Schibsted, github.com/schibsted/schibsted-grotesk (as shipped in the Relay app) | SIL OFL 1.1, `test/fixtures/fonts/OFL-SchibstedGrotesk.txt` |
| `make/fonts/schibsted-bold.ttf` | Schibsted Grotesk Bold | as above | SIL OFL 1.1, `OFL-SchibstedGrotesk.txt` |

The OFL allows embedding the fonts in documents that are sold, which is what a printed cover is.
It forbids selling the font files on their own; the engine never does. The fonts keep their own
names (no Reserved Font Name is changed).

## Ornaments and pictures

None is taken from anywhere. Every ornament is drawn in code in `art.js`, an original drawing made
for Carrier Press on 2026-12-12: the diamond divider, fleuron, sunburst, keyhole, compass rose,
lancet arch, crescent, stars, Greek key, laurel, vine, quill, curtain swags and tassels, side
curtains and folds, temple front, art deco corners. Owned by Carrier Press LLC; Carrier Press may
use them in anything. No engraving or photograph is used by any classics design.

The children's star field is placed by a counter seeded from the book's title, so each book gets
its own sky and the same book always gets the same one.

## The author cover tool's picture library (`scenes.js`, added 2026-12-13)

Six scenes, each drawn in code as flat vector shapes, original drawings made for Carrier Press:
Mountains at dusk, Moon over the sea, Pines in the mist, City at night, Desert dunes, Starfield.
Owned by Carrier Press LLC. Authors who make a cover with the free tool may use the scene on that
cover, printed or as an ebook, for sale, with no credit owed. No photograph, stock image or
AI-made picture is in the library, and no picture is fetched from anywhere.

A picture an author uploads stays the author's: the tool draws it in their own browser and never
sends it anywhere. The author is responsible for having the right to use it.
