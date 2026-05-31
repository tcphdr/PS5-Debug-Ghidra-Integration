#!/usr/bin/env python3

from ps5debug_client.transport import Transport, Packet
from ps5debug_client.commands import info, kernel
from ps5debug_client import config

# Do we really need this here? looks ugly.
from ps5debug_client.protocol import CMD_BRANDING

def main():
    print(f"connecting to {config.HOST}:{config.PORT}...")
    with Transport(config.HOST, config.PORT, config.TIMEOUT) as t:
        print(f"branding:    {info.branding(t)}")
        print(f"fw_version:  {info.fw_version(t)}")
        print(f"platform_id: {info.platform_id(t)}")

if __name__ == "__main__":
    main()
