# Security review

## GitHub release candidate — December 8, 2026

Trivy 0.77.0 scanned the local Linux/amd64 candidates offline using the advisory database updated December 7, 2026 at 13:03 UTC. Counts are unique per image, advisory, package and installed version. The [release inventory](security-release-residuals.csv) records every remaining result, including scope, applicability, mitigation and any fix version reported by Trivy.

| Image | Image ID prefix | Critical | High | Medium | Low | Unknown |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| API | `96cbb60bcc2e` | 0 | 48 | 65 | 73 | 12 |
| ETL | `20031edf8eed` | 0 | 48 | 65 | 73 | 12 |
| Web | `c8721b1dab0d` | 0 | 0 | 0 | 0 | 0 |
| MySQL | `38c47594db9b` | 0 | 0 | 1 | 0 | 1 |
| Node build stage | `227bb25776e1` | 0 | 19 | 6 | 0 | 0 |
| Go build stage | `0434cf53ce04` | 0 | 0 | 1 | 0 | 1 |
| Optional HAProxy | `2fc188d946d2` | 0 | 0 | 0 | 0 | 0 |

### Fixes verified

- Removed MySQL Shell from the runtime filesystem, which cleared the bundled `certifi` critical finding (CVE-2026-144304) and its related high findings. The server and the `mysql` and `mysqldump` CLI paths are separate. Use an authorized, updated external MySQL Shell for upgrade checks if required. Rebuilding `gosu` 1.19 from its pinned upstream commit with Go 1.27.4 cleared CVE-2025-68121 and the prior high Go standard library findings in `gosu`. Oracle Linux updates were applied to the MySQL image.
- Vite 8.4.2 replaced the production use of esbuild with Rolldown and cleared esbuild's CVE-2025-68121 and related builder findings. The npm 12.2.3 build stage uses tar 7.5.24 to clear CVE-2026-140242. The Go stage also upgraded Alpine packages carrying CVE-2026-107494, CVE-2026-124709 and CVE-2026-140044. [Vite 8 migration guide](https://vite.dev/guide/migration.html)

### Residual risks and mitigations

- **API and ETL.** Debian lists no fixes for the remaining high OS package matches in the scan. A package-index refresh returned no upgradable packages when checked. Keep both containers unprivileged with the API bound to loopback, and retain the read-only input mount and database reader account. The current paths do not use privileged mount helpers, SQLite extension or database-file processing, terminal definitions, homed, or Perl processing. The CVE-2025-47273 setuptools result is present in the SBOM. `pip show` and a filesystem search found no installed copy in the image's Python library directory. The inventory retains the result.
- **Node builder.** Nineteen high alerts remain in npm's tar 7.5.24. The fixes reported for these require tar 8.x. Replacing npm's bundled dependency with tar 8.1.5 caused `npm ci` to fail, so the candidate uses the patched, compatible 7.x version. The CLI does unpack dependency archives during builds. Keep registry inputs trusted, retain npm integrity checks, disable install scripts in the Docker build and keep the builder out of the runtime image. Reassess when npm ships a compatible fix.
- **Go builder and MySQL.** CVE-2026-39824 is reported for a Windows-specific `x/sys` path. Both scanned images run Linux. CVE-2026-61801 concerns crafted user or group database files. The configured `gosu` startup reads container-owned account files. Keep host account files and untrusted replacements out of these containers. The CSV records both advisories in both images.
- The local MySQL installation remains on its previous image. The counts above describe the candidate artifacts. Re-run scans on any rebuilt release artifacts and review exposure before deploying beyond loopback. [Installation verification and publication conditions](publication-review.md)

## Previous audit baseline

December 8, 2026. The repository and images remain local. The image findings below apply to the tested candidates, and the MySQL image serving the existing local installation was left running on its original image.

### Changes in the previous audit

- Python dependencies were updated to FastAPI 0.165.2, Starlette 1.10.0, Uvicorn 0.56.0, PyMySQL 1.2.4, pytest 9.2.0, and pip 26.3. The Debian and Alpine images receive package updates during build. That resolved the previously reported OpenSSL, zstd, BusyBox, and libxml2 findings on the corresponding updated images.
- Vite was updated within version 6 to 6.4.6. The checked-in npm lockfile preserves the resolved dependency graph and integrity hashes. Docker and CI use `npm ci`. The Node build stage uses npm 11.21.3 and the final static server uses Nginx 1.30.8.
- Python, Node, Nginx, MySQL, and the optional HAProxy bridge base images are pinned by digest. MySQL 8.4.13.1 is the candidate for fresh installations. Oracle identifies it as a critical security patch release. The original local MySQL container ID, image ID, and start time were checked around the isolated installation test. [MySQL 8.4.13.1 release notes](https://dev.mysql.com/doc/relnotes/mysql/8.4/en/news-8-4-13-1.html)
- The three password fields in `.env.example` are blank. Ignore rules cover local credentials, Power BI state and exports, backups, and audit output. Docker build contexts exclude common local credential files. The backend image copies only the required workbook from the datasets directory. The workbook still requires redistribution clearance before sharing that image.

### Previous verification

| Check | Result |
| --- | --- |
| Python | 6 automated tests passed on the final image. The 11 source tables passed ETL validation and `pip check` reported no conflicts. Starlette emitted a test-client deprecation warning for HTTPX. |
| npm audit | The baseline flagged Vite. The locked tree had zero reported vulnerabilities both on the host and from the Docker build stage, including development dependencies. |
| pip-audit | The intermediate scan found advisories in pip and pytest. The final scan of the installed application packages reported zero known vulnerabilities after upgrading both. |
| Frontend | TypeScript and Vite built successfully on the host and in Docker. The JS and CSS output names matched the previous Vite build. The existing bundle-size and Recharts maintenance warnings remain. |
| Isolated Docker setup | MySQL initialized from an empty dedicated volume, ETL exited successfully, and API and Nginx served requests. Tests covered the frontend, Nginx-to-API proxy, health, filters, a filtered indicator, and the reference total of 965,208 reports across 12 months and seven RISP. Both rehearsal projects were stopped and their volumes were kept. |
| Power BI | The existing PBIP rendered all five page tabs and the Azure Maps geographic view in Desktop. The geographic table showed the seven RISP and the reference total. The PBIP, data and semantic model were preserved. The optional MySQL bridge was scanned separately. |
| Publication files | A temporary Git index verified 20 ignore cases. The files eligible for staging passed redacted credential-pattern checks and an offline Trivy secret scan with zero findings. The legacy PDF remains excluded with its documented example credential. The delivered folder has no Git metadata, so the destination history remains outside this review. |

### Previous Trivy scan

Trivy 0.77.0 ran offline against local image IDs with the advisory database updated December 7, 2026 UTC. The counts are deduplicated by advisory ID, package, and installed version within each image. The image scan includes OS libraries and bundled tools beyond the application package inventories used by npm audit and pip-audit.

| Image | Exact ID prefix | Critical | High | Medium | Low | Unknown |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| API | `417617374bb4` | 0 | 48 | 65 | 73 | 12 |
| ETL | `d6f81e79bc28` | 0 | 48 | 65 | 73 | 12 |
| Web / Nginx | `1e56bc934e28` | 0 | 0 | 0 | 0 | 0 |
| MySQL 8.4.13.1 candidate | `32e5836cf953` | 2 | 33 | 39 | 7 | 1 |
| Node build stage | `18cd0c3ef317` | 1 | 45 | 37 | 3 | 1 |
| Optional HAProxy bridge | `2fc188d946d2` | 0 | 0 | 0 | 0 | 0 |

See the [individual CVE analysis and residual inventory](security-findings.md).

### Publication conditions from the previous audit

1. Resolve or explicitly accept the remaining MySQL and Node builder risks. MySQL Shell's certificate store and the bundled `gosu` executable account for the two critical MySQL hits. The Node build-stage critical hit is from the Go runtime embedded in esbuild. The current Compose path does not establish that the affected TLS behavior is reachable. Keep builds on trusted inputs and revisit the findings when updated upstream bundles are available.
2. Track the Debian fixes for the remaining high-severity OS packages. The API and ETL use an unprivileged user and do not invoke the identified privileged mount, terminal, SQLite, homed, or Perl processing paths in the tested configuration. These applicability judgments depend on that configuration. The setuptools hit was reported from an SBOM. Direct file inspection and pip's installed inventory did not find the package in the application environment.
3. Review remaining medium, low, and unknown findings before a deployment with a different network or privilege profile. Archive review decisions with the scanned image digests. A fresh build can resolve different OS and transitive Python dependencies, so repeat the audit for the actual release artifacts.
4. Approve attribution and redistribution separately for the original materials and data-bearing artifacts. Scan the destination repository's staging area and history before pushing. A backup and a validated restore are required before applying changes to an already populated MySQL volume. [Publication review](publication-review.md) · [MySQL maintenance](mysql-maintenance.md)
