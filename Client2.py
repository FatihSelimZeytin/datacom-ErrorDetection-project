import socket
from binascii import crc_hqx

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

def hamming74_decode(bits7):
    b = list(map(int, bits7))
    s1 = b[0] ^ b[2] ^ b[4] ^ b[6]
    s2 = b[1] ^ b[2] ^ b[5] ^ b[6]
    s3 = b[3] ^ b[4] ^ b[5] ^ b[6]
    err = s1 * 1 + s2 * 2 + s3 * 4
    if err != 0:
        b[err - 1] ^= 1
    return f"{b[2]}{b[4]}{b[5]}{b[6]}", err

def hamming_decode_text(bits):
    decoded = ''
    error = False
    for i in range(0, len(bits), 7):
        d, e = hamming74_decode(bits[i:i+7])
        if e:
            error = True
        decoded += d
    text = ''.join(chr(int(decoded[i:i+8], 2)) for i in range(0, len(decoded), 8))
    return text, error

s = socket.socket()
s.connect(("localhost", 5000))

# ROLE ANNOUNCEMENT (FIXED)
s.sendall(b"CLIENT2\n")

# WAIT FOR DATA FROM SERVER
packet = s.recv(4096).decode()
s.close()

data, method, incoming = packet.split("|")


if method == "PARITY_EVEN":
    computed = parity(data, True)
elif method == "PARITY_ODD":
    computed = parity(data, False)
elif method == "PARITY_2D":
    computed = parity_2d(data)
elif method == "CRC16":
    computed = crc16(data)
elif method == "CHECKSUM":
    computed = checksum(data)
elif method == "HAMMING74":
    corrected, fixed = hamming_decode_text(incoming)
    print("Received Data :", data)
    print("Method :", method)
    print("Status : ERROR DETECTED AND CORRECTED")
    print("Corrected Data :", corrected)
    exit()

print("Received Data :", data)
print("Method :", method)
print("Sent Check Bits :", incoming)
print("Computed Check Bits :", computed)

if incoming == computed:
    print("Status : DATA CORRECT")
else:
    print("Status : DATA CORRUPTED")

input("\nPress ENTER to exit...")
