# V8 report storage

A plan with a configured `platforms` section writes new reports using `report-images/1`. Other plans continue to write individual files. Readers select the format from the receipt-bound ledger of each run, never from the current plan or the presence of a file. Existing evidence stays in place. Do not rewrite historical ledgers, move old captures into bundles or use file timestamps to decide whether to skip verification.

### Opening and sharing a report

The dashboard links to the authoritative ledger under `runs/<runId>/page-verification.json`. Its report, image and PDF links open the corresponding portable copy in `exports/<runId>/` under the same local evidence root. Keep the whole export directory together. Open `PAGE-VERIFICATION.md` with a relative-image-capable reader, or use the PDF if generated. The included JSON is in the individual-file format and deliberately omits the storage descriptor. Its hash differs from the authoritative ledger. The export is a presentation copy and cannot replace a receipt, journal, independent review or approval. Keep private exports local unless separately authorized.

The dashboard validates exported files before publishing links. If an export is missing, altered or contains an undeclared file, investigate the warning and rerun the review. Never edit an old receipt to repair the display. Read-only lookup validates the authoritative archive, including its PDF when present, and never uses preview copies to establish freshness. The correction projection additionally checks exports it uses for comparisons.

Disabling platform review affects future writes only. Keep the current reader for histories containing both formats. An older reader can open the individual-file export but cannot establish journal ownership or validate a new bundle. Restore the compatible reader before using that history. Never substitute an export directory for an authoritative run.

### Wire format and integrity

The result entry binds the run ID and SHA-256 of the exact ledger bytes. The ledger's `imageStore` object contains exactly the schema string, integer byte count `size` and SHA-256 hex digest `sha256` for `images.bin`. Unknown descriptors fail closed. The PDF remains an independently hashed file. Other members include Markdown, current captures, before images, comparison references, scroll references, differences and governance highlights. No compression, archive extraction or external dependency is required.

Use the union of the ledger's declared image and Markdown entries in ascending Unicode code point order by filename. Shared names must have the same digest. Case aliases are rejected. Each record consists of an unsigned 64-bit big-endian length and exactly that many bytes. There is no padding. Check every member against the corresponding ledger digest, verify the entire bundle, reject trailing bytes and reject loose files shadowing members. Verification reads in chunks up to 256 KiB. Publication and comparison readers can retain images in memory. Packaging trades additional local storage for fewer opens during read-only history validation.

### Publication and recovery

A new random run ID separates each attempt. The existing edit journal remains pending during rendering. Report generation stages the export under `exports/.pending-<runId>`. The writer builds the bundle from the declared outputs, rechecks it, verifies the complete portable directory and renames that directory into place. It rechecks source identity before writing the authoritative ledger. The existing receipt and checkpoint flow publishes the result. These are separate atomic operations. Directory presence alone proves nothing.

If interrupted, preserve the journal and retry through the ordinary verifier. A failed attempt may leave a staging folder or complete unreferenced files. The retry uses a distinct ID. Only a matching receipt with an intact owner and evidence can establish a result. No automatic deletion, recovery from an unverified copy or fallback to loose files occurs.
