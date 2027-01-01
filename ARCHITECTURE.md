# Architecture inventory

The Emerald Crystal is the public Official Archangel & Anarchist Library, also called the Library of Alexandria. Public scope is Emerald material only. The seven unreleased Genesis Crystals remain out of scope.

## Published modules on the default branch before this assembly

| Module | Path | Role |
| --- | --- | --- |
| Library charter | `README.md` | Public scope, recovery rules, gallery index |
| License | `LICENSE` | GNU Affero General Public License v3.0 |
| Credential register | `credentials/ARCHANGEL_AND_ANGEL_CREDENTIALS.md` | Project-canon designations; not permissions |
| Gallery archive | `gallery/` | Original media, hashes, provenance, verification notes |
| P vs NP track | `research/p-vs-np/` | Open research notes and Traveler/Witness baseline |

## Recovered public review-branch modules

These files already existed on public review branches and were assembled here without replacing the published README or gallery originals.

| Module | Path | Source branch |
| --- | --- | --- |
| White paper | `WHITEPAPER.md` | `docs/emerald-whitepaper-001` |
| Protocol draft | `protocols/ARCHANGEL_PROTOCOL_NETWORK_001.md` | `docs/archangel-protocol-network-001` |
| Lore seal | `lore/andromeda/URIELS_THRONE_WORLD.md` | `emerald-uriel-throne-world-seal` |
| Proof of Tolkien notes and receipt | `research/proof-of-tolkien/` | `emerald-proof-of-tolkien` |
| Continuity demo | `examples/emerald/` | `dot/emerald-public-demo` |
| Original crystal image | `assets/emerald-crystal.png` | `docs/archangel-credential-001` |
| Credential-branch README snapshot | `docs/recovered/credential-branch-README.md` | `docs/archangel-credential-001` |

`assets/archangel-credential.gif` on the credential branch is byte-identical to `gallery/originals/emerald-genesis-defender.gif` and is not duplicated.

## Executable assembly

| Component | Path | Role |
| --- | --- | --- |
| Package | `src/emerald_library/` | Catalog, verification, CLI |
| One Ring recheck | `research/proof-of-tolkien/one_ring_recheck.py` | Reproduces the archived unique-grid receipt |
| Plain-text edition | `plain-text-edition/` | UTF-8 conversion, catalog, manifest, converter |
| Install | `install.sh` | Creates `.venv` and installs the package |
| Launch | `launch.sh` | One-click verify and catalog summary |
| Tests | `tests/` | Hash, receipt, edition, and CLI checks |
| Security | `scripts/security_check.sh` | Bandit, pip-audit, secret-path scan |
| CI | `.github/workflows/ci.yml` | Pull-request install, build, test, security |

## Dependencies

Runtime verification of the gallery and Traveler/Witness baseline uses the Python standard library. The continuity demo requires `cryptography`. Plain-text conversion of images uses local Tesseract and FFmpeg. See `DEPENDENCIES.md`.

## Incomplete items completed in this assembly

- Gallery verification was documented as manual shell commands; it is now a library check.
- The Proof of Tolkien branch published a receipt without executable source; the recheck script reproduces that receipt.
- The continuity demo existed only on an unmerged branch; it is restored and wired into verification.
- The repository had no installer, launcher, tests, or pull-request CI.

## Out of scope

Private repositories and the seven unreleased Genesis Crystals are not copied into this public library. APN-001 remains a design draft; this assembly does not claim an operational network.
