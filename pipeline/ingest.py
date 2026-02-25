import pandas as pd
from sqlalchemy import create_engine
from tqdm.auto import tqdm

# --- CONFIGURATION (Edit these to change the dataset) ---
year  = 2021
month = 1

USER  = 'root'
PASS  = 'root'
HOST  = 'localhost'
PORT  = '5432'
DB    = 'ny_taxi'
TABLE = 'yellow_taxi_data'

# Using f-string to build the URL dynamically
# {month:02d} ensures that month 1 becomes "01" (very important for URLs!)
URL = f"https://github.com/DataTalksClub/nyc-tlc-data/releases/download/yellow/yellow_tripdata_{year}-{month:02d}.csv.gz"

def main():
    engine = create_engine(f'postgresql://{USER}:{PASS}@{HOST}:{PORT}/{DB}')

    dtype = {
        "VendorID": "Int64", "passenger_count": "Int64", "trip_distance": "float64",
        "RatecodeID": "Int64", "store_and_fwd_flag": "string", "PULocationID": "Int64",
        "DOLocationID": "Int64", "payment_type": "Int64", "fare_amount": "float64",
        "extra": "float64", "mta_tax": "float64", "tip_amount": "float64",
        "tolls_amount": "float64", "improvement_surcharge": "float64",
        "total_amount": "float64", "congestion_surcharge": "float64"
    }
    parse_dates = ["tpep_pickup_datetime", "tpep_dropoff_datetime"]

    print(f"Connecting to {URL}...")
    
    df_iter = pd.read_csv(
        URL, 
        dtype=dtype, 
        parse_dates=parse_dates, 
        iterator=True, 
        chunksize=100000
    )

    # Prepare table structure
    df = next(df_iter)
    df.head(n=0).to_sql(name=TABLE, con=engine, if_exists='replace')
    
    # Ingest data
    print(f"Starting ingestion into {TABLE}...")
    df.to_sql(name=TABLE, con=engine, if_exists='append')
    
    for df_chunk in tqdm(df_iter):
        df_chunk.to_sql(name=TABLE, con=engine, if_exists='append')

    print(f"Success! {year}-{month:02d} data is now in Postgres.")

if __name__ == '__main__':
    main()