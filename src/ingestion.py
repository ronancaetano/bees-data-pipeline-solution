import requests
import json
import os
import time

API_URL = "https://api.openbrewerydb.org/v1/breweries"
BRONZE_PATH = "/app/datalake/bronze"

def run_ingestion():
    """Busca dados da API e salva na camada Bronze."""
    print("Iniciando ingestão de dados...")
    all_data = []
    page = 1
    while True:
        try:
            response = requests.get(API_URL, params={"page": page, "per_page": 50})
            response.raise_for_status()
            data = response.json()
            if not data:
                break
            all_data.extend(data)
            print(f"Página {page} carregada.")
            page += 1
            time.sleep(0.5) 
        except requests.exceptions.RequestException as e:
            print(f"Erro ao buscar dados da API: {e}")
            raise

    if not all_data:
        print("Nenhum dado encontrado na API.")
        return

    os.makedirs(BRONZE_PATH, exist_ok=True)

    file_path = os.path.join(BRONZE_PATH, "raw_breweries.json")
    with open(file_path, 'w') as f:
        json.dump(all_data, f)
    
    print(f"Ingestão concluída. Dados salvos em {file_path}")
