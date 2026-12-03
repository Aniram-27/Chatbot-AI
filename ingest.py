"""Milestone 1 & 2: load documents, split into chunks, generate embeddings and store in ChromaDB."""

from pathlib import Path  # Maneja rutas de carpetas y archivos de forma segura en Windows
from pypdf import PdfReader  # Librería para abrir archivos PDF y extraer su texto
import chromadb  #  Librería de la base de datos vectorial

# --- CONFIGURACIÓN GENERAL ---
DATA_DIR = Path("data")  
CHROMA_PATH = "./chroma_db"  
COLLECTION_NAME = "documents"  


def chunk_text(text: str, size: int = 500, overlap: int = 50) -> list[str]:
    """
    (Hito 1) Divide un texto en fragmentos (chunks) de 'size' palabras con solapamiento.
    """
    words = text.split()
    chunks, i = [], 0

    if not words:
        return chunks

    while i < len(words):
        chunks.append(" ".join(words[i:i + size]))
        if i + size >= len(words):
            break
        i += size - overlap

    return chunks


def extract_text_from_file(file_path: Path) -> list[tuple[int, str]]:
   
    suffix = file_path.suffix.lower()

    if suffix == ".pdf":
        reader = PdfReader(str(file_path))
        pages = []
        for page_num, page in enumerate(reader.pages, start=1):
            text = page.extract_text() or ""
            if text.strip():
                pages.append((page_num, text))
        return pages

    if suffix in {".txt", ".md"}:
        text = file_path.read_text(encoding="utf-8", errors="ignore")
        if text.strip():
            return [(1, text)]

    return []


def load_docs(folder: Path = DATA_DIR) -> list[dict]:
    
    folder_path = Path(folder)

    if not folder_path.exists():
        raise FileNotFoundError(
            f"La carpeta '{folder_path}' no existe. Créala con 'mkdir {folder_path}'."
        )

    files = [p for p in folder_path.rglob("*") if p.is_file()]
    print(f"Archivos encontrados en '{folder_path}': {[f.name for f in files]}")

    out = []

    for p in files:
        pages = extract_text_from_file(p)

        if not pages and p.suffix.lower() in {".pdf", ".txt", ".md"}:
            print(f"Aviso: '{p.name}' no contiene texto extraíble.")

        for page_num, page_text in pages:
            for j, c in enumerate(chunk_text(page_text)):
                out.append({
                    "source": f"{p.name} (p.{page_num})#{j}",  # Etiqueta única de origen
                    "file": p.name,                            # Nombre del archivo
                    "page": page_num,                          # Número de página
                    "text": c,                                 # Texto del fragmento
                })

    return out



def store_in_vector_db(docs: list[dict]) -> None:
    
    
    if not docs:
        print("No hay chunks para guardar. Añade documentos con texto en 'data/' primero.")
        return

    # 1. Inicializa el cliente de ChromaDB en modo persistente (guarda los datos en el disco duro)
    client = chromadb.PersistentClient(path=CHROMA_PATH)

    # 2. Si ya existía una colección de una ejecución anterior, la borramos para empezar limpio
    #    y evitar que se dupliquen los fragmentos cada vez que ejecutes 'python ingest.py'
    try:
        client.delete_collection(name=COLLECTION_NAME)
    except Exception:
        pass  # Si es la primera vez que se ejecuta, no existirá nada que borrar

    # 3. Crea la colección nueva donde viviran nuestros vectores
    collection = client.create_collection(name=COLLECTION_NAME)

    # 4. Prepara las 3 listas paralelas que exige ChromaDB para guardar la información:
    #    - texts: el texto de cada chunk (Chroma lo usará para calcular el embedding)
    #    - metadatas: datos extra de cada chunk (archivo y página) para poder citar fuentes luego
    #    - ids: un identificador de texto único para cada fragmento
    texts = [doc["text"] for doc in docs]
    metadatas = [
        {
            "source": doc["source"],
            "file": doc["file"],
            "page": doc["page"],
        }
        for doc in docs
    ]
    ids = [f"id_{idx}_{doc['source']}" for idx, doc in enumerate(docs)]

    print("Generando embeddings y guardando en ChromaDB (la primera vez puede tardar unos segundos)...")

    # 5. Inserta los datos en la colección:
    #    Internamente, ChromaDB pasa cada texto de 'documents' por su modelo de embeddings
    #    y guarda el vector numérico resultante asociado a su texto, metadatos e ID.
    collection.add(
        documents=texts,
        metadatas=metadatas,
        ids=ids,
    )

    # 6. Verificación: consulta cuántos registros quedaron guardados en la base de datos
    total_saved = collection.count()
    print(f"¡Listo! Se han guardado {total_saved} vectores en '{CHROMA_PATH}' (colección '{COLLECTION_NAME}').")



if __name__ == "__main__":
    #  Leer documentos y dividirlos en chunks
    chunks = load_docs()
    print(f"{len(chunks)} chunks generados en total.\n")

    # Convertir esos chunks en embeddings y almacenarlos en ChromaDB
    store_in_vector_db(chunks)