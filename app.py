import tkinter as tk
from tkinter import messagebox
import numpy as np
import sounddevice as sd

# --- Configuration ---
BIT_DURATION = 0.05   # seconds per bit (50 ms)
FS = 44100            # sample rate in Hz
FREQ_0 = 1000         # frequency for bit 0
FREQ_1 = 2000         # frequency for bit 1
AMPLITUDE = 0.3       # wave amplitude (0..1)

# --- Functions ---
def text_to_bits(text):
    return [int(b) for char in text for b in format(ord(char), '08b')]

def bits_to_wave(bits):
    wave = np.array([], dtype=np.float32)
    t = np.linspace(0, BIT_DURATION, int(FS * BIT_DURATION), endpoint=False)
    for b in bits:
        f = FREQ_1 if b else FREQ_0
        wave = np.concatenate((wave, AMPLITUDE * np.sin(2 * np.pi * f * t)))
    return wave

def play_text():
    text = entry.get()
    if not text:
        messagebox.showwarning("Input Error", "Please enter some text!")
        return
    bits = text_to_bits(text)
    wave = bits_to_wave(bits)
    sd.play(wave, FS)
    sd.wait()

# --- GUI ---
root = tk.Tk()
root.title("Text-to-Wave Player")

tk.Label(root, text="Enter text:").pack(pady=5)
entry = tk.Entry(root, width=40)
entry.pack(pady=5)

play_btn = tk.Button(root, text="Play Wave", command=play_text)
play_btn.pack(pady=10)

root.mainloop()
