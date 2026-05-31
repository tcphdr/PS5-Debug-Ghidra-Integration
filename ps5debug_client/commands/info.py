import struct
from ..transport import Transport, Packet
from ..protocol import (
    CMD_NOP, CMD_VERSION, CMD_FW_VERSION,
    CMD_BRANDING, CMD_PLATFORM_ID,
)


def nop(t: Transport) -> None:
    t.transact(Packet(CMD_NOP))


def version(t: Transport) -> int:
    t.transact(Packet(CMD_VERSION))
    return t.recv_u32()


def fw_version(t: Transport) -> int:
    t.transact(Packet(CMD_FW_VERSION))
    return t.recv_u32()


def branding(t: Transport) -> str:
    t.transact(Packet(CMD_BRANDING))
    length = t.recv_u32()
    return t.recv_bytes(length).decode("utf-8", errors="replace")


def platform_id(t: Transport) -> int:
    t.transact(Packet(CMD_PLATFORM_ID))
    return t.recv_u64()
