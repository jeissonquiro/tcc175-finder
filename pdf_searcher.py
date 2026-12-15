import re
import fitz  # PyMuPDF

def search_part_number_in_pdf(pdf_bytes: bytes, part_number: str) -> bool:
    """
    Busca un Part Number dentro del contenido de un PDF.
    Acepta variantes como: 1432, PN-1432, P/N: 1432, Part No. 1432
    """
    pattern = re.compile(
        rf"(?:p(?:art)?[\s\.\-/]*n(?:o|umber)?[\s\.\-:]*)?(?<!\d){re.escape(part_number)}(?!\d)",
        re.IGNORECASE
    )
    try:
        doc = fitz.open(stream=pdf_bytes, filetype="pdf")
        for page in doc:
            text = page.get_text()
            if pattern.search(text):
                doc.close()
                return True
        doc.close()
    except Exception:
        pass
    return False