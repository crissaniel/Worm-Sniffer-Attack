import socket
from threading import Thread
import sys
import struct

# Global flag to keep the threads running
run = True

def send_packet(sock, data: bytes):
    """Sends a length-prefixed packet over the socket."""
    header = struct.pack(">I", len(data))
    sock.sendall(header + data)

def receive_packet(sock) -> bytes:
    """Receives a length-prefixed packet from the socket."""
    length_data = b""
    while len(length_data) < 4:
        chunk = sock.recv(4 - len(length_data))
        if not chunk:
            raise ConnectionError("socket closed while reading length")
        length_data += chunk
    length = struct.unpack(">I", length_data)[0]
    
    data = b""
    while len(data) < length:
        chunk = sock.recv(length - len(data))
        if not chunk:
            raise ConnectionError("socket closed while reading payload")
        data += chunk
    return data

def receiveMsg(sock):
    """Continuously receives and prints messages in plaintext."""
    global run
    while run:
        try:
            data = receive_packet(sock)
            if not data:
                continue
            
            # Decode the plaintext message
            message = data.decode('utf-8')
            
            # Clear current input line and print received message
            sys.stdout.write('\r' + ' ' * 80 + '\r')
            print(f"Message Received: {message}")
            print('Type Message: ', end='', flush=True)
            
        except Exception as e:
            if run:
                print(f"\n[!] Connection lost: {e}")
            run = False
            break

def sendMessage(sock):
    """Continuously takes user input and sends it in plaintext."""
    global run
    while run:
        try:
            msg = input("Type Message: ")
            if msg.lower() == "exit":
                run = False
                break
            
            # Send message directly as bytes without encryption
            send_packet(sock, msg.encode('utf-8'))
            
        except Exception as e:
            if run:
                print(f"[!] Sending error: {e}")
            run = False
            break

if __name__ == '__main__':
    # Change this to the IP address of your Server VM
    SERVER_IP = '192.168.150.129' 
    PORT = 8000
    
    sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    
    try:
        sock.connect((SERVER_IP, PORT))
        print(f"[*] Connected to server on {SERVER_IP}:{PORT}")

        # Start threads for bidirectional communication
        rcv_thread = Thread(target=receiveMsg, args=(sock,))
        snd_thread = Thread(target=sendMessage, args=(sock,))
        
        rcv_thread.start()
        snd_thread.start()
        
        rcv_thread.join()
        snd_thread.join()
        
    except KeyboardInterrupt:
        print("\n[!] Client shutting down...")
    except Exception as e:
        print(f"[!] Connection error: {e}")
    finally:
        sock.close()