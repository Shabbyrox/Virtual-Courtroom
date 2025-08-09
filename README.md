# Virtual Courtroom AI System

A comprehensive AI-powered legal case analysis system with retrieval-augmented generation (RAG) capabilities.

## 🏛️ Features

- **Case File Processing**: Load and chunk legal case files with evidence, witness testimonies, and legal arguments
- **Semantic Search**: Find relevant information using vector embeddings and FAISS indexing
- **AI Integration**: Get context-aware responses using language models
- **Multiple Interfaces**: CLI, Web interface, and Python API
- **Multi-case Support**: Load and search across multiple case files
- **Hallucination Prevention**: Responses based only on provided case evidence

## 📋 Requirements

- Python 3.8+
- Dependencies listed in `requirements.txt`

## 🚀 Quick Start

### 1. Install Dependencies

```bash
pip install -r requirements.txt
```

### 2. CLI Interface

```bash
# Interactive mode with default case file
python cli_interface.py

# Ask a specific question
python cli_interface.py -q "What evidence was found?"

# Load a specific case file
python cli_interface.py -c case_file.json

# Load all cases from a directory
python cli_interface.py -d /path/to/cases/
```

### 3. Web Interface

```bash
# Start the web server
python web_interface.py
```

Then open http://localhost:5000 in your browser.

### 4. Python API

```python
from ai_courtroom import VirtualCourtroomAI

# Initialize
courtroom_ai = VirtualCourtroomAI()

# Load case files
courtroom_ai.load_case_file("case_file.json")

# Ask questions
result = courtroom_ai.ask_question("What are the charges?")
print(result['response'])
```

## 📁 File Structure

```
Virtual-Courtroom/
├── retrieval.py          # Core retrieval system
├── ai_courtroom.py       # AI integration and prompt engineering
├── cli_interface.py      # Command-line interface
├── web_interface.py      # Flask web interface
├── templates/
│   └── index.html        # Web UI template
├── case_file.json        # Sample case file
├── requirements.txt      # Python dependencies
└── README.md            # This file
```

## 🤖 AI Integration

### Using OpenAI

1. Set your OpenAI API key:
```bash
export OPENAI_API_KEY="your-api-key-here"
```

2. Update the AI integration:
```python
courtroom_ai = VirtualCourtroomAI(openai_api_key="your-key")
result = courtroom_ai.ask_question("Your question", use_openai=True)
```

### Prompt Engineering

The system uses carefully crafted prompts to:
- Ensure responses are based only on case evidence
- Maintain legal objectivity
- Cite sources properly
- Avoid hallucinations

### Alternative AI Models

You can easily integrate other language models by modifying the `ask_question` method in `ai_courtroom.py`:

- Anthropic Claude
- Google Gemini
- Local models (Llama, Mistral)
- Azure OpenAI

## 📊 Case File Format

Case files should be JSON with this structure:

```json
{
  "case_summary": "Brief case description",
  "charges": [
    {
      "section": "Legal section",
      "description": "Charge description"
    }
  ],
  "evidence": [
    "Evidence item 1",
    "Evidence item 2"
  ],
  "witnesses": {
    "prosecution": [
      {
        "name": "Witness Name",
        "testimony": "Witness testimony",
        "cross_examination": [
          {
            "question": "Cross-exam question",
            "answer": "Cross-exam answer"
          }
        ]
      }
    ],
    "defense": []
  },
  "legal_arguments": {
    "prosecution": ["Argument 1"],
    "defense": ["Argument 1"]
  }
}
```

## 🔧 Customization

### Adding New Case Types

1. Modify the `chunk_case_file` function in `retrieval.py`
2. Add new chunk types as needed
3. Update the prompt template in `ai_courtroom.py`

### Improving Retrieval

1. Experiment with different embedding models
2. Adjust chunk sizes and overlap
3. Fine-tune FAISS index parameters
4. Add metadata filtering

### Enhancing UI

1. Modify `templates/index.html` for web interface
2. Add new CLI commands in `cli_interface.py`
3. Create mobile-responsive designs

## 📈 Performance Tips

- Use GPU acceleration for embedding generation
- Implement caching for frequently asked questions
- Add database storage for large case collections
- Use async processing for web interface

## 🛡️ Legal Considerations

This system is for educational and research purposes. Always:
- Verify AI responses with legal experts
- Maintain confidentiality of sensitive case data
- Follow applicable data protection regulations
- Use appropriate security measures

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests if applicable
5. Submit a pull request

## 📄 License

[Add your license information here]

## 🆘 Support

For issues and questions:
1. Check the documentation
2. Search existing issues
3. Create a new issue with detailed information

---

**Built with ❤️ for the legal community**
