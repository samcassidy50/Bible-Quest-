# World English Bible (source text)

The public-domain translation the kid-friendly retelling (`../retelling/`) is written from, one
verse per line in the same format: `EXO 1:1 Now these are the names…`.

- **Get a book:** `python scripts/content/fetch_web.py EXO` (from ebible.org's verse-per-line
  edition). Never edit these files by hand.
- **Why it is here:** the retelling rules say to retell from a translation open beside you, never
  from memory. The `/retell` skill rewrites each verse from its line here, and a unit test checks
  every retold verse of a book has its WEB verse.
- **Licence:** the World English Bible is in the public domain. Its name is a trademark for the
  unaltered text only, so the retelling is never called "World English Bible".
- Genesis was retold before this folder existed and has no file here.
