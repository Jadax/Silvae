#!/usr/bin/env python3
"""Silvae Reddit code bot.

Watches Reddit chat DMs, chat requests and comment replies for people asking for a
Silvae Plus code and replies with one lifetime code per person. It explains that the
code is for testing and asks for honest feedback. No review is ever requested.

How it works
------------
The bot drives the user's own logged-in Chrome through the Browser MCP daemon. It
spawns the Browser MCP thin server from the npx cache and speaks MCP over stdio, so
there is no Reddit password, cookie or API key in this repo. Chat threads are read
from Reddit Chat's local store (IndexedDB, read only) and messages are sent through
the normal chat UI, exactly like a person typing. Comment replies are read and
answered with the classic Reddit web endpoints from the logged-in page.

Files (kept outside the repo, in Documents/Astraiva/promo-codes by default)
--------------------------------------------------------------------------
silvae-plus-lifetime-launch-2026-12-31.csv   code pool (read only, never edited)
silvae-reddit-ledger.json                    who got which code
silvae-reddit-bot-state.json                 baseline, processed ids, daily counts
silvae-reddit-bot-status.json                last run summary
silvae-reddit-bot.log                        plain text log (codes are never logged)

Usage
-----
  python scripts/reddit_code_bot.py --once              one pass (scheduled task runs this)
  python scripts/reddit_code_bot.py --once --dry-run    read only, say what it would do
  python scripts/reddit_code_bot.py --report            ledger and status summary
  python scripts/reddit_code_bot.py --selftest          offline checks of rules and copy

Rules
-----
- One code per Reddit username, ever. Codes are never posted in public comments.
- Only replies to people who ask for a code (DM, chat request or comment reply).
- Skips bots, deleted accounts, group chats and messages from before the baseline.
- At most 5 sends per pass and 25 per day. A lock file stops overlapping runs.
- If a send is not confirmed, the code stays reserved and the run is flagged for a
  human check instead of risking a duplicate.
"""

from __future__ import annotations

import argparse
import csv
import datetime as dt
import json
import os
import re
import shutil
import subprocess
import sys
import threading
import time
import urllib.parse
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

# --------------------------------------------------------------------------------------
# Configuration
# --------------------------------------------------------------------------------------

DEFAULT_VAULT = Path.home() / "Documents" / "Astraiva" / "promo-codes"
CODES_FILENAME = "silvae-plus-lifetime-launch-2026-12-31.csv"
LEDGER_FILENAME = "silvae-reddit-ledger.json"
STATE_FILENAME = "silvae-reddit-bot-state.json"
STATUS_FILENAME = "silvae-reddit-bot-status.json"
LOG_FILENAME = "silvae-reddit-bot.log"
LOCK_FILENAME = "silvae-reddit-bot.lock"

REDDIT = "https://www.reddit.com"
CHAT_URL = REDDIT + "/chat"
REQUESTS_URL = REDDIT + "/chat/requests"
MY_USERNAME = "jadax"

MAX_PER_PASS = 5
MAX_PER_DAY = 25
LOCK_STALE_SECONDS = 15 * 60
CHAT_BOOT_WAIT_MS = 9000
ROOM_WAIT_MS = 6000

# --------------------------------------------------------------------------------------
# Copy. Human, plain, no em dashes, no hype. Never asks for a review.
# --------------------------------------------------------------------------------------

CODE_MESSAGES = [
    (
        "hey, here you go: {code}\n\n"
        "redeem it in the Play Store app under Payments & subscriptions > Redeem code "
        "(if that doesn't work, pick the lifetime plan in Silvae and tap Redeem code on the "
        "Google Play payment screen).\n\n"
        "it's a free lifetime code, so unlimited photo IDs. it's a test code, so no need to "
        "write a review or anything, just tell me if something breaks or looks off.\n\n"
        "Tushant (the dev)"
    ),
    (
        "hey, got one for you: {code}\n\n"
        "redeem it in the Play Store app: profile pic > Payments & subscriptions > Redeem code. "
        "if it doesn't show up there, pick the lifetime plan in Silvae and tap Redeem code on "
        "the Google Play payment screen.\n\n"
        "that's lifetime Plus, so unlimited photo IDs. it's a test code, so just tell me if "
        "anything breaks or feels off. no review needed, honestly I just want to know if it "
        "works for you. Tushant"
    ),
]

FOLLOWUP_MESSAGE = (
    "hey, I sent you a code in this chat earlier. did it come through? if it won't redeem, "
    "tell me what it says and I'll sort it out."
)

COMMENT_ALREADY_SERVED = (
    "sent you a code in chat earlier. if it didn't come through, dm me and I'll sort it out."
)

COMMENT_REPLY_AFTER_DM = (
    "just sent you a chat message with a code. let me know how it goes"
)

NEEDS_HUMAN_NOTE = (
    "Someone asked for a code but the bot could not send one. Check Reddit manually."
)

# A request must look like a person asking for a code. Keep it generous but specific so
# random replies ("love the app", "thanks") are left alone.
_CODE_WORDS = re.compile(r"\b(code|codes|promo|coupon|voucher|key|licen[cs]e)\b", re.I)
_PLUS_WORDS = re.compile(r"\b(plus|premium|pro)\b", re.I)
_ASK_WORDS = re.compile(
    r"\b(try|test|testing|get|send|share|want|need|please|pls|available|left|unlock|"
    r"dm|pm|message|me|one|any|still)\b",
    re.I,
)
_SEND_ONE = re.compile(r"\b(send|share|dm|pm|give|pass)\b.{0,40}\b(one|it|me|code)\b", re.I)
_BARE_YES = re.compile(
    r"^\s*(yes|yeah|yep|please|pls|me|me please|yes please|yes pls|sure|ok|okay|"
    r"could i|can i|i'd like one|i would like one|interested)\s*[!.?]*\s*$",
    re.I,
)
_INTERESTED = re.compile(
    r"^\s*(i'?m\s+|i am\s+)?(very\s+|really\s+|definitely\s+)?interested\b.{0,80}$", re.I | re.S
)
_BOT_NAMES = {
    "automoderator",
    "playscraper-bot",
    "sticky-pro",
    "reddit",
    "[deleted]",
    "remindmebot",
}
_NO_CODE = re.compile(
    r"\bno\s+(plus|pro|promo|test)?\s*codes?\b|\b(no thanks|no thank you|not interested|"
    r"don'?t need|do not need|no need)\b",
    re.I,
)
# The Reddit account is shared with other Astraiva apps, so chat DMs only count as Silvae
# requests when they mention plants or Silvae. Comments on our Silvae posts do not need this.
_SILVAE_CONTEXT = re.compile(
    r"\b(silvae|plant|plants|leaf|leaves|watering|water|soil|pot|pots|garden|gardening|"
    r"photo\s*id|plant\s*id|identify|identification|doctor|grow|growing|houseplant|houseplants|"
    r"monstera|pothos|succulent|succulents|cactus|fern|orchid|aloe|philodendron|calathea|"
    r"dracaena|ficus|snake\s?plant|peace\s?lily|ZZ\s?plant)\b",
    re.I,
)


def is_code_request(text: str, need_context: bool = False) -> bool:
    """True when a message reads like someone asking for a Silvae Plus code."""
    if not text:
        return False
    t = text.strip()[:800]
    if _NO_CODE.search(t):
        return False
    if need_context and not _SILVAE_CONTEXT.search(t):
        return False
    if len(t) > 600 and not _CODE_WORDS.search(t[:600]):
        return False
    if _CODE_WORDS.search(t):
        # "the code in the repo is broken" is feedback, not a request. Ask for intent
        # only when the message is long and has no asking tone.
        if len(t) < 180 or _ASK_WORDS.search(t) or "?" in t:
            return True
    if _PLUS_WORDS.search(t) and _ASK_WORDS.search(t):
        return True
    if _SEND_ONE.search(t):
        return True
    if _BARE_YES.match(t) or _INTERESTED.match(t):
        return True
    return False


def is_bot_like(username: str) -> bool:
    n = (username or "").strip().lower()
    if not n or n in _BOT_NAMES:
        return True
    if "modteam" in n or n.startswith("automod"):
        return True
    return n.endswith("bot") or n.endswith("-bot") or n.endswith("_bot")


def build_code_message(code: str, username: str) -> str:
    """Pick one of the human templates. The choice is stable per username."""
    idx = sum(ord(c) for c in username.lower()) % len(CODE_MESSAGES)
    return CODE_MESSAGES[idx].format(code=code)


# --------------------------------------------------------------------------------------
# Logging and small file helpers
# --------------------------------------------------------------------------------------


def now_iso() -> str:
    return dt.datetime.now().astimezone().isoformat(timespec="seconds")


def now_ms() -> int:
    return int(time.time() * 1000)


def read_json(path: Path, default: Any) -> Any:
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except FileNotFoundError:
        return default
    except Exception:
        return default


def write_json(path: Path, data: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(path.suffix + ".tmp")
    tmp.write_text(json.dumps(data, indent=2, ensure_ascii=False), encoding="utf-8")
    tmp.replace(path)


class Logger:
    def __init__(self, path: Path, echo: bool = True, dry_run: bool = False):
        self.path = path
        self.echo = echo
        self.dry_run = dry_run
        self.lines: list[str] = []

    def __call__(self, level: str, message: str) -> None:
        stamp = dt.datetime.now().astimezone().strftime("%Y-%m-%d %H:%M:%S")
        prefix = "DRY " if self.dry_run else ""
        line = f"{stamp} [{prefix}{level}] {message}"
        self.lines.append(line)
        if self.echo:
            print(line, flush=True)
        try:
            self.path.parent.mkdir(parents=True, exist_ok=True)
            with self.path.open("a", encoding="utf-8") as fh:
                fh.write(line + "\n")
        except Exception:
            pass


# --------------------------------------------------------------------------------------
# Browser MCP client (stdio JSON-RPC to the Browser MCP thin server)
# --------------------------------------------------------------------------------------


def find_mcp_index() -> str:
    env = os.environ.get("BROWSER_MCP_INDEX")
    if env and Path(env).exists():
        return env
    roots = [
        Path(os.environ.get("LOCALAPPDATA", "")) / "npm-cache" / "_npx",
        Path.home() / "AppData" / "Local" / "npm-cache" / "_npx",
        Path.home() / ".npm" / "_npx",
    ]
    hits: list[Path] = []
    for root in roots:
        if root.exists():
            hits.extend(root.glob("*/node_modules/@browsermcp/mcp/dist/index.js"))
    if not hits:
        raise RuntimeError(
            "Browser MCP thin server not found. Run 'npx -y @browsermcp/mcp@latest' once "
            "or set BROWSER_MCP_INDEX to .../@browsermcp/mcp/dist/index.js"
        )
    hits.sort(key=lambda p: p.stat().st_mtime, reverse=True)
    return str(hits[0])


@dataclass
class ToolResult:
    ok: bool
    text: str


class BrowserMCP:
    """One Browser MCP connection. Opens its own tab, closes it on exit."""

    def __init__(self, timeout: float = 150.0):
        self.timeout = timeout
        self.node = shutil.which("node") or "node"
        self.index = find_mcp_index()
        self.proc: subprocess.Popen[str] | None = None
        self._id = 0
        self._lock = threading.Lock()
        self._waiters: dict[int, dict[str, Any]] = {}
        self._reader: threading.Thread | None = None
        self.tab_id: str | None = None
        self.log: list[str] = []

    # -- transport ----------------------------------------------------------------
    def __enter__(self) -> "BrowserMCP":
        self.start()
        return self

    def __exit__(self, *exc: object) -> None:
        self.close()

    def start(self) -> None:
        env = os.environ.copy()
        env.setdefault("NO_COLOR", "1")
        self.proc = subprocess.Popen(
            [self.node, self.index],
            stdin=subprocess.PIPE,
            stdout=subprocess.PIPE,
            stderr=subprocess.DEVNULL,
            text=True,
            encoding="utf-8",
            errors="replace",
            bufsize=1,
            env=env,
        )
        self._reader = threading.Thread(target=self._read_loop, daemon=True)
        self._reader.start()
        self._request(
            "initialize",
            {
                "protocolVersion": "2024-11-05",
                "capabilities": {},
                "clientInfo": {"name": "silvae-reddit-code-bot", "version": "1.0"},
            },
            timeout=30,
        )
        self._notify("notifications/initialized", {})

    def _read_loop(self) -> None:
        assert self.proc is not None and self.proc.stdout is not None
        for line in self.proc.stdout:
            line = line.strip()
            if not line:
                continue
            try:
                msg = json.loads(line)
            except Exception:
                continue
            mid = msg.get("id")
            if mid is not None and mid in self._waiters:
                with self._lock:
                    waiter = self._waiters.pop(mid)
                waiter["result"] = msg
                waiter["event"].set()

    def _send(self, payload: dict[str, Any]) -> None:
        assert self.proc is not None and self.proc.stdin is not None
        self.proc.stdin.write(json.dumps(payload) + "\n")
        self.proc.stdin.flush()

    def _notify(self, method: str, params: dict[str, Any]) -> None:
        self._send({"jsonrpc": "2.0", "method": method, "params": params})

    def _request(self, method: str, params: dict[str, Any], timeout: float | None = None) -> dict[str, Any]:
        with self._lock:
            self._id += 1
            mid = self._id
            waiter = {"event": threading.Event(), "result": None}
            self._waiters[mid] = waiter
        self._send({"jsonrpc": "2.0", "id": mid, "method": method, "params": params})
        if not waiter["event"].wait(timeout or self.timeout):
            with self._lock:
                self._waiters.pop(mid, None)
            raise TimeoutError(f"Browser MCP did not answer {method} in time")
        result = waiter["result"]
        if "error" in result:
            raise RuntimeError(f"Browser MCP error: {result['error']}")
        return result.get("result", {})

    def close(self) -> None:
        try:
            if self.tab_id:
                self.run(f"tab close {self.tab_id}", timeout=15)
        except Exception:
            pass
        if self.proc is not None:
            try:
                self.proc.terminate()
                self.proc.wait(timeout=5)
            except Exception:
                try:
                    self.proc.kill()
                except Exception:
                    pass
            self.proc = None

    # -- tool calls ---------------------------------------------------------------
    def run(self, commands: str, timeout: float | None = None) -> ToolResult:
        """Run one or more Browser MCP command lines and return the combined text."""
        try:
            res = self._request(
                "tools/call",
                {"name": "browser", "arguments": {"commands": commands}},
                timeout=timeout or self.timeout,
            )
        except Exception as exc:  # timeout, dead process
            return ToolResult(False, f"browser tool failed: {exc}")
        parts = res.get("content") or []
        text = "\n".join(p.get("text", "") for p in parts if isinstance(p, dict))
        ok = not res.get("isError", False)
        if "✗" in text:
            ok = False
        self.log.append(text)
        if ok and commands.startswith("tab new"):
            m = re.search(r"tab (\d+)", text)
            if m and self.tab_id is None:
                self.tab_id = m.group(1)
        return ToolResult(ok, text)

    def open_tab(self, url: str, wait_ms: int = CHAT_BOOT_WAIT_MS) -> ToolResult:
        r = self.run(f"tab new {url}")
        if not r.ok:
            return r
        if wait_ms:
            self.run(f"wait {wait_ms}", timeout=60)
        return ToolResult(True, r.text)

    def goto(self, url: str, wait_ms: int = 4000) -> ToolResult:
        r = self.run(f"goto {url}")
        if r.ok and wait_ms:
            self.run(f"wait {wait_ms}", timeout=60)
        return r

    def eval_json(self, js: str, timeout: float | None = None) -> Any:
        """Run a JS function or IIFE in the page and parse its JSON return value."""
        single = " ".join(line.strip() for line in js.strip().splitlines())
        # Verbatim eval keeps backslashes intact, so only single quotes need care.
        escaped = single.replace("'", "\\'")
        res = self.run(f"eval '{escaped}'", timeout=timeout or self.timeout)
        if not res.ok:
            raise RuntimeError(f"eval failed: {res.text[-400:]}")
        for line in reversed(res.text.splitlines()):
            line = line.strip()
            if line.startswith("{") or line.startswith("["):
                try:
                    return json.loads(line)
                except Exception:
                    continue
        raise RuntimeError(f"eval returned no JSON: {res.text[-300:]}")


# --------------------------------------------------------------------------------------
# Page scripts (all single-quote free; the client escapes any that slip in)
# --------------------------------------------------------------------------------------

CHAT_STATE_JS = r"""
async () => {
  const __args = __ARGS__;
  const db = await new Promise((res, rej) => { const r = indexedDB.open("reddit-chat-store"); r.onsuccess = () => res(r.result); r.onerror = () => rej(r.error); });
  const getAll = (s) => new Promise((res) => { const q = db.transaction([s], "readonly").objectStore(s).getAll(); q.onsuccess = () => res(q.result); });
  const getKeys = (s) => new Promise((res) => { const q = db.transaction([s], "readonly").objectStore(s).getAllKeys(); q.onsuccess = () => res(q.result); });
  const me = (localStorage.getItem("chat:matrix-user-id") || "").replace(/"/g, "");
  const rooms = await getAll("rooms");
  const sk = await getKeys("room_state"), sv = await getAll("room_state");
  const tk = await getKeys("room_timeline"), tv = await getAll("room_timeline");
  const members = {};
  for (let i = 0; i < sk.length; i++) {
    const k = sk[i];
    if (Array.isArray(k) && k[1] === "m.room.member") {
      const ev = sv[i]; const c = ev && ev.content && ev.content.content;
      if (!c) continue;
      (members[k[0]] || (members[k[0]] = [])).push({ id: k[2], name: c.displayname || "", membership: c.membership || "" });
    }
  }
  const timelines = {};
  for (let i = 0; i < tk.length; i++) {
    const k = tk[i];
    if (!Array.isArray(k)) continue;
    const ev = tv[i]; if (!ev) continue;
    const c = ev.content || {};
    if (c.type !== "m.room.message") continue;
    (timelines[k[0]] || (timelines[k[0]] = [])).push({ seq: ev.seq_id != null ? ev.seq_id : k[3], sender: ev.sender_id || c.sender || "", body: String((c.content && c.content.body) || "").slice(0, 400), ts: c.origin_server_ts || ev.origin_server_ts || 0, id: c.event_id || "" });
  }
  const out = [];
  const joined = {};
  for (const r of rooms) {
    const mem = (members[r.room_id] || []).filter(m => m.membership !== "leave");
    const others = mem.filter(m => m.id !== me);
    if (others.length !== 1) continue;
    if (r.membership === "join" && others[0].name) joined[others[0].name.toLowerCase()] = r.room_id;
    const t = (timelines[r.room_id] || []).sort((a, b) => (a.seq || 0) - (b.seq || 0));
    if (!t.length) continue;
    let lastMine = -1;
    for (let i = 0; i < t.length; i++) if (t[i].sender === me) lastMine = i;
    if (lastMine === t.length - 1) continue;
    const pending = t.slice(lastMine + 1).filter(m => m.sender !== me).map(m => ({ seq: m.seq, id: m.id, ts: m.ts, body: m.body.slice(0, 300) }));
    if (!pending.length) continue;
    const newest = pending[pending.length - 1];
    if ((newest.ts || 0) < (__args.since_ms || 0)) continue;
    out.push({ room: r.room_id, membership: r.membership || "", other: others[0].name || "", pending: pending.slice(-3) });
  }
  return { me: me, rooms: out, joined: joined, total_rooms: rooms.length };
}
"""

INBOX_JS = r"""
async () => {
  const __args = __ARGS__;
  const meR = await fetch("/api/me.json", { credentials: "include" });
  const me = meR.ok ? await meR.json() : null;
  const inbox = await (await fetch("/message/inbox.json?limit=100&raw_json=1", { credentials: "include" })).json();
  const items = ((inbox.data && inbox.data.children) || []).filter(c => (c.data.created_utc || 0) >= (__args.since_s || 0)).map(c => ({ kind: c.kind, id: c.data.id, name: c.data.name || "", author: c.data.author || "", body: String(c.data.body || "").slice(0, 500), subject: c.data.subject || "", subreddit: c.data.subreddit || "", created: c.data.created_utc || 0, was_comment: !!c.data.was_comment, parent_id: c.data.parent_id || "", link_id: c.data.link_id || "" }));
  return { me: me && me.data ? me.data.name : "", items: items };
}
"""

FIND_MESSAGE_JS = r"""
async () => {
  const __args = __ARGS__;
  const db = await new Promise((res, rej) => { const r = indexedDB.open("reddit-chat-store"); r.onsuccess = () => res(r.result); r.onerror = () => rej(r.error); });
  const getAll = (s) => new Promise((res) => { const q = db.transaction([s], "readonly").objectStore(s).getAll(); q.onsuccess = () => res(q.result); });
  const getKeys = (s) => new Promise((res) => { const q = db.transaction([s], "readonly").objectStore(s).getAllKeys(); q.onsuccess = () => res(q.result); });
  const me = (localStorage.getItem("chat:matrix-user-id") || "").replace(/"/g, "");
  const sk = await getKeys("room_state"), sv = await getAll("room_state");
  const tk = await getKeys("room_timeline"), tv = await getAll("room_timeline");
  const names = {};
  for (let i = 0; i < sk.length; i++) {
    const k = sk[i];
    if (Array.isArray(k) && k[1] === "m.room.member" && k[2] !== me) {
      const c = sv[i] && sv[i].content && sv[i].content.content;
      if (c && c.displayname) names[k[0]] = c.displayname;
    }
  }
  const timeline = {};
  for (let i = 0; i < tk.length; i++) {
    const k = tk[i];
    if (!Array.isArray(k)) continue;
    const ev = tv[i]; if (!ev) continue;
    const c = ev.content || {};
    if (c.type !== "m.room.message") continue;
    const body = String((c.content && c.content.body) || "");
    if (body.indexOf(__args.marker) === -1) continue;
    const sender = ev.sender_id || c.sender || "";
    timeline[k[0]] = { sender: sender, mine: sender === me, ts: c.origin_server_ts || ev.origin_server_ts || 0 };
  }
  const hits = [];
  for (const room of Object.keys(timeline)) {
    const n = (names[room] || "").toLowerCase();
    if (n === __args.username.toLowerCase()) hits.push({ room: room, mine: timeline[room].mine, ts: timeline[room].ts });
  }
  return { found: hits.length > 0, hits: hits };
}
"""

COMMENT_REPLY_JS = r"""
async () => {
  const __args = __ARGS__;
  const meR = await fetch("/api/me.json", { credentials: "include" });
  const me = await meR.json();
  const body = new URLSearchParams({ api_type: "json", uh: me.data.modhash, thing_id: "t1_" + __args.id, text: __args.text });
  const r = await fetch("/api/comment", { method: "POST", credentials: "include", headers: { "Content-Type": "application/x-www-form-urlencoded" }, body: body.toString() });
  const t = await r.text();
  let j = null; try { j = JSON.parse(t); } catch (e) {}
  const json = j && j.json ? j.json : null;
  const errors = json && json.errors ? json.errors : null;
  const things = json && json.data && json.data.things ? json.data.things : null;
  return { ok: r.status === 200 && errors && errors.length === 0, status: r.status, errors: errors, id: things && things[0] && things[0].data ? things[0].data.id : null, raw: j ? null : t.slice(0, 200) };
}
"""


def with_args(js: str, args: dict[str, Any]) -> str:
    return js.replace("__ARGS__", json.dumps(args, ensure_ascii=False))


# --------------------------------------------------------------------------------------
# Ledger, state, codes
# --------------------------------------------------------------------------------------


def load_codes(codes_path: Path) -> list[str]:
    with codes_path.open("r", encoding="utf-8-sig", newline="") as fh:
        rows = list(csv.reader(fh))
    codes: list[str] = []
    for row in rows[1:]:
        if row and row[0].strip():
            codes.append(row[0].strip())
    return codes


def load_ledger(path: Path) -> dict[str, Any]:
    data = read_json(path, {})
    if not isinstance(data, dict) or "users" not in data:
        data = {"users": {}}
    return data


def used_codes(ledger: dict[str, Any]) -> set[str]:
    out: set[str] = set()
    for rec in ledger.get("users", {}).values():
        code = rec.get("code")
        if code and rec.get("status") in ("reserved", "sent", "uncertain"):
            out.add(code)
    return out


def next_free_code(codes: list[str], ledger: dict[str, Any]) -> str | None:
    used = used_codes(ledger)
    for c in codes:
        if c not in used:
            return c
    return None


def codes_left(codes: list[str], ledger: dict[str, Any]) -> int:
    used = used_codes(ledger)
    return sum(1 for c in codes if c not in used)


def load_state(path: Path) -> dict[str, Any]:
    data = read_json(path, None)
    if not isinstance(data, dict):
        ts_ms = now_ms()
        data = {
            "version": 1,
            "activated_at": now_iso(),
            "since_ms": ts_ms,
            "since_s": ts_ms // 1000,
            "processed_chat": [],
            "processed_inbox": [],
            "daily": {"date": dt.date.today().isoformat(), "sent": 0},
            "runs": 0,
            "sent_total": 0,
            "needs_human": [],
        }
    data.setdefault("processed_chat", [])
    data.setdefault("processed_inbox", [])
    data.setdefault("daily", {"date": dt.date.today().isoformat(), "sent": 0})
    data.setdefault("needs_human", [])
    data.setdefault("fail_counts", {})
    return data


def trim_list(items: list[Any], limit: int = 800) -> list[Any]:
    if len(items) > limit:
        return items[-limit:]
    return items


# --------------------------------------------------------------------------------------
# Request model
# --------------------------------------------------------------------------------------


@dataclass
class Request:
    kind: str  # chat | invite | comment
    username: str
    body: str
    msg_id: str
    ts_ms: int
    room: str = ""
    extra: dict[str, Any] = field(default_factory=dict)


def room_url(room_id: str) -> str:
    return REDDIT + "/chat/room/" + urllib.parse.quote(room_id, safe="!")


def collect_requests(
    chat: dict[str, Any], inbox: dict[str, Any], state: dict[str, Any]
) -> tuple[list[Request], list[tuple[str, str, str]]]:
    """Return (requests that ask for a code, ignored items (channel, key, who))."""
    since_ms = int(state.get("since_ms", 0))
    since_s = int(state.get("since_s", 0))
    processed_chat = set(state.get("processed_chat", []))
    processed_inbox = set(state.get("processed_inbox", []))

    found: list[Request] = []
    ignored: list[tuple[str, str, str]] = []
    me = (chat.get("me") or "").strip() or "jadax"

    for r in chat.get("rooms", []):
        if r.get("other", "").lower() == me.lower():
            continue
        username = (r.get("other") or "").strip()
        if not username or is_bot_like(username):
            continue
        room = r.get("room") or ""
        membership = r.get("membership") or ""
        if membership not in ("join", "invite"):
            continue
        pending = r.get("pending") or []
        if not pending:
            continue
        latest = pending[-1]
        ts = int(latest.get("ts") or 0)
        if ts < since_ms:
            continue
        key = f"{room}|{latest.get('id') or latest.get('seq')}"
        if key in processed_chat:
            continue
        text = " ".join((m.get("body") or "") for m in pending).strip()
        if not text:
            ignored.append(("chat", key, username))
            continue
        if is_code_request(text, need_context=True):
            found.append(
                Request(
                    kind="invite" if membership == "invite" else "chat",
                    username=username,
                    body=text,
                    msg_id=key,
                    ts_ms=ts,
                    room=room,
                )
            )
        else:
            ignored.append(("chat", key, username))

    for it in inbox.get("items", []):
        author = (it.get("author") or "").strip()
        if not author or is_bot_like(author) or author.lower() == MY_USERNAME.lower() or author.lower() == me.lower():
            continue
        created = int(it.get("created") or 0)
        if created < since_s:
            continue
        key = it.get("name") or f"{it.get('kind')}_{it.get('id')}"
        if key in processed_inbox:
            continue
        body = (it.get("body") or "").strip()
        if not body:
            continue
        if is_code_request(body):
            found.append(
                Request(
                    kind="comment",
                    username=author,
                    body=body,
                    msg_id=key,
                    ts_ms=created * 1000,
                    extra={
                        "item_kind": it.get("kind") or "t1",
                        "item_id": it.get("id") or "",
                        "was_comment": bool(it.get("was_comment")),
                        "subject": it.get("subject") or "",
                        "subreddit": it.get("subreddit") or "",
                    },
                )
            )
        else:
            ignored.append(("inbox", key, author))

    found.sort(key=lambda q: q.ts_ms)
    return found, ignored


# --------------------------------------------------------------------------------------
# UI actions
# --------------------------------------------------------------------------------------


def ui_fill_composer(b: BrowserMCP, text: str, attempts: int = 4) -> ToolResult:
    quoted = json.dumps(text, ensure_ascii=False)
    last = ToolResult(False, "")
    for attempt in range(attempts):
        res = b.run("fill getByRole('textbox', { name: 'Write message' }) " + quoted, timeout=45)
        if res.ok:
            return res
        last = res
        b.run("wait 2500", timeout=30)
    return last


def ui_click_send(b: BrowserMCP) -> ToolResult:
    b.run("wait 700", timeout=30)
    return b.run("click getByRole('button', { name: 'Send message' })", timeout=45)


def verify_sent(b: BrowserMCP, username: str, marker: str) -> tuple[bool, dict[str, Any]]:
    js = with_args(FIND_MESSAGE_JS, {"username": username, "marker": marker})
    for attempt in range(3):
        try:
            info = b.eval_json(js, timeout=45)
            if info.get("found"):
                hits = [h for h in info.get("hits", []) if h.get("mine")]
                if hits:
                    return True, {"room": hits[0].get("room")}
        except Exception as exc:
            info = {"error": str(exc)}
        if attempt == 0:
            b.run("wait 2500", timeout=30)
        elif attempt == 1:
            b.goto(CHAT_URL, CHAT_BOOT_WAIT_MS)
    return False, {"last": info}


def send_on_current_room(b: BrowserMCP, username: str, text: str, marker: str) -> tuple[str, dict[str, Any]]:
    """Fill and send in the room that is already open. Returns sent|failed|uncertain."""
    filled = ui_fill_composer(b, text)
    if not filled.ok:
        return "failed", {"stage": "fill", "detail": filled.text[-300:]}
    clicked = ui_click_send(b)
    if not clicked.ok:
        # Nothing went out; clear the draft so it is not sent later by accident.
        b.run("fill getByRole('textbox', { name: 'Write message' }) \"\"", timeout=30)
        return "failed", {"stage": "send", "detail": clicked.text[-300:]}
    ok, info = verify_sent(b, username, marker)
    if ok:
        return "sent", info
    return "uncertain", info


def open_room(b: BrowserMCP, room_id: str, wait_ms: int = ROOM_WAIT_MS) -> ToolResult:
    return b.goto(room_url(room_id), wait_ms)


def accept_invite(b: BrowserMCP, room_id: str) -> tuple[bool, str]:
    opened = open_room(b, room_id, 6500)
    if not opened.ok:
        return False, opened.text[-300:]
    res = b.run("click getByRole('button', { name: 'Accept', exact: true })", timeout=45)
    if res.ok:
        b.run("wait 2500", timeout=30)
        return True, "accepted"
    snap = b.run("snapshot -i", timeout=45)
    if "Write message" in snap.text:
        return True, "already joined"
    return False, res.text[-300:]


def create_chat_and_send(b: BrowserMCP, username: str, text: str, marker: str) -> tuple[str, dict[str, Any]]:
    """Start a new chat with username (comment or PM requests) and send the message."""
    opened = b.goto(CHAT_URL, 6500)
    if not opened.ok:
        return "failed", {"stage": "open_chat", "detail": opened.text[-300:]}
    res = b.run("click getByRole('link', { name: 'Create new chat' })", timeout=45)
    if not res.ok:
        return "failed", {"stage": "open_dialog", "detail": res.text[-300:]}
    b.run("wait 2200", timeout=30)
    search = (
        "fill getByRole('textbox', { name: 'Begin typing to search for users, or press tab to go through suggested users.' }) "
        + json.dumps(username)
    )
    res = b.run(search, timeout=45)
    if not res.ok:
        return "failed", {"stage": "search", "detail": res.text[-300:]}
    b.run("wait 3500", timeout=30)
    safe_user = username.replace("'", "")
    res = b.run(f"click getByRole('button', {{ name: '{safe_user}', exact: true }}).first()", timeout=45)
    if not res.ok:
        b.run("click getByRole('button', { name: 'Cancel chat creation' })", timeout=30)
        return "failed", {"stage": "pick_user", "detail": res.text[-300:]}
    b.run("wait 1200", timeout=30)
    res = b.run("click getByRole('button', { name: 'Create chat', exact: true })", timeout=45)
    if not res.ok:
        b.run("click getByRole('button', { name: 'Cancel chat creation' })", timeout=30)
        return "failed", {"stage": "create_chat", "detail": res.text[-300:]}
    b.run("wait 4500", timeout=30)
    return send_on_current_room(b, username, text, marker)


def post_comment_reply(b: BrowserMCP, comment_id: str, text: str) -> tuple[bool, dict[str, Any]]:
    if not comment_id:
        return False, {"error": "no comment id"}
    try:
        info = b.eval_json(with_args(COMMENT_REPLY_JS, {"id": comment_id, "text": text}), timeout=45)
    except Exception as exc:
        return False, {"error": str(exc)}
    return bool(info.get("ok")), info


# --------------------------------------------------------------------------------------
# One pass
# --------------------------------------------------------------------------------------


def acquire_lock(lock_path: Path) -> bool:
    lock_path.parent.mkdir(parents=True, exist_ok=True)
    try:
        st = lock_path.stat()
        if time.time() - st.st_mtime > LOCK_STALE_SECONDS:
            lock_path.unlink(missing_ok=True)
    except FileNotFoundError:
        pass
    try:
        fd = os.open(str(lock_path), os.O_CREAT | os.O_EXCL | os.O_WRONLY)
    except FileExistsError:
        return False
    with os.fdopen(fd, "w", encoding="utf-8") as fh:
        fh.write(f"{os.getpid()} {now_iso()}\n")
    return True


def release_lock(lock_path: Path) -> None:
    try:
        lock_path.unlink(missing_ok=True)
    except Exception:
        pass


def read_reddit_data(
    b: BrowserMCP, since_ms: int
) -> tuple[dict[str, Any], dict[str, Any]]:
    opened = b.open_tab(CHAT_URL, CHAT_BOOT_WAIT_MS)
    if not opened.ok:
        raise RuntimeError(f"could not open Reddit chat in Chrome: {opened.text[-300:]}")
    chat = b.eval_json(with_args(CHAT_STATE_JS, {"since_ms": int(since_ms)}))
    if not isinstance(chat, dict) or not chat.get("me"):
        raise RuntimeError("Reddit Chat is not logged in in Chrome, or the chat store did not load")
    inbox = b.eval_json(with_args(INBOX_JS, {"since_s": int(since_ms // 1000)}))
    if not isinstance(inbox, dict):
        inbox = {"me": MY_USERNAME, "items": []}
    return chat, inbox


def run_pass(args: argparse.Namespace) -> int:
    vault = Path(args.vault).expanduser()
    codes_path = vault / CODES_FILENAME
    ledger_path = vault / LEDGER_FILENAME
    state_path = vault / STATE_FILENAME
    status_path = vault / STATUS_FILENAME
    log_path = vault / LOG_FILENAME
    lock_path = vault / LOCK_FILENAME
    dry_run = bool(args.dry_run)
    log = Logger(log_path, echo=not args.quiet, dry_run=dry_run)

    if not codes_path.exists():
        log("ERROR", f"code pool not found: {codes_path}")
        return 2
    if not acquire_lock(lock_path):
        log("INFO", "another pass is still running, skipping")
        return 0
    try:
        codes = load_codes(codes_path)
        ledger = load_ledger(ledger_path)
        state = load_state(state_path)
        today = dt.date.today().isoformat()
        if state.get("daily", {}).get("date") != today:
            state["daily"] = {"date": today, "sent": 0}
        state["runs"] = int(state.get("runs", 0)) + 1

        try:
            with BrowserMCP(timeout=180) as b:
                chat, inbox = read_reddit_data(b, int(state.get("since_ms", 0)))
                found, ignored = collect_requests(chat, inbox, state)
                log(
                    "INFO",
                    f"pass start: {chat.get('total_rooms', 0)} chat rooms, "
                    f"{len(chat.get('rooms', []))} waiting on a reply, "
                    f"{len(inbox.get('items', []))} inbox items, "
                    f"{len(found)} code request(s), {len(ignored)} ignored item(s)",
                )
                notes: list[str] = []
                sent_count = 0
                rooms_by_user: dict[str, str] = {
                    str(k).lower(): str(v) for k, v in (chat.get("joined") or {}).items()
                }

                if dry_run:
                    for req in found:
                        already = ledger.get("users", {}).get(req.username.lower())
                        action = "would send code" if not already else "would send follow-up note"
                        log("INFO", f"dry run: {action} to u/{req.username} via {req.kind}: {(req.body or '')[:80]!r}")
                    state_update_ignored(state, ignored, log, dry_run=True)
                    status = {
                        "last_run": now_iso(),
                        "dry_run": True,
                        "ok": True,
                        "codes_total": len(codes),
                        "codes_left": codes_left(codes, ledger),
                        "pending_requests": len(found),
                        "notes": [],
                    }
                    write_json(status_path, status)
                    return 0

                for req in found:
                    if sent_count >= MAX_PER_PASS:
                        log("INFO", "per pass limit reached, the rest waits for the next pass")
                        break
                    if state["daily"]["sent"] >= MAX_PER_DAY:
                        log("WARN", "daily send limit reached, pausing until tomorrow")
                        notes.append("Daily send limit reached.")
                        break

                    key = req.msg_id
                    uname_key = req.username.lower()
                    existing = ledger.get("users", {}).get(uname_key)

                    # Someone who already has a code asks again: send one short note, no new code.
                    if existing and existing.get("status") in ("sent", "reserved", "uncertain"):
                        if existing.get("status") == "sent" and not existing.get("followup_sent"):
                            if req.kind == "comment" and req.extra.get("item_kind") == "t1":
                                ok, info = post_comment_reply(b, req.extra.get("item_id", ""), COMMENT_ALREADY_SERVED)
                                log("INFO", f"u/{req.username} already has a code; comment note {'posted' if ok else 'failed'}")
                                if ok:
                                    existing["followup_sent"] = True
                                    mark_processed(state, req)
                                    write_json(ledger_path, ledger)
                                    save_state(state_path, state)
                                else:
                                    notes.append(f"Already-issued note failed for u/{req.username}: {info}")
                            else:
                                room = req.room or rooms_by_user.get(uname_key, "")
                                if room:
                                    if req.kind == "invite":
                                        ok_acc, detail = accept_invite(b, room)
                                        if not ok_acc:
                                            log("WARN", f"could not open chat for follow-up to u/{req.username}: {detail}")
                                            notes.append(f"Follow-up failed for u/{req.username}: {detail}")
                                            continue
                                    else:
                                        open_room(b, room, ROOM_WAIT_MS)
                                    status_send, info = send_on_current_room(b, req.username, FOLLOWUP_MESSAGE, "sent you a code in this chat earlier")
                                    if status_send == "sent":
                                        existing["followup_sent"] = True
                                        mark_processed(state, req)
                                        write_json(ledger_path, ledger)
                                        log("INFO", f"sent follow-up note to u/{req.username}")
                                    elif status_send == "failed":
                                        log("WARN", f"follow-up note to u/{req.username} failed: {info}")
                                        notes.append(f"Follow-up failed for u/{req.username}")
                                    else:
                                        existing["followup_sent"] = True
                                        mark_processed(state, req)
                                        write_json(ledger_path, ledger)
                                        notes.append(f"Follow-up to u/{req.username} may not have sent; check manually.")
                                else:
                                    mark_processed(state, req)
                                    notes.append(f"u/{req.username} already has a code; no chat room found for a follow-up.")
                            save_state(state_path, state)
                        else:
                            mark_processed(state, req)
                        continue

                    if existing and existing.get("status") == "failed":
                        # Reservation was released earlier; fall through to try again.
                        ledger["users"].pop(uname_key, None)

                    code = next_free_code(codes, ledger)
                    if not code:
                        log("ERROR", "code pool is empty, cannot send more codes")
                        notes.append("Code pool is empty.")
                        status = {
                            "last_run": now_iso(),
                            "ok": False,
                            "error": "code pool is empty",
                            "codes_total": len(codes),
                            "codes_left": 0,
                            "needs_human": state.get("needs_human", [])[-10:],
                            "notes": notes,
                        }
                        write_json(status_path, status)
                        save_state(state_path, state)
                        return 3

                    text = build_code_message(code, req.username)
                    # Verify with the code itself: it is unique and always in the message body.
                    marker = code
                    record = {
                        "username": req.username,
                        "code": code,
                        "status": "reserved",
                        "via": req.kind,
                        "reserved_at": now_iso(),
                        "room": req.room,
                        "followup_sent": False,
                    }
                    ledger.setdefault("users", {})[uname_key] = record
                    write_json(ledger_path, ledger)
                    log("INFO", f"reserved a code for u/{req.username} via {req.kind}")

                    outcome = "failed"
                    info: dict[str, Any] = {}
                    if req.kind == "invite":
                        ok_acc, detail = accept_invite(b, req.room)
                        if not ok_acc:
                            info = {"stage": "accept", "detail": detail}
                        else:
                            outcome, info = send_on_current_room(b, req.username, text, marker)
                    elif req.kind == "chat":
                        opened = open_room(b, req.room, ROOM_WAIT_MS)
                        if not opened.ok:
                            info = {"stage": "open_room", "detail": opened.text[-300:]}
                        else:
                            outcome, info = send_on_current_room(b, req.username, text, marker)
                    elif req.kind == "comment":
                        room = rooms_by_user.get(uname_key, "")
                        if room:
                            opened = open_room(b, room, ROOM_WAIT_MS)
                            if opened.ok:
                                outcome, info = send_on_current_room(b, req.username, text, marker)
                            else:
                                info = {"stage": "open_room", "detail": opened.text[-300:]}
                        else:
                            outcome, info = create_chat_and_send(b, req.username, text, marker)

                    if outcome == "failed":
                        # Nothing went out. Release the code so the next pass can retry.
                        record["status"] = "failed"
                        record["failed_at"] = now_iso()
                        write_json(ledger_path, ledger)
                        fails = state.setdefault("fail_counts", {})
                        fails[req.msg_id] = int(fails.get(req.msg_id, 0)) + 1
                        log("WARN", f"send to u/{req.username} via {req.kind} failed: {info.get('stage', '?')} {str(info.get('detail', ''))[:160]}")
                        if fails[req.msg_id] >= 3:
                            mark_processed(state, req)
                            state["needs_human"].append({"at": now_iso(), "who": req.username, "what": f"send failed {fails[req.msg_id]} times via {req.kind}"})
                            notes.append(f"Send to u/{req.username} failed {fails[req.msg_id]} times ({info.get('stage', '?')}). Stopped retrying; check manually.")
                        else:
                            notes.append(f"Send failed for u/{req.username} ({req.kind}, {info.get('stage', '?')}). Will retry next pass.")
                        continue

                    record["status"] = "sent" if outcome == "sent" else "uncertain"
                    record["sent_at"] = now_iso()
                    record["room"] = info.get("room") or req.room
                    write_json(ledger_path, ledger)

                    if outcome == "uncertain":
                        log("WARN", f"send to u/{req.username} could not be confirmed; code kept reserved for a manual check")
                        notes.append(f"Send to u/{req.username} may not have gone through. Check the chat manually.")
                        mark_processed(state, req)
                        state["needs_human"].append({"at": now_iso(), "who": req.username, "what": "send uncertain"})
                        state["needs_human"] = trim_list(state["needs_human"], 50)
                        continue

                    mark_processed(state, req)
                    sent_count += 1
                    state["sent_total"] = int(state.get("sent_total", 0)) + 1
                    state["daily"]["sent"] = int(state["daily"].get("sent", 0)) + 1
                    log("INFO", f"sent a code to u/{req.username} via {req.kind} ({codes_left(codes, ledger)} left)")

                    if req.kind == "comment" and req.extra.get("item_kind") == "t1":
                        ok_pub, pub_info = post_comment_reply(b, req.extra.get("item_id", ""), COMMENT_REPLY_AFTER_DM)
                        if not ok_pub:
                            log("WARN", f"code went to u/{req.username} in chat but the comment reply failed: {str(pub_info)[:160]}")
                            notes.append(f"Comment reply failed for u/{req.username}; the chat message was sent.")
                    save_state(state_path, state)
                    time.sleep(2)

                state_update_ignored(state, ignored, log, dry_run=False)
                save_state(state_path, state)

                status = {
                    "last_run": now_iso(),
                    "dry_run": False,
                    "ok": True,
                    "codes_total": len(codes),
                    "codes_left": codes_left(codes, ledger),
                    "sent_this_pass": sent_count,
                    "sent_total": int(state.get("sent_total", 0)),
                    "sent_today": int(state["daily"].get("sent", 0)),
                    "unmatched_ignored_this_pass": len(ignored),
                    "needs_human": state.get("needs_human", [])[-10:],
                    "notes": notes,
                }
                write_json(status_path, status)
                log("INFO", f"pass done: sent {sent_count}, {codes_left(codes, ledger)} codes left")
                return 0
        except Exception as exc:
            log("ERROR", f"pass failed: {type(exc).__name__}: {exc}")
            write_json(
                status_path,
                {
                    "last_run": now_iso(),
                    "ok": False,
                    "error": f"{type(exc).__name__}: {exc}",
                    "codes_total": len(codes),
                    "codes_left": codes_left(codes, ledger),
                },
            )
            return 1
    finally:
        release_lock(lock_path)


def mark_processed(state: dict[str, Any], req: Request) -> None:
    if req.kind in ("chat", "invite"):
        lst = state.setdefault("processed_chat", [])
        if req.msg_id not in lst:
            lst.append(req.msg_id)
        state["processed_chat"] = trim_list(lst)
    else:
        lst = state.setdefault("processed_inbox", [])
        if req.msg_id not in lst:
            lst.append(req.msg_id)
        state["processed_inbox"] = trim_list(lst)


def state_update_ignored(
    state: dict[str, Any], ignored: list[tuple[str, str, str]], log: Logger, dry_run: bool
) -> None:
    for channel, key, who in ignored:
        if dry_run:
            log("INFO", f"dry run: ignored {channel} item from u/{who} (not a code request)")
            continue
        if channel == "chat":
            lst = state.setdefault("processed_chat", [])
            if key not in lst:
                lst.append(key)
            state["processed_chat"] = trim_list(lst)
        else:
            lst = state.setdefault("processed_inbox", [])
            if key not in lst:
                lst.append(key)
            state["processed_inbox"] = trim_list(lst)
        log("INFO", f"left alone: {channel} message from u/{who} (no code request)")


def save_state(path: Path, state: dict[str, Any]) -> None:
    state["needs_human"] = trim_list(state.get("needs_human", []), 50)
    state["updated_at"] = now_iso()
    write_json(path, state)


# --------------------------------------------------------------------------------------
# Report and self test
# --------------------------------------------------------------------------------------


def run_report(args: argparse.Namespace) -> int:
    vault = Path(args.vault).expanduser()
    codes = load_codes(vault / CODES_FILENAME) if (vault / CODES_FILENAME).exists() else []
    ledger = load_ledger(vault / LEDGER_FILENAME)
    state = read_json(vault / STATE_FILENAME, {})
    status = read_json(vault / STATUS_FILENAME, {})
    users = ledger.get("users", {})
    sent = [u for u in users.values() if u.get("status") == "sent"]
    reserved = [u for u in users.values() if u.get("status") in ("reserved", "uncertain")]
    failed = [u for u in users.values() if u.get("status") == "failed"]
    print(f"vault: {vault}")
    print(f"codes: {len(codes)} total, {codes_left(codes, ledger)} free, {len(sent)} sent, {len(reserved)} awaiting check")
    print(f"baseline: {state.get('activated_at', state.get('since_ms', 'not set'))}")
    print(f"runs: {state.get('runs', 0)}, sent total: {state.get('sent_total', 0)}, today: {state.get('daily', {})}")
    if status:
        print(f"last run: {status.get('last_run')} ok={status.get('ok')} sent_this_pass={status.get('sent_this_pass', 0)}")
        for note in status.get("notes", []) or []:
            print(f"  note: {note}")
        for item in status.get("needs_human", []) or []:
            print(f"  check: {item}")
    if sent:
        print("recent sends:")
        for rec in sent[-10:]:
            print(f"  u/{rec.get('username')} via {rec.get('via')} at {rec.get('sent_at')} ({rec.get('code', '')[:3]}...)")
    if failed:
        print(f"failed (will retry): {', '.join('u/' + str(r.get('username')) for r in failed[-5:])}")
    return 0


def run_selftest() -> int:
    cases = [
        ("Hey, can I get a code please?", True),
        ("Code?", True),
        ("any promo codes left?", True),
        ("I'd love to try Plus, can you send me one?", True),
        ("yes please", True),
        ("Interested in testing the app", True),
        ("send me one please", True),
        ("does the lifetime unlock photo IDs?", False),
        ("I love the app, the watering plan is great", False),
        ("thanks", False),
        ("The app crashed when I opened the journal on Android 14", False),
        ("", False),
        ("I sent you a DM", False),
        ("Thanks for fixing all three lessons! No Plus code needed.", False),
        ("I don't need a code, just wanted to say the app is great", False),
    ]
    bad = 0
    for text, want in cases:
        got = is_code_request(text)
        if got != want:
            print(f"FAIL classify {text!r}: got {got}, want {want}")
            bad += 1
    # Chat DMs need Silvae or plant words, because the Reddit account is shared by three apps.
    context_cases = [
        ("can I get a code for my monstera?", True),
        ("code please", False),
        ("No Plus code needed. Thanks for fixing the Japanese lessons.", False),
        ("loving the plant watering reminders, any promo codes left?", True),
    ]
    for text, want in context_cases:
        got = is_code_request(text, need_context=True)
        if got != want:
            print(f"FAIL chat context {text!r}: got {got}, want {want}")
            bad += 1
    for i, msg in enumerate(CODE_MESSAGES):
        if "\u2014" in msg or "\u2013" in msg:
            print(f"FAIL template {i}: contains a dash")
            bad += 1
        out = msg.format(code="ABCDEFGHIJKLMNOPQRST")
        if "code" not in out.lower() or "test" not in out.lower():
            print(f"FAIL template {i}: missing code/test wording")
            bad += 1
        if "review" not in out.lower() and "no review" not in out.lower():
            print(f"FAIL template {i}: should say no review needed")
            bad += 1
    if "\u2014" in FOLLOWUP_MESSAGE + COMMENT_ALREADY_SERVED + COMMENT_REPLY_AFTER_DM:
        print("FAIL follow-up copy has a dash")
        bad += 1
    for name in ("AutoModerator", "playscraper-bot", "sticky-pro", "[deleted]", "somebot"):
        if not is_bot_like(name):
            print(f"FAIL bot filter missed {name}")
            bad += 1
    if is_bot_like("jadax") or is_bot_like("plantlover88"):
        print("FAIL bot filter rejected a person")
        bad += 1
    print("selftest", "ok" if bad == 0 else f"failed: {bad}")
    return 0 if bad == 0 else 1


def main() -> int:
    parser = argparse.ArgumentParser(description="Silvae Reddit code bot")
    parser.add_argument("--once", action="store_true", help="run one pass")
    parser.add_argument("--dry-run", action="store_true", help="read only, do not send")
    parser.add_argument("--report", action="store_true", help="print ledger and last run summary")
    parser.add_argument("--selftest", action="store_true", help="run offline checks")
    parser.add_argument("--vault", default=os.environ.get("SILVAE_CODE_VAULT", str(DEFAULT_VAULT)))
    parser.add_argument("--quiet", action="store_true", help="do not echo log lines")
    args = parser.parse_args()
    if args.selftest:
        return run_selftest()
    if args.report:
        return run_report(args)
    if args.once or args.dry_run:
        args.once = True
        return run_pass(args)
    parser.print_help()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
