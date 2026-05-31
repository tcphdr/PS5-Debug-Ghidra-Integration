import os
from dotenv import load_dotenv

load_dotenv()

HOST         = os.getenv("PS5_HOST", "192.168.1.1")
PORT         = int(os.getenv("PS5_PORT", "744"))
TIMEOUT      = float(os.getenv("PS5_TIMEOUT", "10.0"))
DEBUG_PORT   = int(os.getenv("PS5_DEBUG_PORT", "755"))
KLOG_PORT    = int(os.getenv("PS5_KLOG_PORT", "3232"))
