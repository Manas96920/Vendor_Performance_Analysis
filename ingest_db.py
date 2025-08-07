# Import required libraries
import pandas as pd
import os
from sqlalchemy import create_engine
import logging
import time

# Create logs for the complete process
logging.basicConfig(
    filename="logs/ingestion_db.log",
    level=logging.DEBUG,
    format="%(asctime)s - %(levelname)s - %(message)s",
    filemode="a"
)

# Create database engine
engine = create_engine('sqlite:///vendor_inventory.db')

# Define a function for data ingestion. 
# Passed values: dataframe with data for ingestion, table names to create tables and engine to create database
def ingest_db(df, table_name, engine):
    '''This function will ingest the dataframe into database table'''
    df.to_sql(table_name, con = engine, if_exists = 'replace', index = False)

# Create dataframe with csv files for data ingestion. Add the function for data ingestion to ingest data
def load_raw_data():
    '''This function will load the CSVs as dataframe and ingest into database'''
    start = time.time() # Ingestion starting time
    for files in os.listdir('data'):
        if '.csv' in files:
            df = pd.read_csv('data/'+files)
            logging.info(f'Ingesting {files} in DB.') # Check dataframe and csv files shape
            ingest_db(df, files[:-4], engine) # Ingest data to database
    end = time.time() # Ingestion ending time
    total_time = (end-start)/60 # Time taken for data ingestion
    logging.info('--------------------Ingestion Complete.--------------------')
    logging.info(f'\nTotal time taken: {total_time} minutes.')

# Call the load_raw_data function in main
if __name__ == '__main__':
    load_raw_data()