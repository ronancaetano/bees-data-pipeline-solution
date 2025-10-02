import pandas as pd
import os
import shutil

BRONZE_PATH = "/app/datalake/bronze/raw_breweries.json"
SILVER_PATH = "/app/datalake/silver"
GOLD_PATH = "/app/datalake/gold"

def run_processing():
    """Lê dados da Bronze, transforma para Silver e agrega para Gold usando Pandas."""
    print("Iniciando processamento com Pandas...")

    df_bronze = pd.read_json(BRONZE_PATH)


    df_silver = df_bronze[['id', 'name', 'brewery_type', 'street', 'city', 'state', 'country', 'longitude', 'latitude']].copy()
    
    df_silver['longitude'] = pd.to_numeric(df_silver['longitude'])
    df_silver['latitude'] = pd.to_numeric(df_silver['latitude'])
    
 
    df_silver.dropna(subset=['id', 'state'], inplace=True)
    
    print("Iniciando escrita particionada para a camada Silver...")
    if os.path.exists(SILVER_PATH):
        shutil.rmtree(SILVER_PATH) 
    
    for state_value in df_silver['state'].unique():
        partition_path = os.path.join(SILVER_PATH, f"state={state_value}")
        os.makedirs(partition_path, exist_ok=True)
        
        df_state = df_silver[df_silver['state'] == state_value]
        
        df_state.to_parquet(os.path.join(partition_path, 'data.parquet'), engine='pyarrow')
        
    print("Camada Silver criada com sucesso.")

    
    df_gold = df_silver.groupby(['state', 'brewery_type']).size().reset_index(name='count')
    
    print("Iniciando escrita da camada Gold...")
    if os.path.exists(GOLD_PATH):
        shutil.rmtree(GOLD_PATH)
    os.makedirs(GOLD_PATH, exist_ok=True)
    
    df_gold.to_parquet(os.path.join(GOLD_PATH, 'breweries_agg.parquet'), engine='pyarrow')
    print("Camada Gold criada com sucesso.")
    
    print("Processamento Pandas concluído.")
