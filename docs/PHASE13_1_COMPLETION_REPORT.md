# Phase 13.1 ? Completion report

Ng?y ho?n t?t: 02/12/2026, Asia/Saigon. B?t ??u 01/12/2026. **PASS cho ph?m vi kh?c ph?c c?ng c? audit; d?ng tr??c Phase14.**

## 1. B?n nghi?m thu v? ph?m vi

Run ch?nh th?c: `reports/phase13_remediation/20261202T001451_e6be96ffe46e4ef0b5de0e78fa1f03d4/`; schema **13.1.1**. Gate: `acceptance_gate.json`. Kh?ng ghi ?? gate Phase13, b?o c?o c?, Independent Review ho?c baseline. Kh?ng merge main, kh?ng push, kh?ng train V2, kh?ng t?o Official Test decisions m?i. Full pytest c? fit model nh? trong unit tests, kh?ng ph?i th?c nghi?m V2.

V1 freeze tag v?n `v1-freeze-20261201` ? `4083d592b0efb1a8741c2831eaef6be66b7e1a00`; nh?nh `v2/phase13-independent-audit`. Source m?i ch? ? `audit_tools/phase13_1` v? package init. Worktree t?i th?i ?i?m tests ch?a commit; `tool_source.json` l?u HEAD/dirty state v? hash to?n b? code/test m?i, kh?ng gi? l? clean commit. Commit handover sau ?? kh?ng thay ??i bytes code ?? ki?m th?.

## 2. Tr??c v? sau s?a

| Finding | Tr??c | B?n ch?t |
|---|---|---|
| IR13-001 | Gate ch?p nh?n evidence r?ng/XML h?ng; summary kh?ng ?? r?ng bu?c | Schema/check IDs/coverage/findings/collection/XML/exit codes/hashes ???c x?c minh; ledger v? stored gate ph?i kh?p; unknown/invalid evidence fail closed |
| IR13-002 | Git diff b? s?t source additions | SHA inventory th?c k?t h?p tracked/untracked/ignored; additions/deletions/changed/rename/cache/output source ??u ???c ki?m v?i allowlist c?ng khai |
| IR13-003 | Helper ghi v?o path c? v? overwrite | Run ID/reservation, staging, atomic rename, output CLI, direct API guards, sealed-directory refusal, checksum cho success/failure v? sentinel tests |
| IR13-004 | Header counts ghi c?ng | Counts t? records cho JSON/header/table/conclusion, severity/type/count mismatch b? t? ch?i |

Ch? b?n findings Independent Review ???c kh?c ph?c cho workflow m?i. 19 findings g?c gi? nguy?n, g?m 6 High v?i owner/containment c?. Legacy helper v?n frozen v? ???c ghi r? kh?ng d?ng cho run m?i; kh?ng n?i ?? s?a source nghi?n c?u V1.

## 3. Ki?m th? th?c t?

| Suite | Collected | Executed/pass | Failed | Errors | Skipped | Warnings |
|---|---:|---:|---:|---:|---:|---:|
| regression | 59 | 59 | 0 | 0 | 0 | 0 |
| full | 277 | 277 | 0 | 0 | 0 | 3 |

Full suite g?m **218 tests V1 hi?n c? + 59 tests remediation**. Kh?ng l?y 218 l?m ng??ng trong validator. Collection-only, collection l?c execution v? XML kh?p IDs/counters. Logs/XML ???c l?u nguy?n trong run; kh?ng d?ng s? trong b?o c?o c? l?m s? ch?y m?i.

Negative controls g?m: empty JSON/subchecks/findings; invalid/zero/duplicate XML/tests; collection mismatch; invalid/missing/duplicate coverage; missing/modified artifacts/hash sai; counts sai; subprocess th?t b?i/check b?t bu?c thi?u; invalid check kind/ledger mismatch/stored gate mismatch; ignored source; source-anchor mismatch. Tests d?ng validator th?t v? subprocess CLI th?t, kh?ng thay implementation b?ng mock validator.

Inventory sandbox c? tracked/untracked/ignored/changed/deleted/renamed/cache-source/output-source cases. Publication tests ki?m ID collision/reservation, sentinel, second-run refusal, partial failure v? failure manifest; API tr?c ti?p kh?ng th? ghi frozen ho?c sealed folder b?ng writer ???c cung c?p. Synthetic fixtures l? metadata/Git/contract data, kh?ng VN2 demand thay th?.

### L?nh, exit codes v? runtime

| Check | Kind | Exit code | Seconds |
|---|---|---:|---:|
| dependencies | subprocess | 0 | 1.284 |
| collection_regression | subprocess | 0 | 1.389 |
| regression | subprocess | 0 | 45.751 |
| collection_full | subprocess | 0 | 8.003 |
| full | subprocess | 0 | 247.264 |
| v1_manifest | subprocess | 0 | 2.605 |
| source_integrity | in_process | N/A | 15.178 |
| artifact_integrity | in_process | N/A | 15.175 |
| baseline_snapshot | in_process | N/A | 14.929 |
| protocol | in_process | N/A | 0.001 |
| report_consistency | in_process | N/A | 0.003 |

C?c d?ng in_process kh?ng c? subprocess exit code (null trong JSON). L?nh c? th?, command args, log, return code v? runtime trong `checks.json`/`execution_logs/*.json`. Kh?ng c?ng c?c b??c n?y r?i g?i l? overall wallclock; runner ch?a instrument m?t t?ng runtime bao g?m m?i I/O/publication.

```powershell
.venv/Scripts/python.exe -m audit_tools.phase13_1.runner --protected-snapshot reports/phase13_remediation/preflight_20261201T234947_36c3df1a/protected_snapshot.json --output-dir reports/phase13_remediation
.venv/Scripts/python.exe -m audit_tools.phase13_1.validator --run-dir reports/phase13_remediation/20261202T001451_e6be96ffe46e4ef0b5de0e78fa1f03d4 --expected-baseline-sha256 00bb35f4ff53cbeaf8c55318936d767c99a8b6d04c5d9077229fdbaa002a76a7
```

Kh?ng ch?y l?i runner v?o ID c?; validator CLI l? read-only. T?i l?p pipeline c?n ?? local V1 assets ?? khai b?o, kh?ng ch? bare clone.

## 4. L?ch s? development ? kh?ng che c?c kho?ng tr?ng ph?t hi?n

- `development_01/`: XML 45 tests c?a b??c ph?t tri?n s?m, console log kh?ng ???c ??ng g?i ri?ng; kh?ng d?ng l?m gate cu?i.
- `20261201T235848_82f3e226017f413f9eabd446b571fdd4`: candidate schema 13.1, regression49/full267; sau ?? si?t direct API boundary. Gi? nguy?n.
- `20261202T000556_2a0dba25d3c8418aa27078f2083a74ed`: candidate schema 13.1, regression54/full272; sau ?? sandbox probes ph?t hi?n ledger v? stored-gate mismatches v?n PASS. Gi? nguy?n, kh?ng d?ng l?m nghi?m thu cu?i.
- `probes/metadata_consistency_v13_1/`: hai negative probes th?c t? tr?n copy candidate, kh?ng s?a accepted run. Source ZIP/manifest cho hai candidate n?m ? `implementation_versions/`; ZIP local b? Git ignore, kh?ng upload.
- `20261202T001451_e6be96ffe46e4ef0b5de0e78fa1f03d4`: schema13.1.1, b?n ch?t; regression59/full277 v? ki?m tra metadata b? sung ??t. Validator hi?n t?i t? ch?i schema candidate c? thay v? silently di?n gi?i theo contract m?i.

## 5. Checksum v? provenance

Protected snapshot tr??c s?a: 1138 t?p; SHA-256 `00bb35f4ff53cbeaf8c55318936d767c99a8b6d04c5d9077229fdbaa002a76a7`. B?n snapshot c? kh?ng b? vi?t l?i.
Baseline V1 ki?m 1051 t?p; manifest Phase13 + initial review ki?m 83 hashes (hai root docs mutable ???c c?ng khai lo?i kh?i review manifest c?). Snapshot ZIP `eb84a7676197c9f62e6a52067b7c5f2318294e8b64668bcf34e077350ed3b195`, CRC ??t; kh?ng extract ?? workspace ho?c claim clean restore.
Inventory trong run ??t, unexpected added/changed/removed = 0 ngo?i allowlist. Sau c?p nh?t status/changelog s? c? closure revalidation ri?ng, l?u checksum t?i li?u m?i v? tr?ng th?i before/after; kh?ng vi?t th?m v?o accepted run ch?nh. V1 manifest worker x?c minh journal/orders/hash chain tr?n ??n c?, kh?ng ra quy?t ??nh test m?i.

## 6. Protocol v? t?i nguy?n

Amendment `V2_EXPERIMENT_PROTOCOL_AMENDMENT_13_1.md` ???c l?u b?n copy trong run. Origin116..153/H1?H3 c? 38 targets m?i horizon (H1:117..154, H2:118..155, H3:119..156); inventory demand117..156 c?40 tu?n. Order117..154 nh?n119..156 v?i L2; 155?156 ch? v?n h?nh tail, kh?ng ??n m?i. Outer state li?n t?c, common warm-up91..116 t? zero tr??c91. b=c?20, HPO/inner fits/cutoffs kh?ng backcast b?ng final weights; matched support v? inner-only grid/service selection ???c gi?. ??y l? arithmetic/protocol verification, implementation t??ng ?ng c?n ? Phase14?16.
M?y ?o 2026-12-02T00:15:08.031421+07:00: i7-8550U,4 cores/8 threads; RAM visible 15.85 GiB, free 5.89 GiB; C free 51.37 GiB. Default1 worker/2 threads, causal cache v? training-only pilot tr??c HPO; kh?ng full Cartesian/HPO trong phase n?y.

## 7. Files t?o/ch?nh s?a v? gi?i h?n

M?i: `audit_tools/__init__.py`; `audit_tools/phase13_1/{contracts,inventory,integrity,publication,reporting,protocol,validator,collection_plugin,runner}.py`, package init v? `tests/` g?m conftest +4 modules. Docs m?i: PHASE13_1_PLAN/REMEDIATION/COMPLETION_REPORT v? V2_EXPERIMENT_PROTOCOL_AMENDMENT_13_1. Evidence: run ch?nh, preflight, development/candidates/probes/version archives v? closure ? reports/phase13_remediation. Ch?nh root PROJECT_STATUS.md/CHANGELOG.md theo quy?n cho ph?p; c?c file ?? frozen kh?c gi? nguy?n.

Gi?i h?n: local hashes kh?ng l? ch? k? ??c l?p ho?c x?c th?c upstream; guard l? API contract ch? kh?ng quy?n OS ch?ng manual edits. Kh?ng clean install/retrain/full restore, browser visual/real HTTP smoke m?i, CVE audit/pentest ho?c HPO. AppTest thu?c full suite ???c ch?y, kh?ng g?i ?? l? ki?m tra th? gi?c. Ba warnings V1 c?n gi? v? kh?ng s?a frozen research source. V2 v?n ch?a c? k?t qu?; external unseen validation c?n thi?u, original research High ch?a ???c gi?i quy?t ? phase n?y.

## 8. Acceptance Gate v? ?i?u ki?n chuy?n Phase14

**PASS trong ph?m vi Phase13.1 audit remediation**, d?a tr?n b?n ch?t schema13.1.1 v? revalidation closure. Kh?ng chuy?n status project th?nh production-ready ho?c s?n s?ng b?o v?. ?? chuy?n Phase14: ng??i d?ng review run ch?nh/closure, ch?p thu?n amendment v? cho ph?p b?t ??u r? r?ng; ti?p t?c namespace V2, future perturbation/data contracts v? owners c?a 19 findings g?c. D?ng sau Phase13.1, kh?ng merge main ho?c push GitHub.

## 9. Closure verification

Evidence closure: `reports/phase13_remediation/closure/20261202T002439_4b51120c320744f9936f912f8c87e025`. Validator CLI read-only exit0/PASS sau c?p nh?t root docs; hai metadata probes tr?n copy b?n ch?t b? REJECT ??ng l? do. Closure l?u integrity before/after, document hashes, command/runtime/logs v? checksum packet ri?ng. Hai candidate tr??c c?ng ???c ki?m l?i manifest, kh?ng ghi ??.
