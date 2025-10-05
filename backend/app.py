import os
from flask import Flask, request, jsonify, send_file
from flask_cors import CORS
import google.generativeai as genai
from gtts import gTTS
import io
import requests
import json
from datetime import datetime
import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
import tempfile
import networkx as nx
from video_generator import VideoGenerator
from advanced_video_generator import KinematicVideoGenerator
from video_script_generator import VideoScriptGenerator
from video_generator_standalone import StandaloneVideoGenerator
from gemini_tts import GeminiTTSGenerator

app = Flask(__name__)
CORS(app)

# Configure Gemini API
GEMINI_API_KEY = "AIzaSyDGX4z4NPgg8bOD_bUtxN0vd-v1l7mOpR8"
genai.configure(api_key=GEMINI_API_KEY)
model = genai.GenerativeModel('models/gemini-2.5-flash')

# Initialize advanced Gemini TTS
gemini_tts = GeminiTTSGenerator(GEMINI_API_KEY)

# Sample research papers data (in production, this would be a proper database)
space_research_papers = [
    {
        "id": 1,
        "title": "Mice in Bion-M 1 space mission: training and selection",
        "abstract": "This study examines the selection criteria and training protocols for mice used in the Bion-M 1 space mission, focusing on physiological adaptations to spaceflight conditions and microgravity effects on mammalian biology.",
        "authors": ["NASA Space Biology Team"],
        "year": 2013,
        "citations": 125,
        "keywords": ["space biology", "microgravity", "animal models", "space mission", "physiological adaptation"],
        "link": "https://www.ncbi.nlm.nih.gov/pmc/articles/PMC4136787/"
    },
    {
        "id": 2,
        "title": "Microgravity induces pelvic bone loss through osteoclastic activity, osteocytic osteolysis, and osteoblastic cell cycle inhibition",
        "abstract": "We investigate the mechanisms by which microgravity conditions lead to significant bone density loss, particularly in pelvic structures, through increased osteoclast activity and disrupted bone formation cycles.",
        "authors": ["Bone Research Consortium"],
        "year": 2013,
        "citations": 234,
        "keywords": ["microgravity", "bone loss", "osteoclasts", "space medicine", "bone density"],
        "link": "https://www.ncbi.nlm.nih.gov/pmc/articles/PMC3630201/"
    },
    {
        "id": 3,
        "title": "Stem Cell Health and Tissue Regeneration in Microgravity",
        "abstract": "This comprehensive review examines how microgravity environments affect stem cell behavior, differentiation potential, and tissue regeneration capabilities, with implications for long-duration space missions.",
        "authors": ["Space Stem Cell Research Group"],
        "year": 2024,
        "citations": 89,
        "keywords": ["stem cells", "tissue regeneration", "microgravity", "space biology", "cellular adaptation"],
        "link": "https://www.ncbi.nlm.nih.gov/pmc/articles/PMC11988870/"
    },
    {
        "id": 4,
        "title": "Spaceflight Modulates the Expression of Key Oxidative Stress and Cell Cycle Related Genes in Heart",
        "abstract": "Analysis of cardiac tissue from space-flown organisms reveals significant changes in gene expression patterns related to oxidative stress responses and cell cycle regulation, indicating cardiovascular adaptation to spaceflight.",
        "authors": ["Cardiovascular Space Research Lab"],
        "year": 2021,
        "citations": 156,
        "keywords": ["spaceflight", "cardiovascular", "gene expression", "oxidative stress", "cardiac adaptation"],
        "link": "https://www.ncbi.nlm.nih.gov/pmc/articles/PMC8396460/"
    },
    {
        "id": 5,
        "title": "NASA GeneLab: Omics database for spaceflight experiments",
        "abstract": "GeneLab provides a comprehensive platform for sharing and analyzing omics data from spaceflight experiments, enabling collaborative research into biological responses to space environments.",
        "authors": ["NASA GeneLab Team"],
        "year": 2021,
        "citations": 298,
        "keywords": ["genomics", "database", "spaceflight", "omics", "data sharing", "bioinformatics"],
        "link": "https://www.ncbi.nlm.nih.gov/pmc/articles/PMC8044432/"
    },
    {
        "id": 6,
        "title": "Multi-omics analysis of multiple missions to space reveal a theme of lipid dysregulation in mouse liver",
        "abstract": "Comprehensive multi-omics analysis across several space missions demonstrates consistent patterns of lipid metabolism disruption in mouse liver tissue, suggesting fundamental metabolic adaptations to spaceflight.",
        "authors": ["Space Metabolism Consortium"],
        "year": 2020,
        "citations": 187,
        "keywords": ["multi-omics", "lipid metabolism", "liver", "spaceflight", "metabolic dysregulation"],
        "link": "https://www.ncbi.nlm.nih.gov/pmc/articles/PMC6985101/"
    },
    {
        "id": 7,
        "title": "Spaceflight increases sarcoplasmic reticulum Ca2+ leak and this cannot be counteracted with BuOE treatment",
        "abstract": "Investigation of muscle calcium handling mechanisms reveals that spaceflight induces significant calcium leakage from sarcoplasmic reticulum, contributing to muscle weakness observed in astronauts.",
        "authors": ["Muscle Physiology Research Group"],
        "year": 2024,
        "citations": 67,
        "keywords": ["muscle physiology", "calcium signaling", "spaceflight", "sarcoplasmic reticulum", "muscle weakness"],
        "link": "https://www.ncbi.nlm.nih.gov/pmc/articles/PMC11271499/"
    },
    {
        "id": 8,
        "title": "Human Neural Stem Cells Flown into Space Proliferate and Generate Young Neurons",
        "abstract": "Microgravity conditions promote enhanced proliferation of human neural stem cells and accelerated neurogenesis, suggesting potential therapeutic applications for neurological disorders.",
        "authors": ["Neurogenesis Space Lab"],
        "year": 2021,
        "citations": 143,
        "keywords": ["neural stem cells", "neurogenesis", "microgravity", "brain development", "space neuroscience"],
        "link": "https://www.ncbi.nlm.nih.gov/pmc/articles/PMC8412175/"
    }
]

class ResearchPaperRecommender:
    def __init__(self):
        self.papers = space_research_papers
        self.vectorizer = TfidfVectorizer(stop_words='english', max_features=1000)
        self._build_vectors()
    
    def _build_vectors(self):
        """Build TF-IDF vectors for all papers"""
        texts = [paper['abstract'] + ' ' + ' '.join(paper['keywords']) for paper in self.papers]
        self.paper_vectors = self.vectorizer.fit_transform(texts)
    
    def find_similar_papers(self, query, top_k=5):
        """Find papers similar to the query"""
        query_vector = self.vectorizer.transform([query])
        similarities = cosine_similarity(query_vector, self.paper_vectors).flatten()
        
        # Calculate hybrid scores (similarity + recency + citations)
        scores = []
        for i, paper in enumerate(self.papers):
            similarity_score = similarities[i]
            recency_score = (paper['year'] - 2000) / (2025 - 2000)  # Normalize to 0-1
            citation_score = min(paper['citations'] / 50000, 1.0)  # Normalize to 0-1
            
            final_score = (similarity_score * 0.7) + (recency_score * 0.2) + (citation_score * 0.1)
            scores.append((final_score, paper))
        
        # Sort by score and return top k
        scores.sort(key=lambda x: x[0], reverse=True)
        return [paper for _, paper in scores[:top_k]]

recommender = ResearchPaperRecommender()

@app.route('/api/search', methods=['POST'])
def search_papers():
    """Search for research papers based on query"""
    data = request.get_json()
    query = data.get('query', '')
    
    if not query:
        return jsonify({'error': 'Query is required'}), 400
    
    try:
        similar_papers = recommender.find_similar_papers(query)
        return jsonify({'papers': similar_papers})
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/generate_summary', methods=['POST'])
def generate_summary():
    """Generate human-like summary using Gemini API"""
    data = request.get_json()
    paper_abstract = data.get('abstract', '')
    paper_title = data.get('title', '')
    
    if not paper_abstract:
        return jsonify({'error': 'Abstract is required'}), 400
    
    try:
        prompt = f"""
        You are a knowledgeable science communicator. Create an engaging, conversational summary of this research paper that sounds natural when spoken aloud. 
        
        Use:
        - Conversational tone with natural speech patterns
        - Short, clear sentences that flow well
        - Everyday language while maintaining scientific accuracy  
        - Enthusiasm and wonder about the discoveries
        - Personal pronouns and active voice
        - Natural transitions between ideas
        
        Avoid:
        - Robotic or formal academic language
        - Long, complex sentences
        - Too many technical terms without explanation
        - Passive voice constructions
        
        Paper Title: {paper_title}
        Abstract: {paper_abstract}
        
        Create a 3-4 sentence summary that captures the essence and excitement of this discovery in a way that would sound great as an audio summary.
        """
        
        response = model.generate_content(prompt)
        summary = response.text.strip()
        
        return jsonify({'summary': summary})
    except Exception as e:
        return jsonify({'error': f'Failed to generate summary: {str(e)}'}), 500

@app.route('/api/generate_audio', methods=['POST'])
def generate_audio():
    """Generate premium audio summary using Gemini TTS with persona voices"""
    data = request.get_json()
    text = data.get('text', '')
    voice_persona = data.get('voice', 'kore')  # Default to Kore voice
    paper_title = data.get('title', '')
    
    if not text:
        return jsonify({'error': 'Text is required'}), 400
    
    try:
        print(f"🎙️ Generating Gemini TTS audio with {voice_persona} voice...")
        
        # Generate enhanced audio using Gemini TTS
        if paper_title:
            # Use enhanced summary generation if we have paper title
            audio_file_path = gemini_tts.generate_enhanced_summary_audio(
                paper_title=paper_title,
                paper_abstract=text,
                voice_persona=voice_persona
            )
        else:
            # Use direct text-to-speech
            audio_file_path = gemini_tts.generate_audio_from_text(
                text=text,
                voice_name=voice_persona,
                temperature=1.2
            )
        
        print(f"✅ Gemini TTS audio generated successfully!")
        
        # Return the premium audio file
        return send_file(
            audio_file_path,
            as_attachment=True,
            download_name=f'gemini_summary_{voice_persona}.wav',
            mimetype='audio/wav'
        )
        
    except Exception as e:
        print(f"❌ Gemini TTS failed, falling back to basic TTS: {str(e)}")
        
        # Fallback to basic gTTS if Gemini TTS fails
        try:
            processed_text = text.replace('. ', '... ')
            processed_text = processed_text.replace(', ', '.. ')
            
            tts = gTTS(
                text=processed_text, 
                lang='en', 
                slow=False,
                tld='com'
            )
            
            with tempfile.NamedTemporaryFile(delete=False, suffix='.mp3') as tmp_file:
                tts.save(tmp_file.name)
                
                return send_file(
                    tmp_file.name,
                    as_attachment=True,
                    download_name='fallback_summary.mp3',
                    mimetype='audio/mpeg'
                )
        except Exception as fallback_error:
            return jsonify({'error': f'Both Gemini TTS and fallback failed: {str(fallback_error)}'}), 500

@app.route('/api/knowledge_graph', methods=['POST'])
def generate_knowledge_graph():
    """Generate enhanced knowledge graph using Graph RAG"""
    data = request.get_json()
    paper_ids = data.get('paper_ids', [])
    
    if not paper_ids:
        return jsonify({'error': 'Paper IDs are required'}), 400
    
    try:
        global graph_rag
        if graph_rag is None:
            graph_rag = GraphRAG(space_research_papers, model)
        
        # Use Graph RAG for enhanced knowledge graph
        result = graph_rag.generate_enhanced_knowledge_graph(paper_ids)
        
        return jsonify(result)
    except Exception as e:
        return jsonify({'error': f'Failed to generate knowledge graph: {str(e)}'}), 500

@app.route('/api/video_script', methods=['POST'])
def generate_video_script():
    """Generate video explainer script using Gemini API"""
    data = request.get_json()
    paper_data = data.get('paper', {})
    
    if not paper_data:
        return jsonify({'error': 'Paper data is required'}), 400
    
    try:
        prompt = f"""
        Create a 1-minute explainer video script for this research paper. 
        Include scene-by-scene descriptions with visual suggestions and narration.
        Make it engaging and accessible to a general audience.
        
        Paper Title: {paper_data.get('title', '')}
        Abstract: {paper_data.get('abstract', '')}
        
        Format as:
        SCENE 1: [Visual description]
        NARRATOR: [Narration text]
        
        SCENE 2: [Visual description]  
        NARRATOR: [Narration text]
        
        (Continue for 4-5 scenes total)
        """
        
        response = model.generate_content(prompt)
        script = response.text
        
        return jsonify({'script': script})
    except Exception as e:
        return jsonify({'error': f'Failed to generate video script: {str(e)}'}), 500

@app.route('/api/enhanced_analysis', methods=['POST'])
def enhanced_analysis():
    """Generate enhanced AI analysis for papers using Gemini API"""
    try:
        data = request.json
        paper_data = data.get('paper', {})
        connected_papers = data.get('connected_papers', [])
        shared_keywords = data.get('shared_keywords', [])
        
        title = paper_data.get('title', '')
        abstract = paper_data.get('abstract', '')
        authors = paper_data.get('authors', [])
        year = paper_data.get('year', '')
        
        prompt = f"""
        You are an expert research analyst. Create a comprehensive but engaging analysis of this research paper and its connections in a knowledge network.

        Main Paper:
        - Title: {title}
        - Authors: {', '.join(authors) if isinstance(authors, list) else authors}
        - Year: {year}
        - Abstract: {abstract}

        Network Context:
        - Connected to {len(connected_papers)} other papers
        - Shared research themes: {', '.join(shared_keywords)}
        - Connected papers: {[p.get('title', '') for p in connected_papers[:3]]}

        Provide a natural, conversational analysis with:

        1. **Summary**: A compelling 2-3 sentence overview explaining what this research accomplishes and why it's significant in the broader scientific landscape.

        2. **Key Insights**: 4 bullet points highlighting:
           - The primary research focus and methodology
           - Its position in the research network (how central/connected it is)
           - The main concepts and themes it explores
           - Its potential impact based on connections and citations

        3. **Research Connections**: A paragraph explaining how this paper fits into the larger research ecosystem, what themes connect it to other work, and why these connections matter for advancing the field.

        Write in an engaging, accessible style that sounds natural and avoids academic jargon. Make it sound like an expert colleague explaining the research over coffee.
        """

        response = model.generate_content(prompt)
        
        if response.candidates and len(response.candidates) > 0:
            analysis_text = response.candidates[0].content.parts[0].text
            
            # Try to parse the structured response
            lines = analysis_text.strip().split('\n')
            summary = ""
            key_insights = []
            research_connections = ""
            
            current_section = ""
            current_content = []
            
            for line in lines:
                line = line.strip()
                if '**Summary**' in line or 'Summary:' in line:
                    current_section = "summary"
                    current_content = []
                elif '**Key Insights**' in line or 'Key Insights:' in line:
                    if current_section == "summary":
                        summary = ' '.join(current_content)
                    current_section = "insights"
                    current_content = []
                elif '**Research Connections**' in line or 'Research Connections:' in line:
                    if current_section == "insights":
                        key_insights = [item.strip('- •*') for item in current_content if item.strip()]
                    current_section = "connections"
                    current_content = []
                elif line:
                    current_content.append(line)
            
            # Handle the last section
            if current_section == "summary":
                summary = ' '.join(current_content)
            elif current_section == "insights":
                key_insights = [item.strip('- •*') for item in current_content if item.strip()]
            elif current_section == "connections":
                research_connections = ' '.join(current_content)
            
            # Fallback to full text if parsing fails
            if not summary:
                summary = analysis_text[:300] + "..."
            if not key_insights:
                key_insights = ["Detailed analysis of research methodology", "Significant contributions to the field", "Important connections to related work", "Potential for future research directions"]
            if not research_connections:
                research_connections = "This research forms an important part of the broader scientific landscape, contributing valuable insights and connecting multiple research themes."
            
            return jsonify({
                'summary': summary,
                'keyInsights': key_insights,
                'researchConnections': research_connections,
                'status': 'success'
            })
        else:
            return jsonify({'error': 'Failed to generate analysis'}), 500
            
    except Exception as e:
        print(f"Error generating enhanced analysis: {str(e)}")
        return jsonify({'error': f'Failed to generate enhanced analysis: {str(e)}'}), 500

@app.route('/api/generate_video', methods=['POST'])
def generate_video():
    """Generate professional animated explainer video using advanced video generation"""
    temp_files = []
    video_generator = None
    
    try:
        data = request.json
        paper_data = data.get('paper', {})
        
        title = paper_data.get('title', '')
        abstract = paper_data.get('abstract', '')
        
        if not abstract or not title:
            return jsonify({'error': 'Paper title and abstract are required'}), 400
        
        print(f"🎬 Generating professional video for: {title}")
        
        # Step 1: Generate structured video script
        script_generator = VideoScriptGenerator()
        script_content = script_generator.generate_script_from_paper(title, abstract, target_duration=60)
        
        # Save script to temporary file
        script_path = os.path.join(tempfile.gettempdir(), f"video_script_{os.getpid()}.txt")
        with open(script_path, 'w', encoding='utf-8') as f:
            f.write(script_content)
        temp_files.append(script_path)
        
        # Step 2: Generate professional animated video
        video_generator = KinematicVideoGenerator()
        output_path = os.path.join(tempfile.gettempdir(), f"professional_video_{os.getpid()}.mp4")
        
        final_video_path = video_generator.generate_video(script_path, output_path)
        temp_files.append(final_video_path)
        
        # Step 3: Return the video file
        return send_file(
            final_video_path,
            as_attachment=True,
            download_name=f'{title[:50]}_explainer.mp4',
            mimetype='video/mp4'
        )
        
    except Exception as e:
        print(f"❌ Advanced video generation error: {str(e)}")
        import traceback
        traceback.print_exc()
        
        return jsonify({
            'error': f'Failed to generate professional video: {str(e)}',
            'status': 'error',
            'message': 'Professional video generation failed. Please try again or contact support.'
        }), 500
    
    finally:
        # Cleanup
        if video_generator:
            try:
                video_generator.cleanup()
            except:
                pass
        
        # Clean up temporary files (after a delay to allow download)
        import threading
        def cleanup_files():
            import time
            time.sleep(30)  # Wait 30 seconds before cleanup
            for file_path in temp_files:
                try:
                    if os.path.exists(file_path):
                        os.remove(file_path)
                except:
                    pass
        
        cleanup_thread = threading.Thread(target=cleanup_files)
        cleanup_thread.daemon = True
        cleanup_thread.start()

@app.route('/api/generate_photo_video', methods=['POST'])
def generate_photo_video():
    """Generate professional animated video with user-uploaded photos"""
    temp_files = []
    video_generator = None
    
    try:
        # Check if the request contains form data (multipart/form-data)
        if 'files[]' not in request.files:
            return jsonify({'error': 'No image files uploaded'}), 400
        
        # Get paper data and other parameters
        paper_data = request.form.get('paper_data')
        if paper_data:
            paper_data = json.loads(paper_data)
        else:
            return jsonify({'error': 'Paper data is required'}), 400
        
        title = paper_data.get('title', '')
        abstract = paper_data.get('abstract', '')
        
        if not abstract or not title:
            return jsonify({'error': 'Paper title and abstract are required'}), 400
        
        print(f"🎬 Generating photo-based video for: {title}")
        print(f"📸 Processing uploaded images...")
        
        # Create temporary directory for images
        images_dir = os.path.join(tempfile.gettempdir(), f"video_images_{os.getpid()}")
        os.makedirs(images_dir, exist_ok=True)
        temp_files.append(images_dir)
        
        # Process uploaded images
        uploaded_files = request.files.getlist('files[]')
        image_count = 0
        
        for file in uploaded_files:
            if file and file.filename:
                # Validate file type
                allowed_extensions = {'.jpg', '.jpeg', '.png', '.bmp', '.tiff', '.webp'}
                file_ext = os.path.splitext(file.filename)[1].lower()
                
                if file_ext in allowed_extensions:
                    # Save image to temporary directory
                    filename = f"image_{image_count:03d}{file_ext}"
                    file_path = os.path.join(images_dir, filename)
                    file.save(file_path)
                    image_count += 1
                    print(f"✅ Saved image: {filename}")
                else:
                    print(f"⚠️ Skipped unsupported file: {file.filename}")
        
        if image_count == 0:
            return jsonify({'error': 'No valid image files found'}), 400
        
        print(f"📸 Successfully processed {image_count} images")
        
        # Step 1: Generate structured video script
        script_generator = VideoScriptGenerator()
        script_content = script_generator.generate_script_from_paper(title, abstract, target_duration=60)
        
        # Save script to temporary file
        script_path = os.path.join(tempfile.gettempdir(), f"video_script_{os.getpid()}.txt")
        with open(script_path, 'w', encoding='utf-8') as f:
            f.write(script_content)
        temp_files.append(script_path)
        
        # Step 2: Generate audio narration
        print("🎙️ Generating audio narration...")
        audio_path = os.path.join(tempfile.gettempdir(), f"video_audio_{os.getpid()}.mp3")
        
        # Extract narration text from script for TTS
        narration_text = script_generator.extract_narration_for_tts(script_content)
        
        # Generate TTS audio
        tts = gTTS(
            text=narration_text,
            lang='en',
            slow=False,
            tld='com'
        )
        tts.save(audio_path)
        temp_files.append(audio_path)
        print("✅ Audio narration generated")
        
        # Step 3: Generate photo-based animated video
        print("🎬 Creating photo-based animated video...")
        video_generator = StandaloneVideoGenerator(script_path, audio_path, images_dir)
        
        output_path = os.path.join(tempfile.gettempdir(), f"photo_video_{os.getpid()}.mp4")
        final_video_path = video_generator.generate(output_path)
        temp_files.append(final_video_path)
        
        print("✅ Photo-based video generated successfully!")
        
        # Step 4: Return the video file
        return send_file(
            final_video_path,
            as_attachment=True,
            download_name=f'{title[:50]}_photo_explainer.mp4',
            mimetype='video/mp4'
        )
        
    except Exception as e:
        print(f"❌ Photo video generation error: {str(e)}")
        import traceback
        traceback.print_exc()
        
        return jsonify({
            'error': f'Failed to generate photo-based video: {str(e)}',
            'status': 'error',
            'message': 'Photo-based video generation failed. Please try again.'
        }), 500
    
    finally:
        # Cleanup
        if video_generator:
            try:
                video_generator.cleanup()
            except:
                pass
        
        # Clean up temporary files (after a delay to allow download)
        import threading
        def cleanup_files():
            import time
            time.sleep(30)  # Wait 30 seconds before cleanup
            for file_path in temp_files:
                try:
                    if os.path.isdir(file_path):
                        import shutil
                        shutil.rmtree(file_path)
                    elif os.path.exists(file_path):
                        os.remove(file_path)
                except:
                    pass
        
        cleanup_thread = threading.Thread(target=cleanup_files)
        cleanup_thread.daemon = True
        cleanup_thread.start()

@app.route('/api/papers', methods=['GET'])
def get_all_papers():
    """Get all available papers"""
    return jsonify({'papers': space_research_papers})

@app.route('/api/voices', methods=['GET'])
def get_available_voices():
    """Get available Gemini TTS voice personas"""
    try:
        voices = gemini_tts.get_available_voices()
        return jsonify({'voices': voices})
    except Exception as e:
        return jsonify({'error': f'Failed to get voices: {str(e)}'}), 500

@app.route('/api/test_models', methods=['GET'])
def test_models():
    """Test endpoint to list available models"""
    try:
        models = genai.list_models()
        model_list = [m.name for m in models]
        return jsonify({'models': model_list})
    except Exception as e:
        return jsonify({'error': str(e)}), 500

class GraphRAG:
    """Graph Retrieval-Augmented Generation for enhanced knowledge extraction"""
    
    def __init__(self, papers, model):
        self.papers = papers
        self.model = model
        self.vectorizer = TfidfVectorizer(stop_words='english', max_features=1000)
        self.paper_vectors = None
        self._build_graph()
    
    def _build_graph(self):
        """Build the knowledge graph with semantic relationships"""
        # Create TF-IDF vectors for all papers
        texts = [paper['abstract'] + ' ' + ' '.join(paper['keywords']) + ' ' + paper['title'] for paper in self.papers]
        self.paper_vectors = self.vectorizer.fit_transform(texts)
        
        # Build NetworkX graph
        self.graph = nx.Graph()
        
        # Add nodes (papers)
        for paper in self.papers:
            self.graph.add_node(f"paper_{paper['id']}", **paper)
        
        # Add semantic edges based on similarity
        similarities = cosine_similarity(self.paper_vectors)
        threshold = 0.3  # Similarity threshold
        
        for i, paper1 in enumerate(self.papers):
            for j, paper2 in enumerate(self.papers[i+1:], i+1):
                if similarities[i][j] > threshold:
                    self.graph.add_edge(f"paper_{paper1['id']}", f"paper_{paper2['id']}", 
                                      weight=similarities[i][j], type='semantic_similarity')
    
    def extract_entities_and_relationships(self, selected_papers):
        """Use Gemini to extract entities and relationships from paper abstracts"""
        try:
            # Combine abstracts for analysis
            combined_text = "\n\n".join([f"Title: {paper['title']}\nAbstract: {paper['abstract']}" 
                                        for paper in selected_papers])
            
            prompt = f"""
            Analyze the following research papers and extract:
            1. Key scientific entities (diseases, proteins, genes, biological processes, treatments, etc.)
            2. Relationships between these entities
            3. Important concepts and their connections
            
            Papers:
            {combined_text}
            
            Please provide the output as a structured JSON with:
            {{
                "entities": [
                    {{"name": "entity_name", "type": "entity_type", "description": "brief_description"}}
                ],
                "relationships": [
                    {{"source": "entity1", "target": "entity2", "type": "relationship_type", "description": "relationship_description"}}
                ]
            }}
            
            Focus on biological, medical, and scientific entities and their meaningful relationships.
            """
            
            response = self.model.generate_content(prompt)
            
            # Try to parse the JSON response
            import re
            json_match = re.search(r'\{.*\}', response.text, re.DOTALL)
            if json_match:
                try:
                    return json.loads(json_match.group())
                except json.JSONDecodeError:
                    pass
            
            return {"entities": [], "relationships": []}
            
        except Exception as e:
            print(f"Error in entity extraction: {e}")
            return {"entities": [], "relationships": []}
    
    def generate_enhanced_knowledge_graph(self, selected_paper_ids):
        """Generate an enhanced knowledge graph with AI-extracted entities"""
        selected_papers = [p for p in self.papers if p['id'] in selected_paper_ids]
        
        # Extract entities and relationships using AI
        ai_extracted = self.extract_entities_and_relationships(selected_papers)
        
        nodes = []
        edges = []
        
        # Add paper nodes
        for paper in selected_papers:
            nodes.append({
                'id': f"paper_{paper['id']}",
                'label': paper['title'][:40] + ("..." if len(paper['title']) > 40 else ""),
                'type': 'paper',
                'data': paper,
                'color': '#667eea',
                'size': 35
            })
        
        # Add AI-extracted entity nodes
        for entity in ai_extracted.get('entities', []):
            entity_id = f"entity_{entity['name'].replace(' ', '_')}"
            nodes.append({
                'id': entity_id,
                'label': entity['name'],
                'type': 'entity',
                'entity_type': entity.get('type', 'unknown'),
                'description': entity.get('description', ''),
                'color': self._get_entity_color(entity.get('type', 'unknown')),
                'size': 25
            })
            
            # Connect entities to relevant papers based on content
            for paper in selected_papers:
                paper_text = (paper['title'] + ' ' + paper['abstract'] + ' ' + ' '.join(paper['keywords'])).lower()
                if entity['name'].lower() in paper_text:
                    edges.append({
                        'from': f"paper_{paper['id']}",
                        'to': entity_id,
                        'type': 'contains_entity',
                        'color': '#9ca3af',
                        'width': 2
                    })
        
        # Add AI-extracted relationship edges
        entity_name_to_id = {entity['name']: f"entity_{entity['name'].replace(' ', '_')}" 
                           for entity in ai_extracted.get('entities', [])}
        
        for relationship in ai_extracted.get('relationships', []):
            source_id = entity_name_to_id.get(relationship['source'])
            target_id = entity_name_to_id.get(relationship['target'])
            
            if source_id and target_id:
                edges.append({
                    'from': source_id,
                    'to': target_id,
                    'type': relationship.get('type', 'related_to'),
                    'description': relationship.get('description', ''),
                    'color': '#f59e0b',
                    'width': 3
                })
        
        # Add keyword nodes and connections
        all_keywords = set()
        for paper in selected_papers:
            all_keywords.update(paper['keywords'])
        
        for keyword in all_keywords:
            nodes.append({
                'id': f"keyword_{keyword}",
                'label': keyword,
                'type': 'keyword',
                'color': '#10b981',
                'size': 20
            })
            
            # Connect papers to keywords
            for paper in selected_papers:
                if keyword in paper['keywords']:
                    edges.append({
                        'from': f"paper_{paper['id']}",
                        'to': f"keyword_{keyword}",
                        'type': 'has_keyword',
                        'color': '#6b7280',
                        'width': 1
                    })
        
        # Add paper-to-paper connections based on semantic similarity
        for i, paper1 in enumerate(selected_papers):
            for paper2 in selected_papers[i+1:]:
                shared_keywords = set(paper1['keywords']) & set(paper2['keywords'])
                if len(shared_keywords) >= 2:  # Strong keyword overlap
                    edges.append({
                        'from': f"paper_{paper1['id']}",
                        'to': f"paper_{paper2['id']}",
                        'type': 'shares_keywords',
                        'weight': len(shared_keywords),
                        'color': '#ef4444',
                        'width': min(len(shared_keywords) * 2, 8)
                    })
        
        return {
            'nodes': nodes,
            'edges': edges,
            'ai_insights': ai_extracted
        }
    
    def _get_entity_color(self, entity_type):
        """Get color based on entity type"""
        colors = {
            'protein': '#8b5cf6',
            'gene': '#06b6d4', 
            'disease': '#ef4444',
            'treatment': '#84cc16',
            'process': '#f59e0b',
            'organism': '#14b8a6',
            'chemical': '#ec4899',
            'unknown': '#9ca3af'
        }
        return colors.get(entity_type.lower(), '#9ca3af')

# Initialize Graph RAG
graph_rag = None

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5001)
