# GIF to SVGA Converter

[中文文档](README_zh-CN.md) | English

A modern web application for converting GIF animations to SVGA format with real-time preview.

## Features

- 🎬 Convert GIF to SVGA format
- 🖼️ Support WebP and PNG image formats
- 📊 Adjustable frame limit control
- 👁️ Real-time SVGA preview
- 📱 Responsive design with mobile-friendly UI
- 🐳 Docker support for easy deployment

## Tech Stack

- **Backend**: FastAPI (Python 3.12)
- **Frontend**: Vue 3 + Tailwind CSS
- **Image Processing**: Pillow
- **Protocol Buffers**: protobuf for SVGA format

## Quick Start

### Using Docker (Recommended)

```bash
# Build the image
docker build -t gif2svga .

# Run the container
docker run -d -p 8000:8000 gif2svga
```

Access the application at http://localhost:8000

### Local Development

1. Clone the repository:
```bash
git clone https://github.com/ikyxxs/gif2svga.git
cd gif2svga
```

2. Create a virtual environment and install dependencies:
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
pip install -r requirements.txt
```

3. Run the application:
```bash
python main.py
```

The server will start at http://127.0.0.1:8000

## API Reference

### POST /api/convert

Convert a GIF file to SVGA format.

**Parameters:**
- `file`: GIF file (required)
- `session_id`: Session identifier (required)
- `max_frames_limit`: Maximum number of frames (optional, default: 0 = unlimited)
- `use_webp`: Use WebP format for images (optional, default: true)

**Response:**
- Content-Type: `application/octet-stream`
- SVGA binary file

**Example:**
```bash
curl -X POST "http://localhost:8000/api/convert" \
  -F "file=@animation.gif" \
  -F "session_id=test123" \
  -F "max_frames_limit=30" \
  -F "use_webp=true" \
  --output output.svga
```

## Project Structure

```
gif2svga/
├── main.py              # FastAPI application and conversion logic
├── svga.proto           # SVGA protocol buffer definition
├── svga_pb2.py          # Generated protobuf Python code
├── requirements.txt     # Python dependencies
├── Dockerfile           # Docker configuration
├── .dockerignore        # Docker build exclusions
├── .gitignore          # Git exclusions
├── static/
│   └── index.html       # Frontend web interface
└── downloads/           # Generated SVGA files (created at runtime)
```

## Configuration

The application runs on port 8000 by default. You can modify the port in `main.py`:

```python
uvicorn.run(app, host="0.0.0.0", port=8000)
```

## SVGA Format

SVGA is a lightweight animation format used in mobile applications. This converter supports:
- Version 2.0 SVGA format
- PNG and WebP image compression
- Frame rate preservation
- Transparent background support

## Browser Support

The web interface supports all modern browsers:
- Chrome/Edge (recommended)
- Firefox
- Safari
- Mobile browsers

## Development

### Prerequisites
- Python 3.12+
- Docker (optional)

### Building from Source

If you modify `svga.proto`, regenerate the Python code:

```bash
protoc --python_out=. svga.proto
```

## License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## Contributing

Contributions are welcome! Please feel free to submit a Pull Request.

## Acknowledgments

- [SVGA](https://github.com/svga/SVGA-Spec) - SVGA format specification
- [FastAPI](https://fastapi.tiangolo.com/) - Modern Python web framework
- [Pillow](https://python-pillow.org/) - Python imaging library
