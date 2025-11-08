
import tkinter as tk
from tkinter import filedialog, ttk
from PIL import Image, ImageTk
from transformers import VisionEncoderDecoderModel, ViTFeatureExtractor, AutoTokenizer
import torch
import os
from gtts import gTTS
from playsound import playsound
from deep_translator import GoogleTranslator

# Available languages and their codes (English, Hindi, and Kannada)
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
    try:
        # Generate speech with gTTS
        tts = gTTS(text=caption, lang=language_code, slow=False)
        audio_file = f"caption_audio_{language_code}.mp3"
        tts.save(audio_file)

        # Try playing the generated audio file
        playsound(audio_file)

        # Optionally, remove the file after playing
        os.remove(audio_file)
    except Exception as e:
        result_label.config(text=f"Error with audio playback: {e}")

# Function to open file dialog and handle image upload
def upload_file():
    global generated_caption
    file_path = filedialog.askopenfilename(filetypes=[("Image files", "*.jpg *.jpeg *.png")])

    if file_path:
        # Load and display the image
        img = Image.open(file_path)
        img = img.resize((300, 300))
        img = ImageTk.PhotoImage(img)
        image_label.config(image=img)
        image_label.image = img  # Keep a reference to avoid garbage collection

        # Here you'd generate the caption based on the image
        generated_caption = "This is a placeholder caption."
        result_label.config(text=f"Generated Caption: {generated_caption}")

        # Show the replay button after caption generation
        replay_button.pack(pady=10)

# Function to update the language of the caption
def update_language():
    selected_language = language_var.get()
    target_language_code = language_options[selected_language]
    
    # Translate and update the caption
    translated_caption = translate_caption(generated_caption, target_language_code)
    result_label.config(text=f"Translated Caption ({selected_language}): {translated_caption}")

    # Replay the translated caption
    speak_caption(translated_caption, target_language_code)

# Function to replay the caption in the selected language
def replay_caption():
    selected_language = language_var.get()
    target_language_code = language_options[selected_language]

    # Replay the last translated caption
    translated_caption = translate_caption(generated_caption, target_language_code)
    speak_caption(translated_caption, target_language_code)

# Create the main window
root = tk.Tk()
root.title("Image to Text with Speech")

# Set the size of the window
root.geometry("500x600")
root.resizable(False, False)

# Add a title label
title_label = tk.Label(root, text="Image to Text with Speech", font=("Helvetica", 16, "bold"))
title_label.pack(pady=10)

# Create a button to upload the image
upload_button = tk.Button(root, text="Upload Image", command=upload_file, font=("Helvetica", 12))
upload_button.pack(pady=10)

# Label to display the uploaded image
image_label = tk.Label(root)
image_label.pack(pady=10)

# Dropdown menu for language selection
language_var = tk.StringVar()
language_var.set('English')  # Default language
language_label = tk.Label(root, text="Select Language:", font=("Helvetica", 12))
language_label.pack(pady=5)
language_dropdown = ttk.Combobox(root, textvariable=language_var, values=list(language_options.keys()))
language_dropdown.pack(pady=5)

# Button to update the caption language
update_language_button = tk.Button(root, text="Translate Caption", command=update_language, font=("Helvetica", 12))
update_language_button.pack(pady=10)

# Label to display the generated or translated caption
result_label = tk.Label(root, text="", wraplength=400, justify="center", font=("Helvetica", 12))
result_label.pack(pady=10)

# Button to replay the caption in the selected language (initially hidden)
replay_button = tk.Button(root, text="Replay Caption", command=replay_caption, font=("Helvetica", 12))
replay_button.pack_forget()

# Start the GUI main loop
root.mainloop()
