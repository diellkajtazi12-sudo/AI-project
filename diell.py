from pathlib import Path
import tkinter as tk
from tkinter import filedialog, messagebox

import numpy as np
from PIL import Image, ImageOps, ImageTk
from tensorflow.keras.models import load_model

# ============================================================
# SETTINGS
# ============================================================

APP_TITLE = "AI Cat vs Dog Classifier"

MODEL_FOLDER = "model"
MODEL_FILE = "keras_model.h5"
LABELS_FILE = "labels.txt"

WINDOW_SIZE = "650x800"
PREVIEW_SIZE = (500, 500)
IMAGE_SIZE = (224, 224)

# ============================================================
# COLORS
# ============================================================

BG_COLOR = "#1E1E2E"
CARD_COLOR = "#2A2A3C"
ACCENT_COLOR = "#00C896"
ACCENT_HOVER = "#00A67E"
TEXT_COLOR = "#FFFFFF"
SECONDARY_TEXT = "#CFCFCF"

# ============================================================
# PATHS
# ============================================================

BASE_DIR = Path(__file__).resolve().parent
MODEL_PATH = BASE_DIR / MODEL_FOLDER / MODEL_FILE
LABELS_PATH = BASE_DIR / MODEL_FOLDER / LABELS_FILE

# ============================================================
# LOAD LABELS
# ============================================================

def load_labels():
    labels = []

    with open(LABELS_PATH, "r", encoding="utf-8") as file:
        for line in file:
            label = line.strip()

            if not label:
                continue

            parts = label.split(" ", 1)

            if len(parts) == 2 and parts[0].isdigit():
                labels.append(parts[1])
            else:
                labels.append(label)

    return labels

# ============================================================
# IMAGE PREPARATION
# ============================================================

def prepare_image(image_path):
    data = np.ndarray(shape=(1, 224, 224, 3), dtype=np.float32)

    image = Image.open(image_path).convert("RGB")

    image = ImageOps.fit(
        image,
        IMAGE_SIZE,
        Image.Resampling.LANCZOS
    )

    image_array = np.asarray(image)

    normalized_image_array = (
        image_array.astype(np.float32) / 127.5
    ) - 1

    data[0] = normalized_image_array

    return data

# ============================================================
# ANIMAL PREDICTION
# ============================================================

def classify_animal(image_path):
    data = prepare_image(image_path)

    prediction = model.predict(data, verbose=0)

    index = int(np.argmax(prediction[0]))
    animal = class_names[index]
    confidence = float(prediction[0][index])

    return index, animal, confidence

# ============================================================
# IMAGE PREVIEW
# ============================================================

def show_image_preview(file_path):
    image = Image.open(file_path).convert("RGB")
    image.thumbnail(PREVIEW_SIZE)

    photo = ImageTk.PhotoImage(image)

    image_label.config(image=photo, text="")
    image_label.image = photo

# ============================================================
# HIGHLIGHT PREDICTED CLASS
# ============================================================

def highlight_animal(index):
    for i, label in enumerate(animal_labels):

        if i == index:
            label.config(
                bg=ACCENT_COLOR,
                fg="white",
                font=("Arial", 13, "bold")
            )
        else:
            label.config(
                bg=CARD_COLOR,
                fg=TEXT_COLOR,
                font=("Arial", 12)
            )

# ============================================================
# UPLOAD IMAGE
# ============================================================

def upload_image():

    file_path = filedialog.askopenfilename(
        title="Choose Cat or Dog Image",
        filetypes=[
            ("Image files", "*.png;*.jpg;*.jpeg;*.bmp;*.webp"),
            ("All files", "*.*")
        ]
    )

    if not file_path:
        return

    try:
        show_image_preview(file_path)

        index, animal, confidence = classify_animal(file_path)

    except Exception as error:
        messagebox.showerror(
            "Error",
            f"Prediction failed:\n{error}"
        )
        return

    result_label.config(
        text=(
            f"Predicted Animal: {animal}\n"
            f"Confidence: {confidence * 100:.2f}%"
        )
    )

    highlight_animal(index)

# ============================================================
# LOAD MODEL
# ============================================================

try:
    model = load_model(MODEL_PATH, compile=False)
    class_names = load_labels()

except Exception as error:
    root = tk.Tk()
    root.withdraw()

    messagebox.showerror(
        "Model Error",
        f"Could not load model or labels:\n{error}"
    )

    raise

# ============================================================
# GUI
# ============================================================

app = tk.Tk()
app.title(APP_TITLE)
app.geometry(WINDOW_SIZE)
app.resizable(True, True)
app.configure(bg=BG_COLOR)

# ============================================================
# TITLE
# ============================================================

title_label = tk.Label(
    app,
    text=APP_TITLE,
    font=("Arial", 22, "bold"),
    bg=BG_COLOR,
    fg=TEXT_COLOR
)
title_label.pack(pady=15)

# ============================================================
# IMAGE PREVIEW
# ============================================================

image_label = tk.Label(
    app,
    text="Upload an image of a Cat or Dog",
    font=("Arial", 14),
    bg=CARD_COLOR,
    fg=SECONDARY_TEXT,
    relief="flat",
    width=45,
    height=14
)
image_label.pack(pady=20)

# ============================================================
# UPLOAD BUTTON
# ============================================================

upload_button = tk.Button(
    app,
    text="Upload Image",
    command=upload_image,
    bg=ACCENT_COLOR,
    fg="white",
    activebackground=ACCENT_HOVER,
    activeforeground="white",
    relief="flat",
    cursor="hand2",
    font=("Arial", 14, "bold"),
    padx=25,
    pady=12
)
upload_button.pack(pady=10)

# ============================================================
# RESULT LABEL
# ============================================================

result_label = tk.Label(
    app,
    text="Prediction will appear here",
    font=("Arial", 16),
    justify="center",
    bg=BG_COLOR,
    fg=TEXT_COLOR
)
result_label.pack(pady=20)

# ============================================================
# CLASSES TITLE
# ============================================================

classes_title = tk.Label(
    app,
    text="Animal Classes",
    font=("Arial", 16, "bold"),
    bg=BG_COLOR,
    fg=TEXT_COLOR
)
classes_title.pack(pady=(10, 5))

# ============================================================
# CLASSES FRAME
# ============================================================

classes_frame = tk.Frame(
    app,
    bg=BG_COLOR
)
classes_frame.pack()

animal_labels = []

for animal in class_names:

    lbl = tk.Label(
        classes_frame,
        text=animal,
        width=25,
        bg=CARD_COLOR,
        fg=TEXT_COLOR,
        relief="flat",
        font=("Arial", 12),
        pady=6
    )

    lbl.pack(pady=3)
    animal_labels.append(lbl)

# ============================================================
# RUN APP
# ============================================================

app.mainloop()
