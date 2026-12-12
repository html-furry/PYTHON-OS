#!/usr/bin/env python3
"""
PyOS - Mini Operating System berbasis Python
Dapat dijalankan di terminal lokal, GitHub Codespaces, atau langsung di browser via GitHub Pages (Pyodide).
"""

import ast
import datetime
import json
import math
import operator
import os
import re
import shlex
import sys
import time
import urllib.parse
import urllib.request
import webbrowser


class SafeCalculator:
    """Evaluator matematika aman berbasis AST."""
    OPS = {
        ast.Add: operator.add,
        ast.Sub: operator.sub,
        ast.Mult: operator.mul,
        ast.Div: operator.truediv,
        ast.FloorDiv: operator.floordiv,
        ast.Mod: operator.mod,
        ast.Pow: operator.pow,
        ast.USub: operator.neg,
        ast.UAdd: operator.pos,
    }
    FUNCS = {
        "sqrt": math.sqrt,
        "sin": math.sin,
        "cos": math.cos,
        "tan": math.tan,
        "log": math.log10,
        "ln": math.log,
        "abs": abs,
        "round": round,
        "pi": math.pi,
        "e": math.e,
    }

    @classmethod
    def evaluate(cls, expr: str):
        node = ast.parse(expr, mode="eval").body
        return cls._eval_node(node)

    @classmethod
    def _eval_node(cls, node):
        if isinstance(node, ast.Constant) and isinstance(node.value, (int, float)):
            return node.value
        if isinstance(node, ast.Name) and node.id in cls.FUNCS:
            val = cls.FUNCS[node.id]
            if isinstance(val, (int, float)):
                return val
        if isinstance(node, ast.BinOp) and type(node.op) in cls.OPS:
            return cls.OPS[type(node.op)](cls._eval_node(node.left), cls._eval_node(node.right))
        if isinstance(node, ast.UnaryOp) and type(node.op) in cls.OPS:
            return cls.OPS[type(node.op)](cls._eval_node(node.operand))
        if isinstance(node, ast.Call) and isinstance(node.func, ast.Name) and node.func.id in cls.FUNCS:
            func = cls.FUNCS[node.func.id]
            if callable(func):
                args = [cls._eval_node(a) for a in node.args]
                return func(*args)
        raise ValueError("Ekspresi matematika tidak valid atau tidak didukung.")


class PyOS:
    VERSION = "1.1.0"
    CODENAME = "Nusantara"

    def __init__(self, vfs_path: str = "vfs.json", auto_save: bool = True, web_mode: bool = False):
        self.vfs_path = vfs_path
        self.auto_save = auto_save
        self.web_mode = web_mode
        self.boot_time = time.time()
        self.user = "user"
        self.hostname = "pyos-github"
        self.cwd = "/home/user"
        self.history = []
        self.env = {
            "USER": self.user,
            "HOME": "/home/user",
            "PATH": "/bin:/usr/bin",
            "SHELL": "/bin/pysh",
            "OS": f"PyOS {self.VERSION}",
        }
        self.processes = [
            {"pid": 1, "name": "init", "status": "running", "cpu": "0.1%"},
            {"pid": 2, "name": "vfsd", "status": "running", "cpu": "0.2%"},
            {"pid": 3, "name": "pysh", "status": "running", "cpu": "0.5%"},
            {"pid": 4, "name": "wa-app", "status": "ready", "cpu": "0.1%"},
        ]
        self.vfs = self._default_vfs()
        self.load_vfs()

    def _default_vfs(self):
        now = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        return {
            "type": "dir",
            "created": now,
            "children": {
                "bin": {
                    "type": "dir",
                    "created": now,
                    "children": {
                        "pysh": {"type": "file", "created": now, "content": "# PyOS Shell Binary"},
                        "calc": {"type": "file", "created": now, "content": "# Built-in Calculator"},
                        "todo": {"type": "file", "created": now, "content": "# Built-in Todo Manager"},
                        "wa": {"type": "file", "created": now, "content": "# Built-in WhatsApp Sender App"},
                    },
                },
                "etc": {
                    "type": "dir",
                    "created": now,
                    "children": {
                        "os-release": {
                            "type": "file",
                            "created": now,
                            "content": f'NAME="PyOS"\nVERSION="{self.VERSION} ({self.CODENAME})"\nID=pyos\nHOST=github',
                        },
                        "motd": {
                            "type": "file",
                            "created": now,
                            "content": "Selamat datang di PyOS! Ketik 'help' untuk daftar perintah atau 'wa help' untuk aplikasi WhatsApp.",
                        },
                    },
                },
                "home": {
                    "type": "dir",
                    "created": now,
                    "children": {
                        "user": {
                            "type": "dir",
                            "created": now,
                            "children": {
                                "readme.txt": {
                                    "type": "file",
                                    "created": now,
                                    "content": (
                                        "Halo! Ini adalah sistem file virtual PyOS.\n"
                                        "Coba perintah seperti: ls, cat readme.txt, wa send 08123456789 Halo, calc 25*4, atau neofetch."
                                    ),
                                },
                                "todos.json": {
                                    "type": "file",
                                    "created": now,
                                    "content": json.dumps(
                                        [{"task": "Upload PyOS ke GitHub", "done": False}],
                                        indent=2,
                                    ),
                                },
                                "wa_contacts.json": {
                                    "type": "file",
                                    "created": now,
                                    "content": json.dumps({}, indent=2),
                                },
                                "wa_history.json": {
                                    "type": "file",
                                    "created": now,
                                    "content": json.dumps([], indent=2),
                                },
                            },
                        }
                    },
                },
                "tmp": {"type": "dir", "created": now, "children": {}},
            },
        }

    def load_vfs(self):
        if self.vfs_path and os.path.exists(self.vfs_path):
            try:
                with open(self.vfs_path, "r", encoding="utf-8") as f:
                    data = json.load(f)
                if isinstance(data, dict) and data.get("type") == "dir":
                    self.vfs = data
            except Exception:
                pass

    def save_vfs(self):
        if not self.auto_save or not self.vfs_path:
            return
        try:
            with open(self.vfs_path, "w", encoding="utf-8") as f:
                json.dump(self.vfs, f, indent=2, ensure_ascii=False)
        except Exception:
            pass

    def export_vfs_json(self) -> str:
        return json.dumps(self.vfs, ensure_ascii=False)

    def import_vfs_json(self, raw_json: str) -> bool:
        try:
            data = json.loads(raw_json)
            if isinstance(data, dict) and data.get("type") == "dir":
                self.vfs = data
                return True
        except Exception:
            pass
        return False

    def _resolve_path(self, path: str) -> str:
        if not path or path == "~":
            return self.env["HOME"]
        if path.startswith("~/"):
            path = self.env["HOME"] + path[1:]
        if not path.startswith("/"):
            path = self.cwd.rstrip("/") + "/" + path
        parts = []
        for part in path.split("/"):
            if part in ("", "."):
                continue
            if part == "..":
                if parts:
                    parts.pop()
            else:
                parts.append(part)
        return "/" + "/".join(parts)

    def _get_node(self, abs_path: str):
        if abs_path == "/":
            return self.vfs
        curr = self.vfs
        for part in abs_path.strip("/").split("/"):
            if curr.get("type") != "dir" or part not in curr.get("children", {}):
                return None
            curr = curr["children"][part]
        return curr

    def _get_parent_and_name(self, abs_path: str):
        if abs_path == "/":
            return None, ""
        parts = abs_path.strip("/").split("/")
        name = parts[-1]
        parent_path = "/" + "/".join(parts[:-1]) if len(parts) > 1 else "/"
        return self._get_node(parent_path), name

    def _read_vfs_json(self, abs_path: str, default):
        node = self._get_node(abs_path)
        if node and node.get("type") == "file":
            try:
                return json.loads(node["content"])
            except Exception:
                pass
        return default

    def _write_vfs_json(self, abs_path: str, data):
        parent, name = self._get_parent_and_name(abs_path)
        if parent and parent.get("type") == "dir":
            now = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            parent["children"][name] = {
                "type": "file",
                "created": now,
                "content": json.dumps(data, indent=2, ensure_ascii=False),
            }
            self.save_vfs()

    def get_prompt(self) -> str:
        short_cwd = self.cwd.replace(self.env["HOME"], "~", 1) if self.cwd.startswith(self.env["HOME"]) else self.cwd
        return f"{self.user}@{self.hostname}:{short_cwd}$ "

    def boot(self) -> str:
        motd_node = self._get_node("/etc/motd")
        motd = motd_node["content"] if motd_node else ""
        return (
            "==================================================\n"
            f"   PyOS {self.VERSION} ({self.CODENAME}) - Python Mini OS\n"
            "==================================================\n"
            f"{motd}\n"
        )

    def run_command(self, raw_cmd: str) -> str:
        raw_cmd = raw_cmd.strip()
        if not raw_cmd:
            return ""

        self.history.append(raw_cmd)

        redirect_mode = None
        redirect_target = None
        if " >> " in raw_cmd:
            cmd_part, redirect_target = raw_cmd.split(" >> ", 1)
            redirect_mode = "append"
            raw_cmd = cmd_part.strip()
            redirect_target = redirect_target.strip()
        elif " > " in raw_cmd:
            cmd_part, redirect_target = raw_cmd.split(" > ", 1)
            redirect_mode = "overwrite"
            raw_cmd = cmd_part.strip()
            redirect_target = redirect_target.strip()

        try:
            tokens = shlex.split(raw_cmd)
        except ValueError as e:
            return f"Syntax error: {e}"

        if not tokens:
            return ""

        cmd = tokens[0]
        args = tokens[1:]

        handler = getattr(self, f"cmd_{cmd}", None)
        if not handler:
            return f"pysh: {cmd}: perintah tidak ditemukan. Ketik 'help' untuk bantuan."

        output = handler(args)

        if redirect_mode and redirect_target:
            abs_target = self._resolve_path(redirect_target)
            parent, name = self._get_parent_and_name(abs_target)
            if not parent or parent.get("type") != "dir":
                return f"pysh: direktori tujuan '{redirect_target}' tidak ditemukan."
            existing = parent["children"].get(name)
            if existing and existing.get("type") == "dir":
                return f"pysh: '{redirect_target}' adalah direktori."
            now = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            if redirect_mode == "append" and existing:
                sep = "\n" if existing["content"] and not existing["content"].endswith("\n") else ""
                existing["content"] = existing["content"] + sep + output
            else:
                parent["children"][name] = {
                    "type": "file",
                    "created": now,
                    "content": output,
                }
            self.save_vfs()
            return ""

        return output

    # --- WhatsApp App ---

    @staticmethod
    def _normalize_phone(raw: str) -> str:
        digits = re.sub(r"\D", "", raw)
        if not digits:
            return ""
        if digits.startswith("0"):
            digits = "62" + digits[1:]
        return digits

    def cmd_wa(self, args):
        contacts_path = "/home/user/wa_contacts.json"
        history_path = "/home/user/wa_history.json"
        config_path = "/etc/wa_config.json"

        if not args or args[0] == "help":
            return (
                "PyOS WhatsApp App (wa):\n"
                "  wa send <nomor/kontak> <pesan>   : Kirim pesan WA (buka WhatsApp Web/App)\n"
                "  wa api <nomor/kontak> <pesan>    : Kirim otomatis via API Fonnte (mode terminal)\n"
                "  wa config <token_fonnte>         : Simpan token API Fonnte\n"
                "  wa kontak list                   : Lihat daftar kontak tersimpan\n"
                "  wa kontak add <nama> <nomor>     : Simpan kontak baru\n"
                "  wa kontak del <nama>             : Hapus kontak\n"
                "  wa log                           : Lihat riwayat pesan terkirim"
            )

        sub = args[0]
        contacts = self._read_vfs_json(contacts_path, {})

        if sub == "kontak":
            if len(args) < 2 or args[1] == "list":
                if not contacts:
                    return "Kontak WA kosong. Tambah dengan: wa kontak add <nama> <nomor>"
                lines = ["Daftar Kontak WhatsApp:"]
                for name, num in sorted(contacts.items()):
                    lines.append(f"  - {name}: +{num}")
                return "\n".join(lines)
            if args[1] == "add" and len(args) >= 4:
                cname = args[2]
                phone = self._normalize_phone(args[3])
                if len(phone) < 8:
                    return "Nomor telepon tidak valid."
                contacts[cname] = phone
                self._write_vfs_json(contacts_path, contacts)
                return f"Kontak '{cname}' (+{phone}) berhasil disimpan."
            if args[1] == "del" and len(args) >= 3:
                cname = args[2]
                if cname in contacts:
                    del contacts[cname]
                    self._write_vfs_json(contacts_path, contacts)
                    return f"Kontak '{cname}' dihapus."
                return f"Kontak '{cname}' tidak ditemukan."
            return "Penggunaan: wa kontak [list | add <nama> <nomor> | del <nama>]"

        if sub == "config":
            if len(args) < 2:
                cfg = self._read_vfs_json(config_path, {})
                status = "Tersimpan" if cfg.get("fonnte_token") else "Belum diatur"
                return f"Status Token API Fonnte: {status}\nAtur dengan: wa config <token>"
            self._write_vfs_json(config_path, {"fonnte_token": args[1]})
            return "Token API Fonnte berhasil disimpan ke /etc/wa_config.json."

        if sub == "log":
            logs = self._read_vfs_json(history_path, [])
            if not logs:
                return "Belum ada riwayat pesan WhatsApp."
            lines = ["Riwayat Pesan WhatsApp:"]
            for idx, item in enumerate(logs[-10:], 1):
                lines.append(f"  {idx}. [{item['time']}] -> +{item['to']} ({item['mode']}): {item['msg']}")
            return "\n".join(lines)

        if sub in ("send", "api"):
            if len(args) < 3:
                return f"Penggunaan: wa {sub} <nomor_atau_kontak> <pesan>"
            target_raw = args[1]
            message = " ".join(args[2:])

            # Cek apakah target adalah nama kontak tersimpan
            phone = contacts.get(target_raw) or self._normalize_phone(target_raw)
            if len(phone) < 8:
                return f"Nomor atau kontak '{target_raw}' tidak valid."

            now = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            logs = self._read_vfs_json(history_path, [])

            if sub == "api":
                if self.web_mode:
                    return "Mode 'wa api' hanya didukung di terminal lokal/Codespaces. Gunakan 'wa send' di browser."
                cfg = self._read_vfs_json(config_path, {})
                token = cfg.get("fonnte_token", "")
                if not token:
                    return "Token API belum diatur. Jalankan 'wa config <token_fonnte>' atau gunakan 'wa send'."
                try:
                    payload = urllib.parse.urlencode({"target": phone, "message": message}).encode("utf-8")
                    req = urllib.request.Request(
                        "https://api.fonnte.com/send",
                        data=payload,
                        headers={"Authorization": token},
                        method="POST",
                    )
                    with urllib.request.urlopen(req, timeout=15) as resp:
                        resp_text = resp.read().decode("utf-8", errors="replace")
                    logs.append({"time": now, "to": phone, "msg": message, "mode": "api"})
                    self._write_vfs_json(history_path, logs)
                    return f"Pesan terkirim ke +{phone} via API.\nRespon: {resp_text}"
                except Exception as e:
                    return f"Gagal mengirim via API: {e}"

            # Mode 'wa send': buat link wa.me resmi
            encoded_msg = urllib.parse.quote(message)
            wa_url = f"https://wa.me/{phone}?text={encoded_msg}"
            logs.append({"time": now, "to": phone, "msg": message, "mode": "wa.me"})
            self._write_vfs_json(history_path, logs)

            if self.web_mode:
                return f"__WA_OPEN__|{wa_url}|Menyiapkan pesan WhatsApp ke +{phone}: {message}"

            opened = False
            try:
                opened = webbrowser.open(wa_url)
            except Exception:
                opened = False

            status_msg = "Browser dibuka otomatis." if opened else "Salin & buka link di bawah untuk mengirim:"
            return f"WhatsApp siap dikirim ke +{phone}! ({status_msg})\nLink: {wa_url}"

        return "Sub-perintah tidak dikenal. Ketik 'wa help' untuk bantuan."

    # --- Built-in Commands ---

    def cmd_help(self, args):
        return (
            "Daftar Perintah PyOS:\n"
            "  File & Direktori : ls, cd, pwd, mkdir, touch, cat, write, rm, cp, mv, tree\n"
            "  Sistem & Info    : whoami, uname, uptime, date, neofetch, ps, env, history, clear\n"
            "  Aplikasi Mini    : wa <send|kontak|log|help>, calc <ekspresi>, todo, py <kode>\n"
            "  Penyimpanan      : save, reset, exit\n"
            "  Tips             : Ketik 'wa send 08123456789 Halo!' untuk mengirim pesan WhatsApp."
        )

    def cmd_pwd(self, args):
        return self.cwd

    def cmd_ls(self, args):
        target = self._resolve_path(args[0]) if args else self.cwd
        node = self._get_node(target)
        if not node:
            return f"ls: tidak dapat mengakses '{args[0]}': Tidak ada file atau direktori"
        if node["type"] == "file":
            return os.path.basename(target)
        items = []
        for name, child in sorted(node["children"].items()):
            if child["type"] == "dir":
                items.append(f"{name}/")
            else:
                items.append(name)
        return "  ".join(items) if items else "(kosong)"

    def cmd_cd(self, args):
        target = self._resolve_path(args[0]) if args else self.env["HOME"]
        node = self._get_node(target)
        if not node:
            return f"cd: {args[0]}: Tidak ada file atau direktori"
        if node["type"] != "dir":
            return f"cd: {args[0]}: Bukan direktori"
        self.cwd = target
        return ""

    def cmd_mkdir(self, args):
        if not args:
            return "mkdir: masukkan nama direktori"
        out = []
        now = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        for arg in args:
            abs_path = self._resolve_path(arg)
            parent, name = self._get_parent_and_name(abs_path)
            if not parent or parent["type"] != "dir":
                out.append(f"mkdir: gagal membuat '{arg}': direktori induk tidak ada")
            elif name in parent["children"]:
                out.append(f"mkdir: gagal membuat '{arg}': sudah ada")
            else:
                parent["children"][name] = {"type": "dir", "created": now, "children": {}}
        self.save_vfs()
        return "\n".join(out)

    def cmd_touch(self, args):
        if not args:
            return "touch: masukkan nama file"
        now = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        for arg in args:
            abs_path = self._resolve_path(arg)
            parent, name = self._get_parent_and_name(abs_path)
            if not parent or parent["type"] != "dir":
                return f"touch: tidak dapat membuat '{arg}': direktori induk tidak ada"
            if name not in parent["children"]:
                parent["children"][name] = {"type": "file", "created": now, "content": ""}
        self.save_vfs()
        return ""

    def cmd_cat(self, args):
        if not args:
            return "cat: masukkan nama file"
        abs_path = self._resolve_path(args[0])
        node = self._get_node(abs_path)
        if not node:
            return f"cat: {args[0]}: File tidak ditemukan"
        if node["type"] == "dir":
            return f"cat: {args[0]}: Adalah direktori"
        return node["content"]

    def cmd_echo(self, args):
        return " ".join(args)

    def cmd_write(self, args):
        if len(args) < 2:
            return "Penggunaan: write <nama_file> <isi teks>"
        abs_path = self._resolve_path(args[0])
        parent, name = self._get_parent_and_name(abs_path)
        if not parent or parent["type"] != "dir":
            return f"write: direktori induk untuk '{args[0]}' tidak ditemukan"
        existing = parent["children"].get(name)
        if existing and existing["type"] == "dir":
            return f"write: '{args[0]}' adalah direktori"
        now = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        parent["children"][name] = {
            "type": "file",
            "created": now,
            "content": " ".join(args[1:]),
        }
        self.save_vfs()
        return f"Berhasil menulis ke {abs_path}"

    def cmd_rm(self, args):
        if not args:
            return "rm: masukkan nama file atau direktori"
        abs_path = self._resolve_path(args[0])
        if abs_path == "/":
            return "rm: tidak bisa menghapus root '/'"
        parent, name = self._get_parent_and_name(abs_path)
        if not parent or name not in parent["children"]:
            return f"rm: tidak dapat menghapus '{args[0]}': Tidak ditemukan"
        del parent["children"][name]
        if self.cwd.startswith(abs_path):
            self.cwd = "/"
        self.save_vfs()
        return ""

    def cmd_cp(self, args):
        if len(args) < 2:
            return "Penggunaan: cp <sumber> <tujuan>"
        src_path = self._resolve_path(args[0])
        dst_path = self._resolve_path(args[1])
        src_node = self._get_node(src_path)
        if not src_node:
            return f"cp: '{args[0]}' tidak ditemukan"
        dst_parent, dst_name = self._get_parent_and_name(dst_path)
        if not dst_parent or dst_parent["type"] != "dir":
            return "cp: direktori tujuan tidak valid"
        dst_parent["children"][dst_name] = json.loads(json.dumps(src_node))
        self.save_vfs()
        return ""

    def cmd_mv(self, args):
        if len(args) < 2:
            return "Penggunaan: mv <sumber> <tujuan>"
        res = self.cmd_cp(args)
        if res:
            return res
        return self.cmd_rm([args[0]])

    def cmd_tree(self, args):
        target = self._resolve_path(args[0]) if args else self.cwd
        node = self._get_node(target)
        if not node:
            return f"tree: '{args[0]}' tidak ditemukan"
        lines = [target]

        def walk(curr, prefix=""):
            if curr["type"] != "dir":
                return
            entries = sorted(curr["children"].items())
            for idx, (name, child) in enumerate(entries):
                is_last = idx == len(entries) - 1
                connector = "└── " if is_last else "├── "
                suffix = "/" if child["type"] == "dir" else ""
                lines.append(f"{prefix}{connector}{name}{suffix}")
                if child["type"] == "dir":
                    walk(child, prefix + ("    " if is_last else "│   "))

        walk(node)
        return "\n".join(lines)

    def cmd_whoami(self, args):
        return self.user

    def cmd_uname(self, args):
        return f"PyOS {self.VERSION} ({self.CODENAME}) python-kernel x86_64/wasm"

    def cmd_date(self, args):
        return datetime.datetime.now().strftime("%A, %d %B %Y %H:%M:%S")

    def cmd_uptime(self, args):
        elapsed = int(time.time() - self.boot_time)
        mins, secs = divmod(elapsed, 60)
        hours, mins = divmod(mins, 60)
        return f"up {hours} jam, {mins} menit, {secs} detik"

    def cmd_ps(self, args):
        lines = ["PID   NAMA     STATUS    CPU"]
        for p in self.processes:
            lines.append(f"{p['pid']:<5} {p['name']:<8} {p['status']:<9} {p['cpu']}")
        return "\n".join(lines)

    def cmd_env(self, args):
        return "\n".join(f"{k}={v}" for k, v in self.env.items())

    def cmd_history(self, args):
        return "\n".join(f"{i+1:3d}  {cmd}" for i, cmd in enumerate(self.history))

    def cmd_neofetch(self, args):
        uptime_str = self.cmd_uptime([])
        return (
            "      ____        ____  _____\n"
            "     / __ \\__  __/ __ \\/ ___/   User    : " + f"{self.user}@{self.hostname}\n"
            "    / /_/ / / / / / / /\\__ \\    OS      : " + f"PyOS {self.VERSION} ({self.CODENAME})\n"
            "   / ____/ /_/ / /_/ /___/ /    Kernel  : Python 3 Runtime\n"
            "  /_/    \\__, /\\____//____/     Shell   : pysh\n"
            f"        /____/                  Uptime  : {uptime_str}"
        )

    def cmd_calc(self, args):
        if not args:
            return "Penggunaan: calc <ekspresi> (contoh: calc (12 + 8) * 3)"
        expr = " ".join(args)
        try:
            result = SafeCalculator.evaluate(expr)
            return f"{expr} = {result}"
        except Exception as e:
            return f"calc error: {e}"

    def cmd_todo(self, args):
        todo_path = "/home/user/todos.json"
        todos = self._read_vfs_json(todo_path, [])

        if not args or args[0] == "list":
            if not todos:
                return "Daftar tugas kosong. Tambah dengan: todo add <tugas>"
            lines = ["Daftar Tugas PyOS:"]
            for i, item in enumerate(todos, 1):
                mark = "[x]" if item.get("done") else "[ ]"
                lines.append(f"  {i}. {mark} {item.get('task')}")
            return "\n".join(lines)

        sub = args[0]
        if sub == "add" and len(args) > 1:
            todos.append({"task": " ".join(args[1:]), "done": False})
            self._write_vfs_json(todo_path, todos)
            return "Tugas ditambahkan."
        if sub == "done" and len(args) > 1 and args[1].isdigit():
            idx = int(args[1]) - 1
            if 0 <= idx < len(todos):
                todos[idx]["done"] = True
                self._write_vfs_json(todo_path, todos)
                return f"Tugas #{idx + 1} ditandai selesai."
            return "Nomor tugas tidak ditemukan."
        if sub == "del" and len(args) > 1 and args[1].isdigit():
            idx = int(args[1]) - 1
            if 0 <= idx < len(todos):
                removed = todos.pop(idx)
                self._write_vfs_json(todo_path, todos)
                return f"Tugas dihapus: {removed['task']}"
            return "Nomor tugas tidak ditemukan."
        return "Penggunaan: todo [list | add <teks> | done <no> | del <no>]"

    def cmd_py(self, args):
        if not args:
            return "Penggunaan: py <ekspresi python> (contoh: py [x**2 for x in range(5)])"
        code = " ".join(args)
        try:
            res = eval(code, {"__builtins__": {"range": range, "len": len, "sum": sum, "min": min, "max": max, "list": list, "str": str, "int": int, "float": float, "math": math}})
            return repr(res)
        except Exception as e:
            return f"Python error: {e}"

    def cmd_save(self, args):
        self.save_vfs()
        return "Sistem file virtual berhasil disimpan."

    def cmd_reset(self, args):
        self.vfs = self._default_vfs()
        self.cwd = "/home/user"
        self.save_vfs()
        return "Sistem file virtual telah direset ke kondisi awal."

    def cmd_clear(self, args):
        return "__CLEAR__"

    def cmd_exit(self, args):
        return "__EXIT__"


def main():
    os_sys = PyOS()
    print(os_sys.boot())
    while True:
        try:
            cmd = input(os_sys.get_prompt())
        except (EOFError, KeyboardInterrupt):
            print("\nKeluar dari PyOS...")
            break
        result = os_sys.run_command(cmd)
        if result == "__EXIT__":
            print("Sampai jumpa! PyOS dimatikan.")
            break
        if result == "__CLEAR__":
            os.system("cls" if os.name == "nt" else "clear")
            continue
        if result:
            print(result)


if __name__ == "__main__" and sys.platform != "emscripten":
    main()
