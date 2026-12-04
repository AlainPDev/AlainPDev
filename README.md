# Offensive Security & Network Tooling Arsenal

A curated collection of custom penetration testing utilities, network scanners, and red team proof-of-concepts written in **Python**, **Go**, and **Bash**. 

This repository serves as an active research lab and portfolio documenting offensive security mechanics, protocol analysis, and automated reconnaissance workflows.

> **⚠️ Legal & Ethical Disclaimer:** All scripts, binaries, and proof-of-concepts in this repository are developed **strictly for educational purposes, academic research, and authorized security assessments**. Unauthorized access, scanning, or exploitation of systems without explicit, prior written permission from the system owner is illegal. The author assumes no liability and is not responsible for any misuse or damage caused by these tools.

---

## 📂 Repository Structure

Tools are organized by functional category and primary programming language:

```text
├── reconnaissance/       # Host discovery, port scanners, and OSINT automation
├── web-security/         # HTTP fuzzers, header analyzers, and vulnerability checks
├── network-attacks/      # Packet crafting, MITM utilities, and protocol parsers
├── red-team-pocs/        # Post-exploitation, payload delivery, and Windows/Linux lab utilities
└── automation-scripts/   # Bash wrappers and environment setup helpers
```

---

## 🛠️ Tool Index

*Note: This repository is actively maintained as new research and lab modules are completed.*

### 🐍 Python Tools
*Focus: Rapid prototyping, packet manipulation (`scapy`), web requests, and automation.*
* **`[scanner_name.py]`** *(Coming Soon)* – Multi-threaded TCP/UDP port scanner and service banner grabber.
* **`[web_enum.py]`** *(Coming Soon)* – Automated directory brute-forcer and HTTP response analyzer.
* **`[packet_sniffer.py]`** *(Coming Soon)* – Custom network traffic sniffer for analyzing raw Ethernet, IP, and TCP/UDP headers.

### 🐹 Go (Golang) Tools
*Focus: High-concurrency network scanning, cross-platform standalone binaries, and speed.*
* **`[go-recon]`** *(Coming Soon)* – Concurrent subdomain enumerator and DNS resolver utilizing worker pools.
* **`[go-portscan]`** *(Coming Soon)* – Fast, lightweight TCP connect scanner compiled for Linux and Windows targets.

### 🐚 Bash & System Utilities
*Focus: Linux privilege escalation checks, log parsing, and reconnaissance chaining.*
* **`[recon_wrapper.sh]`** *(Coming Soon)* – Automates initial enumeration workflows by chaining standard Linux networking utilities.

---

## 🚀 Getting Started

### Prerequisites
Depending on the tool you intend to run, ensure your lab environment has the following installed:
* **Python:** `3.10+` with `pip`
* **Go:** `1.21+` (for compiling Go source files into standalone binaries)
* **OS:** Linux (Kali, Parrot, or Ubuntu recommended) or Windows/macOS via WSL2

### General Setup

1. **Clone the repository:**
   ```bash
   git clone https://github.com[your-username]/[repo-name].git
   cd [repo-name]
   ```

2. **For Python tools:**
   Navigate to the specific tool's directory and install its dependencies (if a `requirements.txt` is present):
   ```bash
   cd reconnaissance/[tool-folder]
   pip install -r requirements.txt
   python3 [script_name].py -h
   ```

3. **For Go tools:**
   Navigate to the Go project directory and build the binary:
   ```bash
   cd reconnaissance/[go-tool-folder]
   go build -o [tool-name] main.go
   ./[tool-name] -h
   ```

---

## 🎯 Core Focus Areas

* **Network Fundamentals:** Low-level socket programming, raw packet inspection, and protocol behavior.
* **Concurrency & Performance:** Leveraging Go goroutines and Python threading/asyncio to optimize scanning speed without overwhelming target networks.
* **Offensive Mechanics:** Understanding how red team tools operate under the hood to build better detection and defense strategies.

---

## 📄 License

This project is licensed under the MIT License. See the `LICENSE` file for full details.
