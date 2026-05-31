#!/usr/bin/env python3

from ps5debug_client.transport import Transport
from ps5debug_client.commands import info, kernel
from ps5debug_client import config


def main():
    print(f"connecting to {config.HOST}:{config.PORT}...")
    with Transport(config.HOST, config.PORT, config.TIMEOUT) as t:
        print(f"fw_version:  0x{info.fw_version(t):08x}")

#def main():
#    print(f"connecting to {config.HOST}:{config.PORT}...")
#    with Transport(config.HOST, config.PORT, config.TIMEOUT) as t:
#        print(f"branding:    {info.branding(t)}")
#        print(f"fw_version:  0x{info.fw_version(t):08x}")
#        print(f"platform_id: 0x{info.platform_id(t):016x}")
#        kbase = kernel.base(t)
#        print(f"kernel_base: 0x{kbase:016x}")
#        first_qword = kernel.read_u64(t, kbase)
#        print(f"kbase[0]:    0x{first_qword:016x}")

if __name__ == "__main__":
    main()
