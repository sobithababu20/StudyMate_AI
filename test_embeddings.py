
from pdf_processor import extract_text_from_pdf, create_chunks
from embeddings import generate_embeddings

# Read PDF
pdf_path = "sample_documents/sample.pdf"

pages = extract_text_from_pdf(pdf_path)

# Create chunks
chunks = create_chunks(pages)

# Generate embeddings
embeddings = generate_embeddings(chunks)

print("Total chunks:", len(chunks))

print("Embedding shape:", embeddings.shape)

print("First embedding:")
print(embeddings[0])

print("Embedding dimension:", len(embeddings[0]))
