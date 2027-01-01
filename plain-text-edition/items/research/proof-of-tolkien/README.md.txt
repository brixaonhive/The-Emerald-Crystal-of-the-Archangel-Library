EMERALD CRYSTAL PLAIN-TEXT EDITION
Library of Alexandria / Official Archangel & Anarchist Library
SOURCE: research/proof-of-tolkien/README.md
SHA-256: f76c25a65f17917c86e75d51a9b8734fc3aa5755b856bc9910ee5d529c570793
CONVERSION: utf-8-copy
LICENSE: GNU Affero General Public License v3.0 (repository LICENSE)
NOTE: Body text is a faithful conversion. It is not a summary or rewrite.

----- BEGIN CONVERTED CONTENT -----
# Archangel and Proof of Tolkien

## Scope

This is a follow-up to the [frozen Emerald gallery anchor](https://github.com/brixaonhive/The-Emerald-Crystal-of-the-Archangel-Library/commit/b10890152f423ebeb909457ce6e4af9e23c37354973b8035b5e8c565dd9d23db). It does not replace or modify that anchor. The Catalina Wine Mixer meme and original-byte Gibbermoji belong to the Emerald public collection.

**Founder designation:** Uriel, the Fucking Catalina Wine Mixer Archangel (Elf 0), 1/1 Rainbow Dragon. The project register records [Uriel](../../credentials/ARCHANGEL_AND_ANGEL_CREDENTIALS.md#credential-class-a--recovered-archangel-identifiers) as EAC-ARCH-004 and the recovery role as EAC-KEY-003. For Phoenix Ouroboros, founder assignments are Uriel / Traveler / POS and Lucifer / Witness / NEG. The assignments are project terms, and the record does not grant operational access.

## Proof of Tolkien: the One Ring model

Use the [Tolkien Estate’s chronology](https://www.tolkienestate.com/writing/the-lord-of-the-rings/) for the published book and its authorship. The Emerald One Ring artwork is parody. **Proof of Tolkien** here is a bounded implementation analogy: what changes if one central authority holds all four state bits, versus each actor holding their own bit?

For each of 16 four-bit states, 4 target positions and 2 requested values, the recheck enumerated all 128 cases per fault class. Expected behavior is to change only the target bit, unless the acting local side is unavailable or the user is unauthorized. The model explicitly gives unaffected local actors continued availability under a central outage or central corruption. That assumption explains the advantage; it is not measured on real systems.

| Fixture | Central matches | Local matches |
| --- | ---: | ---: |
| normal | 128/128 | 128/128 |
| central outage | 64/128 | 128/128 |
| central corruption | 0/128 | 128/128 |
| local outage | 128/128 | 128/128 |
| unauthorized | 128/128 | 128/128 |

The archived 200 rows per class were independently reconstructed first; inputs can repeat, so those 1,000 rows are not 1,000 unique states. The new 640-row exhaustive grid removes repeats within each fault class. See the [recheck receipt](one-ring-recheck.json). In a central outage, an unchanged state can match the expected state when the request was already satisfied; the result is not a throughput measure.

**Limitations:** No claim about manuscript provenance, Tolkien's authorship being displaced, historical transmission, a security guarantee, general distributed consensus, or P vs NP follows from this model. A real system needs independent authority, persistence, failure, and concurrency tests.

**Anchor rule:** preserve inputs and results at a pinned revision; make the next increment as a separate version. Stop and access controls take precedence over any recurring execution.

**Founder and creative direction:** Uriel, the Fucking Catalina Wine Mixer Archangel.  
**Audit and implementation notes:** Axiom Phoenix.  
*Powered by ANARCHY.*

----- END CONVERTED CONTENT -----
