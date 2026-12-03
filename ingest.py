"""Milestone 1: load documents and split them into overlapping chunks."""

from pathlib import Path  # Maneja rutas de carpetas y archivos de forma segura en Windows
from pypdf import PdfReader  # Librería para abrir archivos PDF y extraer su texto

# Carpeta donde guardas tus documentos (si prefieres llamarla "docs", cambia "data" por "docs")
DATA_DIR = Path("data")


def chunk_text(text: str, size: int = 500, overlap: int = 50) -> list[str]:
    """
    Divide un texto en fragmentos (chunks) de 'size' palabras con un solapamiento de 'overlap' palabras.
    - size=500 palabras equivale aproximadamente a ~650 tokens.
    - overlap=50 repite las últimas 50 palabras en el siguiente bloque para no cortar ideas a medias.
    """
    # Separa el texto en una lista de palabras (también limpia espacios y saltos de línea sobrantes)
    words = text.split()
    chunks, i = [], 0

    # Si el texto está vacío, devuelve una lista vacía directamente
    if not words:
        return chunks

    while i < len(words):
        # Une desde la palabra 'i' hasta 'i + size' formando un bloque de texto
        chunks.append(" ".join(words[i:i + size]))

        # CAMBIO: Si con este bloque ya cubrimos hasta la última palabra, salimos del bucle
        # (esto evita crear un último chunk duplicado y diminuto)
        if i + size >= len(words):
            break

        # Avanza el índice restando el overlap para mantener continuidad entre bloques
        i += size - overlap

    return chunks


def extract_text_from_file(file_path: Path) -> list[tuple[int, str]]:
    """
    NUEVA FUNCIÓN: Resuelve el '# TODO' para soportar .pdf, .md y .txt.
    Devuelve una lista de tuplas (numero_de_pagina, texto) para poder citar la página exacta en el Hito 6.
    """
    suffix = file_path.suffix.lower()  # Obtiene la extensión en minúsculas (ej: ".pdf")

    # Caso 1: Archivo PDF -> extrae el texto página por página
    if suffix == ".pdf":
        reader = PdfReader(str(file_path))  # Abre el PDF
        pages = []
        for page_num, page in enumerate(reader.pages, start=1):
            text = page.extract_text() or ""  # Extrae texto; si la página es solo una imagen, devuelve ""
            if text.strip():  # Solo guarda la página si realmente contiene texto
                pages.append((page_num, text))
        return pages

    # Caso 2: Archivo Markdown (.md) o texto plano (.txt) -> lee todo el archivo como página 1
    if suffix in {".txt", ".md"}:
        text = file_path.read_text(encoding="utf-8", errors="ignore")
        if text.strip():
            return [(1, text)]

    # Si hay otro tipo de archivo (ej. una imagen .png), lo ignora devolviendo lista vacía
    return []


def load_docs(folder: Path = DATA_DIR) -> list[dict]:
    """
    CAMBIO: Ahora apunta a DATA_DIR ("data") y recorre todos los archivos .txt, .md y .pdf
    (incluso dentro de subcarpetas) devolviendo cada chunk con su fuente y página.
    """
    folder_path = Path(folder)

    # Comprueba que la carpeta exista para mostrar un mensaje claro si falta crearla
    if not folder_path.exists():
        raise FileNotFoundError(
            f"La carpeta '{folder_path}' no existe. Créala con 'mkdir {folder_path}' y mete dentro algún .pdf, .md o .txt."
        )

    out = []  # Lista final donde se guardarán todos los chunks

    # rglob("*") recorre todos los archivos dentro de la carpeta y subcarpetas
    for p in folder_path.rglob("*"):
        # Ignora si 'p' es una carpeta en lugar de un archivo
        if not p.is_file():
            continue

        # Extrae el texto según sea .pdf, .md o .txt
        pages = extract_text_from_file(p)

        # Para cada página extraída, la trocea en chunks y guarda sus metadatos
        for page_num, page_text in pages:
            for j, c in enumerate(chunk_text(page_text)):
                out.append({
                    "source": f"{p.name} (p.{page_num})#{j}",  # Etiqueta legible de origen (archivo, página y chunk)
                    "file": p.name,                            # Nombre limpio del archivo (útil para el Hito 2 y 6)
                    "page": page_num,                          # Número de página (útil para citar fuentes)
                    "text": c,                                 # Texto del fragmento
                })

    return out


# Se ejecuta únicamente cuando corres 'python ingest.py' en la terminal
if __name__ == "__main__":
    docs = load_docs()  # Ejecuta la ingesta sobre DATA_DIR ("data")
    print(f"{len(docs)} chunks generados en total.\n")

    # Muestra una vista previa de los 2 primeros chunks para comprobar visualmente que lee bien
    for item in docs[:2]:
        print(f"--- {item['source']} ---")
        print(f"{item['text'][:250]}...\n")