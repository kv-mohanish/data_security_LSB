import streamlit as st
from PIL import Image
import io
from lsb import encode_image, decode_image, capacity_bytes

# --- Streamlit App Layout ---

st.title(" LSB Image Steganography Tool")
st.markdown("Hide a message in an image or extract a message from an image using the Least Significant Bit (LSB) method.")

# Select mode: Encrypt or Decrypt
mode = st.radio("Choose Mode:", ("Encode Message", "Decode Message"))

st.caption("Educational steganography only; this does not encrypt or protect confidential information. New-format PNGs only.")
st.markdown("---")

if mode == "Encode Message":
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
            st.caption(f"UTF-8 payload capacity: {capacity_bytes(original_img)} bytes")
            st.image(original_img, caption="Original Image", use_container_width=True)

            if st.button("Encode Message"):
                with st.spinner('Hiding message...'):
                    # Perform the encoding
                    stego_image = encode_image(original_img, secret_message)
                    
                    if stego_image:
                        st.success("Message successfully hidden!")
                        
                        # Display the stego image
                        st.subheader("Stego Image (Contains Secret)")
                        st.image(stego_image, caption="Stego Image", use_container_width=True)
                        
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

elif mode == "Decode Message":
    ## DECRYPTION INTERFACE
    st.header("Decode (Extract) a Message")

    # 1. Stego Image Upload
    stego_file = st.file_uploader("Upload the Stego Image (containing the secret)", type=["png"])

    if stego_file:
        try:
            stego_img = Image.open(stego_file).convert("RGB")
            
            # Display stego image
            st.subheader("Stego Image Uploaded")
            st.image(stego_img, caption="Image for decoding", use_container_width=True)

            if st.button("Decode Message"):
                with st.spinner('Extracting message...'):
                    # Perform the decoding
                    extracted_message = decode_image(stego_img)
                    
                    if extracted_message:
                        st.success("Message successfully extracted!")
                        st.subheader("Extracted Secret Message:")
                        st.code(extracted_message, language='text')
                    else:
                        st.warning("The encoded message is empty.")
                        
        except Exception as e:
            st.error(f"An error occurred during decoding: {e}")
