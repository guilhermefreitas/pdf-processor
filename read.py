import os
import re
import json
import pandas
from pypdf import PdfReader

regex_dados = r"(\d+)\s+(\d{2}:\d{2})\s+(\d+)\s+(\d+)\s+(\d+)\s+(\d+)\s+(\d+)\s+(\d+)\s+(\d+)\s+(\d+)\s+(\d,\d)\s+(\d,\d)\s+(\d,\d)\s+(\d+)\s+(\d+)\s+(\d+)\s+(\d,\d)"
regex_data = r"(\d{2})[./\-](\d{2})[./\-](\d{4})\s(\d{2})[:.](\d{2})[:.](\d{2})"
colunas = [
        'Indice', 'Horario', 
        'PAS', 'PAD', 'PAM', 'PP', 'FC', 'cSis', 'cDia', 'cPP',
        'DC', 'RVT', 'IC', 
        'PA', 'CR', 'AIx', 
        'VOP', 'COMENTARIO'
    ]

def read_pdf(file_path, page = None):

    data = {
        'fields': []
    }

    if not os.path.isfile(file_path):
        raise FileNotFoundError(f"File not found: {file_path}")

    if not file_path.lower().endswith(".pdf"):
        raise ValueError("The file must have a .pdf extension")

    try:
        reader = PdfReader(file_path)

        for page_num, page in enumerate(reader.pages, start=1):
            match page_num:
                case  1:
                    pageTextArray = page.extract_text().split("\n")

                    # for idx, text in enumerate(pageTextArray, start=0):
                    #     print(f"{idx} - {text}")

                    # return
        
                    for idx, text in enumerate(pageTextArray, start=0):
                        match text.strip().casefold():
                            case "seus vasos sanguíneos tem":
                                age = re.sub("[^\\d\\.]+\\.", "", pageTextArray[idx+1])
                                
                                data['IDADE'] = age
                            case "data de instalação:":
                                data['NOME'] = pageTextArray[idx+1]

                                data_match = re.search(regex_data, pageTextArray[idx+2])
                                if data_match:
                                    age = data_match.group(0)
                                    data['DATA_EXAME'] = data_match.group(0) 

                            case _:
                                continue
                        
                case 3:
                    pageTextArray = page.extract_text()

                    index = 0
                    for match in re.finditer(regex_dados, pageTextArray):

                        campos = list(match.groups())
                        
                        campos_limpos = [
                            campo.replace(',', '.') if re.match(r"\d,\d", campo) else campo
                            for campo in campos
                        ]

                        data['fields'].append(dict(zip(colunas, campos_limpos)))

                        #text_content.extend(campos_limpos)
                        index += 1

        
        

        media = calcularMedia(data)
        return media

        print(json.dumps(media, indent = True))
    
        #return "\n".join(text_content)
        #return text_content
    
    except Exception as e:
        raise RuntimeError(f"Error reading PDF: {e}")

def calcularMedia(dados_completos):
    # 1. Extrair a lista de dicionários que contém as medições
    dados_medicoes = dados_completos['fields']

    # 2. Criar um DataFrame a partir da lista de dicionários de medições
    df = pandas.DataFrame(dados_medicoes)

    # 3. Identificar as colunas a serem ignoradas (não numéricas)
    colunas_para_ignorar = ['Indice', 'Horario', 'COMENTARIO'] # Incluindo a coluna COMENTARIO que você adicionou

    # 4. Converter colunas numéricas para o tipo float e calcular a média
    colunas_numericas = [col for col in df.columns if col not in colunas_para_ignorar]
    
    # Conversão de tipo (Necessário para o cálculo)
    df[colunas_numericas] = df[colunas_numericas].apply(pandas.to_numeric, errors='coerce')
    
    # 5. Calcular a média de todas as colunas numéricas.
    # O resultado é uma Series do Pandas.
    media_por_coluna = df[colunas_numericas].mean()

    # 6. Criar o DataFrame de UMA LINHA com as médias
    # Colocamos a Série de média DENTRO de um novo DataFrame.
    # O método .to_frame().T faz isso: transforma a Series em coluna e depois a Transpõe para ser uma linha.
    # No entanto, para ser mais direto, vamos usar o método do dicionário de uma linha.
    
    # Transforma a Series em dicionário para criar o DataFrame de linha única
    media_dict = media_por_coluna.round(2).to_dict()

    # Cria o DataFrame final de linha única com as médias
    df_media_final = pandas.DataFrame([media_dict])
    
    # 7. Adicionar a Idade (Age) ao DataFrame final
    # O valor 'age' está em dados_completos
    df_media_final['IDADE'] = dados_completos.get('IDADE', 'N/A') # Use .get() para segurança
    df_media_final['NOME'] = dados_completos.get('NOME', 'N/A') # Use .get() para segurança
    df_media_final['DATA_EXAME'] = dados_completos.get('DATA_EXAME', 'N/A') # Use .get() para segurança

    print("--- DataFrame Final (Linha Única com Médias) ---")
    print(df_media_final)
    
    # 8. Retorna APENAS o DataFrame com a média (linha única)
    return df_media_final


def main():
    
    folder  = "./files/teste" 
    arquivo_csv_saida = "./output/processed.csv"
    for nome_arquivo in os.listdir(folder):
        file_path = os.path.join(folder, nome_arquivo)

        try:
            content = read_pdf(file_path)
            
            if os.path.exists(arquivo_csv_saida):
                escrever_cabecalho =  os.stat(arquivo_csv_saida).st_size == 0
            else:
                escrever_cabecalho = True
  
            content.to_csv(
                    arquivo_csv_saida, 
                    mode='a', 
                    header=escrever_cabecalho, 
                    index=False,
                    sep=';',     
                    decimal=',',
                    encoding='utf-8'
            )

                
                # Após o primeiro arquivo ser escrito, o cabeçalho não deve ser mais escrito
            #escrever_cabecalho = False

            # content.to_csv(
            #     "./output/first.csv", 
            #     index=False, 
            #     sep=';',     
            #     decimal=','
            # )
            
            # print("=== PDF Content ===")
            # print(content)
        except Exception as err:
            print(f"Failed to read PDF: {err}")

if __name__ == "__main__":
    main()