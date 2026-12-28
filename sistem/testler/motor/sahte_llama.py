#!/usr/bin/env python3
"""Sahte llama-server (ek denetçi için): «-m dosya --host h --port N …» alır, sahte_model ile cevap verir."""
import sys
sys.path.insert(0, "/home/claude/testler/ekip")
import sahte_model
from http.server import ThreadingHTTPServer
a = sys.argv[1:]
port = int(a[a.index("--port") + 1])
ThreadingHTTPServer(("127.0.0.1", port), sahte_model.H).serve_forever()
