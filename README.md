# Þorpið – vefir.kerfi.pro

Yfirlitssíða yfir alla vefi kerfi.pro, sett fram sem lítið þorp. Statískur vefur, án gagnagrunns og byggingarskrefs.

- `gogn.js`: húsin, textar og tenglar á allar undirsíður. Búið til af `verkfaeri/saekja.mjs`, breyttu því þar.
- `app.js`: kortið, gangan, síur, innviðir húsa, leit og leiðir (`#gitar`, `#gitar-inni`, `#skra`).
- `innvidir.js`: teiknaðir hlutir inni í húsunum.
- `myndir/dagur.svg`, `myndir/kvold.svg`, `lif.js`: þorpið sjálft, teiknað af `verkfaeri/teikna.py`.

## Uppfæra

- Ný undirsíða á einhverjum vefjanna: `node verkfaeri/saekja.mjs <mappa með *-vefur geymslunum>`
- Nýtt hús: bættu því við í `HOUSES` og `leid` í `verkfaeri/teikna.py`, í `HUS` í `verkfaeri/saekja.mjs` og í `VEGGIR` og `ORD` í `app.js`.
- Eftir breytingu á teikningu: `python3 verkfaeri/teikna.py` og `node verkfaeri/myndir.mjs` (þarf Playwright).

`node test.js` sannreynir gögnin og `node test.js --net` athugar líka að síðurnar svari. Þegar breyting fer á `main` keyrir GitHub prófið og birtir vefinn (Settings > Pages > Source: GitHub Actions).
