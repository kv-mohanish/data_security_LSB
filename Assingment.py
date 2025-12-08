import streamlit as st
from PIL import Image
import numpy as np
import io
import binascii

# --- Helper Functions ---

def text_to_binary(text):
    """Converts a string to its binary representation."""
    # Add a delimiter for the end of the message (e.g., '###')
    text += '###'
    return ''.join(format(ord(i), '08b') for i in text)

def binary_to_text(binary):
    """Converts a binary string back to text."""
    # Split the binary string into 8-bit chunks
    chars = []
    for i in range(0, len(binary), 8):
        byte = binary[i:i+8]
        # Handle cases where the last byte might be incomplete (shouldn't happen with the delimiter)
        if len(byte) == 8:
            chars.append(chr(int(byte, 2)))
    
    # Reconstruct the string and find the delimiter
    message = "".join(chars)
    delimiter = '###'
    if delimiter in message:
        return message.split(delimiter)[0]
    return message

def encode_image(img, secret_message):
    """Hides the secret message in the image using LSB."""
    
    # 1. Convert text to binary string
    binary_message = text_to_binary(secret_message)
    data_len = len(binary_message)

    # Convert image to numpy array for efficient manipulation
    img_array = np.array(img)
    rows, cols, channels = img_array.shape
    
    # Calculate the maximum capacity (pixels * 3 channels * 1 bit per channel)
    max_bits = rows * cols * 3
    if data_len > max_bits:
        st.error(f"Message is too long. Max characters: {max_bits // 8}")
        return None

    # 2. Embed the message
    data_index = 0
    
    # Iterate through all pixels (row, col, channel)
    for r in range(rows):
        for c in range(cols):
            for ch in range(channels):
                if data_index < data_len:
                    # Get the current color value
                    current_value = img_array[r, c, ch]
                    
                    # Overwrite the Least Significant Bit (LSB)
                    # (current_value & 0b11111110) clears the LSB
                    # | int(binary_message[data_index]) sets the LSB to the message bit
                    
                    new_value = (current_value & 254) | int(binary_message[data_index])
                    img_array[r, c, ch] = new_value
                    data_index += 1
                else:
                    break # Message is fully embedded
            if data_index >= data_len:
                break
        if data_index >= data_len:
            break
            
    # Convert the modified numpy array back to an Image object
    stego_img = Image.fromarray(img_array.astype('uint8'))
    return stego_img

def decode_image(img):
    """Extracts the secret message from the LSBs of the image."""
    
    img_array = np.array(img)
    rows, cols, channels = img_array.shape
    
    binary_data = ""
    delimiter = text_to_binary('###')
    delimiter_len = len(delimiter)
    
    # 1. Extract LSBs
    for r in range(rows):
        for c in range(cols):
            for ch in range(channels):
                # Extract the LSB: (value & 1)
                binary_data += str(img_array[r, c, ch] & 1)
                
                # Check for the delimiter early to stop extraction
                if len(binary_data) >= delimiter_len and binary_data[-delimiter_len:] == delimiter:
                    break
            if len(binary_data) >= delimiter_len and binary_data[-delimiter_len:] == delimiter:
                break
        if len(binary_data) >= delimiter_len and binary_data[-delimiter_len:] == delimiter:
            break

    # 2. Convert binary string to text
    secret_message = binary_to_text(binary_data)
    return secret_message

# --- Streamlit App Layout ---

st.title("🤫 LSB Image Steganography Tool")
st.markdown("Encrypt a message into an image or decrypt a message from an image using the Least Significant Bit (LSB) method.")

# Select mode: Encrypt or Decrypt
mode = st.radio("Choose Mode:", ("Encrypt Message", "Decrypt Message"))

st.markdown("---")

if mode == "Encrypt Message":
    ## ENCRYPTION INTERFACE
    st.header("Encode (Hide) a Message")

    # 1. Image Upload
    uploaded_file = st.file_uploader("Upload an image (PNG recommended)", type=["png", "jpg", "jpeg"])
    
    # 2. Message Input
    secret_message = st.text_area("Enter the secret message to hide:", "")

    if uploaded_file and secret_message:
        try:
            # Open the image using PIL
            original_img = Image.open(uploaded_file).convert("RGB")
            
            # Display original image
            st.subheader("Original Image")
            st.image(original_img, caption="Original Image", use_column_width=True)

            if st.button("Encode Message"):
                with st.spinner('Hiding message...'):
                    # Perform the encoding
                    stego_image = encode_image(original_img, secret_message)
                    
                    if stego_image:
                        st.success("Message successfully hidden!")
                        
                        # Display the stego image
                        st.subheader("Stego Image (Contains Secret)")
                        st.image(stego_image, caption="Stego Image", use_column_width=True)
                        
                        # Provide a download button
                        buf = io.BytesIO()
                        stego_image.save(buf, format="PNG")
                        byte_im = buf.getvalue()

                        st.download_button(
                            label="Download Stego Image (PNG)",
                            data=byte_im,
                            file_name="stego_image.png",
                            mime="image/png"
                        )
                        st.info("Note: Save the image as **PNG** to preserve the LSB changes.")
                        
        except Exception as e:
            st.error(f"An error occurred during encoding: {e}")

elif mode == "Decrypt Message":
    ## DECRYPTION INTERFACE
    st.header("Decode (Extract) a Message")

    # 1. Stego Image Upload
    stego_file = st.file_uploader("Upload the Stego Image (containing the secret)", type=["png"])

    if stego_file:
        try:
            stego_img = Image.open(stego_file).convert("RGB")
            
            # Display stego image
            st.subheader("Stego Image Uploaded")
            st.image(stego_img, caption="Image for Decryption", use_column_width=True)

            if st.button("Decode Message"):
                with st.spinner('Extracting message...'):
                    # Perform the decoding
                    extracted_message = decode_image(stego_img)
                    
                    if extracted_message:
                        st.success("Message successfully extracted!")
                        st.subheader("Extracted Secret Message:")
                        st.code(extracted_message, language='text')
                    else:
                        st.warning("Could not find a valid secret message or the delimiter.")
                        
        except Exception as e:
            st.error(f"An error occurred during decoding: {e}")