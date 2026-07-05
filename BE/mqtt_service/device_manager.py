"""
MQTT Device Manager — tạo/xóa client trên Mosquitto Dynamic Security Plugin.
Giao tiếp qua topic $CONTROL/dynamic-security/v1.
"""

import json
import logging
import secrets
import string
import threading

import paho.mqtt.client as mqtt
from django.conf import settings

logger = logging.getLogger("mqtt_service")

_lock = threading.Lock()


def _generate_device_password(length=16):
    alphabet = string.ascii_letters + string.digits + "!@#$%"
    return "".join(secrets.choice(alphabet) for _ in range(length))


def _send_command(commands, timeout=5):
    """
    Gửi command tới Dynamic Security Plugin qua MQTT.
    Trả về response dict hoặc None nếu timeout/lỗi.
    """
    broker = getattr(settings, "MQTT_BROKER", "10.140.222.156")
    port = getattr(settings, "MQTT_PORT", 1883)
    user = getattr(settings, "MQTT_USER", "admin")
    password = getattr(settings, "MQTT_PASS", "")

    result = {"response": None}
    event = threading.Event()

    def on_connect(client, userdata, flags, reason_code, properties):
        client.subscribe("$CONTROL/dynamic-security/v1/response", qos=1)

    def on_message(client, userdata, msg):
        try:
            result["response"] = json.loads(msg.payload.decode("utf-8"))
        except (json.JSONDecodeError, UnicodeDecodeError):
            result["response"] = None
        event.set()

    client = mqtt.Client(
        callback_api_version=mqtt.CallbackAPIVersion.VERSION2,
        client_id=f"django-device-mgr-{secrets.token_hex(4)}",
        clean_session=True,
        protocol=mqtt.MQTTv311,
    )
    client.username_pw_set(user, password)
    client.on_connect = on_connect
    client.on_message = on_message

    try:
        client.connect(broker, port, keepalive=10)
        client.loop_start()

        # Đợi subscribe xong
        event.wait(timeout=2)
        event.clear()

        payload = json.dumps({"commands": commands})
        client.publish("$CONTROL/dynamic-security/v1", payload, qos=1)

        event.wait(timeout=timeout)
    except Exception as e:
        logger.error("Lỗi gửi command Dynamic Security: %s", e)
    finally:
        client.loop_stop()
        client.disconnect()

    return result["response"]


def register_device(device_id, password):
    """
    Tạo MQTT client cho device trên broker với password chỉ định.
    Trả về True nếu thành công, False nếu thất bại.
    """
    commands = [
        {
            "command": "createClient",
            "username": device_id,
            "password": password,
            "groups": [{"groupname": "devices", "priority": -1}],
        }
    ]

    with _lock:
        resp = _send_command(commands)

    if resp:
        responses = resp.get("responses", [])
        if responses and responses[0].get("command") == "createClient":
            if "error" not in responses[0]:
                logger.info("Đã tạo MQTT client cho device %s", device_id)
                return True
            else:
                logger.error(
                    "Lỗi tạo MQTT client %s: %s",
                    device_id,
                    responses[0].get("error"),
                )
    else:
        logger.error("Không nhận được response từ Dynamic Security Plugin")

    return False


def delete_device(device_id):
    """Xóa MQTT client của device khỏi broker."""
    commands = [
        {
            "command": "deleteClient",
            "username": device_id,
        }
    ]

    with _lock:
        resp = _send_command(commands)

    if resp:
        responses = resp.get("responses", [])
        if responses and "error" not in responses[0]:
            logger.info("Đã xóa MQTT client cho device %s", device_id)
            return True
        else:
            error = responses[0].get("error", "unknown") if responses else "no response"
            logger.error("Lỗi xóa MQTT client %s: %s", device_id, error)
    else:
        logger.error("Không nhận được response từ Dynamic Security Plugin")

    return False


def disable_device(device_id):
    """Khóa device (disconnect ngay, không cho kết nối lại)."""
    commands = [
        {
            "command": "disableClient",
            "username": device_id,
        }
    ]

    with _lock:
        resp = _send_command(commands)

    if resp:
        logger.info("Đã disable MQTT client %s", device_id)
        return True
    return False


def enable_device(device_id):
    """Mở khóa device."""
    commands = [
        {
            "command": "enableClient",
            "username": device_id,
        }
    ]

    with _lock:
        resp = _send_command(commands)

    if resp:
        logger.info("Đã enable MQTT client %s", device_id)
        return True
    return False


def ensure_admin_acl():
    """
    Đảm bảo role 'super-admin' (của user admin) có quyền publish/subscribe
    trên station/#. Cần thiết vì default ACL publishClientSend = false.
    """
    ROLE_NAME = "super-admin"
    acl_entries = [
        {"acltype": "publishClientSend",  "topic": "station/#", "allow": True},
        {"acltype": "publishClientReceive", "topic": "station/#", "allow": True},
        {"acltype": "subscribePattern",   "topic": "station/#", "allow": True},
    ]
    cmds = [
        {"command": "addRoleACL", "rolename": ROLE_NAME, **acl}
        for acl in acl_entries
    ]
    with _lock:
        resp = _send_command(cmds)
    if resp:
        errors = [r.get("error") for r in resp.get("responses", []) if "error" in r]
        if errors:
            logger.debug("[ACL] admin ACL already set: %s", errors)
        else:
            logger.info("[ACL] Added %d ACL entries to '%s'", len(acl_entries), ROLE_NAME)
    return True


def _ensure_ack_in_role(role_name, priority=1):
    """Thêm publishClientSend station/%u/ack vào role nếu chưa có."""
    with _lock:
        resp = _send_command([{"command": "getRole", "rolename": role_name}])
    if not resp:
        return
    role_data = resp.get("responses", [{}])[0].get("data", {})
    acls = role_data.get("role", {}).get("acls", [])
    has_ack = any(
        a.get("acltype") == "publishClientSend" and "ack" in a.get("topic", "")
        for a in acls
    )
    if not has_ack:
        with _lock:
            _send_command([{
                "command": "addRoleACL",
                "rolename": role_name,
                "acltype": "publishClientSend",
                "topic": "station/%u/ack",
                "priority": priority,
                "allow": True,
            }])
        logger.info("[ACL] Added publishClientSend station/%%u/ack to role '%s'", role_name)
    else:
        logger.debug("[ACL] '%s' already has ack ACL", role_name)


def ensure_devices_group_acl():
    """
    Đảm bảo group 'devices' có đủ ACL để device publish/subscribe.

    Broker deploy có thể có các role riêng (device_publish priority 1,
    device_subscribe priority 2). Để tương thích, ta add ack vào
    device_publish (nếu có) VÀ vào device-role (fallback).

    %u = username = device_id
    """
    # ── Thêm ack vào device_publish nếu role đó tồn tại (priority 1) ──
    _ensure_ack_in_role("device_publish", priority=1)

    ROLE_NAME = "device-role"

    # Bước 1: Tạo role (nếu đã có thì ignore lỗi)
    create_role = [{"command": "createRole", "rolename": ROLE_NAME}]
    with _lock:
        resp = _send_command(create_role)
    if resp:
        r = resp.get("responses", [{}])[0]
        if "error" in r and "already exists" not in r.get("error", "").lower():
            logger.warning("[ACL] createRole error: %s", r.get('error'))

    # Bước 2: Thêm ACL entries cho role
    acl_entries = [
        {"acltype": "publishClientSend", "topic": "station/%u/data", "allow": True},
        {"acltype": "publishClientSend", "topic": "station/%u/status", "allow": True},
        {"acltype": "publishClientSend", "topic": "station/%u/config", "allow": True},
        {"acltype": "publishClientSend", "topic": "station/%u/ack", "allow": True},
        {"acltype": "publishClientReceive", "topic": "station/%u/config", "allow": True},
        {"acltype": "publishClientReceive", "topic": "station/%u/status", "allow": True},
        {"acltype": "publishClientReceive", "topic": "station/%u/cmd", "allow": True},
        {"acltype": "subscribeLiteral", "topic": "station/%u/config", "allow": True},
        {"acltype": "subscribeLiteral", "topic": "station/%u/status", "allow": True},
        {"acltype": "subscribeLiteral", "topic": "station/%u/cmd", "allow": True},
    ]
    add_acl_commands = []
    for acl in acl_entries:
        add_acl_commands.append({
            "command": "addRoleACL",
            "rolename": ROLE_NAME,
            **acl,
        })

    with _lock:
        resp = _send_command(add_acl_commands)
    if resp:
        errors = [r.get("error") for r in resp.get("responses", []) if "error" in r]
        if errors:
            logger.debug("[ACL] addRoleACL errors (may be duplicates): %s", errors)
        else:
            logger.info("[ACL] Added %d ACL entries to '%s'", len(acl_entries), ROLE_NAME)

    # Bước 3: Gán role cho group 'devices'
    add_group_role = [{
        "command": "addGroupRole",
        "groupname": "devices",
        "rolename": ROLE_NAME,
        "priority": -1,
    }]
    with _lock:
        resp = _send_command(add_group_role)
    if resp:
        r = resp.get("responses", [{}])[0]
        if "error" in r:
            logger.debug("[ACL] addGroupRole: %s (OK if already set)", r.get('error'))
        else:
            logger.info("[ACL] Role '%s' assigned to group 'devices'", ROLE_NAME)

    logger.info("[ACL] ensure_devices_group_acl() done")
    return True


def ensure_all_acl():
    """Thiết lập đầy đủ ACL cho cả admin và devices."""
    ensure_admin_acl()
    ensure_devices_group_acl()
