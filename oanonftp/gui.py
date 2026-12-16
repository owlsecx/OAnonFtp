from __future__ import annotations

from ftplib import FTP
from tkinter import messagebox, scrolledtext, ttk
import threading
import tkinter as tk

from .config import ACCENT, ANON_PASSWORDS, ANON_USERS, APP_NAME, BG, DEVELOPER, FONT, PRIMARY, PROJECT_NAME, SIDEBAR_BG, STATUS_BG, TIMEOUT, VERSION, WEBSITE, YEAR
from .ftp_core import _close, card_lines, list_names, parse_port, scan_host_one

# ═══════════════════════════════════════════════════════════════
# TKINTER GUI
# ═══════════════════════════════════════════════════════════════


class OAnonFtpApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.is_running = False
        self.found_creds = None
        self.last_card = None
        self.tk.call("tk", "scaling", 1.0)
        self.title(f"{APP_NAME}  [{VERSION}]")
        self.configure(bg=BG)
        self.minsize(1024, 600)
        try:
            self.attributes("-alpha", 0.999)
        except tk.TclError:
            pass
        self.protocol("WM_DELETE_WINDOW", self.safe_exit)
        self._build_style()
        self._build_ui()

    def _build_style(self):
        style = ttk.Style()
        try:
            style.theme_use("clam")
        except tk.TclError:
            pass
        style.configure("TCombobox", fieldbackground="#111")

    def _build_ui(self):
        header = tk.Frame(self, bg=BG)
        header.pack(fill="x")
        tk.Label(header, text=f"🦉 {APP_NAME}", fg=PRIMARY, bg=BG,
                 font=(FONT, 18, "bold")).pack(side="left", padx=12, pady=6)
        tk.Button(header, text="HOW TO USE", bg=SIDEBAR_BG, fg=PRIMARY,
                  font=(FONT, 9, "bold"), relief=tk.FLAT,
                  command=self.show_how_to_use).pack(side="right", padx=12)

        paned = tk.PanedWindow(self, orient=tk.HORIZONTAL, bg=BG, sashwidth=4)
        paned.pack(fill="both", expand=True)

        left = tk.Frame(paned, bg=SIDEBAR_BG, width=280)
        right = tk.Frame(paned, bg=BG)
        paned.add(left)
        paned.add(right)

        tk.Label(left, text="CONTROL PANEL", fg=PRIMARY, bg=SIDEBAR_BG,
                 font=(FONT, 12, "bold")).pack(anchor="w", padx=12, pady=8)
        ttk.Separator(left, orient="horizontal").pack(fill="x", padx=12)

        tk.Label(left, text="Target IP / Host", fg=PRIMARY, bg=SIDEBAR_BG,
                 font=(FONT, 9)).pack(anchor="w", padx=12, pady=(12, 4))
        self.host_entry = tk.Entry(left, bg="#111", fg=PRIMARY, insertbackground=PRIMARY,
                                    font=(FONT, 10), relief=tk.FLAT)
        self.host_entry.pack(fill="x", padx=12)
        self.host_entry.insert(0, "127.0.0.1")

        tk.Label(left, text="Port (FTP Default: 21)", fg=PRIMARY, bg=SIDEBAR_BG,
                 font=(FONT, 9)).pack(anchor="w", padx=12, pady=(12, 4))
        self.port_entry = tk.Entry(left, bg="#111", fg=PRIMARY, insertbackground=PRIMARY,
                                    font=(FONT, 10), relief=tk.FLAT)
        self.port_entry.pack(fill="x", padx=12)
        self.port_entry.insert(0, "21")

        self.start_btn = tk.Button(
            left, text="START SCAN", bg=PRIMARY, fg=BG, font=(FONT, 10, "bold"),
            relief=tk.FLAT, command=self.start_scan,
        )
        self.start_btn.pack(fill="x", padx=12, pady=(20, 4))

        self.list_btn = tk.Button(
            left, text="LIST FILESYSTEM", bg="#333", fg="gray",
            font=(FONT, 10, "bold"), relief=tk.FLAT, state=tk.DISABLED,
            command=self.start_file_listing,
        )
        self.list_btn.pack(fill="x", padx=12, pady=4)

        tk.Button(
            left, text="STOP / CLEAR", bg=ACCENT, fg=BG, font=(FONT, 10, "bold"),
            relief=tk.FLAT, command=self.clear_log,
        ).pack(fill="x", padx=12, pady=4)

        self.log_display = scrolledtext.ScrolledText(
            right, bg=BG, fg=PRIMARY, font=(FONT, 10), borderwidth=0,
            state=tk.DISABLED, height=24,
        )
        self.log_display.pack(fill="both", expand=True, padx=8, pady=8)
        self.log_display.tag_configure("error", foreground=ACCENT)
        self.log_display.tag_configure("success", foreground=PRIMARY)
        self.log_display.tag_configure("vuln", foreground="#FFFF00", font=(FONT, 10, "bold"))
        self.log_display.tag_configure("header", foreground="#00BFFF", font=(FONT, 10, "bold"))
        self.log_display.tag_configure("info", foreground=PRIMARY)

        self.status_var = tk.StringVar(value="Ready")
        bar = tk.Frame(self, bg=STATUS_BG)
        bar.pack(fill="x", side="bottom")
        tk.Label(bar, textvariable=self.status_var, bg=STATUS_BG, fg="gray",
                 font=(FONT, 8), anchor="w").pack(side="left", padx=10, pady=4)
        tk.Label(bar, text=f"{DEVELOPER} | {WEBSITE} | © {YEAR}",
                 bg=STATUS_BG, fg="gray", font=(FONT, 8)).pack(side="right", padx=10)

        self._write_log(f"[*] {PROJECT_NAME} {VERSION} initialized.\n[*] Ready for FTP audit...", "info")

    def _write_log(self, message, tag="info"):
        self.log_display.config(state=tk.NORMAL)
        self.log_display.insert(tk.END, message + "\n", tag)
        self.log_display.see(tk.END)
        self.log_display.config(state=tk.DISABLED)

    def append_log(self, message, tag="info"):
        self.after(0, lambda: self._write_log(message, tag))

    def clear_log(self):
        self.is_running = False
        self.log_display.config(state=tk.NORMAL)
        self.log_display.delete("1.0", tk.END)
        self.log_display.insert(tk.END, "[*] Logs cleared.\n", "info")
        self.log_display.config(state=tk.DISABLED)
        self.status_var.set("Ready")

    def start_scan(self):
        if self.is_running:
            return
        host = self.host_entry.get().strip()
        port_str = self.port_entry.get().strip()
        if not host or not port_str:
            messagebox.showwarning("Input Error", "Please enter host and port.")
            return
        try:
            port = parse_port(port_str)
        except ValueError:
            messagebox.showwarning("Input Error", "Port must be a number from 1 to 65535.")
            return
        self.is_running = True
        self.found_creds = None
        self.last_card = None
        self.list_btn.config(state=tk.DISABLED, bg="#333", fg="gray")
        self.start_btn.config(text="SCANNING...", state=tk.DISABLED, bg="#333")
        threading.Thread(target=self._scan_thread, args=(host, port), daemon=True).start()

    def _scan_thread(self, host, port):
        try:
            self._scan_attempts(host, port)
        except Exception as exc:
            self.append_log(f"[!] Connection Error: {exc}", "error")
            self.is_running = False
            self.after(0, lambda: self.finish_scan(False, "Connection error"))

    def _scan_attempts(self, host, port):
        self.append_log(f"\n--- STARTING FTP SCAN: {host}:{port} ---", "header")
        seen_error = False
        for user in ANON_USERS:
            for password in ANON_PASSWORDS:
                if not self.is_running:
                    self.after(0, lambda: self.finish_scan(False))
                    return
                shown = password if password else "(empty)"
                self.after(0, lambda u=user, s=shown: self.status_var.set(f"Testing: {u}:{s}"))
                result = scan_host_one(host, port, user, password)
                if result["status"] == "fail":
                    self.append_log(f"[-] Failed: {user}:{shown}", "error")
                    continue
                if result["status"] == "error":
                    self.append_log(f"[!] Connection Error: {result['error']}", "error")
                    seen_error = True
                    self.is_running = False
                    self.after(0, lambda: self.finish_scan(False, "Connection error"))
                    return
                card = result["card"]
                self.found_creds = (host, port, user, password)
                self.last_card = card
                self.append_log(f"[+] ANONYMOUS LOGIN: {user}:{shown}", "vuln")
                for line in card_lines(card):
                    self.append_log(line, "success")
                self.after(0, lambda: self.finish_scan(True))
                return
        if not seen_error:
            self.append_log("Scan finished. No anonymous access.", "info")
        self.after(0, lambda: self.finish_scan(False))

    def finish_scan(self, found, status=None):
        self.is_running = False
        self.start_btn.config(text="START SCAN", state=tk.NORMAL, bg=PRIMARY, fg=BG)
        if found:
            self.status_var.set(self.last_card.get("verdict", "ANONYMOUS LOGIN"))
            self.list_btn.config(state=tk.NORMAL, bg=PRIMARY, fg=BG)
            return
        self.status_var.set(status or "Scan Finished. No anonymous access.")

    def start_file_listing(self):
        if not self.found_creds or self.is_running:
            return
        self.is_running = True
        self.list_btn.config(text="LISTING...", state=tk.DISABLED)
        threading.Thread(target=self._list_thread, daemon=True).start()

    def _list_thread(self):
        host, port, user, password = self.found_creds
        self.append_log("\n--- DIRECTORY LISTING ---", "header")
        ftp = FTP()
        ftp.timeout = TIMEOUT
        try:
            ftp.connect(host, port, timeout=TIMEOUT)
            ftp.login(user, password)
            names, truncated, listable = list_names(ftp)
            if not listable:
                self.append_log("Listing failed.", "error")
            else:
                for name in names:
                    if not self.is_running:
                        break
                    self.append_log(f"[FOUND] {name}", "info")
                extra = " (capped)" if truncated else ""
                self.append_log(f"\n[DONE] Found {len(names)} items{extra}.", "success")
        except Exception as exc:
            self.append_log(f"Listing Error: {exc}", "error")
        finally:
            _close(ftp)
            self.is_running = False
            self.after(0, lambda: self.list_btn.config(
                text="LIST FILESYSTEM", state=tk.NORMAL, bg=PRIMARY, fg=BG,
            ))

    def show_how_to_use(self):
        how = tk.Toplevel(self)
        how.title("HOW TO USE - OWL OS")
        how.geometry("600x420")
        how.configure(bg=BG)
        how.transient(self)
        tk.Label(how, text="USAGE GUIDE", fg=ACCENT, bg=BG,
                 font=(FONT, 14, "bold")).pack(pady=8)
        text = scrolledtext.ScrolledText(how, bg=BG, fg=PRIMARY, font=(FONT, 10),
                                          borderwidth=0, height=14)
        text.pack(fill="both", expand=True, padx=12)
        text.insert(tk.END, (
            "1. TARGET: Enter the IP or hostname of the FTP server you are allowed to audit.\n"
            "2. PORT: Default is 21.\n"
            "3. SCAN: Checks only the anonymous accounts anonymous and ftp.\n"
            "4. ACCESS CARD: A successful login records banner, system, features,\n"
            "   directory, whether TLS is offered, and whether listing works.\n"
            "   The card is saved under ~/.local/share/oanonftp/reports/.\n"
            "5. LIST: Shows one directory level. It does not upload or delete.\n\n"
            "THIS TOOL IS FOR AUTHORISED AUDIT ONLY.\n"
            "UNAUTHORIZED ACCESS TO SYSTEMS IS ILLEGAL.\n"
        ))
        text.config(state=tk.DISABLED)
        tk.Button(how, text="I UNDERSTAND", bg=ACCENT, fg=BG, font=(FONT, 10, "bold"),
                  relief=tk.FLAT, command=how.destroy).pack(pady=8)

    def safe_exit(self):
        if messagebox.askyesno("Exit", f"Exit {APP_NAME}?"):
            self.is_running = False
            self.destroy()
