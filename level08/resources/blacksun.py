#!/usr/bin/python3
import socket, struct

SOCK_PATH = "/run/blacksun/blacksun.sock"

s = socket.socket(socket.AF_UNIX, socket.SOCK_STREAM)
s.connect(SOCK_PATH)
b = bytes([0b00000001, 0x02, 0x00, 0x00, 0x00, 0x72, 0x00, 0x00, 0xAD, 0xDE])
s.sendall(b)
print(s.recv(512).decode(errors="replace"))
bb = bytes([0b01000001, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00])