# OAnonFtp — Authorised Anonymous FTP Audit
# Checks one FTP server for the anonymous accounts it already knows
# (anonymous / ftp with a small known credential set), records a
# read-only access card (banner, login result, a limited directory
# listing) and saves a JSON report. It never uploads, deletes, or
# tries any password outside that anonymous set. Tkinter GUI plus a
# --check CLI mode. Standard library only.

__version__ = "1.0"
__author__  = "khaled.s.haddad"
__website__ = "owlsec.org"
__license__ = "GPL-3.0"
