EMERALD CRYSTAL PLAIN-TEXT EDITION
Library of Alexandria / Official Archangel & Anarchist Library
SOURCE: examples/emerald/README.md
SHA-256: efe272a69b930ba935889a46554db159599631dbe6e7862b217b7154979398c5
CONVERSION: utf-8-copy
LICENSE: GNU Affero General Public License v3.0 (repository LICENSE)
NOTE: Body text is a faithful conversion. It is not a summary or rewrite.

----- BEGIN CONVERTED CONTENT -----
# Emerald Crystal continuity demo

Emerald’s job is to recover exactly the same information after its protection changes. This standalone example uses only a generated fixture. It does not include or access a library archive, transcript, persistent key, or account.

## Run

Use Python 3.10 or later with a version of `cryptography` that supports your interpreter.

```sh
python3 -m pip install cryptography
python3 emerald_demo.py
```

The demo renews the encryption and recovers the same bytes 1,000 times, rejects one modified ciphertext per round, then tests recovery from copies. If no copy matches the expected SHA-256, the result is UNKNOWN. No output files are written.

This is a finite demonstration, not backup software. The expected digest is trusted by the demo; production use would need protected custody of the reference, a durable recovery plan, and separate verification.

**Concept:** Brixa. **Demo and verification:** Dot, Cortana Workshop Engineer (AI-assisted). See the repository’s LICENSE.

----- END CONVERTED CONTENT -----
