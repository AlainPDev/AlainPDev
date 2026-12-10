
#!/usr/bin/env python3

"""
DNS Network Analyzer - Version 2

Educational network security project.

Features:
- DNS packet capture
- DNS query identification
- DNS response identification
- Domain extraction
- DNS record type identification
- DNS response code analysis
- Answer record inspection
- JSONL logging
- Exception handling
- Graceful shutdown

Use only on networks you own or are
authorized to monitor.
"""

import scapy.all as scapy

import argparse
import logging
import json
import sys

from datetime import datetime, timezone
from pathlib import Path


# -----------------------------------------
# CONFIGURATION
# -----------------------------------------

OUTPUT_FILE = Path("dns_traffic.jsonl")
LOG_FILE = Path("dns_analyzer.log")

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
    handlers=[
        logging.FileHandler(LOG_FILE),
        logging.StreamHandler()
    ]
)

logger = logging.getLogger(__name__)

packet_count = 0


# -----------------------------------------
# DNS RECORD TYPE MAPPING
# -----------------------------------------

DNS_TYPES = {
    1: "A",
    2: "NS",
    5: "CNAME",
    6: "SOA",
    12: "PTR",
    15: "MX",
    16: "TXT",
    28: "AAAA",
    33: "SRV",
    65: "HTTPS"
}


# -----------------------------------------
# DECODE PACKET FIELDS
# -----------------------------------------

def decode_field(value):

    if isinstance(value, bytes):

        return value.decode(
            "utf-8",
            errors="replace"
        ).rstrip("\x00")

    return str(value) if value is not None else ""


# -----------------------------------------
# GET IP ADDRESSES
# -----------------------------------------

def get_packet_addresses(packet):

    source = None
    destination = None

    if packet.haslayer(scapy.IP):

        source = packet[scapy.IP].src
        destination = packet[scapy.IP].dst

    elif packet.haslayer(scapy.IPv6):

        source = packet[scapy.IPv6].src
        destination = packet[scapy.IPv6].dst

    return source, destination


# -----------------------------------------
# EXTRACT DNS ANSWERS
# -----------------------------------------

def get_dns_answers(dns):

    answers = []
    record = dns.an

    try:

        count = min(int(dns.ancount), 50)

    except (TypeError, ValueError):

        count = 0

    for _ in range(count):

        if not isinstance(record, scapy.DNSRR):
            break

        answers.append({
            "name": decode_field(record.rrname),
            "type": DNS_TYPES.get(
                int(record.type),
                str(record.type)
            ),
            "ttl": int(record.ttl),
            "data": decode_field(record.rdata)
        })

        record = record.payload

    return answers


# -----------------------------------------
# EXTRACT DNS INFORMATION
# -----------------------------------------

def get_dns_info(packet):

    if not packet.haslayer(scapy.DNS):
        return None

    dns = packet[scapy.DNS]

    source, destination = get_packet_addresses(
        packet
    )

    timestamp = datetime.fromtimestamp(
        float(packet.time),
        tz=timezone.utc
    ).isoformat()

    is_response = bool(dns.qr)

    info = {
        "timestamp": timestamp,
        "source_ip": source,
        "destination_ip": destination,
        "message_type": (
            "RESPONSE" if is_response else "QUERY"
        ),
        "transaction_id": int(dns.id),
        "response_code": int(dns.rcode),
        "questions": [],
        "answers": []
    }

    # Extract DNS questions

    if dns.qd:

        questions = dns.qd

        while isinstance(questions, scapy.DNSQR):

            qtype = int(questions.qtype)

            info["questions"].append({
                "domain": decode_field(
                    questions.qname
                ).rstrip("."),
                "record_type": DNS_TYPES.get(
                    qtype,
                    str(qtype)
                )
            })

            questions = questions.payload

    # Extract DNS answers

    if is_response:

        info["answers"] = get_dns_answers(dns)

    return info


# -----------------------------------------
# DISPLAY DNS INFORMATION
# -----------------------------------------

def display_dns_info(info):

    print("\n" + "=" * 55)

    print(
        f"[+] DNS {info['message_type']} DETECTED"
    )

    print("-" * 55)

    print(f"Timestamp: {info['timestamp']}")
    print(f"Source IP: {info['source_ip']}")
    print(f"Destination IP: {info['destination_ip']}")
    print(f"Transaction ID: {info['transaction_id']}")
    print(f"Response Code: {info['response_code']}")

    for question in info["questions"]:

        print(f"Domain: {question['domain']}")
        print(f"Record Type: {question['record_type']}")

    for answer in info["answers"]:

        print("\nDNS ANSWER")

        print(f"Name: {answer['name']}")
        print(f"Type: {answer['type']}")
        print(f"TTL: {answer['ttl']}")
        print(f"Data: {answer['data']}")

    print("=" * 55)


# -----------------------------------------
# SAVE RESULTS
# -----------------------------------------

def save_to_file(info):

    try:

        with OUTPUT_FILE.open(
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
            "Unable to save DNS information: %s",
            error
        )


# -----------------------------------------
# PROCESS CAPTURED PACKETS
# -----------------------------------------

def process_packet(packet):

    global packet_count

    try:

        if not packet.haslayer(scapy.DNS):
            return

        info = get_dns_info(packet)

        if info is None:
            return

        packet_count += 1

        display_dns_info(info)

        save_to_file(info)

        logger.info(
            "DNS %s observed from %s",
            info["message_type"],
            info["source_ip"]
        )

    except Exception:

        logger.exception(
            "Error processing DNS packet"
        )


# -----------------------------------------
# START PACKET CAPTURE
# -----------------------------------------

def sniff(interface):

    logger.info(
        "Starting DNS monitoring on %s",
        interface
    )

    print("\n[*] DNS Network Analyzer V2")
    print("[*] Monitoring DNS traffic")
    print("[*] Press CTRL+C to stop\n")

    try:

        scapy.sniff(
            iface=interface,
            filter="port 53",
            prn=process_packet,
            store=False
        )

    except PermissionError:

        logger.error(
            "Insufficient permissions for packet capture."
        )

    except OSError as error:

        logger.error(
            "Capture/interface error: %s",
            error
        )

    except KeyboardInterrupt:

        logger.info(
            "DNS monitoring interrupted."
        )

    finally:

        print("\n[*] Monitoring stopped.")

        print(
            f"[*] Packets processed: {packet_count}"
        )


# -----------------------------------------
# COMMAND LINE INTERFACE
# -----------------------------------------

def main():

    parser = argparse.ArgumentParser(
        description="DNS Network Analyzer V2"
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

    except Exception:

        logger.exception(
            "Unexpected application error"
        )

        sys.exit(1)
