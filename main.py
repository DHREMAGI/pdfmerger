from fastapi import FastAPI, HTTPException, Body
from pypdf import PdfWriter, PdfReader
from PIL import Image
from io import BytesIO
import base64
import tempfile
import os
import json
from datetime import datetime

app = FastAPI()


def convert_image_to_pdf(image_bytes: bytes) -> BytesIO:
    """Convert image bytes to a single-page PDF."""
    image = Image.open(BytesIO(image_bytes)).convert("RGB")
    pdf_bytes = BytesIO()
    image.save(pdf_bytes, format="PDF")
    pdf_bytes.seek(0)
    return pdf_bytes


@app.post("/merge-base64-json/")
async def merge_base64_json(files: list[dict] = Body(...)):
    """
    Accept multiple base64 files (PDF/JPG/PNG/JPEG) via JSON array,
    merge them into a single PDF, return as base64 JSON,
    and save JSON response to output folder with unique filename.
    """
    try:
        pdf_writer = PdfWriter()
        temp_pdfs = []

        # Ensure output folder exists
        os.makedirs("output", exist_ok=True)

        # Process each input file
        for file_info in files:
            filename = file_info.get("filename", "file.pdf")
            mimetype = file_info.get("mimetype", "")
            base64content = file_info.get("base64content", "")

            if not base64content:
                raise HTTPException(status_code=400, detail=f"Missing base64content for {filename}")

            file_bytes = base64.b64decode(base64content.strip().split(",")[-1])

            # Detect PDF or Image
            is_pdf = file_bytes[:4] == b"%PDF"
            temp_pdf_path = tempfile.NamedTemporaryFile(delete=False, suffix=".pdf").name

            if is_pdf:
                # Save PDF bytes directly
                with open(temp_pdf_path, "wb") as f:
                    f.write(file_bytes)
            else:
                # Convert image → PDF
                image_pdf = convert_image_to_pdf(file_bytes)
                with open(temp_pdf_path, "wb") as f:
                    f.write(image_pdf.read())

            temp_pdfs.append(temp_pdf_path)

        # Merge all PDFs
        for pdf_path in temp_pdfs:
            with open(pdf_path, "rb") as pdf_file:
                reader = PdfReader(pdf_file)
                for page in reader.pages:
                    pdf_writer.add_page(page)

        output_pdf = BytesIO()
        pdf_writer.write(output_pdf)
        output_pdf.seek(0)

        # Cleanup temporary files
        for temp_file in temp_pdfs:
            try:
                os.remove(temp_file)
            except Exception:
                pass

        merged_base64 = base64.b64encode(output_pdf.getvalue()).decode("utf-8")

        # Prepare final JSON response
        output_data = {
            "outputfilename": "merged_output.pdf",
            "outputmimetype": "application/pdf",
            "outputbase64content": merged_base64
        }

        # Create unique output filename using timestamp
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        output_file_path = os.path.join("output", f"merged_output_{timestamp}.txt")

        # Save JSON data in required format
        with open(output_file_path, "w", encoding="utf-8") as f:
            json.dump(output_data, f, indent=2)

        return output_data

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error merging files: {e}")
