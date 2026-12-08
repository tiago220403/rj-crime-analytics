# Publication review

## GitHub release candidate — December 8, 2026

The web, API, and ETL can be installed from the publishable source tree. The public demo builds all four Compose services and passes through the usual workbook importer using generated data. Importing the 2025 snapshot and opening Power BI require separately authorized inputs. [Installation and authorized import](../README.md#run-locally)

| Check | Local result |
| --- | --- |
| Clean installation | Built the Compose stack from a temporary copy of Git-eligible files. Verified Nginx HTML and JavaScript, API health, synthetic-data label, 30 reports, two months, one RISP and a filtered indicator total of five. |
| Tests and dependency audits | Clean copy had six passing tests and one expected skip for the private workbook. With the authorized workbook, seven tests passed. TypeScript, Vite, `pip check`, `npm audit` and `pip-audit` passed. Recharts maintenance, bundle size and a Starlette test-client deprecation warning remain. |
| Authorized import | Validated 11 tables and loaded the original snapshot from a read-only mount in a separate Compose project. The dashboard returned 965,208 reports, 12 months and seven RISP. The RISP 1 mobile phone robbery filter returned 9,610. |
| Power BI | Compared 65 embedded PBIX report JSON definitions with the PBIP files. All matched, including five pages and 56 visuals. The PBIX contains a binary data model and security bindings. The BIM carries four embedded partitions and stays private. Desktop's file dialog prevented a separate visual confirmation of the copied PBIX in this run. The earlier PBIP Desktop review remains the visual baseline. |
| GitHub Actions | Workflow runs independent Python and locked frontend checks plus a Docker smoke test of the documented demonstration. Local actionlint validation passed. The hosted run awaits a repository and a push. |
| Staging | The final simulation selected 125 files, including all eight README captures. The restricted files were excluded and Trivy found zero secrets in the selected tree. |

The legacy schema copy, original SQL and guide, workbook, BIM, PBIX and Power BI caches are excluded. A schema for the normalized workbook interface ships with the source, with attribution retained. Only the ETL receives the authorized workbook at runtime. The eight reference captures were inspected for visible account details and credentials. Confirm permission to share the captures and their displayed aggregate data, verify map attribution terms and confirm the A3 credits and software license before publishing.

The destination repository and any history were unavailable. Check its staging list and history before the first push. The local MySQL installation was neither upgraded nor started as part of the rehearsals. Keep the existing MySQL backup and restore prerequisite for any later migration. [Current security results](security-review.md) · [MySQL maintenance runbook](mysql-maintenance.md)

## Previous audit baseline

Review completed locally on 2026-12-08. The checkout has no Git metadata, so this review covers working files and ignore behavior. Review any existing history and staged changes in the intended Git repository before publishing.

### Redistribution and attribution

| Material | Action before publication |
| --- | --- |
| `database/original/*.sql` | Obtain permission for the original A3 schema and derived load. Preserve the original changesets credited to `bia.portela`. |
| `datasets/PLANILHA EXPLICADA.xlsx` | Confirm the A3 team's permission and the applicable ISP-RJ and IBGE terms for the transformed workbook. This workbook is required by the ETL and data tests. |
| `docs/original/GUIA_DE_ACESSO.pdf` | Obtain permission from the guide's authors. Review or redact the legacy example database credential and local setup details before any redistribution. |
| Power BI semantic model `model.bim` | Clear redistribution for the 2025 dataset embedded in its Power Query partitions. The PBIP needs the matching model to open. |
| Screenshots, exports, and container images | Review derivative data and map attribution. The API and ETL Dockerfile copies the workbook into both images, so the same redistribution decision applies to pushing those images. |

The originals and embedded model are preserved locally and ignored by default. Remove each hold only after confirming the applicable permission, or arrange approved private artifact delivery and adapt the build and CI accordingly. Credit the full A3 team once the attribution is confirmed, and establish a license and data terms for the approved release.

### Credentials and staging

- The working-tree review found sample passwords in `.env.example` and an example credential in the legacy PDF. No active `.env`, private-key file, provider token, or credential-bearing connection URI was identified in the checks performed. Verify separately whether the guide's example credential was ever reused.
- The Power BI cache and local security-binding and consent files are ignored. The report, theme, and portable editor settings remain eligible for source control. Keep local PBIX/PBIT exports and backups out of staging.
- Ignore rules were tested using a temporary Git repository. Before release, inspect the actual staged list and scan the intended Git history locally. An ignore rule does not remove content from past commits.

### Local verification

| Check | Result |
| --- | --- |
| Workbook validation | Passed for all 11 source tables, including 1,644 monthly records and 83,844 indicator rows. |
| Python pytest | 6 passed in an isolated container using the workspace sources and real workbook. The API unit tests mock database access. |
| Frontend build | TypeScript and Vite passed in a temporary copy. Vite reported a bundle-size warning and npm flagged Recharts 2.x as deprecated. |
| Running stack | HTTP 200 from the web app, API health, filters, and the 2025 police-report dashboard request. The API returned 965,208 reports, 12 months, and seven RISP. |
| Power BI | Verified five pages, 56 visuals, six interaction rules, two formatted tables, and the Azure Maps visual. The prior Desktop interaction checks are recorded in the Power BI guide. |
| MySQL maintenance | Bash syntax passed. The dump arguments, gzip output, and SHA-256 verification passed with a stubbed dump. Backup, restore rehearsal, and upgrade await a separate maintenance window. |

### Container vulnerability scan

Trivy 0.77.0 scanned the local images offline on 2026-12-08. The advisory database was updated on 2026-12-07 UTC. The scan covered detected OS and language packages. Counts are unique per image and per advisory, package, and installed-version combination. The MySQL candidate was scanned without deploying it.

| Image | Image ID prefix | Critical | High | Medium | Low | Unknown | Critical/high with a fix listed |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| API | `ef63d88bfd84` | 0 | 54 | 87 | 90 | 12 | 7 |
| ETL | `f7bf73ae60b2` | 0 | 57 | 91 | 91 | 12 | 10 |
| Web / Nginx | `ab9eefceebe1` | 0 | 13 | 11 | 9 | 0 | 13 |
| MySQL `8.4` currently used | `dda33f32f0a2` | 2 | 33 | 46 | 7 | 1 | 35 |
| MySQL `8.4.13.1` candidate | `32e5836cf953` | 2 | 33 | 39 | 7 | 1 | 35 |
| HAProxy bridge | `2fc188d946d2` | 0 | 0 | 0 | 0 | 0 | 0 |

- Both MySQL images contain the same two critical findings in bundled components. Trivy reports CVE-2026-144304 in Python `certifi` and CVE-2025-68121 in the Go standard library linked into `gosu`. The candidate still requires remediation review and does not clear the critical findings.
- Prioritize refreshed and pinned base images for Python and Nginx, then review application packages including Starlette in the ETL image. Rebuild the publication candidates, rerun functional checks, and scan the resulting image IDs before release.
- The final Nginx image contains a compiled browser bundle. Trivy did not identify an npm package inventory in that image. Audit the resolved npm dependency tree and the Node build stage separately before release.
- For a repeat scan, use the exact local image ID, an up-to-date Trivy database, and flags that disable network lookups and telemetry. The offline scan avoided sending image contents or metadata to Docker Scout. [Trivy offline scan documentation](https://trivy.dev/docs/v0.77/guide/advanced/air-gap/)
