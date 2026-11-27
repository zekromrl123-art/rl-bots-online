#!/usr/bin/env python3
"""Puts each new version of RL Bots Online (RL Career Online until 27 Nov 2026) on this repository's Releases page.

Run by .github/workflows/mirror.yml every 10 minutes:
1. asks the relay (the address in this repository's relay.json, the one every copy of the app follows; else
   the secret RELAY, "host:port") which version it serves: its build time, size and SHA-256;
2. if this repository already has the release v<version> with its two files, stops there;
3. else fetches the file from the relay the way the app does (UDP, parts of 900 bytes), checks its size and
   SHA-256, publishes it as the release v<version> (marked latest) and keeps the five newest releases. The file
   goes up twice: RLCareerOnline.exe, what the copies already installed download (updater.RELEASES), and
   RLBotsOnline.exe, what people download since the game is called RL Bots Online.

The app trusts nothing from here: each copy checks what it downloads against the size and SHA-256 the relay
signs with its own key, and takes the relay's copy when they differ.

Python standard library only. The relay's address is never printed (the workflow's log is public).
"""

from __future__ import annotations

import base64
import hashlib
import itertools
import json
import os
import re
import socket
import sys
import time
import urllib.error
import urllib.request
from collections import deque
from pathlib import Path

MAGIC, PROTOCOL = b"RLCD", 1
REQUEST_SIZE, MAX_DATAGRAM = 600, 1400  # the relay answers no request shorter than its answer
PART = 900
WINDOW, RATE, WAIT, PATIENCE = 32, 400.0, 1.0, 30.0  # parts asked at once, a second, again after, give up after
MAX_SIZE = 64 * 1024 * 1024
KEEP = 5
ASSETS = ("RLCareerOnline.exe", "RLBotsOnline.exe")  # the installed copies' updaters', then people's (27 Nov 2026)
ASSET = ASSETS[-1]  # the one the notes and the links name
API, UPLOADS = "https://api.github.com", "https://uploads.github.com"
TAG = re.compile(r"v\d{12}")
MONTHS = ("Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec")
NOTICE = ("Fan project, not affiliated with Psyonix. Portions of the materials used are trademarks and/or copyrighted "
          "works of Epic Games, Inc. All rights reserved by Epic. This material is not official and is not endorsed by Epic.")


class Failure(Exception):
    """Why this run published nothing."""


class Gone(Failure):
    """The relay took a newer version while this one was being fetched: the next run takes it."""


# ---- the relay

def encode(message: dict, pad_to: int = 0) -> bytes:
    def pack(body: dict) -> bytes:
        return MAGIC + bytes([PROTOCOL]) + json.dumps(body, separators=(",", ":")).encode("utf-8")

    data = pack(message)
    if pad_to and len(data) < pad_to:
        bare = pack({**message, "pad": ""})
        data = pack({**message, "pad": " " * (pad_to - len(bare))})
    return data


def decode(data: bytes) -> dict | None:
    if data[: len(MAGIC)] != MAGIC or len(data) < len(MAGIC) + 2 or data[len(MAGIC)] != PROTOCOL:
        return None
    try:
        message = json.loads(data[len(MAGIC) + 1 :].decode("utf-8"))
    except (UnicodeDecodeError, ValueError):
        return None
    return message if isinstance(message, dict) else None


def pointer(path: Path) -> str | None:
    """"host:port" from relay.json (as the app reads it); None when there is no usable one."""
    try:
        value = json.loads(path.read_text(encoding="utf-8-sig"))
    except (OSError, ValueError):
        return None
    if not isinstance(value, dict):
        return None
    relay, port = value.get("relay"), value.get("control_port", 7700)
    if not isinstance(relay, str) or not relay.strip() or isinstance(port, bool) or not isinstance(port, int):
        return None
    return f"{relay.strip()}:{port}"


def relay_address(text: str) -> tuple[str, int]:
    host, _, port = text.strip().rpartition(":")
    if not host:
        host, port = text.strip(), "7700"
    try:
        return socket.gethostbyname(host), int(port)
    except (OSError, ValueError):
        raise Failure("RELAY is not a usable host:port.") from None


def ask_info(address: tuple[str, int], *, tries: int = 5, timeout: float = 2.0) -> dict:
    with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as link:
        link.settimeout(timeout)
        for rid in range(1, tries + 1):
            link.sendto(encode({"op": "upd_info", "rid": rid}, REQUEST_SIZE), address)
            deadline = time.monotonic() + timeout
            while time.monotonic() < deadline:
                try:
                    data, sender = link.recvfrom(65535)
                except (socket.timeout, TimeoutError):
                    break
                message = decode(data)
                if sender == address and message and message.get("op") == "upd" and message.get("rid") == rid:
                    return message
    raise Failure("The relay does not answer.")


def offered(info: dict) -> tuple[str, int, str] | None:
    """(version, size, sha) of the relay's answer; None when it serves none."""
    version, size, sha = info.get("version"), info.get("size"), info.get("sha")
    if version is None:
        return None
    if (not isinstance(version, str) or not re.fullmatch(r"\d{12}", version) or isinstance(size, bool)
            or not isinstance(size, int) or not 0 < size <= MAX_SIZE
            or not isinstance(sha, str) or not re.fullmatch(r"[0-9a-f]{64}", sha)):
        raise Failure("The relay's answer is not a version.")
    return version, size, sha


def fetch(address: tuple[str, int], version: str, size: int) -> bytes:
    count = -(-size // PART)
    chunks: list[bytes | None] = [None] * count
    waiting = deque(range(count))
    flying: dict[int, tuple[int, float]] = {}
    ids = itertools.count(100)
    done = 0
    with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as link:
        link.settimeout(0.02)
        heard = next_send = time.monotonic()
        while done < count:
            now = time.monotonic()
            if now - heard > PATIENCE:
                raise Failure(f"The relay stopped answering ({done} of {count} parts).")
            for rid, (part, sent) in list(flying.items()):
                if now - sent > WAIT:
                    del flying[rid]
                    waiting.appendleft(part)
            while waiting and len(flying) < WINDOW and now >= next_send:
                part = waiting.popleft()
                if chunks[part] is not None:
                    continue
                rid = next(ids)
                link.sendto(encode({"op": "upd_get", "rid": rid, "version": version, "part": part}, MAX_DATAGRAM), address)
                flying[rid] = (part, now)
                next_send = max(next_send, now - 0.05) + 1.0 / RATE
            try:
                data, sender = link.recvfrom(65535)
            except (socket.timeout, TimeoutError):
                continue
            message = decode(data) if sender == address else None
            entry = flying.pop(message.get("rid"), None) if message else None
            if entry is None:
                continue
            heard = time.monotonic()
            if message.get("op") == "upd_gone":
                raise Gone("The relay has a newer version now: the next run takes it.")
            part = entry[0]
            try:
                if message.get("op") != "upd_part" or message.get("version") != version or message.get("part") != part:
                    raise ValueError
                chunk = base64.b64decode(message.get("data"), validate=True)
            except (TypeError, ValueError):
                waiting.append(part)
                continue
            if chunks[part] is None:
                chunks[part] = chunk
                done += 1
    return b"".join(chunks)  # type: ignore[arg-type]


# ---- GitHub

def github(method: str, url: str, token: str, *, body: object = None, data: bytes | None = None,
           content_type: str | None = None) -> tuple[int, object]:
    headers = {"Authorization": f"Bearer {token}", "Accept": "application/vnd.github+json",
               "X-GitHub-Api-Version": "2022-11-28", "User-Agent": "rl-career-online-mirror"}
    if body is not None:
        data, content_type = json.dumps(body).encode("utf-8"), "application/json"
    if content_type:
        headers["Content-Type"] = content_type
    request = urllib.request.Request(url, data=data, method=method, headers=headers)
    try:
        with urllib.request.urlopen(request, timeout=600) as response:
            text = response.read()
            return response.status, (json.loads(text) if text else None)
    except urllib.error.HTTPError as error:
        text = error.read()
        try:
            return error.code, json.loads(text)
        except ValueError:
            return error.code, text.decode("utf-8", "replace")[:300]


def title(version: str) -> str:
    year, month, day, hour, minute = version[:4], int(version[4:6]), int(version[6:8]), version[8:10], version[10:12]
    return f"RL Bots Online, {day} {MONTHS[month - 1]} {year} {hour}:{minute} UTC"


def notes(size: int, sha: str) -> str:
    return (f"**Download `{ASSET}` below** (Windows). Copies already installed update themselves.\n\n"
            "First launch: if Windows says \"Windows protected your PC\", click **More info**, then **Run anyway** "
            "(the app is not code-signed).\n\n"
            f"- Size: {size:,} bytes\n- SHA-256: `{sha}`\n\n"
            "This is a beta: report bugs with **Settings > Report a bug** in the app.\n\n"
            f"{NOTICE}\n")


def prune(repo: str, token: str) -> None:
    """Keeps the KEEP newest of the releases this workflow made (the relay never serves an older one again)."""
    status, releases = github("GET", f"{API}/repos/{repo}/releases?per_page=100", token)
    if status != 200 or not isinstance(releases, list):
        return
    mine = sorted((release for release in releases if TAG.fullmatch(str(release.get("tag_name", "")))),
                  key=lambda release: release["tag_name"], reverse=True)
    for release in mine[KEEP:]:
        github("DELETE", f"{API}/repos/{repo}/releases/{release['id']}", token)
        github("DELETE", f"{API}/repos/{repo}/git/refs/tags/{release['tag_name']}", token)
        print(f"Removed the old release {release['tag_name']}.")


def publish(repo: str, token: str, version: str, size: int, sha: str, data: bytes, release: dict | None) -> str:
    tag = f"v{version}"
    if release is None:
        status, release = github("POST", f"{API}/repos/{repo}/releases", token,
                                 body={"tag_name": tag, "name": title(version), "body": notes(size, sha), "make_latest": "true"})
        if status != 201 or not isinstance(release, dict):
            raise Failure(f"The release could not be made: {status} {release}")
    urls = {}
    for name in ASSETS:
        there = [asset for asset in release.get("assets", []) if asset.get("name") == name]
        if any(complete(asset, size) for asset in there):
            urls[name] = str(there[0].get("browser_download_url"))
            continue
        for asset in there:  # a file left half way by an earlier run
            github("DELETE", f"{API}/repos/{repo}/releases/assets/{asset['id']}", token)
        status, asset = github("POST", f"{UPLOADS}/repos/{repo}/releases/{release['id']}/assets?name={name}", token,
                               data=data, content_type="application/octet-stream")
        if status != 201 or not isinstance(asset, dict) or asset.get("size") != size:
            raise Failure(f"{name} could not be put on the release: {status} {asset}")
        urls[name] = str(asset.get("browser_download_url"))
    github("PATCH", f"{API}/repos/{repo}/releases/{release['id']}", token, body={"make_latest": "true"})
    return urls[ASSET]


def complete(asset: dict, size: int) -> bool:
    """A file of a release fully put up, of the size the relay announced."""
    return asset.get("state") == "uploaded" and asset.get("size") == size


def main() -> int:
    repo, token = os.environ.get("GITHUB_REPOSITORY", ""), os.environ.get("GITHUB_TOKEN", "")
    relay = pointer(Path(__file__).resolve().parent.parent / "relay.json") or os.environ.get("RELAY", "")
    if not (repo and token and relay):
        print("GITHUB_REPOSITORY, GITHUB_TOKEN and a relay (relay.json or RELAY) are needed.")
        return 2
    try:
        address = relay_address(relay)
        version_info = offered(ask_info(address))
        if version_info is None:
            print("The relay serves no version yet.")
            return 0
        version, size, sha = version_info
        status, release = github("GET", f"{API}/repos/{repo}/releases/tags/v{version}", token)
        release = release if status == 200 and isinstance(release, dict) else None
        if release is not None and all(any(asset.get("name") == name and complete(asset, size) for asset in release.get("assets", []))
                                       for name in ASSETS):
            print(f"v{version} is on GitHub already.")
            return 0
        print(f"New version {version} ({size:,} bytes): fetching it from the relay...")
        started = time.monotonic()
        data = fetch(address, version, size)
        if len(data) != size or hashlib.sha256(data).hexdigest() != sha:
            raise Failure("The file fetched is not the one the relay announced.")
        print(f"Fetched and checked in {time.monotonic() - started:.0f} s.")
        print(f"Published: {publish(repo, token, version, size, sha, data, release)}")
        prune(repo, token)
        return 0
    except Gone as reason:
        print(reason)
        return 0
    except Failure as reason:
        print(reason)
        return 1
    except OSError as error:
        print(f"Network error: {error.strerror or type(error).__name__}.")
        return 1


if __name__ == "__main__":
    sys.exit(main())
