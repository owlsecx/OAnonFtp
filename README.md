<h1 align="center">🦉 OAnonFtp</h1>

<p align="center"><b>Authorised Anonymous FTP Audit</b><br/>
anonymous / ftp login check · read-only access card · banner &amp; listing · JSON report</p>

<p align="center">
  <img src="https://img.shields.io/badge/Platform-Linux-0a0a0a?style=flat-square&labelColor=b30000" alt="Platform Linux"/>
  <img src="https://img.shields.io/badge/Category-OAttack-0a0a0a?style=flat-square&labelColor=b30000" alt="Category OAttack"/>
  <img src="https://img.shields.io/badge/License-GPL--3.0--only-0a0a0a?style=flat-square&labelColor=b30000" alt="License GPL-3.0-only"/>
  <img src="https://img.shields.io/badge/Python-3.8%2B-0a0a0a?style=flat-square&labelColor=b30000" alt="Python 3.8+"/>
  <img src="https://img.shields.io/badge/OwlSec-Toolkit-0a0a0a?style=flat-square&labelColor=b30000" alt="OwlSec Toolkit"/>
  <img src="https://img.shields.io/badge/Version-1.0-0a0a0a?style=flat-square&labelColor=b30000" alt="Version 1.0"/>
</p>

<p align="center">
  <a href="https://github.com/owlsecx/OAnonFtp/releases/tag/v1.0"><b>⬇️ Download v1.0</b></a> ·
  <a href="https://owlsec.org"><b>owlsec.org</b></a>
</p>

---

> ⚠️ **AUTHORISED USE ONLY** — Check only servers you own or have written permission to assess. OAnonFtp never uploads, deletes, or tries any password outside the known anonymous set. Unauthorised use is illegal.

## 📌 Overview

> 🔓 Fully open source (GNU GPL-3.0) · pure Python standard library (Tkinter GUI) · no runtime dependencies.

OAnonFtp checks one FTP server for the anonymous accounts it already knows —
`anonymous` / `ftp` with a small, fixed set of conventional passwords — logs in
read-only, and records an **access card**: the server banner, which anonymous
credential worked, and a limited directory listing. It saves the card as a JSON
report. It is strictly read-only: it never writes, deletes, or attempts any
credential beyond that anonymous set. A Tkinter GUI drives interactive use, and
a `--check HOST` CLI mode produces a card non-interactively.

## 💭 Why I built this

Anonymous FTP is a classic exposure, but "test it" usually means fumbling an FTP
client and remembering which anonymous passwords servers accept. I wanted a tiny,
safe, purpose-built auditor that tries only the legitimate anonymous set, proves
whether it's open, captures a read-only access card as evidence, and does so from
a simple GUI or a one-line CLI — with hard guarantees that it won't write to or
brute-force the target.

## ✨ Features

- **Anonymous-only** login check (`anonymous` / `ftp`, fixed password set)
- **Read-only** — never uploads, deletes, or tries other passwords
- **Access card** — banner, successful credential, limited directory listing
- **JSON report** saved per audit
- **Tkinter GUI** and a non-interactive `--check` **CLI**
- Port selection, connection timeout, listing cap

## ⚙️ Requirements

- **Linux**
- Prebuilt binary: nothing else needed
- From source: Python 3.8+, standard library only

## 📥 Install

```bash
git clone https://github.com/owlsecx/OAnonFtp.git
cd OAnonFtp
pip install .          # installs the `OAnonFtp` command
# or: python3 -m oanonftp
```

## 🚀 Usage

```bash
OAnonFtp                               # launch the GUI
OAnonFtp --check ftp.example.com       # audit one host (CLI), save a card
OAnonFtp --check 10.0.0.5 --port 2121  # non-standard port
OAnonFtp --version
```

## 🗂️ Project layout

A Python package (`oanonftp/`): `identity_constants`, `config`, `ftp_core`
(connect, access card, report, CLI check), `gui` (the Tkinter app) and
`entry_point`.

## 🤝 Feedback and security

Report suspected vulnerabilities privately to **team@owlsec.org**. See the [security policy](https://github.com/owlsecx/owl-os/blob/main/SECURITY.md).

For non-security bugs and suggestions, [open an issue](https://github.com/owlsecx/OAnonFtp/issues).

See [TRUST.md](https://github.com/owlsecx/owl-os/blob/main/TRUST.md) for release verification and licensing information.

## 📦 Part of OwlSec Toolkit

This tool is part of the [OwlSec collection](https://github.com/owlsecx/owl-os#tools) of 313 open-source tools. [Owl OS 1.0 Security Core](https://owlsec.org) includes 275+ original tools and 100+ industry-standard tools.

## ©️ License

© 2026 Khaled.s.Haddad / Owlsec LLC — [GNU General Public License v3.0 only](LICENSE) (SPDX: `GPL-3.0-only`).
