#!/usr/bin/env python3
"""Check a WebSocket handshake only; do not send a DB-backed chat message."""
import argparse
import base64
import os
import socket
import time

p = argparse.ArgumentParser()
p.add_argument('port', type=int)
a = p.parse_args()
key = base64.b64encode(os.urandom(16)).decode()
request = (f'GET /?pseudo=ci-probe HTTP/1.1\r\nHost: localhost:{a.port}\r\n'
           f'Upgrade: websocket\r\nConnection: Upgrade\r\nSec-WebSocket-Key: {key}\r\n'
           'Sec-WebSocket-Version: 13\r\n\r\n').encode()
for attempt in range(40):
    try:
        with socket.create_connection(('127.0.0.1', a.port), timeout=1) as stream:
            stream.sendall(request)
            response = stream.recv(4096)
            if not response.startswith(b'HTTP/1.1 101 '):
                raise SystemExit('WebSocket handshake did not return 101')
            print('WebSocket handshake passed without accessing MySQL')
            break
    except (OSError, TimeoutError):
        if attempt == 39:
            raise SystemExit('WebSocket server did not become ready')
        time.sleep(0.25)
