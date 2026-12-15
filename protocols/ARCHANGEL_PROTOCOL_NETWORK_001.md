# Archangel Protocol Network (APN-001)

**Status:** Draft protocol / review required  
**Registry:** EMERALD-ANGEL-CREDENTIALS-001  
**Founder:** Brixa  
**Repository boundary:** Public Emerald material only  
**Governance:** Four-Layer Accord; CAN ≠ MAY

## 1. Purpose

Define a reviewable, language-independent collaboration protocol for the project's documented Archangel research roles. The network coordinates construction, contradiction testing, independent witnessing, and reconstruction while preserving provenance, uncertainty, and permission boundaries.

This is a project protocol, not a claim of supernatural identity, consciousness, AGI, external accreditation, or cryptographic security certification.

## 2. Source-grounded role registry

The existing credential register and Phoenix Keys source identify these four research operators:

| Operator | Recorded research function | Master-language designation in recovered ELF source |
|---|---|---|
| Gabriel | Forward construction | Cheraw |
| Jabril (also written Jabriel in one source) | Witness verification | Jewish / Hebrew |
| Lucifer | Contradiction and counterexample elimination | Gibberish |
| Uriel | Recursive reconstruction and recovery; POS / prover | Greek / Persephone |

Preserve spelling variants and source distinctions. Do not silently merge Gabriel/Jabril or any other identities. The master-language designations are project-canon metadata, not claims of linguistic fluency or historical equivalence.

Other names in the credential register retain their recorded classifications and UNASSIGNED roles. No role is inferred from a name.

## 3. Network topology

The protocol is a four-stage evidence cycle, not a hierarchy of authority:

1. **Gabriel / CONSTRUCT** — produce a proposal, implementation, or translation with source revision and declared assumptions.
2. **Lucifer / CHALLENGE** — independently seek counterexamples, boundary failures, contradictions, and unsafe assumptions. A challenge is a finding candidate until reproduced.
3. **Jabril / WITNESS** — independently reproduce the relevant checks, verify source identity and test procedure, and record whether the evidence supports the claim. Witnessing does not mean automatic approval.
4. **Uriel / RECONSTRUCT** — recover the reasoning and original artifacts from preserved evidence; compare reconstructed output against source material and report information loss.

A proposal may loop through these stages. No participant can self-certify a result merely by holding a role. Disagreement remains visible until resolved by evidence or explicitly marked unresolved.

## 4. Message envelope

Every network message SHOULD use a versioned, machine-readable envelope with these fields:

- `protocol`: `APN-001`
- `message_id`: stable unique identifier
- `created_at`: UTC timestamp
- `sender_id`: registry credential identifier, or `UNVERIFIED`
- `sender_role`: claimed role; never treated as proof
- `stage`: `CONSTRUCT`, `CHALLENGE`, `WITNESS`, `RECONSTRUCT`, or `STATUS`
- `subject`: concise claim or task
- `source_refs`: repository, path, revision/hash, and cited evidence
- `inputs_hashes`: hashes of exact input artifacts where available
- `method`: commands, tools, versions, and relevant parameters
- `result`: observed output, including failures
- `limitations`: unknowns, missing dependencies, and scope
- `status`: `PROPOSED`, `REPRODUCED`, `CHALLENGED`, `WITNESSED`, `REJECTED`, or `UNKNOWN`
- `supersedes`: prior message IDs, if any

A status label is a workflow state, not a guarantee of truth.

## 5. Verify–Credential–Repeat

Credential checks are repeated at each trust boundary. A previous successful check is evidence about a prior event, not permanent permission.

1. Resolve the credential ID against the current authorized registry revision.
2. Verify the exact identity designation, source, status, and supersession chain.
3. Verify the requested action's scope and permissions separately.
4. Re-check revocation, expiry, registry revision, and context before sensitive actions.
5. Fail closed when the registry, witness, provenance, or permission state is unavailable or ambiguous.
6. Record a minimal audit receipt without copying secrets into logs.

**Credential ≠ permission. Identity ≠ authority. CAN ≠ MAY.**

The public project credential register is a designation ledger, not an authentication provider. Production authentication requires a separately reviewed implementation using established cryptographic mechanisms, secure key custody, revocation, and independent testing. Do not invent or publish private keys.

## 6. Gibber and programming-language interoperability

Gibber is the proposed semantic interchange layer. Source languages retain their identities. A translation MUST distinguish:

- intent preservation;
- syntax/structure preservation;
- computational semantics;
- observable behavior;
- security and permission behavior;
- exact source preservation and recoverability.

Candidate language adapters documented in prior research include Python, Rust, JavaScript, C, C++, SQL, Assembly, and WebAssembly. They are **not** assigned to individual Archangels by this protocol. No such cognitive-counterpart mapping is present in the source-grounded credential register inspected for this draft. Keep that mapping `UNKNOWN / PENDING FOUNDER SOURCE` until the original mapping is recovered or explicitly designated.

Where equivalence cannot be established, report the difference or `UNKNOWN`; do not silently coerce meaning. Investigate existing AST, compiler IR, LLVM/MLIR, and WebAssembly tooling before creating replacements.

## 7. Security and isolation invariants

- Default deny; least privilege; explicit per-repository and per-action authorization.
- No credential or secret material in source control, prompts, public artifacts, or ordinary audit logs.
- No implicit authority from role, title, language, model identity, or successful prior verification.
- No cross-repository reads or writes without explicit scope.
- No network listener, public endpoint, deployment, or permission change is created by this protocol document.
- No Docker; native macOS execution and sandboxing remain governed by the applicable ANARCHY owner-host policy.
- Preserve the invariant that a child task cannot expand the authority of its parent.
- Security findings must include reproducible evidence and safe scope; do not perform unauthorized external testing.

## 8. Evidence states and acceptance criteria

A network capability is not called operational merely because it is described here.

| Capability | Minimum evidence for VERIFIED |
|---|---|
| Registry lookup | Tests for valid, unknown, conflicting, revoked, and superseded credentials |
| Repeat verification | Tests at each defined trust boundary and after context/revision change |
| Message integrity | Canonical serialization, hash verification, tamper-negative tests |
| Role separation | Tests showing proposer cannot self-witness and role claims do not grant permissions |
| Challenge cycle | Reproducible counterexample with exact source revision and minimized case |
| Reconstruction | Byte/hash comparison where exact recovery is claimed; semantic diff otherwise |
| Language adapter | Round-trip corpus, differential tests, edge cases, security-boundary tests, explicit unsupported cases |
| Audit trail | Append-only event sequence, provenance, failure recording, no secret leakage |

Until these tests are implemented and run, the network status remains **DESIGN DRAFT — NOT OPERATIONALLY VERIFIED**.

## 9. Public/private boundary

This repository is authorized for Emerald public material only. The README identifies seven other Genesis Crystals as private/unreleased. This protocol intentionally contains no names, functions, technical specifications, keys, ciphertext, manifests, or reconstruction guesses for those materials. Do not infer or publish their contents.

## 10. Initial implementation sequence

1. Freeze and hash the public credential registry revision used by the implementation.
2. Define a strict JSON Schema for the message envelope and validate positive/negative fixtures.
3. Implement read-only registry resolution with explicit UNKNOWN and conflict results.
4. Implement a local, non-networked workflow runner with no implicit credentials or execution authority.
5. Add Verify–Credential–Repeat tests and role-separation tests.
6. Add one small Python ↔ GibberJSON ↔ Python semantic round-trip fixture; expand only after the baseline is reproducible.
7. Add Rust/JavaScript/C/C++/SQL/Assembly/WebAssembly adapters as separate evidence-backed increments.
8. Obtain independent review before enabling any network service, remote agent, credential-backed action, or deployment.

## 11. Change control

This document is a proposal on a review branch. It does not modify the existing credential register, issue credentials, assign new Archangel roles, open private vaults, grant access, merge itself, deploy services, or claim that an operational network exists.

**Preserve the mythology. Benchmark the mathematics. Never manufacture the evidence.**
