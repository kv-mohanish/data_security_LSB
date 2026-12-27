import unittest
from PIL import Image
from lsb import encode_image, decode_image, capacity_bytes

class LSBTests(unittest.TestCase):
    def setUp(self):
        self.image = Image.new("RGB", (32, 32), "white")
    def test_unicode_delimiter(self):
        message = "Hello ### नमस्ते 👋"
        self.assertEqual(decode_image(encode_image(self.image, message)), message)
    def test_capacity(self):
        message = "x" * capacity_bytes(self.image)
        self.assertEqual(decode_image(encode_image(self.image, message)), message)
        with self.assertRaises(ValueError):
            encode_image(self.image, message + "x")
    def test_unencoded(self):
        with self.assertRaises(ValueError):
            decode_image(self.image)
    def test_corrupted(self):
        encoded = encode_image(self.image, "hello")
        pixels = list(encoded.getdata())
        r,g,b = pixels[32]
        pixels[32] = (r ^ 1,g,b)
        encoded.putdata(pixels)
        with self.assertRaises(ValueError):
            decode_image(encoded)
