# Fintech Intelligence Agent

An automated financial intelligence gathering system that processes queries about financial regulations, AI/ML regulations, crypto/blockchain laws, and compliance updates.

## Setup Instructions

### 1. Create Virtual Environment

The virtual environment has been created. To activate it:

**Windows:**
```bash
venv\Scripts\activate
```

**Unix/Linux/macOS:**
```bash
source venv/bin/activate
```

### 2. Install Dependencies

After activating the virtual environment, install the required dependencies:

```bash
pip install -r requirements.txt
```

### 3. Configure Environment Variables

Copy the `.env.example` file to `.env` and fill in your API keys:

```bash
cp .env.example .env
```

Required API keys:
- Google Gemini API key
- Google Custom Search API key and Search Engine ID
- SendGrid API key and verified sender email

### 4. Run the Application

```bash
python main.py
```

## Usage

Once the application starts, you'll see a welcome message. Enter your financial intelligence query at the prompt:

```
Enter your query: What are the latest SEC regulations on crypto custody?
```

The system will:
1. Parse your query
2. Execute targeted searches
3. Extract and analyze content
4. Generate a comprehensive report
5. Send the report via email

Type `quit` to exit the application.

## Features

- Multi-agent architecture using LangGraph
- Intelligent query understanding and categorization
- Source credibility scoring (Tier-1, Tier-2, Tier-3)
- Automated fact-checking and verification
- Critical alert detection
- Email delivery with confidence scores

## Project Structure

```
.
├── agents/              # Specialized agent implementations
├── config/              # Configuration and prompts
├── utils/               # Utility functions
├── tests/               # Unit and property-based tests
├── main.py              # Terminal interface
├── workflow.py          # LangGraph workflow orchestration
└── requirements.txt     # Python dependencies
```

## Testing

Run unit tests:
```bash
pytest tests/unit/
```

Run property-based tests:
```bash
pytest tests/property_tests/
```

## License

[Add your license here]
