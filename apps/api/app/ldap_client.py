from __future__ import annotations

import re
from dataclasses import dataclass

from ldap3 import SUBTREE, Connection, Server
from ldap3.utils.conv import escape_filter_chars

from app.config import settings

USERNAME_RE = re.compile(r"^[A-Za-z0-9._-]+$")


class LdapAuthError(Exception):
    pass


def normalize_username(raw: str) -> str:
    username = raw.strip()
    slash = username.rfind("\\")
    if slash >= 0:
        username = username[slash + 1 :]
    return username.lower()


@dataclass
class LdapProfile:
    username: str
    display_name: str
    mail: str | None
    description: str
    office: str | None
    manager_username: str | None


def _first(entry, *names: str) -> str | None:
    for name in names:
        val = getattr(entry, name, None)
        if val is None:
            continue
        values = getattr(val, "values", None)
        if values:
            raw = values[0]
            text = raw.decode() if isinstance(raw, bytes) else str(raw)
            text = text.strip()
            if text:
                return text
    return None


def _username_from_dn(dn: str) -> str | None:
    if not dn:
        return None
    for part in dn.split(","):
        part = part.strip()
        if part.lower().startswith("cn="):
            return part[3:].strip()
    return None


def authenticate_ad(username: str, password: str) -> LdapProfile:
    username = normalize_username(username)
    if not USERNAME_RE.match(username):
        raise LdapAuthError("username tidak valid")
    if not password:
        raise LdapAuthError("password wajib")
    if not settings.ad_base_dn:
        raise LdapAuthError("AD_BASE_DN belum diisi")

    server = Server(settings.ad_host, port=settings.ad_port, get_info=None)
    bind_dn = f"{settings.ad_domain}\\{username}"
    conn = Connection(server, user=bind_dn, password=password, auto_bind=False, receive_timeout=8)
    try:
        if not conn.bind():
            raise LdapAuthError("credential LDAP salah")

        filt = f"(sAMAccountName={escape_filter_chars(username)})"
        attrs = [
            "sAMAccountName",
            "description",
            "displayName",
            "mail",
            "telephoneNumber",
            "physicalDeliveryOfficeName",
            "manager",
        ]
        ok = conn.search(settings.ad_base_dn, filt, SUBTREE, attributes=attrs, size_limit=1)
        if not ok or not conn.entries:
            raise LdapAuthError("user tidak ditemukan di AD")

        entry = conn.entries[0]
        description = _first(entry, "description")
        display_name = _first(entry, "displayName") or username
        mail = _first(entry, "mail")
        office = _first(entry, "physicalDeliveryOfficeName")
        manager_dn = _first(entry, "manager")
        if not description:
            raise LdapAuthError("user tidak memiliki description, hubungi IT")

        manager_username = None
        if manager_dn:
            mgr_ok = conn.search(
                manager_dn,
                "(objectClass=*)",
                attributes=["sAMAccountName"],
                size_limit=1,
            )
            if mgr_ok and conn.entries:
                manager_username = _first(conn.entries[0], "sAMAccountName")
            if not manager_username:
                manager_username = _username_from_dn(manager_dn)

        return LdapProfile(
            username=username,
            display_name=display_name,
            mail=mail,
            description=description,
            office=office,
            manager_username=manager_username.lower() if manager_username else None,
        )
    finally:
        try:
            conn.unbind()
        except Exception:
            pass
