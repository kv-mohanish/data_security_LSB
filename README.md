# LSB Image Steganography Lab

A Streamlit educational demo of how least significant bits in RGB pixels can carry UTF-8 text. Uses NumPy for vectorized image processing and Pillow for image I/O; capacity, framing and CRC checks reject invalid or corrupted messages. It is **not encryption** or a secure secret-sharing tool. Use synthetic, non-sensitive data. Only PNG preserves the encoded bits reliably. The new format is not compatible with the old delimiter-based format.

## Run
```sh
python -m venv .venv
# Activate the environment (Windows: .venv\Scripts\activate; macOS/Linux: source .venv/bin/activate)
pip install -r requirements.txt
streamlit run Assingment.py
python -m unittest discover -s tests
```
