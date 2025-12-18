import socket
from binascii import crc_hqx

s = socket.socket()
s.connect(("localhost", 5000))

s.sendall(b"CLIENT1\n")


def text_to_bits(text):
    return ''.join(f'{ord(c):08b}' for c in text)

def parity(text, even=True):
    ones = text_to_bits(text).count('1')
    if even:
        return '0' if ones % 2 == 0 else '1'
    else:
        return '1' if ones % 2 == 0 else '0'

def parity_2d(text):
    bits = text_to_bits(text)
    while len(bits) % 64 != 0:
        bits += '0'

    rows = [bits[i:i+8] for i in range(0, len(bits), 8)]
    row_p = ''.join('1' if r.count('1') % 2 else '0' for r in rows)

    col_p = ''
    for i in range(8):
        col = ''.join(r[i] for r in rows)
        col_p += '1' if col.count('1') % 2 else '0'

    return row_p + col_p

def crc16(text):
    return f"{crc_hqx(text.encode(), 0xFFFF):04X}"

def checksum(text):
    data = text.encode()
    if len(data) % 2:
        data += b'\x00'
    s = 0
    for i in range(0, len(data), 2):
        s += (data[i] << 8) + data[i+1]
        s = (s & 0xFFFF) + (s >> 16)
    return f"{~s & 0xFFFF:04X}"

def hamming74_encode(bits4):
    d1, d2, d3, d4 = map(int, bits4)
    p1 = d1 ^ d2 ^ d4
    p2 = d1 ^ d3 ^ d4
    p3 = d2 ^ d3 ^ d4
    return f"{p1}{p2}{d1}{p3}{d2}{d3}{d4}"

def hamming_encode_text(text):
    bits = text_to_bits(text)
    while len(bits) % 4 != 0:
        bits += '0'
    encoded = ''
    for i in range(0, len(bits), 4):
        encoded += hamming74_encode(bits[i:i+4])
    return encoded

text = input("Enter text to send: ")

print("""
Choose Control Method:
1 - PARITY EVEN
2 - PARITY ODD
3 - 2D PARITY
4 - CRC16
5 - HAMMING(7,4)
6 - CHECKSUM
""")

choice = input("Choice: ")

if choice == "1":
    method = "PARITY_EVEN"
    control = parity(text, True)
elif choice == "2":
    method = "PARITY_ODD"
    control = parity(text, False)
elif choice == "3":
    method = "PARITY_2D"
    control = parity_2d(text)
elif choice == "4":
    method = "CRC16"
    control = crc16(text)
elif choice == "5":
    method = "HAMMING74"
    control = hamming_encode_text(text)
elif choice == "6":
    method = "CHECKSUM"
    control = checksum(text)
else:
    print("Invalid choice")
    exit()

packet = f"{text}|{method}|{control}"

input("Press ENTER after Client2 connects...")

s.sendall(packet.encode())
s.close()

print("\nPacket sent to server.")


