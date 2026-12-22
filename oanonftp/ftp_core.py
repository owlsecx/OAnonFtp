from __future__ import annotations

from datetime import datetime
from ftplib import FTP, error_perm
from pathlib import Path
import json
import os

from .config import ANON_PASSWORDS, ANON_USERS, MAX_NAMES, PROJECT_NAME, TIMEOUT, VERSION

# ═══════════════════════════════════════════════════════════════
# FTP CORE  (connect, access card, report, CLI check)
# ═══════════════════════════════════════════════════════════════


def data_root() -> Path:
    env = os.environ.get("OANONFTP_HOME", "").strip()
    if env:
        root = Path(env)
    else:
        xdg = os.environ.get("XDG_DATA_HOME", "").strip()
        base = Path(xdg) if xdg else Path.home() / ".local" / "share"
        root = base / "oanonftp"
    root.mkdir(parents=True, exist_ok=True)
    try:
        os.chmod(root, 0o700)
    except OSError:
        pass
    return root


def parse_port(text) -> int:
    port = int(str(text).strip())
    if not 1 <= port <= 65535:
        raise ValueError("port out of range")
    return port


def _close(ftp: FTP) -> None:
    try:
        ftp.quit()
    except Exception:
        try:
            ftp.close()
        except Exception:
            pass


def _cmd(ftp: FTP, command: str) -> str:
    try:
        return ftp.sendcmd(command)
    except Exception as exc:
        return str(exc)


def list_names(ftp: FTP, limit: int = MAX_NAMES):
    """One directory level. Returns (names, truncated)."""
    names = []
    truncated = False
    try:
        for name in ftp.nlst():
            if name in (".", ".."):
                continue
            if len(names) >= limit:
                truncated = True
                break
            names.append(name)
    except Exception:
        return names, truncated, False
    return names, truncated, True


def access_card(ftp: FTP) -> dict:
    """Read-only picture of an already authenticated session."""
    banner = ""
    try:
        banner = ftp.getwelcome() or ""
    except Exception:
        banner = ""
    syst = _cmd(ftp, "SYST")
    feat = _cmd(ftp, "FEAT")
    try:
        pwd = ftp.pwd()
    except Exception as exc:
        pwd = str(exc)
    names, truncated, listable = list_names(ftp)
    feat_up = feat.upper()
    tls = ("AUTH TLS" in feat_up) or ("AUTH SSL" in feat_up)
    if listable and tls:
        verdict = "ANONYMOUS READ, TLS OFFERED"
    elif listable:
        verdict = "ANONYMOUS READ, PLAINTEXT ONLY"
    elif tls:
        verdict = "ANONYMOUS LOGIN, NOT LISTABLE, TLS OFFERED"
    else:
        verdict = "ANONYMOUS LOGIN, NOT LISTABLE, PLAINTEXT ONLY"
    return {
        "banner": banner.strip(),
        "syst": syst.strip(),
        "feat": feat.strip(),
        "pwd": pwd,
        "tls_offered": tls,
        "listable": listable,
        "names": names,
        "truncated": truncated,
        "verdict": verdict,
    }


def save_report(card: dict) -> str:
    folder = data_root() / "reports"
    folder.mkdir(parents=True, exist_ok=True)
    try:
        os.chmod(folder, 0o700)
    except OSError:
        pass
    stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    host = str(card.get("host", "host")).replace("/", "_")
    path = folder / f"oanonftp_{host}_{stamp}.json"
    path.write_text(json.dumps({**card, "password": "[REDACTED]"}, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    try:
        os.chmod(path, 0o600)
    except OSError:
        pass
    return str(path)


def scan_host(host: str, port: int) -> dict:
    """Try the anonymous set. On the first success, record the access card."""
    for user in ANON_USERS:
        for password in ANON_PASSWORDS:
            result = scan_host_one(host.strip(), port, user, password)
            if result["status"] == "fail":
                continue
            if result["status"] == "error":
                return {"ok": False, "error": result.get("error", ""), "found": None}
            return {"ok": True, "error": "", "found": result["card"]}
    return {"ok": True, "error": "", "found": None}


def card_lines(card: dict) -> list:
    lines = [
        f"Verdict     {card.get('verdict', '')}",
        f"User        {card.get('user', '')}",
        f"Directory   {card.get('pwd', '')}",
        f"System      {card.get('syst', '')}",
        f"TLS offered {'yes' if card.get('tls_offered') else 'no'}",
        f"Listable    {'yes' if card.get('listable') else 'no'}",
        f"Banner      {card.get('banner', '')}",
    ]
    names = card.get("names") or []
    if names:
        lines.append(f"Names       {len(names)}" + (" (capped)" if card.get("truncated") else ""))
    if card.get("report"):
        lines.append(f"Report      {card['report']}")
    return lines


def scan_host_one(host: str, port: int, user: str, password: str) -> dict:
    """One anonymous attempt. status is ok, fail, or error."""
    ftp = FTP()
    ftp.timeout = TIMEOUT
    try:
        ftp.connect(host, port, timeout=TIMEOUT)
        ftp.login(user, password)
    except error_perm:
        _close(ftp)
        return {"status": "fail"}
    except Exception as exc:
        _close(ftp)
        return {"status": "error", "error": str(exc)}
    try:
        card = access_card(ftp)
    finally:
        _close(ftp)
    card.update({
        "tool": PROJECT_NAME,
        "version": VERSION,
        "host": host,
        "port": port,
        "user": user,
        "password": password,
        "checked": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "wrote_files": False,
    })
    card["report"] = save_report(card)
    return {"status": "ok", "card": card}


def run_check(host: str, port: int) -> int:
    print(f"OAnonFtp {VERSION}  {host}:{port}")
    result = scan_host(host, port)
    if not result["ok"]:
        print(f"Connection error: {result['error']}")
        return 1
    card = result["found"]
    if not card:
        print("No anonymous access.")
        return 2
    for line in card_lines(card):
        print(line)
    return 0
