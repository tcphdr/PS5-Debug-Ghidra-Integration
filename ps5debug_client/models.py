from __future__ import annotations
from dataclasses import dataclass, field
from typing import List, Optional


@dataclass
class ProcessEntry:
    pid:  int
    name: str


@dataclass
class MemoryMap:
    start:   int
    end:     int
    prot:    int
    name:    str

    @property
    def size(self) -> int:
        return self.end - self.start

    @property
    def readable(self) -> bool:
        return bool(self.prot & 0x01)

    @property
    def writable(self) -> bool:
        return bool(self.prot & 0x02)

    @property
    def executable(self) -> bool:
        return bool(self.prot & 0x04)


@dataclass
class ProcessInfo:
    pid:       int
    name:      str
    path:      str
    title_id:  str
    content_id: str


@dataclass
class ForegroundApp:
    pid:        int
    title_id:   str
    content_id: str
    name:       str
    version:    str


@dataclass
class Registers:
    rax: int = 0
    rbx: int = 0
    rcx: int = 0
    rdx: int = 0
    rsi: int = 0
    rdi: int = 0
    rbp: int = 0
    rsp: int = 0
    r8:  int = 0
    r9:  int = 0
    r10: int = 0
    r11: int = 0
    r12: int = 0
    r13: int = 0
    r14: int = 0
    r15: int = 0
    rip: int = 0
    rflags: int = 0


@dataclass
class DebugRegisters:
    dr0: int = 0
    dr1: int = 0
    dr2: int = 0
    dr3: int = 0
    dr6: int = 0
    dr7: int = 0


@dataclass
class ThreadInfo:
    tid:   int
    name:  str
    state: int


@dataclass
class StackFrame:
    rbp:       int
    rsp:       int
    saved_rbp: int
    ret_addr:  int
    flags:     int
    locals:    bytes
    code:      bytes


@dataclass
class DisasmEntry:
    addr:          int
    length:        int
    mnemonic_lo:   int
    kind:          int
    mem_base_reg:  int
    mem_index_reg: int
    mem_scale:     int
    mem_disp:      int
    rip_rel_target: int

    @property
    def is_call(self) -> bool:
        return bool(self.kind & 0x01)

    @property
    def is_ret(self) -> bool:
        return bool(self.kind & 0x02)

    @property
    def is_branch(self) -> bool:
        return bool(self.kind & 0x04)

    @property
    def is_cond_branch(self) -> bool:
        return bool(self.kind & 0x08)

    @property
    def has_mem_operand(self) -> bool:
        return bool(self.kind & 0x10)

    @property
    def is_rip_relative(self) -> bool:
        return bool(self.kind & 0x20)


@dataclass
class ScanResult:
    address: int
    value:   bytes


@dataclass
class CallResult:
    pid: int
    rax: int


@dataclass
class AllocResult:
    address: int


@dataclass
class ConsoleInfo:
    sdk_version: int
    fw_version:  int
    kernel_base: int
    title_id:    str


@dataclass
class DebugInterrupt:
    lwpid:   int
    status:  int
    tdname:  str
    reg64:   Registers     = field(default_factory=Registers)
    dbreg64: DebugRegisters = field(default_factory=DebugRegisters)
