"""PDF, image, and Office document conversion helpers for extraction pipelines."""

import base64
import io
import subprocess
import tempfile
from pathlib import Path

import fitz  # PyMuPDF
from PIL import Image, ImageDraw, ImageFont

from app.core.config import settings

# Target rasterization resolution for PDF pages (balance quality vs token cost).
_PDF_TARGET_DPI = 200
_PDF_MAX_PAGES = 30
_IMAGE_EXTENSIONS = {".jpg", ".jpeg", ".png", ".webp"}
_PDF_EXTENSIONS = {".pdf"}
_OFFICE_EXTENSIONS = {".docx", ".xlsx"}


def _max_bytes() -> int:
    return settings.MAX_FILE_SIZE_MB * 1024 * 1024


def _mime_for_image_suffix(suffix: str) -> str:
    if suffix in (".jpg", ".jpeg"):
        return "image/jpeg"
    if suffix == ".png":
        return "image/png"
    if suffix == ".webp":
        return "image/webp"
    raise ValueError(f"Unsupported image extension for MIME mapping: {suffix!r}")


def convert_file_to_images(file_bytes: bytes, filename: str) -> list[dict]:
    """
    Converts PDF pages, images, or Office documents to a list of base64-encoded images.
    Returns: [{"page": 1, "base64": "...", "mime_type": "image/png"}, ...]

    Supports: .pdf, .jpg, .jpeg, .png, .webp, .docx, .xlsx
    Max pages for PDF: 30 (raise ValueError if exceeded)
    Resolution: 200 DPI for PDFs (balance quality/token cost)
    """
    if not isinstance(file_bytes, (bytes, bytearray)):
        raise TypeError("file_bytes must be bytes")

    if not filename or not str(filename).strip():
        raise ValueError("filename must be a non-empty string")

    data = bytes(file_bytes)
    if len(data) == 0:
        raise ValueError("Uploaded file is empty; no pages or image data to convert.")

    max_b = _max_bytes()
    if len(data) > max_b:
        raise ValueError(
            f"File size ({len(data)} bytes) exceeds maximum allowed size "
            f"({settings.MAX_FILE_SIZE_MB} MB)."
        )

    suffix = Path(filename).suffix.lower()
    if suffix not in _PDF_EXTENSIONS and suffix not in _IMAGE_EXTENSIONS and suffix not in _OFFICE_EXTENSIONS:
        raise ValueError(
            f"Unsupported file type {suffix!r} for filename {filename!r}. "
            f"Allowed: {sorted(_PDF_EXTENSIONS | _IMAGE_EXTENSIONS | _OFFICE_EXTENSIONS)}."
        )

    if suffix in _PDF_EXTENSIONS:
        return _pdf_bytes_to_page_images(data)

    if suffix in _OFFICE_EXTENSIONS:
        return _office_to_images(data, suffix)

    # Single image: return one "page" with original bytes as base64
    mime = _mime_for_image_suffix(suffix)
    b64 = base64.b64encode(data).decode("ascii")
    return [{"page": 1, "base64": b64, "mime_type": mime}]


def _pdf_bytes_to_page_images(pdf_bytes: bytes) -> list[dict]:
    try:
        doc = fitz.open(stream=pdf_bytes, filetype="pdf")
    except Exception as e:  # fitz raises various exception types for corrupt input
        raise ValueError(
            "Failed to open PDF: file may be corrupted or not a valid PDF."
        ) from e

    try:
        page_count = doc.page_count
        if page_count <= 0:
            raise ValueError("PDF contains no pages to render.")
        if page_count > _PDF_MAX_PAGES:
            raise ValueError(
                f"PDF has {page_count} pages; maximum allowed is {_PDF_MAX_PAGES} pages."
            )

        zoom = _PDF_TARGET_DPI / 72.0
        matrix = fitz.Matrix(zoom, zoom)
        results: list[dict] = []

        for page_index in range(page_count):
            page = doc.load_page(page_index)
            try:
                pix = page.get_pixmap(matrix=matrix, alpha=False)
                png_bytes = pix.tobytes("png")
            except Exception as e:
                raise ValueError(
                    f"Failed to rasterize PDF page {page_index + 1} at {_PDF_TARGET_DPI} DPI."
                ) from e

            b64 = base64.b64encode(png_bytes).decode("ascii")
            results.append(
                {
                    "page": page_index + 1,
                    "base64": b64,
                    "mime_type": "image/png",
                }
            )

        return results
    finally:
        doc.close()


def _office_to_images(file_bytes: bytes, suffix: str) -> list[dict]:
    """
    Convert Office documents (.docx, .xlsx) to images.
    Uses LibreOffice to convert to PDF first, then rasterizes.
    """
    try:
        # Create temporary directory for conversion
        with tempfile.TemporaryDirectory() as tmpdir:
            tmp_path = Path(tmpdir)
            
            # Write input file
            input_ext = suffix
            input_file = tmp_path / f"input{input_ext}"
            input_file.write_bytes(file_bytes)
            
            # Try LibreOffice conversion to PDF
            pdf_bytes = _convert_to_pdf_with_libreoffice(input_file, tmp_path)
            
            if pdf_bytes:
                # Convert PDF to images using existing function
                return _pdf_bytes_to_page_images(pdf_bytes)
            else:
                # Fallback: create a text representation as image
                if suffix == ".docx":
                    return _docx_to_text_image(file_bytes)
                else:  # .xlsx
                    return _xlsx_to_text_image(file_bytes)
                    
    except Exception as e:
        raise ValueError(
            f"Failed to convert {suffix} file to images: {str(e)}"
        ) from e


def _convert_to_pdf_with_libreoffice(input_file: Path, output_dir: Path) -> bytes | None:
    """
    Convert Office document to PDF using LibreOffice in headless mode.
    Returns PDF bytes or None if conversion fails.
    """
    try:
        # Run LibreOffice conversion
        result = subprocess.run(
            [
                "soffice",
                "--headless",
                "--convert-to", "pdf",
                "--outdir", str(output_dir),
                str(input_file)
            ],
            capture_output=True,
            text=True,
            timeout=60  # 60 second timeout
        )
        
        if result.returncode != 0:
            return None
        
        # Find the generated PDF
        pdf_file = output_dir / f"{input_file.stem}.pdf"
        if pdf_file.exists():
            return pdf_file.read_bytes()
        
        return None
    except (subprocess.TimeoutExpired, FileNotFoundError, Exception):
        # LibreOffice not available or failed
        return None


def _docx_to_text_image(file_bytes: bytes) -> list[dict]:
    """
    Fallback: Convert DOCX text content to an image.
    Extracts text and renders it as an image.
    """
    try:
        from docx import Document
        
        doc = Document(io.BytesIO(file_bytes))
        
        # Extract text from all paragraphs
        lines = []
        for para in doc.paragraphs:
            if para.text.strip():
                lines.append(para.text.strip())
        
        # Extract text from tables (common in school lists)
        for table in doc.tables:
            for row in table.rows:
                row_text = [cell.text.strip() for cell in row.cells if cell.text.strip()]
                if row_text:
                    lines.append(" | ".join(row_text))
        
        text = "\n".join(lines)
        
        if not text.strip():
            text = "[Document vide ou non lisible]"
        
        return [_text_to_image(text, "Document Word")]
        
    except Exception as e:
        raise ValueError(f"Failed to convert DOCX to image: {str(e)}") from e


def _xlsx_to_text_image(file_bytes: bytes) -> list[dict]:
    """
    Fallback: Convert XLSX content to an image.
    Extracts tabular data and renders it as an image.
    """
    try:
        from openpyxl import load_workbook
        
        wb = load_workbook(io.BytesIO(file_bytes))
        
        all_sheets_text = []
        
        for sheet_name in wb.sheetnames:
            sheet = wb[sheet_name]
            all_sheets_text.append(f"=== FEUILLE: {sheet_name} ===")
            
            # Extract data from each row
            for row in sheet.iter_rows():
                row_values = []
                for cell in row:
                    if cell.value is not None:
                        row_values.append(str(cell.value))
                if row_values:
                    all_sheets_text.append(" | ".join(row_values))
            
            all_sheets_text.append("")  # Empty line between sheets
        
        text = "\n".join(all_sheets_text)
        
        if not text.strip():
            text = "[Classeur vide ou non lisible]"
        
        return [_text_to_image(text, "Classeur Excel")]
        
    except Exception as e:
        raise ValueError(f"Failed to convert XLSX to image: {str(e)}") from e


def _text_to_image(text: str, title: str) -> dict:
    """
    Render text as a PNG image.
    Returns a dict compatible with the image format.
    """
    # Image dimensions
    width = 1200
    line_height = 24
    padding = 40
    
    # Split text into lines
    lines = text.split("\n")
    
    # Calculate height based on number of lines
    height = max(600, len(lines) * line_height + padding * 2 + 60)  # +60 for title
    
    # Create image with white background
    img = Image.new('RGB', (width, height), 'white')
    draw = ImageDraw.Draw(img)
    
    # Try to use a nice font, fallback to default if not available
    try:
        title_font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 20)
        text_font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 14)
    except:
        title_font = ImageFont.load_default()
        text_font = ImageFont.load_default()
    
    # Draw title
    draw.text((padding, padding), title, fill='black', font=title_font)
    
    # Draw text lines
    y = padding + 40
    for line in lines:
        # Truncate very long lines
        if len(line) > 150:
            line = line[:147] + "..."
        draw.text((padding, y), line, fill='black', font=text_font)
        y += line_height
        
        # Stop if we're running out of space
        if y > height - padding:
            draw.text((padding, y), "... [Suite du document tronquée]", fill='gray', font=text_font)
            break
    
    # Convert to bytes
    img_buffer = io.BytesIO()
    img.save(img_buffer, format='PNG')
    img_bytes = img_buffer.getvalue()
    
    b64 = base64.b64encode(img_bytes).decode("ascii")
    
    return {
        "page": 1,
        "base64": b64,
        "mime_type": "image/png",
    }
