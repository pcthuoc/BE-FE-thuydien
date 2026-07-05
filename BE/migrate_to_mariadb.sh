#!/usr/bin/env bash
# =============================================================================
# migrate_to_mariadb.sh — SQLite → MariaDB migration script
# Dự án: iot_monitor
# Cách dùng: bash migrate_to_mariadb.sh
# =============================================================================
set -euo pipefail

PROJECT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$PROJECT_DIR"

# ─── Màu terminal ────────────────────────────────────────────────────────────
GREEN='\033[0;32m'; YELLOW='\033[1;33m'; RED='\033[0;31m'; NC='\033[0m'
info()  { echo -e "${GREEN}[INFO]${NC}  $*"; }
warn()  { echo -e "${YELLOW}[WARN]${NC}  $*"; }
error() { echo -e "${RED}[ERROR]${NC} $*"; exit 1; }

# =============================================================================
# BƯỚC 0 — Nhập thông tin MariaDB
# =============================================================================
echo ""
echo "======================================================="
echo "  SQLite → MariaDB Migration — iot_monitor"
echo "======================================================="
echo ""

read -rp "MariaDB host     [localhost]: " DB_HOST;  DB_HOST="${DB_HOST:-localhost}"
read -rp "MariaDB port     [3306]:      " DB_PORT;  DB_PORT="${DB_PORT:-3306}"
read -rp "Database name    [iot_monitor]: " DB_NAME; DB_NAME="${DB_NAME:-iot_monitor}"
read -rp "Database user    [iot_monitor]: " DB_USER; DB_USER="${DB_USER:-iot_monitor}"
read -rsp "Database password: " DB_PASS; echo ""

# =============================================================================
# BƯỚC 1 — Kiểm tra mysqlclient
# =============================================================================
info "BƯỚC 1 — Kiểm tra mysqlclient..."
python3 -c "import MySQLdb" 2>/dev/null || {
    warn "mysqlclient chưa được cài. Đang cài..."
    pip install mysqlclient || error "Cài mysqlclient thất bại. Thử: sudo apt install libmariadb-dev && pip install mysqlclient"
}
info "mysqlclient OK"

# =============================================================================
# BƯỚC 2 — Kiểm tra kết nối MariaDB và tạo database
# =============================================================================
info "BƯỚC 2 — Kiểm tra kết nối MariaDB..."
mysql -h "$DB_HOST" -P "$DB_PORT" -u "$DB_USER" -p"$DB_PASS" -e "SELECT 1;" &>/dev/null \
    || error "Không kết nối được MariaDB. Kiểm tra host/user/password."

info "Tạo database '$DB_NAME' nếu chưa tồn tại..."
mysql -h "$DB_HOST" -P "$DB_PORT" -u "$DB_USER" -p"$DB_PASS" -e \
    "CREATE DATABASE IF NOT EXISTS \`${DB_NAME}\` CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;"
info "Database '$DB_NAME' sẵn sàng."

# =============================================================================
# BƯỚC 3 — Export fixture từ SQLite (nếu chưa có)
# =============================================================================
FIXTURE="$PROJECT_DIR/fixture_config.json"
if [[ -f "$FIXTURE" ]]; then
    info "BƯỚC 3 — Đã có $FIXTURE, bỏ qua export."
else
    info "BƯỚC 3 — Export dữ liệu cấu hình từ SQLite..."
    python3 manage.py dumpdata \
      auth.user auth.group auth.permission \
      sites \
      station.station \
      station.analogchannelconfig \
      station.encoderchannelconfig \
      station.digitalinputconfig \
      station.rs485bus1sensorconfig \
      station.rs485bus2sensorconfig \
      station.modbustcpsensorconfig \
      station.iec62056sensorconfig \
      station.stationsensor \
      station.interpolationtable \
      station.interpolationrow \
      station.calculatedvalue \
      station.datatransmission \
      station.datatransmissionfactor \
      station.siteprofile \
      station.watershedzone \
      station.profile \
      django_celery_beat \
      --indent 2 --natural-foreign --natural-primary \
      -o "$FIXTURE"
    info "Export xong: $(wc -c < "$FIXTURE") bytes"
fi

# =============================================================================
# BƯỚC 4 — Ghi cấu hình MariaDB vào local_settings.py (tạm thời)
# =============================================================================
info "BƯỚC 4 — Cập nhật local_settings.py → dùng MariaDB..."

LOCAL_SETTINGS="$PROJECT_DIR/iot_monitor/local_settings.py"
BACKUP="$PROJECT_DIR/iot_monitor/local_settings.py.sqlite_backup"

# Backup bản SQLite
cp "$LOCAL_SETTINGS" "$BACKUP"
info "Backup SQLite settings → $BACKUP"

# Ghi cấu hình MariaDB
python3 - <<PYEOF
import re, pathlib

path = pathlib.Path("$LOCAL_SETTINGS")
content = path.read_text()

mariadb_block = """DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.mysql',
        'NAME': '${DB_NAME}',
        'USER': '${DB_USER}',
        'PASSWORD': '${DB_PASS}',
        'HOST': '${DB_HOST}',
        'PORT': '${DB_PORT}',
        'OPTIONS': {
            'charset': 'utf8mb4',
            'sql_mode': 'STRICT_TRANS_TABLES,NO_ENGINE_SUBSTITUTION',
            'connect_timeout': 10,
        },
    }
}"""

# Thay thế khối DATABASES = { ... } đầu tiên
new_content = re.sub(
    r'DATABASES\s*=\s*\{.*?\n\}',
    mariadb_block,
    content,
    count=1,
    flags=re.DOTALL,
)

if new_content == content:
    # Không tìm được pattern → append vào cuối
    new_content = content + "\n\n" + mariadb_block + "\n"

path.write_text(new_content)
print("OK: local_settings.py đã được cập nhật.")
PYEOF

# =============================================================================
# BƯỚC 5 — Chạy migrate trên MariaDB
# =============================================================================
info "BƯỚC 5 — Chạy migrate trên MariaDB (tạo tất cả bảng)..."
python3 manage.py migrate --run-syncdb
info "Migrate xong."

# =============================================================================
# BƯỚC 6 — Nạp dữ liệu fixture
# =============================================================================
info "BƯỚC 6 — Nạp fixture_config.json vào MariaDB..."
python3 manage.py loaddata "$FIXTURE"
info "Loaddata xong."

# =============================================================================
# BƯỚC 7 — Kiểm tra nhanh
# =============================================================================
info "BƯỚC 7 — Kiểm tra số bản ghi..."
python3 - <<PYEOF2
import django, os
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'iot_monitor.settings')
django.setup()

from django.contrib.auth.models import User
from station.models import Station, DataTransmission, InterpolationTable

print(f"  Users:              {User.objects.count()}")
print(f"  Stations:           {Station.objects.count()}")
print(f"  DataTransmissions:  {DataTransmission.objects.count()}")
print(f"  InterpolationTables:{InterpolationTable.objects.count()}")
PYEOF2

# =============================================================================
# BƯỚC 8 — Copy media/
# =============================================================================
info "BƯỚC 8 — Media folder: $PROJECT_DIR/media/"
info "  Firmware files:            $(find "$PROJECT_DIR/media/firmware" -type f 2>/dev/null | wc -l) files"
info "  Interpolation CSV files:   $(find "$PROJECT_DIR/media/interpolation_tables" -type f 2>/dev/null | wc -l) files"
warn "Media folder đã sẵn sàng — không cần copy nếu chạy trên cùng máy."
warn "Nếu chuyển sang máy khác, hãy copy thư mục media/ sang server mới."

# =============================================================================
# HOÀN THÀNH
# =============================================================================
echo ""
echo "======================================================="
echo -e "${GREEN}  MIGRATION HOÀN THÀNH!${NC}"
echo "======================================================="
echo ""
echo "  Database:  MariaDB $DB_HOST:$DB_PORT/$DB_NAME"
echo "  Backup:    $BACKUP"
echo "  Fixture:   $FIXTURE"
echo ""
echo "  Để khởi động lại các service:"
echo "    - Celery worker & beat: khởi động lại để load DB mới"
echo "    - Daphne/Gunicorn: khởi động lại"
echo "    - MQTT listener: khởi động lại"
echo ""
echo "  Nếu cần rollback về SQLite:"
echo "    cp $BACKUP $LOCAL_SETTINGS"
echo ""
