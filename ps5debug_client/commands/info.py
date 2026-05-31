import struct
from ..transport import Transport, Packet
from ..protocol import (
    CMD_NOP, CMD_VERSION, CMD_FW_VERSION,
    CMD_BRANDING, CMD_PLATFORM_ID, CMD_PROC_NOP,
)


def nop(t: Transport) -> None:
    t.send_command(Packet(CMD_PROC_NOP))
    t.recv_status()


def version(t: Transport) -> str:
    t.send_command(Packet(CMD_VERSION))
    length = t.recv_u32()
    return t.recv_bytes(length).decode("utf-8", errors="replace")


def fw_version(t: Transport) -> int:
    t.send_command(Packet(CMD_FW_VERSION))
    raw = t.recv_bytes(2)
    return struct.unpack("<H", raw)[0]


def branding(t: Transport) -> str:
    t.send_command(Packet(CMD_BRANDING))
    length = t.recv_u32()
    return t.recv_bytes(length).decode("utf-8", errors="replace")


def platform_id(t: Transport) -> int:
    t.send_command(Packet(CMD_PLATFORM_ID))
    raw = t.recv_bytes(2)
    return struct.unpack("<H", raw)[0]
