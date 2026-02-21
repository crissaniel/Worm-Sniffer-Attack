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

def handle_client(conn, addr):
    """Handles the chat session for a connected client."""
    print(f"[+] Chat session started with {addr}")
    
    # Start threads for bidirectional communication
    rcv_thread = Thread(target=receiveMsg, args=(conn,))
    snd_thread = Thread(target=sendMessage, args=(conn,))
    
    rcv_thread.start()
    snd_thread.start()
    
    rcv_thread.join()
    snd_thread.join()
    print(f"[-] Connection with {addr} closed.")
    conn.close()

if __name__ == '__main__':
    # Use '0.0.0.0' to listen on all network interfaces (needed for VM communication)
    HOST = '0.0.0.0' # Change to '0.0.0.0' or specific VM IP in your lab
    PORT = 8000
    
    # Using '127.0.0.1' as default, but in your lab, 
    # the server should bind to its own IP address.
    server_ip = '0.0.0.0' 
    
    s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    s.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    
    try:
        s.bind((server_ip, PORT))
        s.listen(1)
        print(f"[*] Server listening on {server_ip}:{PORT}")
        print("[*] Waiting for Client to connect...")
        
        while run:
            conn, addr = s.accept()
            # Handle one client at a time for this exercise
            handle_client(conn, addr)
            break 
            
    except KeyboardInterrupt:
        print("\n[!] Server shutting down...")
    except Exception as e:
        print(f"[!] Server error: {e}")
    finally:
        s.close()