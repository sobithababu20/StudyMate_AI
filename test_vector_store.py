
from pdf_processor import extract_text_from_pdf, create_chunks
from embeddings import generate_embeddings
from vector_store import create_vector_database, search_documents


# Step 1: Read PDF
pdf_path = "sample_documents/sample.pdf"

pages = extract_text_from_pdf(pdf_path)

# Step 2: Create chunks
chunks = create_chunks(pages)

# Step 3: Generate embeddings
embeddings = generate_embeddings(chunks)

# Step 4: Create FAISS database
index = create_vector_database(chunks, embeddings)

print("Vector database created!")
print("Total vectors stored:", index.ntotal)


# Step 5: Ask a question
query = "What is the Collections Framework in Java?"

results = search_documents(query, index, chunks)

print("\nQuestion:", query)
print("\nRelevant document sections:")

for i, result in enumerate(results, start=1):

    print("\nResult:", i)
    print("Page:", result["page"])
    print("Text:", result["text"])
