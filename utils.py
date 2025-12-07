from pdfminer.high_level import extract_text

def extract_text_from_pdf(path: str) -> str:
    try:
        text = extract_text(path)
        return text or ''
    except Exception as e:
        return ''
