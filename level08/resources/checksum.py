#!/usr/bin/python3
def compute_checksum(buf):
    acc = 0
    for i in range(len(buf)):
        acc ^= buf[i] ^ (i & 0xFF)
        acc &= 0xFFFF
    return acc

print(compute_checksum(bytes([0xAD, 0xDE])))