# Pilot migrations

The two historical pilot archives remain byte-identical. The `-M2` directories are
separate migrated copies, not replacements. Each copy records its own
`MIGRATION.md` and `manifest.migration` block.

| Source archive | Source ZIP SHA-256 | Migrated copy | Migrated ZIP SHA-256 | Validator result |
|---|---|---|---|---|
| `EH-PILOT-001` | `67df35a667db6db1cb0c0885251c3bb82ef3eb90e95802481258e075dba73bb9` | `EH-PILOT-001-M2` | `561157bd88955d33e413ff7e09a2d840cb68497664e7fcc3b12320a0e4c2d9ac` | `PARTIAL`, structural `PASS`, errors `[]` |
| `EH-CLEAN-E2E` | `ff4555800de61ac389147ac7266327e0a426a926b1780335593186615eed3592` | `EH-CLEAN-E2E-M2` | `3dee2715f6d0cbd44e90a4df09f9bb39dda3c05bcf9f2b84f598f1314c8236b4` | `PARTIAL`, structural `PASS`, errors `[]` |

Migration command (reproducible structural migration; the copies' do_nothing
prose and report metadata were then corrected manually and re-validated):

```powershell
python scripts/migrate_p2_pilots.py pilots/EH-PILOT-001 pilots/EH-PILOT-001-M2 --new-id EH-PILOT-001-M2 --do-nothing-unknown U-006 --source-zip pilots/EH-PILOT-001.zip
python scripts/migrate_p2_pilots.py pilots/EH-CLEAN-E2E pilots/EH-CLEAN-E2E-M2 --new-id EH-CLEAN-E2E-M2 --do-nothing-unknown U-007 --source-zip pilots/EH-CLEAN-E2E.zip
```

Packaging command:

```powershell
python scripts/pack_archive.py pilots/EH-PILOT-001-M2 pilots/EH-PILOT-001-M2.zip
python scripts/pack_archive.py pilots/EH-CLEAN-E2E-M2 pilots/EH-CLEAN-E2E-M2.zip
```

The source ZIP hashes above are also checked by
`skills/engineer-hunter/tests/test_pilot_migration.py`. The originals are
expected to fail the stricter v2.1 contract; the migrated copies are expected
to be structurally valid but still research-`PARTIAL` because their decision
claims remain partially verified and the owner's action remains open.
