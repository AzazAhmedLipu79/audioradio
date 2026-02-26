import numpy as np
import sounddevice as sd
from kivy.app import App
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.button import Button
from kivy.uix.label import Label
from kivy.clock import Clock
from collections import deque

# --- Configuration ---
FS = 44100           # sample rate
BIT_DURATION = 0.05  # seconds per bit
FREQ_0 = 1000
FREQ_1 = 2000
BUFFER_SIZE = int(FS * BIT_DURATION)

# --- Goertzel Algorithm for detecting single frequencies ---
def goertzel(samples, freq, fs):
    s_prev = 0
    s_prev2 = 0
    normalized_freq = freq / fs
    coeff = 2 * np.cos(2 * np.pi * normalized_freq)
    for sample in samples:
        s = sample + coeff * s_prev - s_prev2
        s_prev2 = s_prev
        s_prev = s
    power = s_prev2**2 + s_prev**2 - coeff*s_prev*s_prev2
    return power

# --- GUI Layout ---
class ReceiverLayout(BoxLayout):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.orientation = 'vertical'
        self.start_btn = Button(text="Start Listening")
        self.start_btn.bind(on_press=self.start)
        self.stop_btn = Button(text="Stop Listening", disabled=True)
        self.stop_btn.bind(on_press=self.stop)
        self.text_label = Label(text="", size_hint_y=None, height=200)
        self.add_widget(self.start_btn)
        self.add_widget(self.stop_btn)
        self.add_widget(self.text_label)

        self.stream = None
        self.audio_buffer = deque()
        self.bit_buffer = []

    # --- Audio Callback ---
    def audio_callback(self, indata, frames, time, status):
        if status:
            print(status)
        # Mono only
        samples = indata[:,0]
        self.audio_buffer.extend(samples)

    def start(self, instance):
        self.stream = sd.InputStream(channels=1, samplerate=FS,
                                     blocksize=BUFFER_SIZE,
                                     callback=self.audio_callback)
        self.stream.start()
        self.start_btn.disabled = True
        self.stop_btn.disabled = False
        Clock.schedule_interval(self.process_audio, BIT_DURATION/2)

    def stop(self, instance):
        if self.stream:
            self.stream.stop()
            self.stream.close()
        self.start_btn.disabled = False
        self.stop_btn.disabled = True
        Clock.unschedule(self.process_audio)

    # --- Process audio buffer ---
    def process_audio(self, dt):
        if len(self.audio_buffer) >= BUFFER_SIZE:
            samples = [self.audio_buffer.popleft() for _ in range(BUFFER_SIZE)]
            power0 = goertzel(samples, FREQ_0, FS)
            power1 = goertzel(samples, FREQ_1, FS)
            bit = 1 if power1 > power0 else 0
            self.bit_buffer.append(bit)
            # Convert to character every 8 bits
            if len(self.bit_buffer) >= 8:
                byte_bits = self.bit_buffer[:8]
                self.bit_buffer = self.bit_buffer[8:]
                char_code = int("".join(map(str, byte_bits)), 2)
                char = chr(char_code)
                self.text_label.text += char

class WaveReceiverApp(App):
    def build(self):
        return ReceiverLayout()

if __name__ == '__main__':
    WaveReceiverApp().run()
