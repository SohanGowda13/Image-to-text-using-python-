import tkinter as tk
from tkinter import filedialog, ttk
from PIL import Image, ImageTk
from transformers import VisionEncoderDecoderModel, ViTFeatureExtractor, AutoTokenizer
import torch
import os
from gtts import gTTS
from playsound import playsound  # To play the generated audio
from deep_translator import GoogleTranslator

# Available languages and their codes (limited to English, Hindi, and Kannada)
language_options = {
    'English': 'en',
    'Hindi': 'hi',
    'Kannada': 'kn'
}

# Global variable to store the caption
generated_caption = ""

# Function to translate the caption
def translate_caption(caption, target_lang):
    translated_caption = GoogleTranslator(source='auto', target=target_lang).translate(caption)
    return translated_caption

# Function to speak the caption using gTTS
def speak_caption(caption, language_code):
    if language_code in ['hi', 'kn']:  # Use gTTS for Hindi and Kannada
        try:
            # Create a gTTS object for the caption in the selected language
            tts = gTTS(text=caption, lang=language_code, slow=False)
            audio_file = "caption_audio.mp3"
            tts.save(audio_file)

            # Play the generated audio file
            playsound(audio_file)

            # Optionally, remove the file after playing
            os.remove(audio_file)
        except Exception as e:
            result_label.config(text=f"Error playing speech: {e}")
    else:
        # Handle English using gTTS
        try:
            tts = gTTS(text=caption, lang='en', slow=False)
            audio_file = "caption_audio_en.mp3"
            tts.save(audio_file)
            playsound(audio_file)
            os.remove(audio_file)
        except Exception as e:
            result_label.config(text=f"Error playing speech: {e}")

# Function to open file dialog and pass image path to your program
def upload_file():
    global generated_caption  # Store the generated caption globally
    file_path = filedialog.askopenfilename(
        title="Select an Image",
        filetypes=[("Image files", "*.jpg *.jpeg *.png *.bmp")]
    )
    
    if file_path:
        try:
            # Display the image in the interface
            display_image(file_path)

            # Process the image path with your transformers model to generate a caption
            generated_caption = process_image(file_path)

            # Get the selected language from the dropdown
            selected_language = language_var.get()
            target_language_code = language_options[selected_language]

            # Translate the caption
            translated_caption = translate_caption(generated_caption, target_language_code)

            # Update the result label with the translated caption in large font
            result_label.config(text="Generated Caption: " + translated_caption, font=("Helvetica", 18, "bold"))

            # After the caption is displayed, speak the translated caption
            result_label.after(100, lambda: speak_caption(translated_caption, target_language_code))

            # Make the replay button visible
            replay_button.pack(pady=10)

        except Exception as e:
            result_label.config(text=f"Error: {e}")

# Function to process the image and generate a caption
def process_image(image_path):
    model = VisionEncoderDecoderModel.from_pretrained("nlpconnect/vit-gpt2-image-captioning")
    feature_extractor = ViTFeatureExtractor.from_pretrained("nlpconnect/vit-gpt2-image-captioning")
    tokenizer = AutoTokenizer.from_pretrained("nlpconnect/vit-gpt2-image-captioning")

    # Load image
    image = Image.open(image_path)
    pixel_values = feature_extractor(images=image, return_tensors="pt").pixel_values

    # Generate captions
    output_ids = model.generate(pixel_values)
    caption = tokenizer.decode(output_ids[0], skip_special_tokens=True)

    return caption

# Function to display the image in the GUI
def display_image(image_path):
    img = Image.open(image_path)
    img.thumbnail((200, 200))  # Resize image to fit within the window (maintain aspect ratio)

    # Convert image to PhotoImage for tkinter
    img_tk = ImageTk.PhotoImage(img)

    # Update the image_label with the new image
    image_label.config(image=img_tk)
    image_label.image = img_tk  # Keep a reference to avoid garbage collection

# Function to update the caption language after generation
def update_language():
    global generated_caption
    if generated_caption:
        # Get the newly selected language from the dropdown
        selected_language = language_var.get()
        target_language_code = language_options[selected_language]

        # Translate the caption
        translated_caption = translate_caption(generated_caption, target_language_code)

        # Update the result label with the translated caption
        result_label.config(text="Generated Caption: " + translated_caption, font=("Helvetica", 18, "bold"))

# Function to replay the caption in the selected language
def replay_caption():
    global generated_caption
    if generated_caption:
        # Get the currently selected language
        selected_language = language_var.get()
        target_language_code = language_options[selected_language]

        # Translate the caption and replay the speech
        translated_caption = translate_caption(generated_caption, target_language_code)
        speak_caption(translated_caption, target_language_code)

# Create the main window
root = tk.Tk()
root.title("Image to Caption")

# Set the increased size of the window (500x600 pixels)
root.geometry("500x600")
root.resizable(False, False)  # Disable resizing of the window

# Add a label with the title "Image to Text"
title_label = tk.Label(root, text="Image to Caption ", font=("Helvetica", 16, "bold"))
title_label.pack(pady=10)

# Create a button to trigger file upload
upload_button = tk.Button(root, text="Upload Image", command=upload_file, font=("Helvetica", 12))
upload_button.pack(pady=10)

# Create a label to display the uploaded image
image_label = tk.Label(root)
image_label.pack(pady=10)

# Create a dropdown to select the language for caption
language_var = tk.StringVar()
language_var.set('English')  # Default value
language_label = tk.Label(root, text="Select Language:")
language_label.pack(pady=5)
language_dropdown = ttk.Combobox(root, textvariable=language_var, values=list(language_options.keys()))
language_dropdown.pack(pady=5)

# Create a button to update the caption language after generation
update_language_button = tk.Button(root, text="Update Language", command=update_language, font=("Helvetica", 12))
update_language_button.pack(pady=10)

# Create a label to display the generated caption in large font
result_label = tk.Label(root, text="", wraplength=380, justify="center", font=("Helvetica", 10))
result_label.pack(pady=10)

# Create a button to replay the caption with the selected language (initially hidden)
replay_button = tk.Button(root, text="Replay Caption", command=replay_caption, font=("Helvetica", 12))
replay_button.pack_forget()  # Hide button initially

# Start the GUI main loop
root.mainloop()
