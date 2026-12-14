# Verification

Run from repository root after checkout:

```sh
sha256sum -c gallery/SHA256SUMS
python research/p-vs-np/traveler_witness.py | diff -u research/p-vs-np/baseline.json -
```

- **001:** five archive files byte-compared with their recovered sources; generation-chain evidence remains partial.
- **002:** Python SHA-256 and an independent `sha256sum` pass verify the manifest checksums.
- **003:** generation order unknown; no upload timestamp substituted.
- **004:** new repository-relative README embeds checked locally. The original cover URL was read and matched its published SHA-256.
- **005:** the two GIFs decode as nine frames each.
- **006:** five files scoped to the public Emerald cover and founder-authorized artwork; private crystals, prompts and conversation contents excluded.
- **007:** unresolved categories listed in MISSING_ARTIFACTS.md.
- **008:** byte-identical aliases retained in the manifest; no visual deduplication.
- **009:** verify on a fresh checkout; local checkout reproduction does not prove remote availability.
- **010:** partial; available sources do not establish a complete gallery.

## December 14 additions

The first-batch counts above apply to its original scope. The extended manifest contains 15 originals, one marked sticker export and two earlier duplicate source aliases. December 14 output order is best-evidenced. The new Rainbow Dragon GIF has 48 frames and loops. All new files are covered by SHA256SUMS.
