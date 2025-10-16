# Quick Start Guide

Get started with Local Docs Manager in 5 minutes!

## Installation

1. **Clone the repository:**
   ```bash
   git clone https://github.com/lshtech2021/local-docs-manager.git
   cd local-docs-manager
   ```

2. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

3. **Configure (optional):**
   ```bash
   cp .env.example .env
   # Edit .env with your API keys if you want to use GitHub/OpenAI features
   ```

## Basic Usage

### Step 1: Add Your Documentation

Place your `.txt` or `.md` files in the `data/docs` folder:

```bash
mkdir -p data/docs
echo "Check out https://github.com/python/cpython for Python source code" > data/docs/my-notes.txt
```

### Step 2: Scan Your Files

Parse your documentation files to extract GitHub URLs and notes:

```bash
python main.py scan
```

### Step 3: View Your Data

#### Option A: Web Interface (Recommended)

Start the web server:
```bash
python main.py server
```

Then open http://localhost:5000 in your browser.

#### Option B: Command Line

View statistics:
```bash
python main.py stats
```

### Step 4: Fetch GitHub Metadata (Optional)

If you want to fetch repository details like stars, language, etc.:

```bash
python main.py fetch
```

**Note:** Add a `GITHUB_TOKEN` to your `.env` file to avoid rate limits.

## Example Workflow

```bash
# 1. Create test documentation
mkdir -p data/docs
cat > data/docs/awesome-repos.md << 'MARKDOWN'
# My Favorite Repositories

## Web Development
- Flask: https://github.com/pallets/flask
- Django: https://github.com/django/django

## Machine Learning
- TensorFlow: https://github.com/tensorflow/tensorflow
- PyTorch: https://github.com/pytorch/pytorch
MARKDOWN

# 2. Scan the files
python main.py scan

# 3. Fetch metadata from GitHub
python main.py fetch

# 4. Start the web interface
python main.py server
```

## Features Overview

- 📄 **Automatic Parsing**: Extracts GitHub URLs and descriptions from your notes
- 🔗 **GitHub Integration**: Fetches repository metadata (stars, language, topics)
- 📝 **Smart Notes**: Structures your freeform notes with topics and keywords
- 🔍 **Powerful Search**: Find repositories and notes quickly
- 🌐 **Web Interface**: Beautiful UI to browse and search your content
- 🤖 **AI Enhancement**: Optional LLM integration for better summarization

## Next Steps

- Read the full [README.md](README.md) for detailed documentation
- Explore the web interface at http://localhost:5000
- Try searching for keywords across your documentation
- Filter repositories by language or topic

## Tips

1. **Organize Your Files**: Use folders in `data/docs/` to organize by topic
2. **Regular Scans**: Run `python main.py scan` after adding new files
3. **Use GitHub Token**: Set `GITHUB_TOKEN` in `.env` to avoid API rate limits
4. **LLM Features**: Add `OPENAI_API_KEY` for AI-powered summaries and keywords

## Troubleshooting

**No files found:**
- Make sure files are in `data/docs/` with `.txt` or `.md` extension
- Check the `DOCS_FOLDER` setting in `.env`

**Rate limit errors:**
- Add a GitHub personal access token to `.env`
- Wait for the rate limit to reset (usually 1 hour)

**Import errors:**
- Run `pip install -r requirements.txt` again
- Make sure you're using Python 3.8+

## Support

For issues or questions, please open an issue on GitHub.

Happy documenting! 📚
