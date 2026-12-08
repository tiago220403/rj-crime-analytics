# MySQL backup and upgrade

Use this runbook during an approved maintenance window. The commands assume Bash with Docker Compose v2 and run from the existing project's directory and Compose context. Keep the current database service and its volume intact throughout the rehearsal.

## 1. Identify the running database

Record the Docker context, Compose project, MySQL server version, current image ID and digest, and mounted data volume. Use formatted inspection rather than printing the container environment.

```bash
docker context show
docker compose ps db
db_id=$(docker compose ps -q db)
test -n "$db_id" || exit 1
docker inspect --format '{{.Image}} {{range .Mounts}}{{if eq .Destination "/var/lib/mysql"}}{{.Name}}{{end}}{{end}}' "$db_id"
docker image inspect --format '{{.Id}} {{json .RepoDigests}}' "$(docker inspect --format '{{.Image}}' "$db_id")"
docker compose exec -T db sh -ec 'MYSQL_PWD="$MYSQL_ROOT_PASSWORD" exec mysql --protocol=socket -uroot --batch --skip-column-names -e "SELECT VERSION()"'
```

Choose a specific supported MySQL release and pin its digest in the candidate environment. Compare the source and target release notes, then run the MySQL Shell Upgrade Checker wherever applicable. Keep the current image available until acceptance is complete. [MySQL upgrade prerequisites](https://dev.mysql.com/doc/refman/8.4/en/upgrade-prerequisites.html)

## 2. Create and verify a logical backup

Pause ETL jobs and other writers and avoid schema changes while dumping. Confirm application tables use InnoDB so the dump can use a consistent snapshot. Record source row counts, latest reporting month, and a reference dashboard total while writes are paused. Save application account grants and required server configuration separately in restricted storage. Provision credentials from the approved secret store during restore.

Set `RJ_BACKUP_DIR` to an existing, private backup location outside the checkout. Use encrypted storage with restricted access. The commands below use the credential already available inside the database container.

```bash
set -euo pipefail
: "${RJ_BACKUP_DIR:?Set RJ_BACKUP_DIR to an existing private backup location}"
umask 077
backup_dir=$(mktemp -d "$RJ_BACKUP_DIR/seg-dashboard-$(date -u +%Y%m%dT%H%M%SZ)-XXXXXX")
backup="$backup_dir/seg_dashboard.sql.gz"

docker compose exec -T db sh -ec '
  MYSQL_PWD="$MYSQL_ROOT_PASSWORD" exec mysqldump --protocol=socket -uroot \
    --single-transaction --quick --routines --events --triggers \
    --no-tablespaces --set-gtid-purged=OFF --default-character-set=utf8mb4 \
    --databases seg_dashboard
' | gzip -c > "$backup.partial"

test -s "$backup.partial"
gzip -t "$backup.partial"
mv "$backup.partial" "$backup"
(cd "$backup_dir" && sha256sum seg_dashboard.sql.gz > SHA256SUMS)
(cd "$backup_dir" && sha256sum -c SHA256SUMS)
```

Retain the backup under the team's recovery policy and keep an encrypted copy in a separate recovery location. A checksum verifies the file. A restore rehearsal verifies that it can be used.

## 3. Rehearse on an isolated target

1. Start the pinned candidate MySQL image in a separate Compose project using a dedicated, empty data volume and isolated network. Supply separate credentials. Confirm by inspection that its volume and container IDs differ from the source. Keep the rehearsal database off publicly reachable ports.
2. Restore the dump only to the verified disposable target. The dump includes schema statements and can replace tables in `seg_dashboard`. Create application accounts and their grants for the candidate using the existing schema and least-privilege access.
3. Compare row counts, latest month, sample dashboard results, and account access with the source. Verify a health request and dashboard request through a candidate API using the read-only account. If Power BI uses MySQL, refresh an isolated report copy against the candidate. Record the result, recovery time, and any incompatibilities.

```bash
# Run with Bash, using a dedicated rehearsal Compose file and environment file.
# Confirm the target volume is disposable before running the restore.
set -euo pipefail
rehearsal=(docker compose -p rj-mysql-rehearsal --env-file /path/to/rehearsal.env -f /path/to/rehearsal.compose.yaml)
"${rehearsal[@]}" ps db
(cd "$backup_dir" && sha256sum -c SHA256SUMS)
gzip -dc "$backup" | "${rehearsal[@]}" exec -T db sh -ec '
  MYSQL_PWD="$MYSQL_ROOT_PASSWORD" exec mysql --protocol=socket -uroot
'
```

## 4. Cut over and keep a recovery path

After a successful rehearsal, schedule the cutover, pause writers, take a fresh verified backup, and restore it to a separately provisioned target. Switch clients only after the checks pass. Preserve the old service, image, and volume until the retention window closes. Avoid starting a previous server version against a data directory opened by the newer version.

If acceptance fails before writes resume, reconnect clients to the preserved source. If writes have already reached the new target, pause writes and reconcile those transactions before switching back. Keep the verified backup available for a restore into a fresh instance of the appropriate version. [MySQL upgrade best practices](https://dev.mysql.com/doc/refman/8.4/en/upgrade-best-practices.html)
