import struct
from typing import List
from ..transport import Transport, Packet
from ..models import ProcessEntry, MemoryMap, ProcessInfo, ForegroundApp
from ..protocol import (
    CMD_PROC_LIST, CMD_PROC_MAPS, CMD_PROC_INFO,
    CMD_PROC_READ, CMD_PROC_WRITE, CMD_PROC_PROTECT,
    CMD_PROC_ALLOC, CMD_PROC_FREE, CMD_CONSOLE_FG_APP,
)

PROC_LIST_ENTRY_SIZE = 36
PROC_MAP_ENTRY_SIZE  = 64
PROC_INFO_RESP_SIZE  = 188


def proc_list(t: Transport) -> List[ProcessEntry]:
    t.transact(Packet(CMD_PROC_LIST))
    count = t.recv_u32()
    entries = []
    for _ in range(count):
        raw = t.recv_bytes(PROC_LIST_ENTRY_SIZE)
        name = raw[:32].rstrip(b'\x00').decode("utf-8", errors="replace")
        pid  = struct.unpack_from("<i", raw, 32)[0]
        entries.append(ProcessEntry(pid=pid, name=name))
    return entries


def proc_maps(t: Transport, pid: int) -> List[MemoryMap]:
    data = struct.pack("<I", pid)
    t.transact(Packet(CMD_PROC_MAPS, data))
    count = t.recv_u32()
    maps = []
    for _ in range(count):
        raw   = t.recv_bytes(PROC_MAP_ENTRY_SIZE)
        start  = struct.unpack_from("<Q", raw, 0)[0]
        end    = struct.unpack_from("<Q", raw, 8)[0]
        offset = struct.unpack_from("<Q", raw, 16)[0]
        prot   = struct.unpack_from("<Q", raw, 24)[0]
        name   = raw[32:64].rstrip(b'\x00').decode("utf-8", errors="replace")
        maps.append(MemoryMap(start=start, end=end, prot=prot, name=name))
    return maps


def proc_info(t: Transport, pid: int) -> ProcessInfo:
    data = struct.pack("<I", pid)
    t.transact(Packet(CMD_PROC_INFO, data))
    raw        = t.recv_bytes(PROC_INFO_RESP_SIZE)
    pid_r      = struct.unpack_from("<I", raw, 0)[0]
    name       = raw[4:44].rstrip(b'\x00').decode("utf-8", errors="replace")
    path       = raw[44:108].rstrip(b'\x00').decode("utf-8", errors="replace")
    title_id   = raw[108:124].rstrip(b'\x00').decode("utf-8", errors="replace")
    content_id = raw[124:188].rstrip(b'\x00').decode("utf-8", errors="replace")
    return ProcessInfo(pid=pid_r, name=name, path=path,
                       title_id=title_id, content_id=content_id)


def proc_read(t: Transport, pid: int, address: int, length: int) -> bytes:
    data = struct.pack("<IQI", pid, address, length)
    t.transact(Packet(CMD_PROC_READ, data))
    return t.recv_bytes(length)


def proc_write(t: Transport, pid: int, address: int, data: bytes) -> None:
    header = struct.pack("<IQI", pid, address, len(data))
    t.transact(Packet(CMD_PROC_WRITE, header))
    t._send_all(data)
    t.recv_status()


def proc_protect(t: Transport, pid: int, address: int,
                 length: int, prot: int) -> None:
    data = struct.pack("<IQII", pid, address, length, prot)
    t.transact(Packet(CMD_PROC_PROTECT, data))


def proc_alloc(t: Transport, pid: int, length: int) -> int:
    data = struct.pack("<II", pid, length)
    t.transact(Packet(CMD_PROC_ALLOC, data))
    return t.recv_u64()


def proc_free(t: Transport, pid: int, address: int, length: int) -> None:
    data = struct.pack("<IQI", pid, address, length)
    t.transact(Packet(CMD_PROC_FREE, data))


def foreground_app(t: Transport) -> ForegroundApp:
    t.transact(Packet(CMD_CONSOLE_FG_APP))
    raw        = t.recv_bytes(132)
    pid        = struct.unpack_from("<I", raw, 0)[0]
    title_id   = raw[4:20].rstrip(b'\x00').decode("utf-8", errors="replace")
    content_id = raw[20:84].rstrip(b'\x00').decode("utf-8", errors="replace")
    name       = raw[84:124].rstrip(b'\x00').decode("utf-8", errors="replace")
    version    = raw[124:132].rstrip(b'\x00').decode("utf-8", errors="replace")
    return ForegroundApp(pid=pid, title_id=title_id, content_id=content_id,
                         name=name, version=version)
