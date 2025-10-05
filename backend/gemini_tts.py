"""
Advanced Gemini TTS with Persona Voices for Research Paper GPT
Uses Google's latest Gemini 2.5 Pro Preview TTS model with natural-sounding voices
"""

import base64
import mimetypes
import os
import re
import struct
import tempfile
from google import genai
from google.genai import types


class GeminiTTSGenerator:
    """Enhanced TTS using Gemini's advanced voice synthesis with personas"""
    
    def __init__(self, api_key: str):
        """Initialize Gemini TTS client"""
        self.client = genai.Client(api_key=api_key)
        self.model = "gemini-2.5-flash-preview-tts"  # Free tier model
        
        # Available voice personas - choose based on content type
        self.voices = {
            "kore": "Kore",          # Natural, conversational voice
            "charon": "Charon",      # Professional, authoritative 
            "fenrir": "Fenrir",      # Warm, engaging storyteller
            "aoede": "Aoede",        # Clear, articulate presenter
        }

    def generate_audio_from_text(self, text: str, voice_name: str = "kore", 
                                temperature: float = 1.15) -> str:
        """
        Generate high-quality audio from text using Gemini TTS
        
        Args:
            text: The text to convert to speech
            voice_name: Voice persona to use (kore, charon, fenrir, aoede)
            temperature: Voice variation (1.0-2.0, higher = more expressive)
            
        Returns:
            Path to the generated audio file
        """
        try:
            # Validate voice name
            if voice_name not in self.voices:
                voice_name = "kore"  # Default fallback
            
            # Prepare content for TTS
            contents = [
                types.Content(
                    role="user",
                    parts=[types.Part.from_text(text=text)],
                ),
            ]
            
            # Configure TTS generation
            generate_content_config = types.GenerateContentConfig(
                temperature=temperature,
                response_modalities=["audio"],
                speech_config=types.SpeechConfig(
                    voice_config=types.VoiceConfig(
                        prebuilt_voice_config=types.PrebuiltVoiceConfig(
                            voice_name=self.voices[voice_name]
                        )
                    )
                ),
            )
            
            # Generate audio stream
            audio_data = b""
            mime_type = None
            
            for chunk in self.client.models.generate_content_stream(
                model=self.model,
                contents=contents,
                config=generate_content_config,
            ):
                if (
                    chunk.candidates is None
                    or chunk.candidates[0].content is None
                    or chunk.candidates[0].content.parts is None
                ):
                    continue
                    
                part = chunk.candidates[0].content.parts[0]
                if part.inline_data and part.inline_data.data:
                    audio_data += part.inline_data.data
                    if mime_type is None:
                        mime_type = part.inline_data.mime_type
            
            if not audio_data:
                raise Exception("No audio data generated")
            
            # Save audio to temporary file
            return self._save_audio_file(audio_data, mime_type)
            
        except Exception as e:
            print(f"❌ Gemini TTS Error: {str(e)}")
            raise Exception(f"Failed to generate Gemini TTS audio: {str(e)}")

    def _save_audio_file(self, audio_data: bytes, mime_type: str) -> str:
        """Save audio data to temporary file with proper format"""
        try:
            # Determine file extension
            file_extension = mimetypes.guess_extension(mime_type)
            if file_extension is None:
                # Convert to WAV if unknown format
                file_extension = ".wav"
                audio_data = self._convert_to_wav(audio_data, mime_type)
            
            # Create temporary file
            temp_file = tempfile.NamedTemporaryFile(
                delete=False, 
                suffix=file_extension,
                prefix="gemini_tts_"
            )
            
            temp_file.write(audio_data)
            temp_file.close()
            
            print(f"✅ Gemini TTS audio saved: {temp_file.name}")
            return temp_file.name
            
        except Exception as e:
            print(f"❌ Audio save error: {str(e)}")
            raise Exception(f"Failed to save audio file: {str(e)}")

    def _convert_to_wav(self, audio_data: bytes, mime_type: str) -> bytes:
        """Convert audio data to WAV format with proper headers"""
        try:
            parameters = self._parse_audio_mime_type(mime_type)
            bits_per_sample = parameters["bits_per_sample"]
            sample_rate = parameters["rate"]
            num_channels = 1
            data_size = len(audio_data)
            bytes_per_sample = bits_per_sample // 8
            block_align = num_channels * bytes_per_sample
            byte_rate = sample_rate * block_align
            chunk_size = 36 + data_size
            
            # Generate WAV header
            header = struct.pack(
                "<4sI4s4sIHHIIHH4sI",
                b"RIFF",          # ChunkID
                chunk_size,       # ChunkSize
                b"WAVE",          # Format
                b"fmt ",          # Subchunk1ID
                16,               # Subchunk1Size (PCM)
                1,                # AudioFormat (PCM)
                num_channels,     # NumChannels
                sample_rate,      # SampleRate
                byte_rate,        # ByteRate
                block_align,      # BlockAlign
                bits_per_sample,  # BitsPerSample
                b"data",          # Subchunk2ID
                data_size         # Subchunk2Size
            )
            
            return header + audio_data
            
        except Exception as e:
            print(f"❌ WAV conversion error: {str(e)}")
            return audio_data  # Return original data as fallback

    def _parse_audio_mime_type(self, mime_type: str) -> dict:
        """Parse audio parameters from MIME type"""
        bits_per_sample = 16  # Default
        rate = 24000          # Default
        
        try:
            parts = mime_type.split(";")
            for param in parts:
                param = param.strip()
                if param.lower().startswith("rate="):
                    rate_str = param.split("=", 1)[1]
                    rate = int(rate_str)
                elif param.startswith("audio/L"):
                    bits_per_sample = int(param.split("L", 1)[1])
        except (ValueError, IndexError):
            pass  # Use defaults
        
        return {"bits_per_sample": bits_per_sample, "rate": rate}

    def generate_enhanced_summary_audio(self, paper_title: str, paper_abstract: str, 
                                      voice_persona: str = "kore") -> str:
        """
        Generate enhanced audio summary with persona-appropriate voice
        
        Args:
            paper_title: Title of the research paper
            paper_abstract: Abstract content
            voice_persona: Voice to use (kore, charon, fenrir, aoede)
            
        Returns:
            Path to generated audio file
        """
        # Create engaging, conversational text optimized for TTS
        enhanced_text = self._create_tts_optimized_text(paper_title, paper_abstract)
        
        # Choose appropriate temperature based on content
        temperature = 1.3 if voice_persona in ["fenrir", "aoede"] else 1.15
        
        return self.generate_audio_from_text(
            text=enhanced_text,
            voice_name=voice_persona,
            temperature=temperature
        )

    def _create_tts_optimized_text(self, title: str, abstract: str) -> str:
        """Create text optimized for natural TTS speech patterns"""
        # Add natural speech markers and pauses
        enhanced_text = f"""
        Here's an exciting research discovery I'd love to share with you!
        
        The study titled "{title}" reveals some fascinating insights.
        
        {abstract}
        
        This research opens up incredible possibilities for future scientific advancement 
        and helps us better understand our world. Pretty amazing stuff, don't you think?
        """
        
        # Add natural pauses and emphasis
        enhanced_text = enhanced_text.replace(". ", "... ")
        enhanced_text = enhanced_text.replace("! ", "!... ")
        enhanced_text = enhanced_text.replace("? ", "?... ")
        enhanced_text = enhanced_text.replace(", ", ".. ")
        
        return enhanced_text.strip()

    def get_available_voices(self) -> dict:
        """Get available voice personas with descriptions"""
        return {
            "kore": {
                "name": "Kore", 
                "description": "Natural, conversational voice perfect for engaging explanations",
                "best_for": "General research summaries, accessible content"
            },
            "charon": {
                "name": "Charon", 
                "description": "Professional, authoritative voice for serious content",
                "best_for": "Technical papers, formal presentations"
            },
            "fenrir": {
                "name": "Fenrir", 
                "description": "Warm, engaging storyteller voice",
                "best_for": "Narrative-style explanations, educational content"
            },
            "aoede": {
                "name": "Aoede", 
                "description": "Clear, articulate presenter voice",
                "best_for": "Complex topics, detailed explanations"
            }
        }


def test_gemini_tts():
    """Test function for Gemini TTS"""
    api_key = os.environ.get("GEMINI_API_KEY")
    if not api_key:
        print("❌ GEMINI_API_KEY environment variable not set")
        return
    
    tts = GeminiTTSGenerator(api_key)
    
    test_text = """
    Ever wondered how our bodies heal themselves in space? This fascinating research 
    dives deep into what happens to our stem cells when they're in microgravity. 
    It reveals that floating around can actually impact their ability to repair 
    and regenerate our tissues!
    """
    
    try:
        print("🎙️ Testing Gemini TTS with Kore voice...")
        audio_file = tts.generate_audio_from_text(test_text, "kore")
        print(f"✅ Success! Audio saved to: {audio_file}")
        
        # Test different voices
        for voice in ["charon", "fenrir", "aoede"]:
            print(f"🎙️ Testing {voice} voice...")
            audio_file = tts.generate_audio_from_text(f"Testing {voice} voice with this sample text.", voice)
            print(f"✅ {voice.title()} voice audio: {audio_file}")
            
    except Exception as e:
        print(f"❌ Test failed: {str(e)}")


if __name__ == "__main__":
    test_gemini_tts()
