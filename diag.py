import socket, struct

def bitswap32(x):
    x &= 0xFFFFFFFF
    return ((x << 1) & 0xAAAAAAAA) | ((x >> 1) & 0x55555555)

s = socket.create_connection(("10.100.1.3", 744))
s.sendall(struct.pack("<III", 0xFFAABBCC, 0xBD000501, 0))
status_raw = struct.unpack("<I", s.recv(4))[0]
print(f"status raw: 0x{status_raw:08x} swapped: 0x{bitswap32(status_raw):08x}")
length = struct.unpack("<I", s.recv(4))[0]
print(f"length: {length}")
print("branding:", s.recv(length).decode())
s.close()
