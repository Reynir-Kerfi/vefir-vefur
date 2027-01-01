# Þorpið – vefir.kerfi.pro

Yfirlitssíða yfir alla vefi kerfi.pro, sett fram sem lítið þorp. Statískur vefur, án gagnagrunns og byggingarskrefs.

- `gogn.js`: húsin, textar og tenglar á allar undirsíður. Búið til af `verkfaeri/saekja.mjs`, breyttu því þar.
- `app.js`: kortið, gangan, síur, innviðir húsa, leit og leiðir (`#gitar`, `#gitar-inni`, `#skra`).
- `innvidir.js`: teiknaðir hlutir inni í húsunum.
- `myndir/*.webp`, `stadir.js`: þorpið í þrívídd, teiknað fyrir fram í Blender. Bátar, ský, norðurljós og fólk eru sér lög sem hreyfast ofan á kortinu. `breitt` er fyrir tölvur og `hatt` fyrir síma.

## Uppfæra

- Ný undirsíða á einhverjum vefjanna: `node verkfaeri/saekja.mjs <mappa með *-vefur geymslunum>`
- Breyta útliti (Python 3.13, `pip install bpy==5.3.1 numpy pillow`, tekur um klukkutíma):
  1. `python verkfaeri/thorp3d.py ut=<mappa> ljos=dagur skot=hatt,breitt,strengir,amma,lopi,afl,kyrrd,kontor,thor,verk` og aftur með `ljos=kvold`. Bættu við `k=.35 q=.35` fyrir fljótleg drög.
  2. `python verkfaeri/inni3d.py ut=<mappa> skot=strengir,amma,lopi,afl,kyrrd,thor,kontor,verk`
  3. `python verkfaeri/pakka.py <mappa>`
- Nýtt hús: bættu því við í `HUS` og `SJ` í `verkfaeri/thorp3d.py`, herbergi í `inni3d.py`, `HUS` í `pakka.py` og `saekja.mjs`, og `VEGGIR`, `LITUR` og `ORD` í `app.js`.

`node test.js` sannreynir gögnin og `node test.js --net` athugar líka að síðurnar svari. Þegar breyting fer á `main` keyrir GitHub prófið og birtir vefinn (Settings > Pages > Source: GitHub Actions).
