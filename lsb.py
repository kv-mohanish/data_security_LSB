"""Educational RGB LSB encoding, not cryptography."""
import struct
import zlib
import numpy as np
from PIL import Image

HEADER = struct.Struct(">4sII")
MAGIC = b"LSB1"

def capacity_bytes(image):
    return max(0, image.width * image.height * 3 // 8 - HEADER.size)

def encode_image(image, message):
    payload = message.encode("utf-8")
    if len(payload) > capacity_bytes(image) or image.width * image.height * 3 < HEADER.size * 8:
        raise ValueError("Message exceeds this image's byte capacity.")
    frame = HEADER.pack(MAGIC, len(payload), zlib.crc32(payload)) + payload
    arr = np.array(image.convert("RGB"), dtype=np.uint8)
    flat = arr.reshape(-1)
    bits = np.unpackbits(np.frombuffer(frame, dtype=np.uint8))
    flat[:len(bits)] = (flat[:len(bits)] & 254) | bits
    return Image.fromarray(arr)

def decode_image(image):
    flat = np.asarray(image.convert("RGB"), dtype=np.uint8).reshape(-1)
    header_bits = HEADER.size * 8
    if len(flat) < header_bits:
        raise ValueError("Image is too small to contain a message.")
    raw = np.packbits(flat[:header_bits] & 1).tobytes()
    magic, length, checksum = HEADER.unpack(raw)
    if magic != MAGIC or length > capacity_bytes(image):
        raise ValueError("No valid message header found.")
    payload = np.packbits(flat[header_bits:header_bits+length*8] & 1).tobytes()
    if zlib.crc32(payload) != checksum:
        raise ValueError("Message integrity check failed.")
    return payload.decode("utf-8")
