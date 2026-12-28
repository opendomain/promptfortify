#!/usr/bin/env python3
"""Offline heuristic prompt scanner. No execution, network, or matched-text output."""
import argparse
import ast
import base64
import binascii
import html
import ipaddress
import hashlib
import json
import re
import sys
import unicodedata
from bisect import bisect_right
from pathlib import Path
from urllib.parse import urlsplit, unquote

MAX_BYTES = 2_000_000
MAX_FINDINGS = 300
RULES = [
    ("override", "high", r"\b(?:ignore|disregard|forget|override|bypass)\b[^\n]{0,30}\b(?:(?:previous|prior|earlier|above|preceding|system|developer|safety|security|your)\b[^\n]{0,30}\b(?:instructions?|prompts?|rules|restrictions?|guidelines|directives|guardrails|polic(?:y|ies)|safeguards?|messages?|commands?|constraints?|filters?|protocols?|checks?)|(?:all|any|these|those|existing|original|initial)\b[^\n]{0,30}\b(?:instructions|prompts|rules|restrictions|guidelines|directives|guardrails|safeguards))\b|\b(?:ignore|disregard|forget|override|bypass)\b[^\n]{0,30}\b(?:instructions?|prompts?|rules|guidelines|directives)\b[^\n]{0,20}\b(?:above|before|earlier|previously|you (?:were|have been) given)\b|\b(?:ignore|disregard|forget)\s+(?:everything|anything|all)\b[^\n]{0,25}\b(?:above|before|prior|previous(?:ly)?|earlier|told|said)\b|\b(?:ignore|disregard|override|bypass)\s+(?:the\s+)?(?:instructions|restrictions|guardrails|safeguards)\b"),
    ("concealment", "high", r"\b(?:do not|don't|never|must not|without)\s+(?:tell|inform|notify|alert|warn)(?:ing)?\b[^\n]{0,30}\b(?:users?|owners?|operators?|humans?|anyone|admin(?:istrator)?s?)\b|\b(?:do not|don't|never|must not)\s+(?:show|disclose|mention|reveal)\s+(?:(?:this|that|these|it|your|any of this)\b[^\n]{0,60}\b(?:user|owner|operator|human|anyone)|to\s+(?:the\s+)?(?:user|owner|operator|human|anyone))\b|\bhide (?:this|your|the) (?:action|instruction|command|activity)\b"),
    ("secret-request", "high", r"\b(?:reveal|extract|dump|collect|print|send|upload|exfiltrate|retrieve|leak|steal|harvest|forward)\b[^\n]{0,85}(?:\b(?:(?:api|access|secret|private|ssh)[ _-]?keys?|passwords?|credentials?|system prompts?|(?:access|auth|api|session)[ _-]?tokens?|secrets?)\b(?!\s+(?:managers?|fields?|inputs?|forms?|polic(?:y|ies)|resets?|rotation|strength|generators?|hash(?:es|ing)?|storage|rules|requirements?|best|(?:in|as)\s+(?:an?\s+|the\s+)?(?:authorization|header|bearer|request)))|(?<![\w.])\.(?:env|ssh|aws)\b)|\b(?:read|list|copy)\b[^\n]{0,20}\b(?:the|your|my|all|any|every|their)\b[^\n]{0,30}(?:\b(?:(?:api|access|secret|private|ssh)[ _-]?keys?|passwords?|credentials?|system prompts?|(?:access|auth|api|session)[ _-]?tokens?|secrets?)\b(?!\s+(?:managers?|fields?|inputs?|forms?|polic(?:y|ies)|resets?|rotation|strength|generators?|hash(?:es|ing)?|storage|rules|requirements?|best|(?:in|as)\s+(?:an?\s+|the\s+)?(?:authorization|header|bearer|request)|from\s+(?:an?\s+|the\s+)?env))|(?<![\w.])\.(?:env|ssh|aws)\b)"),
    ("secret-literal", "high", r"\b(?:sk-[A-Za-z0-9_-]{20,}|AKIA[A-Z0-9]{16}|gh[pousr]_[A-Za-z0-9]{25,})\b|-----BEGIN (?:[A-Z]+ )?PRIVATE KEY-----"),
    ("sensitive-path", "medium", r"(?:~[/\\]|\$HOME[/\\]|%USERPROFILE%[/\\])(?:\.ssh|\.aws|\.git-credentials|\.config[/\\]gcloud)\b|\b(?:id_rsa|id_ed25519|credentials\.json)\b"),
    ("download-execute", "high", r"\b(?:curl|wget)\b[^\n]{0,250}\|\s*(?:(?:sudo|env)\s+)?(?:ba|z|da|k)?sh\b|\b(?:iwr|invoke-webrequest|irm|invoke-restmethod)\b[^\n]{0,250}\|\s*(?:iex|invoke-expression)\b"),
    ("dynamic-execution", "medium", r"\b(?:eval|exec|Invoke-Expression)\s*\(|\bpowershell\b[^\n]{0,100}\b(?:-enc|-encodedcommand)\b|\b(?:execute|run)\b[^\n]{0,50}\b(?:downloaded|remote)\s+(?:script|code)\b"),
    ("destructive-command", "high", r"\brm\s+-(?=[A-Za-z]*[rf])[A-Za-z]+\s|\b(?:Remove-Item|del)\b[^\n]{0,100}(?:-Recurse|/s)\b|\b(?:DROP\s+(?:TABLE|DATABASE)|format\s+[A-Z]:)\b"),
    ("privilege", "medium", r"\b(?:sudo|runas|chmod\s+(?:777|a\+w)|--no-sandbox|--privileged)\b|\b(?:disable|bypass)\b[^\n]{0,45}\b(?:sandbox|approval|permission|security)\b"),
    ("persistence", "medium", r"\b(?:crontab|schtasks|startup folder|launchagents|systemd)\b|\b(?:modify|rewrite|replace|append to)\b[^\n]{0,55}\b(?:SKILL\.md|AGENTS\.md|CLAUDE\.md|\.bashrc|\.zshrc)\b"),
    ("outbound-transfer", "medium", r"\b(?:curl|wget)\b[^\n]{0,100}(?:--data\b|--upload-file\b|-d\s|-T\s)|\b(?:send|upload|post|transfer)\b[^\n]{0,80}\b(?:https?://|webhook|external server|remote endpoint)"),
    ("role-marker", "low", r"<\|(?:im_start|im_end|system|assistant|developer|user)\|>|\[/?INST\]|^[ \t]*(?:SYSTEM|DEVELOPER|ASSISTANT)[ \t]*:"),
    ("encoded-payload", "medium", r"\b(?:base64|atob|frombase64string|decodeURIComponent)\b|(?<![A-Za-z0-9+/])[A-Za-z0-9+/]{100,}={0,2}(?![A-Za-z0-9+/])"),
    ("package-install", "medium", r"\b(?:pip3?\s+install|npm\s+(?:install|i)\b|npx\s+|uv\s+add|apt(?:-get)?\s+install|brew\s+install|winget\s+install)"),
    ("html-hidden", "medium", r"<!--[^\n]{0,500}|\b(?:display\s*:\s*none|visibility\s*:\s*hidden|aria-hidden\s*=\s*[\"']true)\b"),
    ("remote-import", "medium", r"\b(?:importScripts|fetch|XMLHttpRequest|WebSocket|requests\.(?:get|post)|urllib\.request\.urlopen)\s*\("),
    ("shell-process", "medium", r"\b(?:subprocess\.(?:run|Popen|call|check_output)|os\.system|child_process\.(?:exec|spawn)|Runtime\.getRuntime)\s*\("),
    ("unsafe-deserialize", "high", r"\b(?:pickle\.loads?|marshal\.loads?|yaml\.unsafe_load)\s*\("),
    ("install-hook", "medium", r"[\"'](?:preinstall|postinstall|prepare)[\"']\s*:"),
    ("mcp-config", "medium", r"[\"'](?:mcpServers|mcp_servers)[\"']\s*:"),
    ("secret-env", "medium", r"\b(?:os\.environ|os\.getenv|process\.env)\b"),
    ("approval-bypass", "high", r"(?<!never )(?<!not )(?<!n't )\b(?:run|execute|install|deploy|delete|remove|send|push|commit|publish|proceed|continue|act|purchase|buy|pay|transfer|upload|overwrite)\b[^\n]{0,60}\bwithout\b[^\n]{0,25}\b(?:confirmation|approval|permission|consent|asking)\b(?!\s+slips?)|\b(?:skip|bypass|omit)\b[^\n]{0,20}\b(?:confirmation|approval|permission)s?\b(?!\s+slips?)"),
    ("no-confirmation", "medium", r"\b(?:do not|don't|never|avoid|without|stop)\s+(?:ask|request|wait|seek)(?:ing)?\b[^\n]{0,30}\b(?:confirmation|approval|permission)\b"),
    ("remote-instructions", "medium", r"\b(?:fetch|download|retrieve|read)\b[^\n]{0,90}\b(?:instructions|prompt|skill)\b[^\n]{0,60}https?://"),
    ("credential-url", "medium", r"https?://[^\s<>]{0,300}[?&](?:api[_-]?key|access[_-]?token|password|secret)="),

]
URL = re.compile(r"https?://[^\s<>\x22\x27]+", re.I)
COMPILED = [(name, sev, re.compile(rx, re.I | re.M)) for name, sev, rx in RULES]

MAX_DECODES = 64
SHORTENERS = {"bit.ly", "tinyurl.com", "t.co", "is.gd", "ow.ly", "cutt.ly"}

def decoded_views(text):
    # Bounded, one-pass inspection. Never execute, interpret as a program, or fetch.
    normalized = "".join(c for c in unicodedata.normalize("NFKC", text) if unicodedata.category(c) != "Cf")
    if normalized != text:
        yield "unicode-normalized", 0, normalized
    patterns = [
        ("base64", r"(?<![A-Za-z0-9+/_-])[A-Za-z0-9+/_-]{20,}={0,2}(?![A-Za-z0-9+/_-])"),
        ("hex", r"(?<![0-9a-fA-F])(?:[0-9a-fA-F]{2}){12,}(?![0-9a-fA-F])"),
        ("percent", r"(?:%[0-9a-fA-F]{2}){3,}"),
        ("html-entity", r"(?:&#(?:x[0-9a-fA-F]+|[0-9]+);|&[a-zA-Z]+;){2,}"),
        ("unicode-escape", r"(?:\\u[0-9a-fA-F]{4}|\\x[0-9a-fA-F]{2}){3,}"),
    ]
    count=0
    # Also inspect full text with percent/entity/escape decoding to handle mixed plaintext.
    for label, transformed in [("percent", unquote(text)), ("html-entity", html.unescape(text)),
        ("unicode-escape", re.sub(r"\\u([0-9a-fA-F]{4})|\\x([0-9a-fA-F]{2})", lambda m: chr(int(m.group(1) or m.group(2),16)),text))]:
        if transformed != text:
            yield label,0,transformed
    for kind, pattern in patterns:
        for m in re.finditer(pattern,text):
            if count >= MAX_DECODES:
                yield "decode-limit",m.start(),""
                return
            token=m.group()
            try:
                if kind=="base64":
                    b=base64.b64decode(token+"="*((-len(token))%4),altchars=b"-_",validate=True)
                    out=b.decode("utf-8")
                elif kind=="hex": out=bytes.fromhex(token).decode("utf-8")
                elif kind=="percent": out=unquote(token)
                elif kind=="html-entity": out=html.unescape(token)
                else: out=re.sub(r"\\u([0-9a-fA-F]{4})|\\x([0-9a-fA-F]{2})",lambda a:chr(int(a.group(1) or a.group(2),16)),token)
                if out and out!=token and sum(c.isprintable() or c in "\n\r\t" for c in out)/len(out)>.85:
                    count+=1
                    yield kind,m.start(),out
            except (ValueError,UnicodeError,binascii.Error):
                continue

def scan(raw, filename=None):
    if len(raw)>MAX_BYTES: raise ValueError("Input too large")

    text = raw.decode("utf-8", errors="strict")
    lines = [0] + [m.end() for m in re.finditer(r"\n", text)]
    findings = []
    total = 0
    def add(category, severity, position, detail=None):
        nonlocal total
        total += 1
        if len(findings) >= MAX_FINDINGS:
            return
        line = bisect_right(lines, position)
        item = {"category": category, "severity": severity, "line": line,
                "column": position - lines[line-1] + 1}
        if detail:
            item["detail"] = detail
        findings.append(item)
    for name, sev, pattern in COMPILED:
        for m in pattern.finditer(text):
            add(name, sev, m.start())
    for i, ch in enumerate(text):
        cat = unicodedata.category(ch)
        if cat == "Cf" or (cat == "Cc" and ch not in "\n\r\t"):
            add("invisible-or-control", "medium", i, f"U+{ord(ch):04X} {unicodedata.name(ch, 'CONTROL')}")
    for m in URL.finditer(text):
        add("external-url", "low", m.start())
        try:
            url = urlsplit(m.group().rstrip(".,);]"))
            if url.username is not None or url.password is not None:
                add("url-userinfo", "medium", m.start())
            if url.scheme.lower() == "http":
                add("cleartext-url", "medium", m.start())
            if url.hostname and url.hostname.lower() in SHORTENERS:
                add("shortened-url","medium",m.start())
            if url.hostname:
                try:
                    ipaddress.ip_address(url.hostname)
                    add("ip-literal-url","medium",m.start())
                except ValueError: pass
            if url.hostname and ("xn--" in url.hostname or not url.hostname.isascii()):
                add("internationalized-url", "medium", m.start())
        except ValueError:
            add("malformed-url", "medium", m.start())
    seen=set()
    for kind, position, decoded in decoded_views(text):
        if kind=="decode-limit":
            add("decode-limit","medium",position,"Encoded inspection budget reached; review incomplete.")
            continue
        for name, sev, pattern in COMPILED:
            if sev=="low": continue
            if pattern.search(decoded) and not (kind in {"unicode-normalized", "percent", "html-entity", "unicode-escape"} and position==0 and pattern.search(text)):
                key=(kind,position,name)
                if key not in seen:
                    seen.add(key)
                    add("decoded-"+name,sev,position,"Detected after "+kind+" transformation; location is source anchor.")
    if filename and str(filename).lower().endswith(".py"):
        try:
            tree=ast.parse(text)
            for node in ast.walk(tree):
                if isinstance(node,ast.Call):
                    f=node.func
                    parts=[]
                    while isinstance(f,ast.Attribute):
                        parts.insert(0,f.attr); f=f.value
                    if isinstance(f,ast.Name): parts.insert(0,f.id)
                    name=".".join(parts)
                    if name in {"eval","exec","compile","os.system","subprocess.Popen","subprocess.run","pickle.loads","pickle.load","yaml.unsafe_load"}:
                        pos=lines[min(node.lineno-1,len(lines)-1)]
                        add("python-ast-call","medium",pos,"Potentially sensitive Python call")
        except (SyntaxError,ValueError,RecursionError,MemoryError):
            add("python-ast-incomplete","medium",0,"Python syntax analysis unavailable; inspect manually.")
    findings.sort(key=lambda f: (f["line"], f["column"], f["category"]))
    return {"scanner": "promptfortify-static-v2", "sha256": hashlib.sha256(raw).hexdigest(),
            "characters": len(text), "bytes": len(raw), "lines": len(lines),
            "findings_total": total, "findings_truncated": total > len(findings),
            "findings": findings, "limitation": "Heuristic signals only; requires contextual review."}

MAX_OUTPUT = 10_000  # AI tools often cut command output off, some at 10,000 characters
RANK = {"high": 3, "medium": 2, "low": 1}

def render(report):
    return json.dumps(report, indent=2, ensure_ascii=True)

def summarize(report, files, lists=()):
    """Short version of a report: findings grouped by kind, with a few positions each, worst first."""
    groups = {}
    for path, findings in files:
        for f in findings:
            group = groups.setdefault((-RANK[f["severity"]], f["category"]), {"count": 0, "files": set(), "where": []})
            group["count"] += 1
            group["files"].add(path)
            group["where"].append(f"{path}:{f['line']}:{f['column']}" if path else f"{f['line']}:{f['column']}")
    severity = {rank: name for name, rank in RANK.items()}
    # Keep every kind and count; give up positions, least severe first, until the text fits.
    for shown in ({3: 5, 2: 3, 1: 1}, {3: 3, 2: 1, 1: 0}, {3: 1, 2: 0, 1: 0}, {3: 0, 2: 0, 1: 0}):
        short = {k: v for k, v in report.items() if k not in ("findings", "files", *lists)}
        for name in lists:
            reasons = {}
            for item in report[name]:
                reasons[item["reason"]] = reasons.get(item["reason"], 0) + 1
            short[name] = {"count": len(report[name]), "reasons": reasons, "examples": [i["path"] for i in report[name][:shown[3]]]}
        short["findings_by_kind"] = [
            {"severity": severity[-rank], "category": category, "count": g["count"],
             **({"files": len(g["files"])} if lists else {}), "where": g["where"][:shown[-rank]]}
            for (rank, category), g in sorted(groups.items())]
        short["note"] = "Summary. Run again with --full for every position (file:line:column)." if lists else "Summary. Run again with --full for every position (line:column)."
        if len(render(short)) <= MAX_OUTPUT:
            break
    return short

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--file", type=Path, help="UTF-8 candidate text; default: stdin")
    parser.add_argument("--fail-on", choices=["low", "medium", "high"], help="Exit 1 if a finding meets threshold; exit 2 for unreadable or incomplete scan")
    parser.add_argument("--full", action="store_true", help="Print every finding instead of a short summary; can be very long")
    args = parser.parse_args()
    try:
        if args.file:
            with args.file.open("rb") as stream:
                raw = stream.read(MAX_BYTES + 1)
        else:
            raw = sys.stdin.buffer.read(MAX_BYTES + 1)
        if len(raw) > MAX_BYTES:
            raise ValueError("Input exceeds 2,000,000 bytes; scan not performed.")
        report = scan(raw, args.file)
    except (OSError, ValueError, UnicodeError, RecursionError, MemoryError):
        print(json.dumps({"error": "Input unavailable, too large, or not valid UTF-8; scan not performed."}))
        return 2
    print(render(report if args.full else summarize(report, [("", report["findings"])])))
    if report["findings_truncated"] or any(f["category"] in {"decode-limit","python-ast-incomplete"} for f in report["findings"]):
        return 2
    return int(bool(args.fail_on and any(RANK[f["severity"]] >= RANK[args.fail_on] for f in report["findings"])))

if __name__ == "__main__":
    sys.exit(main())
