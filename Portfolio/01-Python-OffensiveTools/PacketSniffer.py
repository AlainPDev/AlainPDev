
#!/usr/bin/env python3

"""
HTTP Network Analyzer - Version 2

Educational network security project.

Features:
- HTTP packet capture
- HTTP request identification
- Host extraction
- URL/path extraction
- HTTP method identification
- Content-Type identification
- Timestamp logging
- JSON output
- Exception handling
- Graceful shutdown

Use only on networks you own or are
explicitly authorized to monitor.
"""

import scapy.all as scapy
from scapy.layers import http

import argparse
import logging
import json
import sys
import signal

from datetime import datetime, timezone
from pathlib import Path


# -----------------------------------------
# CONFIGURATION
# -----------------------------------------

LOG_FILE = "http_analyzer.log"
OUTPUT_FILE = "http_traffic.jsonl"

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
    handlers=[
        logging.FileHandler(LOG_FILE),
        logging.StreamHandler()
    ]
)

logger = logging.getLogger(__name__)


# -----------------------------------------
# GLOBAL CONFIGURATION
# -----------------------------------------

packet_count = 0
running = True


# -----------------------------------------
# FORMAT PACKET DATA
# -----------------------------------------

def decode_field(value):

    if isinstance(value, bytes):
        return value.decode(
            "utf-8",
            errors="replace"
        )

    return str(value) if value is not None else ""


# -----------------------------------------
# EXTRACT HTTP METADATA
# -----------------------------------------

def get_http_info(packet):

    if not packet.haslayer(http.HTTPRequest):
        return None

    request = packet[http.HTTPRequest]

    host = decode_field(
        getattr(request, "Host", b"")
    )

    path = decode_field(
        getattr(request, "Path", b"")
    )

    method = decode_field(
        getattr(request, "Method", b"")
    )

    content_type = decode_field(
        getattr(request, "Content_Type", b"")
    )

    timestamp = datetime.fromtimestamp(
        float(packet.time),
        tz=timezone.utc
    ).isoformat()

    return {
        "timestamp": timestamp,
        "source_ip": packet[scapy.IP].src
            if packet.haslayer(scapy.IP) else None,
        "destination_ip": packet[scapy.IP].dst
            if packet.haslayer(scapy.IP) else None,
        "method": method,
        "host": host,
        "path": path,
        "content_type": content_type
    }


# -----------------------------------------
# DISPLAY HTTP INFORMATION
# -----------------------------------------

def display_http_info(info):

    print("\n" + "=" * 55)

    print("[+] HTTP REQUEST DETECTED")

    print("-" * 55)

    print(f"Timestamp:     {info['timestamp']}")
    print(f"Source IP:     {info['source_ip']}")
    print(f"Destination:   {info['destination_ip']}")
    print(f"Method:        {info['method']}")
    print(f"Host:          {info['host']}")
    print(f"Path:          {info['path']}")
    print(f"Content-Type:  {info['content_type']}")

    print("=" * 55)


# -----------------------------------------
# SAVE RESULTS TO JSONL
# -----------------------------------------

def save_to_file(info):

    try:

        with open(
            OUTPUT_FILE,
            "a",
            encoding="utf-8"
        ) as file:

            json.dump(
                info,
                file,
                ensure_ascii=False
            )

            file.write("\n")

    except OSError as error:

        logger.error(
            "Unable to save output: %s",
            error
        )


# -----------------------------------------
# PROCESS CAPTURED PACKETS
# -----------------------------------------

def process_packet(packet):

    global packet_count

    try:

        if not packet.haslayer(http.HTTPRequest):
            return

        info = get_http_info(packet)

        if info is None:
            return

        packet_count += 1

        display_http_info(info)

        save_to_file(info)

        logger.info(
            "HTTP request observed: %s %s%s",
            info["method"],
            info["host"],
            info["path"]
        )

    except Exception as error:

        logger.error(
            "Packet processing error: %s",
            error
        )


# -----------------------------------------
# PACKET CAPTURE
# -----------------------------------------

def sniff(interface):

    logger.info(
        "Starting HTTP monitoring on %s",
        interface
    )

    print("\n[*] HTTP Network Analyzer V2")
    print("[*] Monitoring HTTP requests")
    print("[*] Press CTRL+C to stop\n")

    try:

        scapy.sniff(
            iface=interface,
            filter="tcp port 80",
            prn=process_packet,
            store=False
        )

    except PermissionError:

        logger.error(
            "Insufficient privileges for packet capture."
        )

    except OSError as error:

        logger.error(
            "Network interface/capture error: %s",
            error
        )

    except KeyboardInterrupt:

        logger.info("Monitoring interrupted.")

    finally:

        print("\n[*] Monitoring stopped.")
        print(f"[*] HTTP requests observed: {packet_count}")


# -----------------------------------------
# COMMAND LINE ARGUMENTS
# -----------------------------------------

def main():

    parser = argparse.ArgumentParser(
        description="HTTP Network Analyzer V2"
    )

    parser.add_argument(
        "-i",
        "--interface",
        required=True,
        help="Network interface to monitor"
    )

    args = parser.parse_args()

    sniff(args.interface)


# -----------------------------------------
# PROGRAM ENTRY POINT
# -----------------------------------------

if __name__ == "__main__":

    try:

        main()

    except KeyboardInterrupt:

        print("\n[+] Program terminated.")

    except Exception as error:

        logger.exception(
            "Unexpected program error: %s",
            error
        )

        sys.exit(1)
