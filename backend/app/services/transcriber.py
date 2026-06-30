import sys
import os
import subprocess
import whisper

from app.schemas import (
    Conversation,Lead,Sequence
)

from dataclasses import dataclass


def write_to_file(indat, filename="output.txt"):
    with open(filename, "w") as file: #"example.txt"
        file.write("This is the Beginning.....\n")
        file.write(indat)
        file.write("\nThe END.\n")

async def transcribe_audio(filename) -> str:
    print("\n📝 Starting transcribe file: ", filename)
    model = whisper.load_model("medium")  # Options: tiny, base, small, medium, large
    #warning >> FP16 is not supported on CPU; using FP32 instead")
    result = model.transcribe(audio=filename)
    print("📝 Transcription:", result) #see result log in notes for diarization of segments...save whole result? ToReview**
    base_name, extension = os.path.splitext(filename)
    text_file = os.path.join(os.path.dirname(__file__), base_name + "." + 'txt')
    a = write_to_file(result["text"], text_file) 
    return text_file
