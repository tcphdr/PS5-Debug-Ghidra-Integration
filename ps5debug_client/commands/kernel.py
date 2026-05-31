import struct
from ..transport import Transport, Packet
from ..protocol import CMD_KERN_BASE, CMD_KERN_READ, CMD_KERN_WRITE


def base(t: Transport) -> int:
    t.transact(Packet(CMD_KERN_BASE))
    return t.recv_u64()


def read(t: Transport, address: int, length: int) -> bytes:
    data = struct.pack("<QI", address, length)
    t.transact(Packet(CMD_KERN_READ, data))
    return t.recv_bytes(length)


def write(t: Transport, address: int, data: bytes) -> None:
    payload = struct.pack("<QI", address, len(data)) + data
    t.transact(Packet(CMD_KERN_WRITE, payload))
    t.recv_status()


def read_u8(t: Transport, address: int) -> int:
    return struct.unpack("<B", read(t, address, 1))[0]


def read_u16(t: Transport, address: int) -> int:
    return struct.unpack("<H", read(t, address, 2))[0]


def read_u32(t: Transport, address: int) -> int:
    return struct.unpack("<I", read(t, address, 4))[0]


def read_u64(t: Transport, address: int) -> int:
    return struct.unpack("<Q", read(t, address, 8))[0]


def write_u8(t: Transport, address: int, value: int) -> None:
    write(t, address, struct.pack("<B", value))


def write_u16(t: Transport, address: int, value: int) -> None:
    write(t, address, struct.pack("<H", value))


def write_u32(t: Transport, address: int, value: int) -> None:
    write(t, address, struct.pack("<I", value))


def write_u64(t: Transport, address: int, value: int) -> None:
    write(t, address, struct.pack("<Q", value))


def read_chunked(t: Transport, address: int, length: int,
                 chunk_size: int = 0x10000) -> bytes:
    buf = bytearray()
    offset = 0
    while offset < length:
        to_read = min(chunk_size, length - offset)
        buf += read(t, address + offset, to_read)
        offset += to_read
    return bytes(buf)
