Worm Exfiltration & Network Sniffing Simulation
This repository contains a Python-based simulation of a network compromise involving a Victim, a Server, and an Attacker. The project demonstrates how a worm can be used to sniff local chat traffic on a compromised machine and exfiltrate that data to a remote command-and-control (C2) server.

🏗️ Architecture
The environment consists of three distinct nodes (typically implemented as Virtual Machines):

Client (Victim): The compromised machine running the worm and a legitimate chat application.

Server: The legitimate endpoint receiving messages from the client.

Attacker (Kali Linux): The machine acting as the listener/viewer for exfiltrated data.

📂 Project Structure
client-debug.py: The legitimate chat client used by the victim.

server-debug.py: The chat server that handles incoming connections.

worm-sniffer.py: The malicious script that captures packets using raw sockets and forwards them.

sniffer-receiver.py: The attacker's script to display stolen data on the terminal.

🚀 Getting Started
1. Prerequisites
Python 3.x

Root/Sudo privileges on the Victim machine (required for raw socket access).

Network connectivity between all three VMs.

2. Setup & Execution
Step 1: Start the Attacker Viewer (Kali)
Listen for incoming "stolen" data from the worm:

Bash
python3 sniffer-receiver.py
Step 2: Start the Chat Server (Ubuntu)
Bash
python3 server-debug.py
Step 3: Deploy the Worm (Ubuntu Victim)
The worm requires special capabilities to capture raw packets without running everything as root. You can grant these permissions to the Python binary:

Bash
sudo setcap cap_net_raw,cap_net_admin=eip /usr/bin/python3.13
python3 worm-sniffer.py
Step 4: Run the Chat Client (Ubuntu Victim)
Open a new terminal tab on the Victim machine and start a legitimate chat:

Bash
python3 client-debug.py
🔍 Verification
Type a message in the Client terminal (e.g., "Hello, this is a secret!").

Confirm the message is received by the Server.

Check the Attacker Viewer. You should see the intercepted message displayed along with the source and destination IP addresses.

⚠️ Disclaimer
This project is for educational purposes only. It was developed as part of a computer engineering exercise to understand network vulnerabilities and the mechanics of data exfiltration. Unauthorized use of these scripts against systems you do not own is illegal.
