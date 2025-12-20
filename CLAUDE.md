# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

**airun-hwp** is an AI-powered HWP/HWPX document processing library for the Hamonize project. It provides comprehensive functionality for parsing Korean HWP/HWPX documents, extracting content (text, images, tables), and converting to various formats (Markdown, PDF).

## Key Development Commands

### Installation & Setup
```bash
# Development installation
pip install -e ".[dev]"

# Regular installation
pip install -e .
```

### Testing
```bash
# Run all tests (unit + integration)
make test
pytest test/test_basic.py test/test_models.py test/test_reader.py test/test_writer.py -v

# Run specific test categories
make test-unit          # Unit tests only
make test-integration   # Integration tests only
make test-reader        # Reader module tests
make test-writer        # Writer module tests
make test-models        # Model tests
make test-real          # Real document tests (requires actual HWPX files)

# Full test suite with coverage
make test-all
pytest test/ -v --cov=airun_hwp --cov-report=html --cov-report=term-missing
```

### Code Quality
```bash
# Linting and formatting
make lint
ruff check .
ruff format --check .

make format
ruff format .

# Type checking
make type-check
mypy airun_hwp/
```

### Building & Distribution
```bash
make build
python -m build

# Upload to PyPI
make upload
twine upload dist/*

# Upload to test PyPI
make upload-test
twine upload --repository testpypi dist/*
```

### CLI Usage
```bash
# Convert to Markdown
airun-hwp convert document.hwpx --format markdown

# Convert to PDF
airun-hwp convert document.hwpx --format pdf --output ./results

# Process to multiple formats
airun-hwp process document.hwpx --output ./output
```

## Architecture & Core Components

### Package Structure
```
airun_hwp/
├── models/          # Data models and document structures
├── reader/          # Document parsing and reading logic
├── writer/          # Output format conversion (PDF, etc.)
└── cli.py          # Command-line interface
```

### Core Components

#### 1. **Reader Module** (`airun_hwp/reader/`)
- **`HWPXReaderOrdered`**: Primary document parser that maintains original document flow
- **`HWPXReader`**: Basic HWPX parser
- **`HWPReader`**: Legacy HWP format support
- Uses a **token-stream approach** to preserve document order (text runs, images, tables, paragraph breaks, page breaks)

#### 2. **Models Module** (`airun_hwp/models/`)
- **`HWPXDocument`**: Main document representation
- **`DocumentV2`**: Enhanced document model with improved structure
- **`Content`, `Metadata`**: Content and metadata representations
- Documents are structured as ordered sequences of content tokens

#### 3. **Writer Module** (`airun_hwp/writer/`)
- **`PDFConverter`**: Converts Markdown/documents to PDF using WeasyPrint
- **`PDFToImageConverter`**: Converts PDF pages to images
- **`HWPXWriter`**: Writes HWPX format documents

### Key Dependencies
- **`pypandoc-hwpx>=0.1.0`**: Core HWPX file format support
- **`weasyprint>=60.0`**: HTML to PDF conversion
- **`PyYAML>=6.0`**: Configuration parsing
- **`Pillow>=10.0.0`**: Image processing
- **`markdown>=3.5.0`**: Markdown processing

## Document Processing Pipeline

1. **Parse**: HWPX files are parsed using `HWPXReaderOrdered`
2. **Extract**: Content is extracted as ordered tokens (text, images, tables)
3. **Process**: Images are extracted to files, tables are formatted
4. **Convert**: Content is converted to Markdown or other formats
5. **Export**: Final output is generated (MD, PDF, etc.)

### Output Structure
```
output/
└── document/
    ├── images/          # Extracted images
    ├── document.md      # Markdown output
    └── document.pdf     # PDF output
```

## Development Guidelines

### Test Categories
- **Unit tests**: Individual component testing
- **Integration tests**: Cross-component functionality
- **Reader tests**: Document parsing functionality
- **Writer tests**: Output generation functionality
- **Model tests**: Data structure validation
- **Real document tests**: Testing with actual HWPX files

### Code Formatting
- Line length: 88 characters
- Use `black` and `ruff` for consistent formatting
- Type hints required (mypy enforced)

### Key Design Patterns
- **Token-stream processing**: Maintains document order and structure
- **Content extraction separates concerns**: Text, images, tables handled separately
- **Output format independence**: Core parsing independent of output generation

## Common Tasks

### Adding New Output Formats
1. Create converter in `writer/` module
2. Add CLI command support in `cli.py`
3. Add appropriate tests in `test/test_writer.py`

### Extending Document Parsing
1. Modify reader classes in `reader/` module
2. Update models in `models/` if structure changes
3. Add comprehensive tests

### Testing with Real Documents
- Place test documents in appropriate test directory
- Use `make test-real` for testing with actual HWPX files
- Ensure test documents are committed to repository for CI/CD

## CLI Entry Point
The main CLI is exposed as `airun-hwp` command defined in `pyproject.toml`:
```ini
[project.scripts]
airun-hwp = "airun_hwp.cli:main"
```