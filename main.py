from src.ingestion import run_ingestion
from src.processing import run_processing
import time
import shutil
import os
import traceback

BRONZE_PATH = "/app/datalake/bronze"
SILVER_PATH = "/app/datalake/silver"
GOLD_PATH = "/app/datalake/gold"

def main():

    if os.path.exists(BRONZE_PATH):
        shutil.rmtree(BRONZE_PATH)
    if os.path.exists(SILVER_PATH):
        shutil.rmtree(SILVER_PATH)
    if os.path.exists(GOLD_PATH):
        shutil.rmtree(GOLD_PATH)
    print("Ambiente limpo e pronto.")

    max_retries = 3
    retry_delay_seconds = 5

    for attempt in range(max_retries):
        try:
            run_ingestion()
            run_processing()
            print("===== PIPELINE DE DADOS BEES CONCLUÍDO COM SUCESSO! =====")
            return
        
        except Exception as e:
            print(f"!!!!! TENTATIVA {attempt + 1} DE {max_retries} FALHOU !!!!!")
            traceback.print_exc()
            
            if attempt + 1 < max_retries:
                print(f"Aguardando {retry_delay_seconds} segundos para a próxima tentativa...")
                time.sleep(retry_delay_seconds)
            else:
                print("!!!!! NÚMERO MÁXIMO DE TENTATIVAS ATINGIDO. O PIPELINE FALHOU. !!!!!")
                raise e

if __name__ == "__main__":
    main()
