
from pdf_processor import extract_text_from_pdf, create_chunks

pdf_path = "sample_documents/sample.pdf"

pages = extract_text_from_pdf(pdf_path)

chunks = create_chunks(pages)

print("Total pages:", len(pages))
print("Total chunks:", len(chunks))

for i, chunk in enumerate(chunks[:3]):
    print("\nChunk:", i + 1)
    print("Page:", chunk["page"])
    print("Text:", chunk["text"][:200])
