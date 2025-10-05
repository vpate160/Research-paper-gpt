# 🧬 Research Paper GPT

An AI-powered research paper analysis system with interactive knowledge graphs, premium voice synthesis, and video generation capabilities.

## ✨ Features

- 🔍 **Smart Paper Search** - TF-IDF similarity matching with hybrid recommendation
- 🤖 **AI Summaries** - Google Gemini 2.5 Flash powered summarization
- 🎙️ **Premium Voice Synthesis** - 4 Gemini TTS voice personas (Kore, Charon, Fenrir, Aoede)
- 🕸️ **Interactive Knowledge Graphs** - Visual network connections with vis-network
- 🎬 **Video Generation** - AI-generated explainer videos with multiple styles
- 📊 **Advanced Analytics** - Citation analysis and research insights

## 🏗️ Architecture

```
Frontend (React/TypeScript)
    ↓
Voice Selection & Interactive UI
    ↓
Flask REST API
    ↓
Primary: Gemini 2.5 Flash TTS (4 personas)
    ↓ (fallback)
Enhanced gTTS
    ↓
High-Quality Audio Output
```

## 🚀 Quick Start

### Backend Setup
```bash
cd backend
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
pip install -r requirements.txt
python app.py
```

### Frontend Setup
```bash
cd frontend
npm install
npm start
```

### Environment Variables
Create a `.env` file in the backend directory:
```
GEMINI_API_KEY=your_gemini_api_key_here
```

## 🎯 API Endpoints

- `POST /api/search` - Search for similar papers
- `POST /api/generate_summary` - Generate AI summary
- `POST /api/generate_audio` - Premium voice synthesis
- `POST /api/knowledge_graph` - Generate interactive graphs
- `POST /api/video_script` - Generate video scripts
- `GET /api/voices` - Get available voice personas
- `GET /api/papers` - Get all papers

## 🎤 Voice Personas

1. **Kore** - Natural, conversational voice for engaging explanations
2. **Charon** - Professional, authoritative voice for technical content
3. **Fenrir** - Warm, engaging storyteller voice for narratives
4. **Aoede** - Clear, articulate presenter voice for complex topics

## 🛠️ Tech Stack

### Backend
- **Flask** - REST API framework
- **Google Gemini 2.5 Flash** - AI text generation and TTS
- **scikit-learn** - TF-IDF similarity matching
- **NetworkX** - Knowledge graph processing
- **gTTS** - Fallback text-to-speech

### Frontend
- **React** - UI framework
- **TypeScript** - Type safety
- **styled-components** - CSS-in-JS styling
- **vis-network** - Interactive graph visualization
- **axios** - HTTP client

## 📋 Sample Research Papers

The system includes 8 curated space biology research papers covering:
- Microgravity effects on stem cells
- Bone density loss in space
- Cardiovascular adaptation to spaceflight
- NASA GeneLab omics database
- Neural stem cell proliferation

## 🎬 Video Generation

Multiple video generation modes:
- **Standard**: Basic script-to-video conversion
- **Advanced**: Kurzgesagt-style animations
- **Photo-based**: User-uploaded image integration

## 🔄 Smart Fallback System

- Primary: Premium Gemini 2.5 Flash TTS
- Fallback: Enhanced gTTS when quota exceeded
- Seamless user experience with no interruption

## 📸 Screenshots

[Add screenshots of your application here]

## 🤝 Contributing

1. Fork the repository
2. Create your feature branch (`git checkout -b feature/AmazingFeature`)
3. Commit your changes (`git commit -m 'Add some AmazingFeature'`)
4. Push to the branch (`git push origin feature/AmazingFeature`)
5. Open a Pull Request

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 🙏 Acknowledgments

- Google Gemini API for advanced AI capabilities
- vis-network for interactive graph visualization
- React community for excellent tooling
- Flask for lightweight backend framework

## 📬 Contact

Your Name - [@yourusername](https://twitter.com/yourusername) - your.email@example.com

Project Link: [https://github.com/yourusername/Research-Paper-GPT](https://github.com/yourusername/Research-Paper-GPT)
