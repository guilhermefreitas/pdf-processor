
import fitz  # PyMuPDF

def rastrear_coordenadas(caminho_pdf, pagina_alvo=0):
    """Lê um PDF e imprime as coordenadas dos blocos de texto na página alvo."""
    
    documento = fitz.open(caminho_pdf)
    pagina = documento.load_page(pagina_alvo)
    
    # Obtém o layout da página como um dicionário estruturado
    texto_mapa = pagina.get_text("dict")
    
    print(f"--- Rastreamento de Blocos na Página {pagina_alvo + 1} ---")
    
    # As iterações são: blocos -> linhas -> spans
    for bloco in texto_mapa['blocks']:
        if bloco['type'] == 0: # 0 indica bloco de texto
            for linha in bloco['lines']:
                for span in linha['spans']:
                    # O 'bbox' é a caixa delimitadora: (x0, y0, x1, y1)
                    # Onde (x0, y0) é o canto inferior esquerdo e (x1, y1) é o superior direito.
                    bbox = span['bbox']
                    texto = span['text'].strip()
                    
                    # Imprime as coordenadas e o texto (apenas os 30 primeiros caracteres)
                    if texto:
                        # Para o start_point, o que nos interessa é o canto inferior esquerdo (x0, y0)
                        print(f"BBOX: ({bbox[0]:.2f}, {bbox[1]:.2f}, {bbox[2]:.2f}, {bbox[3]:.2f}) | Texto: '{texto[:30]}...'")

    documento.close()

# Use esta função e encontre a coordenada Y mais próxima do texto que você quer manter.
rastrear_coordenadas("./files/MCPA2025.pdf", pagina_alvo=0)