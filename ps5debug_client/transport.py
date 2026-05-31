import socket, struct, threading
from dataclasses import dataclass
from enum import IntEnum
from typing import Optional

PACKET_MAGIC  = 0xFFAABBCC
PACKET_HEADER = struct.Struct("<III")  # magic, cmd, datalen

class PS5DebugError(Exception):
    pass

class Status(IntEnum):
    SUCCESS    = 0x80000000
    ERROR      = 0xF0000001
    TOO_MUCH   = 0xF0000002
    DATA_NULL  = 0xF0000003
    ALREADY_DB = 0xF0000004
    INVALID_IDX= 0xF0000005

def bitswap32(x: int) -> int:
    x &= 0xFFFFFFFF
    return ((x << 1) & 0xAAAAAAAA) | ((x >> 1) & 0x55555555)

@dataclass
class Packet:
    cmd:     int
    data:    bytes = b""

class Transport:
    def __init__(self, host: str, port: int = 744, timeout: float = 10.0):
        self.host    = host
        self.port    = port
        self.timeout = timeout
        self._sock:  Optional[socket.socket] = None
        self._lock   = threading.Lock()

    def connect(self) -> None:
        if self._sock:
            return
        s = socket.create_connection((self.host, self.port), self.timeout)
        s.setsockopt(socket.IPPROTO_TCP, socket.TCP_NODELAY, 1)
        s.setsockopt(socket.SOL_SOCKET, socket.SO_SNDBUF, 0)
        s.settimeout(self.timeout)
        self._sock = s

    def disconnect(self) -> None:
        if self._sock:
            try:
                self._sock.close()
            except OSError:
                pass
            self._sock = None

    def __enter__(self):
        self.connect()
        return self

    def __exit__(self, *_):
        self.disconnect()

    def _send_all(self, data: bytes) -> None:
        view = memoryview(data)
        sent = 0
        while sent < len(data):
            n = self._sock.send(view[sent:])
            if n == 0:
                raise PS5DebugError("connection closed during send")
            sent += n

    def _recv_exact(self, n: int) -> bytes:
        buf = bytearray(n)
        view = memoryview(buf)
        received = 0
        while received < n:
            chunk = self._sock.recv_into(view[received:], n - received,
                                         socket.MSG_WAITALL)
            if chunk == 0:
                raise PS5DebugError("connection closed during recv")
            received += chunk
        return bytes(buf)

    def send_command(self, packet: Packet) -> None:
        with self._lock:
            header = PACKET_HEADER.pack(PACKET_MAGIC, packet.cmd, len(packet.data))
            raw = header + packet.data
            #print(f"DEBUG sending {len(raw)} bytes: {raw.hex()}")
            self._send_all(raw)

    def recv_status(self) -> Status:
        raw = self._recv_exact(4)
        (word,) = struct.unpack("<I", raw)
        swapped = bitswap32(word)
        try:
            return Status(swapped)
        except ValueError:
            raise PS5DebugError(f"unknown status word 0x{swapped:08x} (raw 0x{word:08x})")

    def recv_u32(self) -> int:
        (v,) = struct.unpack("<I", self._recv_exact(4))
        return v

    def recv_u64(self) -> int:
        (v,) = struct.unpack("<Q", self._recv_exact(8))
        return v

    def recv_bytes(self, n: int) -> bytes:
        return self._recv_exact(n)

    def send_fresh(self, packet: Packet) -> None:
        self.disconnect()
        self.connect()
        self.send_command(packet)

    def transact(self, packet: Packet) -> Status:
        self.disconnect()
        self.connect()
        self.send_command(packet)
        status = self.recv_status()
        if status == Status.ERROR:
            raise PS5DebugError(f"server returned CMD_ERROR for cmd 0x{packet.cmd:08x}")
        if status == Status.DATA_NULL:
            raise PS5DebugError(f"server returned CMD_DATA_NULL for cmd 0x{packet.cmd:08x}")
        return status
