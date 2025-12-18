import socket
import random

HOST = "localhost"
PORT = 5000

def recv_line(conn):
    data = b""
    while not data.endswith(b"\n"):
        chunk = conn.recv(1)
        if not chunk:
            break
        data += chunk
    return data.decode().strip()

def text_to_bits(text):
    return ''.join(f'{ord(c):08b}' for c in text)

def bits_to_text(bits):
    return ''.join(chr(int(bits[i:i+8], 2)) for i in range(0, len(bits), 8))

def corrupt(data, mode):
    if mode == "0":
        return data

    if mode == "1":  # BIT FLIP
        bits = list(text_to_bits(data))
        i = random.randint(0, len(bits) - 1)
        bits[i] = '0' if bits[i] == '1' else '1'
        return bits_to_text(''.join(bits))

    if mode == "2":  # SUBSTITUTION
        i = random.randint(0, len(data) - 1)
        return data[:i] + chr(random.randint(65, 90)) + data[i + 1:]

    if mode == "3":  # DELETION
        i = random.randint(0, len(data) - 1)
        return data[:i] + data[i + 1:]

    if mode == "4":  # INSERTION
        i = random.randint(0, len(data))
        return data[:i] + chr(random.randint(97, 122)) + data[i:]

    if mode == "5":  # SWAP
        if len(data) < 2:
            return data
        i = random.randint(0, len(data) - 2)
        return data[:i] + data[i + 1] + data[i] + data[i + 2:]

    if mode == "6":  # MULTI BIT FLIP
        for _ in range(3):
            data = corrupt(data, "1")
        return data

    if mode == "7":  # BURST
        if len(data) < 3:
            return data
        i = random.randint(0, len(data) - 3)
        length = random.randint(3, min(8, len(data) - i))
        return data[:i] + "#" * length + data[i + length:]

    return data


server = socket.socket()
server.bind((HOST, PORT))
server.listen(2)

print("Server started. Waiting for clients...")

client1 = None
client2 = None

while client1 is None or client2 is None:
    conn, _ = server.accept()
    role = recv_line(conn)

    if role == "CLIENT1" and client1 is None:
        client1 = conn
        print("Client1 connected.")
    elif role == "CLIENT2" and client2 is None:
        client2 = conn
        print("Client2 connected.")
    else:
        conn.close()

print("Waiting for packet from Client1...")
packet = ""
while not packet:
    packet = client1.recv(4096).decode()

client1.close()

data, method, control = packet.split("|")

print("""
Choose Error Injection:
0 - NONE
1 - BIT FLIP
2 - SUBSTITUTION
3 - DELETION
4 - INSERTION
5 - SWAP
6 - MULTI BIT FLIP
7 - BURST
""")

mode = input("Choice: ")

corrupted = corrupt(data, mode)
forward_packet = f"{corrupted}|{method}|{control}"

client2.sendall(forward_packet.encode())
client2.close()

print("Packet forwarded to Client2.")
print("Server finished.")
