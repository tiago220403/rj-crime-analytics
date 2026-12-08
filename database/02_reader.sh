#!/bin/bash
# MySQL sources non-executable init files. Keep shell options local.
(
  set -euo pipefail
  # Restrict the password alphabet before embedding it in an SQL literal.
  if [[ ! "$MYSQL_READ_PASSWORD" =~ ^[A-Za-z0-9_@%+=.-]{16,}$ ]]; then
    echo 'MYSQL_READ_PASSWORD must contain 16+ characters from A-Z a-z 0-9 _@%+=.-' >&2
    exit 1
  fi
  mysql --protocol=socket -uroot -p"$MYSQL_ROOT_PASSWORD" <<SQL
CREATE USER IF NOT EXISTS 'analytics_reader'@'%' IDENTIFIED BY '$MYSQL_READ_PASSWORD';
GRANT SELECT ON seg_dashboard.* TO 'analytics_reader'@'%';
SQL
)
