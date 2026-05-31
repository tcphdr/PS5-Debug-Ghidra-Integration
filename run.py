#!/usr/bin/env python3

from ps5debug_client.transport import Transport
from ps5debug_client.commands import info, kernel, process
from ps5debug_client import config


def main():
    print(f"connecting to {config.HOST}:{config.PORT}...")
    with Transport(config.HOST, config.PORT, config.TIMEOUT) as t:
        print(f"branding:    {info.branding(t)}")
        print(f"fw_version:  {info.fw_version(t)}")
        print(f"platform_id: {info.platform_id(t)}")
        kbase = kernel.base(t)
        print(f"kernel_base: 0x{kbase:016x}")
        first_qword = kernel.read_u64(t, kbase)
        print(f"kbase[0]:    0x{first_qword:016x}")
        procs = process.proc_list(t)
        print(f"\nprocesses ({len(procs)}):")
        for p in procs[:5]:
            try:
                info_r = process.proc_info(t, p.pid)
                print(f"  pid={p.pid:<6} {info_r.name} {info_r.path}")
            except Exception as e:
                print(f"  pid={p.pid:<6} (info failed: {e})")

if __name__ == "__main__":
    main()
