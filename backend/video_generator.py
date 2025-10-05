import os
import json
import tempfile
import subprocess
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
import textwrap
from gtts import gTTS
import librosa
import google.generativeai as genai
from typing import List, Dict, Tuple
import shutil

class VideoGenerator:
    def __init__(self):
        self.temp_dir = tempfile.mkdtemp()
        self.font_size = 48
        self.image_width = 1920
        self.image_height = 1080
        self.background_color = (20, 30, 50)  # Dark blue
        self.text_color = (255, 255, 255)  # White
        self.accent_color = (64, 158, 255)  # Blue accent
        
    def cleanup(self):
        """Clean up temporary files"""
        if os.path.exists(self.temp_dir):
            shutil.rmtree(self.temp_dir)
    
    def extract_timestamps_from_audio(self, audio_path: str, sentences: List[str]) -> List[Dict]:
        """
        Generate timestamps by analyzing audio duration and sentence lengths
        """
        try:
            # Load audio to get total duration
            y, sr = librosa.load(audio_path)
            total_duration = len(y) / sr
            
            # Calculate relative weights based on sentence length
            sentence_lengths = [len(sentence.split()) for sentence in sentences]
            total_words = sum(sentence_lengths)
            
            timestamps = []
            current_time = 0.0
            
            for i, (sentence, length) in enumerate(zip(sentences, sentence_lengths)):
                # Calculate duration based on word count proportion
                duration = (length / total_words) * total_duration
                
                # Add small pause between sentences (except last one)
                if i < len(sentences) - 1:
                    duration = max(1.0, duration)  # Minimum 1 second per sentence
                
                timestamps.append({
                    'text': sentence.strip(),
                    'start': round(current_time, 2),
                    'end': round(current_time + duration, 2),
                    'duration': round(duration, 2)
                })
                
                current_time += duration
            
            return timestamps
            
        except Exception as e:
            print(f"Error extracting timestamps: {e}")
            # Fallback: distribute evenly
            duration_per_sentence = 3.0  # 3 seconds per sentence
            timestamps = []
            for i, sentence in enumerate(sentences):
                start = i * duration_per_sentence
                end = start + duration_per_sentence
                timestamps.append({
                    'text': sentence.strip(),
                    'start': start,
                    'end': end,
                    'duration': duration_per_sentence
                })
            return timestamps
    
    def create_text_image(self, text: str, image_path: str, title: str = None):
        """Create a professional-looking image with text"""
        img = Image.new('RGB', (self.image_width, self.image_height), self.background_color)
        draw = ImageDraw.Draw(img)
        
        # Try to load a system font, fallback to default
        try:
            title_font = ImageFont.truetype("/System/Library/Fonts/Arial.ttf", 72)
            text_font = ImageFont.truetype("/System/Library/Fonts/Arial.ttf", self.font_size)
            small_font = ImageFont.truetype("/System/Library/Fonts/Arial.ttf", 36)
        except:
            title_font = ImageFont.load_default()
            text_font = ImageFont.load_default()
            small_font = ImageFont.load_default()
        
        # Add title if provided
        y_offset = 150
        if title:
            # Wrap title text
            title_lines = textwrap.wrap(title, width=25)
            for line in title_lines:
                bbox = draw.textbbox((0, 0), line, font=title_font)
                text_width = bbox[2] - bbox[0]
                x = (self.image_width - text_width) // 2
                draw.text((x, y_offset), line, fill=self.accent_color, font=title_font)
                y_offset += 90
            y_offset += 60
        
        # Add main content
        # Wrap text to fit width
        words_per_line = 60 if len(text) > 200 else 45
        lines = textwrap.wrap(text, width=words_per_line)
        
        # Calculate total text height
        line_height = 70
        total_text_height = len(lines) * line_height
        
        # Center vertically in remaining space
        if not title:
            y_offset = (self.image_height - total_text_height) // 2
        
        # Draw each line
        for line in lines:
            bbox = draw.textbbox((0, 0), line, font=text_font)
            text_width = bbox[2] - bbox[0]
            x = (self.image_width - text_width) // 2
            draw.text((x, y_offset), line, fill=self.text_color, font=text_font)
            y_offset += line_height
        
        # Add decorative elements
        self._add_decorative_elements(draw)
        
        img.save(image_path, quality=95)
    
    def _add_decorative_elements(self, draw):
        """Add subtle decorative elements to the image"""
        # Add top and bottom accent bars
        bar_height = 8
        draw.rectangle([0, 80, self.image_width, 80 + bar_height], fill=self.accent_color)
        draw.rectangle([0, self.image_height - 80 - bar_height, self.image_width, self.image_height - 80], fill=self.accent_color)
        
        # Add corner elements
        corner_size = 60
        draw.rectangle([50, 50, 50 + corner_size, 50 + 4], fill=self.accent_color)
        draw.rectangle([50, 50, 50 + 4, 50 + corner_size], fill=self.accent_color)
        
        draw.rectangle([self.image_width - 50 - corner_size, 50, self.image_width - 50, 50 + 4], fill=self.accent_color)
        draw.rectangle([self.image_width - 50 - 4, 50, self.image_width - 50, 50 + corner_size], fill=self.accent_color)
    
    def generate_video_from_summary(self, summary_text: str, audio_path: str, paper_title: str) -> str:
        """
        Generate complete animated video from audio summary
        """
        try:
            # Split summary into sentences
            sentences = [s.strip() + '.' for s in summary_text.replace('!', '.').replace('?', '.').split('.') if s.strip()]
            
            # Generate timestamps
            timestamps = self.extract_timestamps_from_audio(audio_path, sentences)
            
            # Create images for each timestamp
            image_paths = []
            for i, timestamp in enumerate(timestamps):
                image_path = os.path.join(self.temp_dir, f"slide_{i:03d}.png")
                
                # First slide gets the title
                title = paper_title if i == 0 else None
                self.create_text_image(timestamp['text'], image_path, title)
                image_paths.append({
                    'path': image_path,
                    'duration': timestamp['duration']
                })
            
            # Generate video using FFmpeg
            video_path = os.path.join(self.temp_dir, "output_video.mp4")
            self._create_video_with_ffmpeg(image_paths, audio_path, video_path)
            
            return video_path
            
        except Exception as e:
            print(f"Error generating video: {e}")
            raise e
    
    def _create_video_with_ffmpeg(self, image_data: List[Dict], audio_path: str, output_path: str):
        """Create video using FFmpeg with precise timing"""
        
        # Create a concat file for FFmpeg
        concat_file = os.path.join(self.temp_dir, "concat_list.txt")
        
        with open(concat_file, 'w') as f:
            for img_data in image_data:
                f.write(f"file '{img_data['path']}'\n")
                f.write(f"duration {img_data['duration']}\n")
            # Repeat last image for final duration
            if image_data:
                f.write(f"file '{image_data[-1]['path']}'\n")
        
        # FFmpeg command to create video
        cmd = [
            'ffmpeg', '-y',  # -y to overwrite output files
            '-f', 'concat',
            '-safe', '0',
            '-i', concat_file,
            '-i', audio_path,
            '-c:v', 'libx264',
            '-pix_fmt', 'yuv420p',
            '-c:a', 'aac',
            '-shortest',  # End video when shortest stream ends
            '-r', '30',  # 30 fps
            '-preset', 'medium',
            '-crf', '23',  # Good quality
            output_path
        ]
        
        # Run FFmpeg
        result = subprocess.run(cmd, capture_output=True, text=True)
        
        if result.returncode != 0:
            raise Exception(f"FFmpeg failed: {result.stderr}")
        
        print("Video generation completed successfully!")

def test_video_generation():
    """Test function to verify video generation works"""
    generator = VideoGenerator()
    
    try:
        # Test data
        test_summary = "This research explores how microgravity affects stem cells. Scientists discovered that space travel impacts cellular behavior significantly. These findings could help us prepare for long-duration space missions."
        
        # Create test audio (you would use real audio in production)
        tts = gTTS(text=test_summary, lang='en')
        audio_path = os.path.join(generator.temp_dir, "test_audio.mp3")
        tts.save(audio_path)
        
        # Generate video
        video_path = generator.generate_video_from_summary(
            test_summary, 
            audio_path,
            "Stem Cell Research in Space"
        )
        
        print(f"Test video generated: {video_path}")
        
    except Exception as e:
        print(f"Test failed: {e}")
    finally:
        generator.cleanup()

if __name__ == "__main__":
    test_video_generation()
