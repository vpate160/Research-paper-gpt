#!/usr/bin/env python3
"""
Standalone Animated Video Generator
Creates professional animated explainer videos from structured text scripts and audio files.

Usage: python video_generator_standalone.py <script_file.txt> <audio_file.mp3>

Author: Research Paper GPT Team
Version: 1.0
"""

import sys
import os
import re
import math
import subprocess
import tempfile
import shutil
import argparse
from pathlib import Path
from typing import List, Dict, Tuple, Optional
from dataclasses import dataclass
from PIL import Image, ImageDraw, ImageFont, ImageFilter

# Try to import audio libraries with fallbacks
try:
    from mutagen.mp3 import MP3
    AUDIO_LIB = 'mutagen'
except ImportError:
    try:
        import librosa
        AUDIO_LIB = 'librosa'
    except ImportError:
        AUDIO_LIB = None

@dataclass
class Scene:
    """Represents a single scene in the video"""
    number: int
    visual_cue: str
    narration_text: str
    start_time: float = 0.0
    end_time: float = 0.0
    duration: float = 0.0

class StandaloneVideoGenerator:
    """Standalone animated video generator with kinetic typography"""
    
    def __init__(self, script_path: str, audio_path: str, images_folder: str = None):
        # Validate inputs
        if not os.path.exists(script_path):
            raise FileNotFoundError(f"Script file not found: {script_path}")
        if not os.path.exists(audio_path):
            raise FileNotFoundError(f"Audio file not found: {audio_path}")
        
        self.script_path = script_path
        self.audio_path = audio_path
        self.images_folder = images_folder
        self.available_images = []
        
        # Load available images if folder provided
        if images_folder and os.path.exists(images_folder):
            self._load_images()
        else:
            print("⚠️ No images folder provided - using solid backgrounds")
        
        # Video configuration
        self.width = 1920
        self.height = 1080
        self.fps = 30
        
        # Color scheme - Professional dark blue theme
        self.bg_color = (20, 30, 60)       # Dark blue background
        self.accent_color = (64, 158, 255)  # Bright blue accent
        self.text_color = (255, 255, 255)   # White text
        self.secondary_color = (150, 200, 255)  # Light blue
        
        # Typography settings
        self.main_font_size = 64
        self.subtitle_font_size = 48
        
        # Animation settings
        self.fade_duration = 0.5  # seconds
        self.slide_distance = 80  # pixels
        
        # Working directory
        self.temp_dir = tempfile.mkdtemp(prefix="video_gen_")
        self.frames_dir = os.path.join(self.temp_dir, "frames")
        os.makedirs(self.frames_dir, exist_ok=True)
        
        # Load fonts
        self._load_fonts()
        
        print(f"🎬 Standalone Video Generator initialized")
        print(f"� Script: {script_path}")
        print(f"🎵 Audio: {audio_path}")
        if self.images_folder:
            print(f"�️ Images: {images_folder} ({len(self.available_images)} images)")
        print(f"�💾 Working directory: {self.temp_dir}")
    
    def _load_images(self):
        """Load all available images from the images folder"""
        image_extensions = ['.jpg', '.jpeg', '.png', '.bmp', '.tiff', '.webp']
        
        for filename in os.listdir(self.images_folder):
            if any(filename.lower().endswith(ext) for ext in image_extensions):
                image_path = os.path.join(self.images_folder, filename)
                
                # Store image info
                image_info = {
                    'path': image_path,
                    'filename': filename,
                    'keywords': self._extract_keywords_from_filename(filename)
                }
                self.available_images.append(image_info)
        
        print(f"📸 Loaded {len(self.available_images)} images")
    
    def _extract_keywords_from_filename(self, filename: str) -> List[str]:
        """Extract potential keywords from image filename"""
        # Remove extension and split by common separators
        name = Path(filename).stem.lower()
        keywords = re.split(r'[_\-\s\.]+', name)
        
        # Filter out common non-descriptive words
        stop_words = {'img', 'image', 'photo', 'pic', 'picture', '01', '02', '03', '04', '05'}
        keywords = [k for k in keywords if k not in stop_words and len(k) > 1]
        
        return keywords
    
    def _load_fonts(self):
        """Load system fonts with fallbacks"""
        font_paths = [
            # macOS
            "/System/Library/Fonts/Helvetica.ttc",
            "/System/Library/Fonts/Arial.ttf",
            # Linux
            "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
            "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf",
            # Windows
            "C:/Windows/Fonts/arial.ttf",
            "C:/Windows/Fonts/calibri.ttf"
        ]
        
        self.main_font = None
        self.subtitle_font = None
        
        for font_path in font_paths:
            if os.path.exists(font_path):
                try:
                    self.main_font = ImageFont.truetype(font_path, self.main_font_size)
                    self.subtitle_font = ImageFont.truetype(font_path, self.subtitle_font_size)
                    print(f"✅ Loaded font: {os.path.basename(font_path)}")
                    break
                except Exception as e:
                    continue
        
        # Fallback to default font
        if not self.main_font:
            self.main_font = ImageFont.load_default()
            self.subtitle_font = ImageFont.load_default()
            print("⚠️ Using default font (text may be small)")
    
    def parse_script(self) -> List[Scene]:
        """Parse the structured video script file - supports multiple formats"""
        print("📜 Parsing video script...")
        
        with open(self.script_path, 'r', encoding='utf-8') as file:
            content = file.read()
        
        scenes = []
        
        # Try Format 1: SCENE N: ... NARRATOR: ... format
        scene_blocks_format1 = re.findall(r"SCENE (\d+):.*?NARRATOR:(.*?)(?=\n\n---\n\nSCENE|\Z)", content, re.DOTALL | re.IGNORECASE)
        visual_cues_format1 = re.findall(r"Visual:\s*\*(.*?)\n", content, re.DOTALL)
        
        if scene_blocks_format1:
            print("📋 Detected Format 1: SCENE/NARRATOR structure")
            for i, (scene_num, narration) in enumerate(scene_blocks_format1):
                visual_cue = visual_cues_format1[i].strip() if i < len(visual_cues_format1) else "Generic visual"
                narration_text = narration.strip().replace('\n', ' ')
                
                if narration_text:
                    scene = Scene(
                        number=int(scene_num),
                        visual_cue=visual_cue,
                        narration_text=narration_text
                    )
                    scenes.append(scene)
        
        # Try Format 2: Scene N: ... Visual: ... Narration: ... format
        if not scenes:
            print("📋 Detected Format 2: Scene/Visual/Narration structure")
            scene_blocks_format2 = re.split(r'\n(?=Scene \d+:)', content.strip())
            
            for i, block in enumerate(scene_blocks_format2):
                if not block.strip():
                    continue
                    
                # Extract scene number
                scene_match = re.match(r'Scene (\d+):', block)
                scene_num = int(scene_match.group(1)) if scene_match else i + 1
                
                # Extract visual cue
                visual_match = re.search(r'Visual:\s*(.+?)(?=\nNarration:|\n\n|$)', block, re.DOTALL | re.IGNORECASE)
                visual_cue = visual_match.group(1).strip() if visual_match else "Generic visual"
                
                # Extract narration
                narration_match = re.search(r'Narration:\s*(.+?)(?=\n\n|$)', block, re.DOTALL | re.IGNORECASE)
                narration_text = narration_match.group(1).strip() if narration_match else ""
                
                if narration_text:
                    scene = Scene(
                        number=scene_num,
                        visual_cue=visual_cue,
                        narration_text=narration_text
                    )
                    scenes.append(scene)
        
        if not scenes:
            raise ValueError("No valid scenes found in script. Please check format.")
        
        print(f"✅ Parsed {len(scenes)} scenes")
        return scenes
    
    def calculate_scene_timing(self, scenes: List[Scene]) -> List[Scene]:
        """Calculate timing for each scene based on audio duration"""
        print("⏱️ Calculating scene timing...")
        
        try:
            # Try mutagen first (faster and more reliable for MP3)
            if AUDIO_LIB == 'mutagen' and self.audio_path.lower().endswith('.mp3'):
                audio = MP3(self.audio_path)
                total_duration = audio.info.length
                print(f"📊 Total audio duration (mutagen): {total_duration:.2f} seconds")
            
            # Fallback to librosa
            elif AUDIO_LIB == 'librosa':
                y, sr = librosa.load(self.audio_path)
                total_duration = len(y) / sr
                print(f"📊 Total audio duration (librosa): {total_duration:.2f} seconds")
            
            else:
                raise ImportError("No audio analysis library available")
                
        except Exception as e:
            print(f"⚠️ Could not analyze audio ({e}), using estimated timing")
            # Estimate based on text length (average 150 words per minute)
            total_words = sum(len(scene.narration_text.split()) for scene in scenes)
            total_duration = (total_words / 150) * 60  # Convert to seconds
            print(f"📊 Estimated duration: {total_duration:.2f} seconds")
        
        # Calculate duration per scene based on text length
        text_lengths = [len(scene.narration_text.split()) for scene in scenes]
        total_words = sum(text_lengths)
        
        current_time = 0.0
        for i, scene in enumerate(scenes):
            # Proportional duration based on text length
            if total_words > 0:
                scene_duration = (text_lengths[i] / total_words) * total_duration
            else:
                scene_duration = total_duration / len(scenes)
            
            # Ensure minimum duration
            scene_duration = max(2.0, scene_duration)
            
            scene.start_time = current_time
            scene.end_time = current_time + scene_duration
            scene.duration = scene_duration
            current_time += scene_duration
            
            print(f"Scene {scene.number}: {scene.duration:.2f}s ({scene.start_time:.1f}s - {scene.end_time:.1f}s)")
        
        return scenes
    
    def generate_frames(self, scenes: List[Scene]) -> int:
        """Generate all animation frames for the video"""
        print("🎨 Generating animation frames...")
        
        total_duration = max(scene.end_time for scene in scenes)
        total_frames = int(total_duration * self.fps) + self.fps  # Add buffer
        
        print(f"📊 Total duration: {total_duration:.2f}s")
        print(f"🎞️ Generating {total_frames} frames at {self.fps} fps")
        
        for frame_num in range(total_frames):
            timestamp = frame_num / self.fps
            self._create_frame(frame_num, timestamp, scenes)
            
            # Progress indicator
            if frame_num % (self.fps * 2) == 0:  # Every 2 seconds
                progress = (frame_num / total_frames) * 100
                print(f"🎨 Progress: {progress:.1f}%")
        
        print("✅ All frames generated")
        return total_frames
    
    def _create_frame(self, frame_num: int, timestamp: float, scenes: List[Scene]):
        """Create a single animation frame with animated photo backgrounds"""
        # Find active scene
        active_scene = None
        scene_progress = 0.0
        
        for scene in scenes:
            if scene.start_time <= timestamp <= scene.end_time:
                active_scene = scene
                scene_progress = (timestamp - scene.start_time) / scene.duration
                break
        
        if active_scene:
            # Get or select image for this scene
            background_image = self._get_scene_image(active_scene, scene_progress)
            
            if background_image:
                # Create frame with animated photo
                img = self._create_animated_photo_frame(background_image, scene_progress, active_scene)
            else:
                # Fallback to solid color background
                img = Image.new('RGB', (self.width, self.height), self.bg_color)
                draw = ImageDraw.Draw(img)
                self._draw_background(draw)
        else:
            # No active scene - solid background
            img = Image.new('RGB', (self.width, self.height), self.bg_color)
            draw = ImageDraw.Draw(img)
            self._draw_background(draw)
        
        if active_scene:
            # Overlay text on the animated image
            self._overlay_text_on_image(img, active_scene, scene_progress)
        
        # Save frame
        frame_path = os.path.join(self.frames_dir, f"frame_{frame_num:06d}.png")
        img.save(frame_path, "PNG", quality=95)
    
    def _get_scene_image(self, scene: Scene, progress: float) -> Optional[str]:
        """Select the best image for this scene based on content matching"""
        if not self.available_images:
            return None
        
        # Extract keywords from scene content
        scene_text = (scene.visual_cue + " " + scene.narration_text).lower()
        scene_keywords = re.findall(r'\b\w+\b', scene_text)
        
        # Score images based on keyword matches
        best_image = None
        best_score = 0
        
        for image_info in self.available_images:
            score = 0
            
            # Check filename keywords
            for keyword in image_info['keywords']:
                if keyword in scene_keywords:
                    score += 2
            
            # Check if any scene keywords appear in filename
            filename_lower = image_info['filename'].lower()
            for keyword in scene_keywords:
                if len(keyword) > 2 and keyword in filename_lower:
                    score += 1
            
            if score > best_score:
                best_score = score
                best_image = image_info['path']
        
        # If no good match, use a random image or return None
        if best_score == 0 and self.available_images:
            # Use scene number to consistently select same image for same scene
            image_index = (scene.number - 1) % len(self.available_images)
            best_image = self.available_images[image_index]['path']
        
        return best_image
    
    def _create_animated_photo_frame(self, image_path: str, progress: float, scene: Scene) -> Image.Image:
        """Create an animated frame using a photo with various effects"""
        try:
            # Load and prepare the background image
            bg_img = Image.open(image_path)
            
            # Convert to RGB if necessary
            if bg_img.mode != 'RGB':
                bg_img = bg_img.convert('RGB')
            
            # Apply animation effects based on scene progress
            animated_bg = self._apply_image_animation(bg_img, progress, scene)
            
            # Create final frame
            frame = Image.new('RGB', (self.width, self.height), self.bg_color)
            
            # Paste the animated background
            frame.paste(animated_bg, (0, 0))
            
            # Add subtle overlay for better text readability
            overlay = Image.new('RGBA', (self.width, self.height), (0, 0, 0, 0))
            overlay_draw = ImageDraw.Draw(overlay)
            
            # Semi-transparent overlay for text areas
            text_overlay_alpha = int(120 * (0.3 + 0.4 * math.sin(progress * math.pi)))
            overlay_draw.rectangle([0, self.height//2 - 200, self.width, self.height//2 + 200], 
                                 fill=(20, 30, 60, text_overlay_alpha))
            
            # Blend overlay
            frame = Image.alpha_composite(frame.convert('RGBA'), overlay).convert('RGB')
            
            return frame
            
        except Exception as e:
            print(f"⚠️ Error loading image {image_path}: {e}")
            # Fallback to solid background
            return Image.new('RGB', (self.width, self.height), self.bg_color)
    
    def _apply_image_animation(self, image: Image.Image, progress: float, scene: Scene) -> Image.Image:
        """Apply various animation effects to the image"""
        # Choose animation type based on scene content
        visual_cue = scene.visual_cue.lower()
        
        if 'zoom' in visual_cue or 'close' in visual_cue:
            return self._zoom_animation(image, progress)
        elif 'pan' in visual_cue or 'across' in visual_cue:
            return self._pan_animation(image, progress)
        elif 'fade' in visual_cue or 'appear' in visual_cue:
            return self._fade_animation(image, progress)
        else:
            # Default: Ken Burns effect (slow zoom + pan)
            return self._ken_burns_animation(image, progress)
    
    def _zoom_animation(self, image: Image.Image, progress: float) -> Image.Image:
        """Zoom in animation effect"""
        # Calculate zoom level (1.0 to 1.3x)
        zoom_factor = 1.0 + (0.3 * progress)
        
        # Resize image
        original_size = image.size
        new_width = int(original_size[0] * zoom_factor)
        new_height = int(original_size[1] * zoom_factor)
        
        # Resize with high quality
        zoomed = image.resize((new_width, new_height), Image.Resampling.LANCZOS)
        
        # Center crop to video dimensions
        return self._center_crop_to_video(zoomed)
    
    def _pan_animation(self, image: Image.Image, progress: float) -> Image.Image:
        """Pan across the image"""
        # First resize image to fit height, allowing width to extend
        aspect_ratio = image.size[0] / image.size[1]
        new_height = self.height
        new_width = int(new_height * aspect_ratio)
        
        # If image is too narrow, resize to fit width
        if new_width < self.width:
            new_width = self.width
            new_height = int(new_width / aspect_ratio)
        
        resized = image.resize((new_width, new_height), Image.Resampling.LANCZOS)
        
        # Calculate pan position
        max_pan = max(0, new_width - self.width)
        pan_x = int(max_pan * progress)
        
        # Crop to video dimensions
        crop_area = (pan_x, 0, pan_x + self.width, self.height)
        return resized.crop(crop_area)
    
    def _fade_animation(self, image: Image.Image, progress: float) -> Image.Image:
        """Fade in animation with slight zoom"""
        # Slight zoom + fade
        zoom_factor = 1.0 + (0.1 * progress)
        fade_alpha = progress
        
        # Resize image
        original_size = image.size
        new_width = int(original_size[0] * zoom_factor)
        new_height = int(original_size[1] * zoom_factor)
        
        zoomed = image.resize((new_width, new_height), Image.Resampling.LANCZOS)
        cropped = self._center_crop_to_video(zoomed)
        
        # Apply fade effect
        if fade_alpha < 1.0:
            fade_overlay = Image.new('RGB', (self.width, self.height), self.bg_color)
            cropped = Image.blend(fade_overlay, cropped, fade_alpha)
        
        return cropped
    
    def _ken_burns_animation(self, image: Image.Image, progress: float) -> Image.Image:
        """Classic Ken Burns effect - slow zoom with subtle pan"""
        # Smooth zoom from 1.0x to 1.2x
        zoom_factor = 1.0 + (0.2 * self._ease_in_out(progress))
        
        # Resize image
        original_size = image.size
        new_width = int(original_size[0] * zoom_factor)
        new_height = int(original_size[1] * zoom_factor)
        
        zoomed = image.resize((new_width, new_height), Image.Resampling.LANCZOS)
        
        # Subtle pan (10% movement)
        max_pan_x = max(0, new_width - self.width)
        max_pan_y = max(0, new_height - self.height)
        
        pan_x = int(max_pan_x * 0.1 * math.sin(progress * math.pi))
        pan_y = int(max_pan_y * 0.1 * math.cos(progress * math.pi))
        
        # Crop to video dimensions
        crop_x = min(max_pan_x, max(0, pan_x))
        crop_y = min(max_pan_y, max(0, pan_y))
        
        crop_area = (crop_x, crop_y, crop_x + self.width, crop_y + self.height)
        
        # Ensure crop area is valid
        if crop_area[2] <= crop_area[0] or crop_area[3] <= crop_area[1]:
            return self._center_crop_to_video(zoomed)
        
        return zoomed.crop(crop_area)
    
    def _center_crop_to_video(self, image: Image.Image) -> Image.Image:
        """Center crop image to video dimensions"""
        img_width, img_height = image.size
        
        # Calculate crop area to center the image
        if img_width >= self.width and img_height >= self.height:
            left = (img_width - self.width) // 2
            top = (img_height - self.height) // 2
            right = left + self.width
            bottom = top + self.height
            
            return image.crop((left, top, right, bottom))
        else:
            # If image is smaller than video dimensions, resize and center
            # First resize to fit the video frame
            aspect_ratio = img_width / img_height
            video_aspect = self.width / self.height
            
            if aspect_ratio > video_aspect:
                # Image is wider - fit to height
                new_height = self.height
                new_width = int(new_height * aspect_ratio)
            else:
                # Image is taller - fit to width
                new_width = self.width
                new_height = int(new_width / aspect_ratio)
            
            resized = image.resize((new_width, new_height), Image.Resampling.LANCZOS)
            
            # Center crop
            if new_width > self.width:
                left = (new_width - self.width) // 2
                resized = resized.crop((left, 0, left + self.width, self.height))
            elif new_height > self.height:
                top = (new_height - self.height) // 2
                resized = resized.crop((0, top, self.width, top + self.height))
            
            return resized
    
    def _overlay_text_on_image(self, image: Image.Image, scene: Scene, progress: float):
        """Overlay animated text on top of the image"""
        draw = ImageDraw.Draw(image)
        
        # Draw kinetic text with better contrast
        self._draw_kinetic_text_overlay(draw, scene, progress)
    
    def _draw_background(self, draw: ImageDraw.Draw):
        """Draw professional background elements"""
        # Elegant accent lines (inspired by your script)
        line_width = 4
        margin = 50
        
        # Top accent line
        draw.line([(margin, margin), (self.width - margin, margin)], 
                 fill=self.accent_color, width=line_width)
        
        # Bottom accent line  
        draw.line([(margin, self.height - margin), (self.width - margin, self.height - margin)], 
                 fill=self.accent_color, width=line_width)
        
        # Optional: Corner elements for extra sophistication
        corner_size = 30
        corner_width = 3
        
        # Top-left corner
        draw.line([(margin, margin + corner_size), (margin, margin)], 
                 fill=self.accent_color, width=corner_width)
        draw.line([(margin, margin), (margin + corner_size, margin)], 
                 fill=self.accent_color, width=corner_width)
        
        # Top-right corner
        x = self.width - margin
        draw.line([(x - corner_size, margin), (x, margin)], 
                 fill=self.accent_color, width=corner_width)
        draw.line([(x, margin), (x, margin + corner_size)], 
                 fill=self.accent_color, width=corner_width)
    
    def _draw_kinetic_text_overlay(self, draw: ImageDraw.Draw, scene: Scene, progress: float):
        """Draw kinetic typography with enhanced contrast for photo backgrounds"""
        text = scene.narration_text
        words = text.split()
        
        if not words:
            return
        
        # Text positioning - centered with enhanced readability
        margin = 200
        text_area = {
            'x': margin,
            'y': self.height // 2 - 120,
            'width': self.width - (2 * margin),
            'max_line_width': self.width - (2 * margin)
        }
        
        # Calculate which words should be visible
        total_words = len(words)
        words_per_second = total_words / scene.duration
        visible_word_count = min(int(progress * total_words) + 1, total_words)
        
        # Smart text wrapping
        lines = []
        current_line = ""
        
        for i, word in enumerate(words):
            test_line = current_line + word + " "
            try:
                bbox = draw.textbbox((0, 0), test_line, font=self.main_font)
                line_width = bbox[2] - bbox[0]
            except:
                line_width = len(test_line) * 30
            
            if line_width <= text_area['max_line_width'] or not current_line:
                current_line += word + " "
            else:
                lines.append(current_line.strip())
                current_line = word + " "
        
        if current_line:
            lines.append(current_line.strip())
        
        # Calculate vertical centering
        line_height = 80
        total_text_height = len(lines) * line_height
        start_y = text_area['y'] + (200 - total_text_height) // 2
        
        # Draw each line with enhanced contrast
        word_index = 0
        
        for line_num, line in enumerate(lines):
            line_words = line.split()
            line_y = start_y + (line_num * line_height)
            
            # Calculate line centering
            try:
                line_bbox = draw.textbbox((0, 0), line, font=self.main_font)
                line_width = line_bbox[2] - line_bbox[0]
            except:
                line_width = len(line) * 25
            
            line_x = (self.width - line_width) // 2
            current_x = line_x
            
            # Draw each word with shadow for better readability
            for word in line_words:
                word_index += 1
                
                if word_index > visible_word_count:
                    break
                
                # Word animation timing
                word_progress = min(1.0, (visible_word_count - word_index + 1))
                if word_progress <= 0:
                    current_x += self._get_word_width(draw, word + " ")
                    continue
                
                # Animation effects
                alpha = self._ease_in_out(word_progress)
                slide_offset = int(self.slide_distance * (1 - alpha))
                
                word_width = self._get_word_width(draw, word + " ")
                word_y = line_y + slide_offset
                
                # Enhanced text with shadow for photo backgrounds
                shadow_offset = 2
                
                # Draw shadow
                try:
                    draw.text((current_x + shadow_offset, word_y + shadow_offset), 
                             word, fill=(0, 0, 0), font=self.main_font)
                except:
                    pass
                
                # Draw main text
                text_color = self._blend_color(self.text_color, (0, 0, 0), alpha)
                
                try:
                    draw.text((current_x, word_y), word, fill=text_color, font=self.main_font)
                except:
                    draw.text((current_x, word_y), word, fill=self.text_color, font=self.main_font)
                
                current_x += word_width
    
    def _get_word_width(self, draw: ImageDraw.Draw, word: str) -> int:
        """Get width of a word for positioning"""
        try:
            bbox = draw.textbbox((0, 0), word, font=self.main_font)
            return bbox[2] - bbox[0]
        except:
            return len(word) * 25  # Fallback estimate
    
    def _ease_in_out(self, t: float) -> float:
        """Smooth easing function for animations"""
        t = max(0.0, min(1.0, t))
        return t * t * (3.0 - 2.0 * t)
    
    def _blend_color(self, color1: Tuple[int, int, int], color2: Tuple[int, int, int], alpha: float) -> Tuple[int, int, int]:
        """Blend two colors with alpha"""
        alpha = max(0.0, min(1.0, alpha))
        return tuple(int(c1 * alpha + c2 * (1 - alpha)) for c1, c2 in zip(color1, color2))
    
    def assemble_video(self, output_path: str) -> str:
        """Assemble final video using FFmpeg"""
        print("🎞️ Assembling final video...")
        
        # FFmpeg command
        cmd = [
            'ffmpeg', '-y',  # Overwrite output
            '-framerate', str(self.fps),
            '-i', os.path.join(self.frames_dir, 'frame_%06d.png'),
            '-i', self.audio_path,
            '-c:v', 'libx264',
            '-pix_fmt', 'yuv420p',
            '-c:a', 'aac',
            '-shortest',  # End when shortest stream ends
            '-preset', 'medium',
            '-crf', '20',  # Good quality
            '-movflags', '+faststart',
            output_path
        ]
        
        print(f"🔧 Running FFmpeg command...")
        
        try:
            result = subprocess.run(cmd, capture_output=True, text=True, timeout=300)
            
            if result.returncode == 0:
                print("✅ Video assembly completed!")
                
                # Check file size
                if os.path.exists(output_path):
                    file_size = os.path.getsize(output_path) / (1024 * 1024)
                    print(f"📊 Final video size: {file_size:.2f} MB")
                
                return output_path
            else:
                raise Exception(f"FFmpeg failed: {result.stderr}")
                
        except subprocess.TimeoutExpired:
            raise Exception("Video assembly timed out")
        except Exception as e:
            raise Exception(f"Video assembly failed: {e}")
    
    def cleanup(self):
        """Clean up temporary files"""
        print("🧹 Cleaning up temporary files...")
        if os.path.exists(self.temp_dir):
            shutil.rmtree(self.temp_dir)
        print("✅ Cleanup completed")
    
    def generate(self, output_path: str = None) -> str:
        """Main method to generate the complete video"""
        print("🎬 Starting Video Generation")
        print("=" * 60)
        
        try:
            # Set default output path
            if not output_path:
                script_name = Path(self.script_path).stem
                output_path = f"{script_name}_animated.mp4"
            
            # Step 1: Parse script
            scenes = self.parse_script()
            
            # Step 2: Calculate timing
            scenes = self.calculate_scene_timing(scenes)
            
            # Step 3: Generate frames
            total_frames = self.generate_frames(scenes)
            
            # Step 4: Assemble video
            final_path = self.assemble_video(output_path)
            
            print("=" * 60)
            print("🎉 VIDEO GENERATION COMPLETED!")
            print(f"📁 Output: {final_path}")
            
            return final_path
            
        except Exception as e:
            print(f"❌ Video generation failed: {e}")
            raise e

def main():
    """Enhanced command line interface with multiple input styles"""
    print("🎬 Enhanced Standalone Animated Video Generator")
    print("=" * 55)
    
    # Support both argument parser and simple command line
    if len(sys.argv) == 1:
        # Interactive mode
        print("🎯 Interactive Mode")
        script_path = input("📜 Enter script file path: ").strip()
        audio_path = input("🎵 Enter audio file path: ").strip()
        images_folder = input("🖼️ Enter images folder path (optional): ").strip()
        if not images_folder:
            images_folder = None
        output_path = input("📁 Enter output file name (or press Enter for auto): ").strip()
        if not output_path:
            output_path = None
    
    elif len(sys.argv) in [3, 4, 5]:
        # Simple command line: script audio [images_folder] [output]
        script_path = sys.argv[1]
        audio_path = sys.argv[2]
        
        if len(sys.argv) >= 4:
            # Check if 3rd argument is a directory (images) or file (output)
            third_arg = sys.argv[3]
            if os.path.isdir(third_arg):
                images_folder = third_arg
                output_path = sys.argv[4] if len(sys.argv) == 5 else None
            else:
                images_folder = None
                output_path = third_arg
        else:
            images_folder = None
            output_path = None
    
    else:
        # Argument parser style
        parser = argparse.ArgumentParser(
            description="Generate professional animated explainer videos from scripts and audio",
            formatter_class=argparse.RawDescriptionHelpFormatter,
            epilog="""
Examples:
  python video_generator_standalone.py script.txt audio.mp3
  python video_generator_standalone.py script.txt audio.mp3 images_folder/
  python video_generator_standalone.py script.txt audio.mp3 images_folder/ output.mp4
  python video_generator_standalone.py script.txt audio.mp3 output.mp4
  python video_generator_standalone.py --script script.txt --audio audio.mp3 --images photos/ --output video.mp4
  
Script Formats Supported:
  Format 1: SCENE N: ... Visual: *description ... NARRATOR: text
  Format 2: Scene N: ... Visual: description ... Narration: text
            """
        )
        
        parser.add_argument("script_path", nargs='?', help="Path to the video script .txt file")
        parser.add_argument("audio_path", nargs='?', help="Path to the audio file (.mp3/.wav)")
        parser.add_argument("images_folder", nargs='?', help="Path to folder containing images/photos")
        parser.add_argument("-s", "--script", help="Script file path (alternative)")
        parser.add_argument("-a", "--audio", help="Audio file path (alternative)")
        parser.add_argument("-i", "--images", help="Images folder path (alternative)")
        parser.add_argument("-o", "--output", help="Output video file name")
        parser.add_argument("--debug", action="store_true", help="Enable debug mode")
        
        args = parser.parse_args()
        
        # Determine file paths
        script_path = args.script_path or args.script
        audio_path = args.audio_path or args.audio
        images_folder = args.images_folder or args.images
        output_path = args.output
        
        if not script_path or not audio_path:
            parser.print_help()
            print(f"\n❌ Error: Both script and audio files are required")
            return 1
    
    # Validate file extensions
    if not script_path.lower().endswith('.txt'):
        print("⚠️ Warning: Script file should have .txt extension")
    
    audio_extensions = ['.mp3', '.wav', '.m4a', '.ogg']
    if not any(audio_path.lower().endswith(ext) for ext in audio_extensions):
        print("⚠️ Warning: Audio file should be MP3, WAV, M4A, or OGG format")
    
    # Check library availability
    if not AUDIO_LIB:
        print("⚠️ Warning: No audio analysis library found.")
        print("   Install with: pip install mutagen librosa")
        print("   Will use text-based timing estimation.")
    
    generator = None
    
    try:
        print(f"\n🚀 Starting Generation Process")
        print(f"📜 Script: {script_path}")
        print(f"🎵 Audio: {audio_path}")
        if AUDIO_LIB:
            print(f"🔧 Audio Library: {AUDIO_LIB}")
        
        # Initialize generator
        generator = StandaloneVideoGenerator(script_path, audio_path, images_folder)
        
        # Generate video
        final_output = generator.generate(output_path)
        
        print(f"\n🎊 SUCCESS! Video generated successfully!")
        print(f"📁 Output: {final_output}")
        print(f"\n� Technical Details:")
        print(f"   Resolution: 1920x1080 (Full HD)")
        print(f"   Frame rate: 30 fps")
        print(f"   Format: MP4 (H.264 + AAC)")
        print(f"   Quality: High (CRF 20)")
        
        # File size info
        if os.path.exists(final_output):
            file_size = os.path.getsize(final_output) / (1024 * 1024)
            print(f"   File size: {file_size:.2f} MB")
        
        print(f"\n✨ Ready for viewing and sharing!")
        return 0
        
    except FileNotFoundError as e:
        print(f"❌ File not found: {e}")
        return 1
        
    except ValueError as e:
        print(f"❌ Script parsing error: {e}")
        return 1
        
    except Exception as e:
        print(f"❌ Generation failed: {e}")
        import traceback
        traceback.print_exc()
        return 1
        
    finally:
        if generator:
            generator.cleanup()

if __name__ == "__main__":
    sys.exit(main())
