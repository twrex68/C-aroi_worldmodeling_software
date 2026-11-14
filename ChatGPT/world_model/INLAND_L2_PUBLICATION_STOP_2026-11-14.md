# Inland L2 publication stop, 14 November 2026

Serves S1 on the shortest path to the50 m Lishan/Palantine test plate. Author:
"Continue", following the exact one-attempt/one-layout ib14 proposal. One attempt
and one layout were credited, with no extra processing time/storage. The421-test
pass carries under all10948 unchanged input identities and the complete file set.
No production source or test changed, and no fresh suite or Linux run is claimed.

## Actual outcome and diagnosed planning error

Attempt20 stopped during checkpoint publication after376.916020
owned seconds. The owner reports **DISK_LIMIT**, "Output/free-disk budget exceeded",
and2,373,684,882 logical output bytes. Its reported peak memory was
5,087,481,856 bytes, within16GiB.
The420-second time cap did not cause this stop. The progress log reaches
blob_flushed at371.485438 seconds and blob_published at372.360427 seconds.
No commit record or production REPORT.json was published. No completed checkpoint,
verified terrain, morphology result or scientific acceptance is claimed.

The1.25GB per-job logical-path cap was a Codex planning error. Existing
checkpoint_v2.commit_file intentionally links the staging file under its content
hash, verifies the published blob, writes/reads the commit and only then removes
the staging alias. During that interval the owner counts both names. The earlier
2.5GB per-job cap allowed this; the new1.25GB cap did not. The reusable checkpoint
protocol and owner behaved as documented. No guard was weakened.

Read-only diagnosis proves both names share the same NTFS volume/file identity
and link count2. They contain **1,186,423,906 unique bytes**, while the two logical
names total2,372,847,812 bytes. SHA-256 matches the blob filename; full ZIP CRC
readback and all22 primitive4179x2839 field headers pass, totaling1,186,418,100 raw
array bytes. Free disk is463,815,327,744 bytes, above the64GiB floor.
This was not physical disk exhaustion. No file was deleted, moved or promoted.

The first diagnostic failed because this NumPy build has no private
_read_array_header. That receipt and source remain. The versioned correction uses
the public version1/version2 header readers and passes. It never allocates the
full arrays, runs a constructor, publishes recovery or calls the failed terrain
again. Hashes/CRCs/headers do not establish finite values, drainage, controls,
physical bounds, descriptors or morphology. Both aliases remain uncommitted and
the existing checkpoint reader correctly ignores them.

## Retention, remaining approval and shortest next step

The single review layout remains unused. The prepared verifier and renderer were
not run because their normal committed state/report inputs do not exist. Their
preparation is retained. No substitute producer report or commit was fabricated.

The inventory lists both names and their common file identity. New retained-byte
accounting charges the verified shared payload once and records zero charged
bytes for its second hard-link name. The owner's2.373GB logical-path count remains
unchanged in its receipt. Unique retained data and transient logical-path limits
are explicitly separate; no historical accounting was rewritten.

Audit the retained attempt20 arrays without regenerating terrain or promoting an orphan to a production checkpoint. Use the still-unused approved layout for a clearly labelled diagnostic review only after independent all-cell checks. This90-second,50MB pass fits existing resources and needs no new terrain attempt, layout allowance, processing time or storage. Production completion remains held because no commit/state record was published.

That next90-second pass is prepared, not run in this stopped generation round.
It will derive clearly labelled independent diagnostics from existing arrays,
without claiming to recover missing producer metadata. Complete production
publication still needs a separately justified recovery or a future authorized
attempt. The full LP, bank, novelty, final shoreline and marine holds remain.

Evidence: [publication diagnosis](evidence/il14/publication_r2/out/DIAGNOSIS.json),
[owner stop](evidence/il14/candidate_r1_owner.result.json),
[local attestation](attestations/20261114_il14_local.json).

## Closed resources

Charged **394.372310700 processing seconds** (385.863348600 owned plus8.5089621 reported runner preparation) and **1,190,295,898 unique retained bytes**. Remaining: **129.93 seconds and 633,610,368 bytes**. Attempts20/20; layouts196/allowance157 retain the historical40 overrun and one unused approved layout. Three verifier preparation shell calls had no timing metadata and are not assigned invented durations. No new credit, deletion or move. Wall-clock since approval: 725.028 seconds. Files inventoried: 81.
