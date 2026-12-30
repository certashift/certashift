# Upstream credit and reuse policy

CertaShift is independent, not a GitHub fork or official continuation of [Bijux Atlas](https://github.com/bijux/bijux-atlas).

Atlas was reviewed as a source of reusable release integrity and reproducibility practices. Reviewed upstream reference (snapshot, not a dependency):
- Repository: https://github.com/bijux/bijux-atlas
- Commit: [d8e5372f0961c3ba9a23cbf3b2ddd85064fc13b8](https://github.com/bijux/bijux-atlas/commit/d8e5372f0961c3ba9a23cbf3b2ddd85064fc13b8)
- License: [Apache-2.0](https://github.com/bijux/bijux-atlas/blob/d8e5372f0961c3ba9a23cbf3b2ddd85064fc13b8/LICENSE)
- [NOTICE](https://github.com/bijux/bijux-atlas/blob/d8e5372f0961c3ba9a23cbf3b2ddd85064fc13b8/NOTICE): Copyright 2026 Bijan Mousavi.

No upstream implementation files are incorporated. Do not import genomic data models, reference files, tooling or legacy CI without separate need.

Before copying/adapting code, open an issue and record original project, exact commit/path, author and license notices, modified files, changes, third-party dependency licenses and review outcome. Keep relevant copyright and attribution notices, Apache-2.0 license text, and mark modified files. Do not remove upstream notices. Audit separately for third-party assets and patent/trademark constraints. No affiliation or endorsement implied.

## Bounded reuse audit (issue #5, 2026-12-30)

**Decision:** adopt relevant design principles with independent CertaShift implementations; no direct source, tests, schemas, data, or dependencies are approved for import by this audit. Existing attribution remains intact. Future direct reuse requires its own reviewed issue. This is a static inspection of selected files, not a security audit, a build of Atlas, or a claim that Atlas implements CertaShift semantics.

### Inventory at the recorded commit

The following identifiers are Git blob SHA-1 values (not artifact SHA-256 digests). Every file was fetched at the pinned revision, and its Git blob hash was recomputed from the returned UTF-8 bytes and matched against the complete, non-truncated recursive tree: 18/18 matches.

| Purpose | Pinned upstream path | Git blob SHA-1 |
| --- | --- | --- |
| Canonical JSON and SHA-256 | [crates/bijux-atlas-core/src/canonical.rs](https://github.com/bijux/bijux-atlas/blob/d8e5372f0961c3ba9a23cbf3b2ddd85064fc13b8/crates/bijux-atlas-core/src/canonical.rs) | `c05fd7f6e334885739d42b2afa0ba8b040d2b7fb` |
| Canonical/hash tests | [crates/bijux-atlas-core/tests/core_contracts/canonical.rs](https://github.com/bijux/bijux-atlas/blob/d8e5372f0961c3ba9a23cbf3b2ddd85064fc13b8/crates/bijux-atlas-core/tests/core_contracts/canonical.rs) | `8817ad6e17f6c8cb1589e945027e06714a50f081` |
| Digest verification | [crates/bijux-atlas-store/src/integrity/sha256_verification.rs](https://github.com/bijux/bijux-atlas/blob/d8e5372f0961c3ba9a23cbf3b2ddd85064fc13b8/crates/bijux-atlas-store/src/integrity/sha256_verification.rs) | `69b6c6b977f4387c5d35c6caccc0b2524d1dff4c` |
| Manifest lock | [crates/bijux-atlas-store/src/integrity/manifest_lock.rs](https://github.com/bijux/bijux-atlas/blob/d8e5372f0961c3ba9a23cbf3b2ddd85064fc13b8/crates/bijux-atlas-store/src/integrity/manifest_lock.rs) | `b031d96be66b89ba2717000dd304b4a02693e5b1` |
| Dataset manifest | [crates/bijux-atlas-model/src/dataset/manifest.rs](https://github.com/bijux/bijux-atlas/blob/d8e5372f0961c3ba9a23cbf3b2ddd85064fc13b8/crates/bijux-atlas-model/src/dataset/manifest.rs) | `8f0e44a314aae467000ddd0fcba03536f31179d3` |
| Release manifest schema | [configs/schemas/contracts/release/release-manifest.schema.json](https://github.com/bijux/bijux-atlas/blob/d8e5372f0961c3ba9a23cbf3b2ddd85064fc13b8/configs/schemas/contracts/release/release-manifest.schema.json) | `adb9a348d0c2988bf58eacdd4b6b7b3e016ad5ba` |
| Store interface | [crates/bijux-atlas-store/src/store/artifact_store.rs](https://github.com/bijux/bijux-atlas/blob/d8e5372f0961c3ba9a23cbf3b2ddd85064fc13b8/crates/bijux-atlas-store/src/store/artifact_store.rs) | `32fbbb3e8d3841335f8c85378f730e859b54ff0f` |
| Local backend | [crates/bijux-atlas-store/src/backends/local.rs](https://github.com/bijux/bijux-atlas/blob/d8e5372f0961c3ba9a23cbf3b2ddd85064fc13b8/crates/bijux-atlas-store/src/backends/local.rs) | `c96246af55e22999db0bbc45a0b28e6181dcb201` |
| Store contract tests | [crates/bijux-atlas-store/tests/store_backend_contracts/store_contract.rs](https://github.com/bijux/bijux-atlas/blob/d8e5372f0961c3ba9a23cbf3b2ddd85064fc13b8/crates/bijux-atlas-store/tests/store_backend_contracts/store_contract.rs) | `7a05bed7ee7ce6440bc38db3a6964d6e578aae9e` |
| Workspace dependencies | [Cargo.toml](https://github.com/bijux/bijux-atlas/blob/d8e5372f0961c3ba9a23cbf3b2ddd85064fc13b8/Cargo.toml) | `291b3c038825fc4662fd917546de89fb613f3514` |
| Core dependencies | [crates/bijux-atlas-core/Cargo.toml](https://github.com/bijux/bijux-atlas/blob/d8e5372f0961c3ba9a23cbf3b2ddd85064fc13b8/crates/bijux-atlas-core/Cargo.toml) | `64798624237c8c058ee5552ad416d06df62588cc` |
| Model dependencies | [crates/bijux-atlas-model/Cargo.toml](https://github.com/bijux/bijux-atlas/blob/d8e5372f0961c3ba9a23cbf3b2ddd85064fc13b8/crates/bijux-atlas-model/Cargo.toml) | `1de3d37507e25e54097b648ddd25005b32057f35` |
| Store dependencies | [crates/bijux-atlas-store/Cargo.toml](https://github.com/bijux/bijux-atlas/blob/d8e5372f0961c3ba9a23cbf3b2ddd85064fc13b8/crates/bijux-atlas-store/Cargo.toml) | `20fcce9d3d1226f5aaf954e63fd73d53da96549d` |
| Root license | [LICENSE](https://github.com/bijux/bijux-atlas/blob/d8e5372f0961c3ba9a23cbf3b2ddd85064fc13b8/LICENSE) | `9c70b9c3b5404c41d45f1c9c134929f5fb55b4bc` |
| Core license | [crates/bijux-atlas-core/LICENSE](https://github.com/bijux/bijux-atlas/blob/d8e5372f0961c3ba9a23cbf3b2ddd85064fc13b8/crates/bijux-atlas-core/LICENSE) | `9c70b9c3b5404c41d45f1c9c134929f5fb55b4bc` |
| Model license | [crates/bijux-atlas-model/LICENSE](https://github.com/bijux/bijux-atlas/blob/d8e5372f0961c3ba9a23cbf3b2ddd85064fc13b8/crates/bijux-atlas-model/LICENSE) | `9c70b9c3b5404c41d45f1c9c134929f5fb55b4bc` |
| Store license | [crates/bijux-atlas-store/LICENSE](https://github.com/bijux/bijux-atlas/blob/d8e5372f0961c3ba9a23cbf3b2ddd85064fc13b8/crates/bijux-atlas-store/LICENSE) | `9c70b9c3b5404c41d45f1c9c134929f5fb55b4bc` |
| Attribution | [NOTICE](https://github.com/bijux/bijux-atlas/blob/d8e5372f0961c3ba9a23cbf3b2ddd85064fc13b8/NOTICE) | `7aaba3194c9f904eac44156c5c561e55ce94d967` |

### Component decisions and design constraints

| Component | Observed upstream approach | CertaShift decision and follow-up |
| --- | --- | --- |
| Canonical JSON | Core recursively normalizes objects, sorts keys, keeps array order and normalizes numeric zero; tests compare key order and repeatability. Uses serde_json and optional base64 for cursor encoding. | **Independent implementation or reviewed standard library.** Define a versioned, exact serialization profile before hashing; reject ambiguous duplicate keys at parse time and disallow floats or represent decimals explicitly. Specify Unicode/key order, array order and number limits. Do not describe the upstream routine as RFC 8785 compliant without evidence. Cursor encoding is out of scope. |
| SHA-256 | Core wraps sha2, returns 32 bytes and lower-case hex; tests include the standard abc vector. Store verifies actual versus expected digests. | **Independent wrapper around a reviewed cryptographic library, not a new hash algorithm.** Pin and audit dependencies in the implementation PR; validate digest format and use known vectors, altered bytes and mismatches. Hash exact bytes with separately versioned artifact/contract identities. A matching digest alone is not authentication or proof. |
| Manifest validation | ManifestLock binds manifest and SQLite bytes separately; dataset model has version/identity and strict validation, but includes domain fields and defaults. Release schema uses a version and artifact/build metadata; individual SHA strings there are only constrained to nonempty. | **New domain-specific schema (#10).** Bind baseline/candidate/IR/contract/input/tool versions and individual evidence obligations; no default evidence or unknown version; reject missing, stale, tampered, mismatched or unsupported evidence. Validate digest shape and content plus expected trusted identity. No genomics fields, defaults, or claim of proof from a manifest. |
| Immutable artifact storage | Store interface operates on DatasetId and SQLite. Local backend verifies hashes, locks publishing, rejects overwrites, syncs temporary files and renames multiple artifacts. Tests cover overwrite and checksum failures. | **Defer implementation.** Borrow the principle, not the API or code. Start local, content-addressed, verify on read, publish only complete validated evidence, fail closed on conflicts; test crash/interruption, concurrent writes, symlink/path containment and recovery. Multiple file renames are not one atomic transaction; do not assume crash consistency from the method name. No remote backends or services. |
| Packaging | Release schema records build and artifact metadata. | **Keep CertaShift's existing release pipeline;** consider digest-bound artifacts and toolchain identity in #19, after independent validation. No Atlas workflows, images, packaging scripts or release assets imported. |

### License and dependency boundary

The pinned root LICENSE and per-crate LICENSE files are byte-identical Apache-2.0 texts with the 2026 Bijan Mousavi copyright appendix; the root NOTICE carries the same attribution. Reviewed Rust candidate sources and test files have SPDX Apache-2.0 headers; workspace and candidate crate manifests declare Apache-2.0. The JSON release schema has no inline SPDX header and is not approved for reuse. The root CertaShift NOTICE already acknowledges Atlas; it is unchanged.

Core declares sha2 0.11.0, serde 1, optionally serde_json 1 and base64 0.23; the model depends on core, serde and serde_json; the store adds the model, serde/serde_json and optional reqwest 0.12 (S3 feature). These are manifest declarations, not a verified transitive dependency/license inventory. No dependency is introduced or approved here; before any later reuse, review exact locked versions and third-party licenses, preserve relevant upstream LICENSE/NOTICE/SPDX/author notices and mark modifications. No claim of separate contributor approval.

### Reproduction and acceptance

Using an authorized local clone of Atlas at the pinned revision, compare each row's path and blob ID with git ls-tree and recompute with git hash-object over the exact raw file bytes (do not use a working-tree file with potentially transformed line endings). For example:

    git ls-tree d8e5372f0961c3ba9a23cbf3b2ddd85064fc13b8 -- crates/bijux-atlas-core/src/canonical.rs
    git show d8e5372f0961c3ba9a23cbf3b2ddd85064fc13b8:crates/bijux-atlas-core/src/canonical.rs | git hash-object --stdin

Both must report c05fd7f6e334885739d42b2afa0ba8b040d2b7fb. Repeat for all rows. The recorded 18/18 verification used the pinned Git tree and raw file bytes without installing or executing Atlas; existing CertaShift CI remains the merge gate. No runtime results or upstream tests are claimed. Implementation-specific positive/negative tests belong to the later tickets above.

| Component | Upstream path/revision | Status |
| --- | --- | --- |
| None | Not applicable | No code reuse; concepts only |
