import pyarrow.parquet as pq
import pandas as pd
from neo4j import GraphDatabase
import time

class DataLoader:
    def __init__(self, uri, user, password):
        self.driver = GraphDatabase.driver(uri, auth=(user, password), encrypted=False)
        self.driver.verify_connectivity()

    def close(self):
        self.driver.close()

    def load_transform_file(self, file_path):
        trips = pq.read_table(file_path)
        trips = trips.to_pandas()
        trips = trips[['tpep_pickup_datetime', 'tpep_dropoff_datetime', 'PULocationID', 'DOLocationID', 'trip_distance', 'fare_amount']]
        bronx = [3, 18, 20, 31, 32, 46, 47, 51, 58, 59, 60, 69, 78, 81, 94, 119, 126, 136, 147, 159, 167, 168, 169, 174, 182, 183, 184, 185, 199, 200, 208, 212, 213, 220, 235, 240, 241, 242, 247, 248, 250, 254, 259]
        trips = trips[trips.iloc[:, 2].isin(bronx) & trips.iloc[:, 3].isin(bronx)]
        trips = trips[trips['trip_distance'] > 0.1]
        trips = trips[trips['fare_amount'] > 2.5]
        trips['tpep_pickup_datetime'] = pd.to_datetime(trips['tpep_pickup_datetime'], format='%Y-%m-%d %H:%M:%S')
        trips['tpep_dropoff_datetime'] = pd.to_datetime(trips['tpep_dropoff_datetime'], format='%Y-%m-%d %H:%M:%S')
        save_loc = "/var/lib/neo4j/import/" + file_path.split(".")[0] + ".csv"
        trips.to_csv(save_loc, index=False)

        with self.driver.session() as ses:
            ses.run("CREATE CONSTRAINT IF NOT EXISTS FOR (l:Location) REQUIRE l.name IS UNIQUE")
            ids = set(trips['PULocationID']).union(trips['DOLocationID'])
            for i in ids:
                ses.run("MERGE (:Location {name:$nm})", nm=int(i))
            ses.run("""
                LOAD CSV WITH HEADERS FROM 'file:///yellow_tripdata_2022-03.csv' AS row
                MATCH (a:Location {name: toInteger(row.PULocationID)}),
                      (b:Location {name: toInteger(row.DOLocationID)})
                MERGE (a)-[:TRIP {
                    distance: toFloat(row.trip_distance),
                    fare: toFloat(row.fare_amount),
                    pickup_dt: datetime(replace(row.tpep_pickup_datetime, ' ', 'T')),
                    dropoff_dt: datetime(replace(row.tpep_dropoff_datetime, ' ', 'T'))
                }]->(b)
            """)

def main():
    total_attempts = 10
    attempt = 0
    while attempt < total_attempts:
        try:
            data_loader = DataLoader("neo4j://localhost:7687", "neo4j", "graphprocessing")
            data_loader.load_transform_file("yellow_tripdata_2022-03.parquet")
            data_loader.close()
            attempt = total_attempts
        except Exception as e:
            print(f"(Attempt {attempt+1}/{total_attempts}) Error:", e)
            attempt += 1
            time.sleep(10)

if __name__ == "__main__":
    main()
