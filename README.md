# Event-driven-graph-analytics

This project implements an event-driven graph analytics pipeline for New York City taxi trip data using Neo4j, Apache Kafka, Kafka Connect, Kubernetes, Docker, and Python.

The pipeline models taxi trips as graph data in Neo4j. Pickup and dropoff locations are represented as graph nodes, and taxi trips are represented as relationships between those locations. Kafka and Kafka Connect are used to stream trip records into Neo4j, while Python scripts are used for data loading, data production, and graph algorithm interaction.

## Project Overview

The goal of this project is to build a scalable graph-based data processing system for NYC taxi trip data.

The project includes two main parts:

1. A Neo4j graph analytics environment for loading and analyzing taxi trip data.
2. A Kafka-based streaming pipeline that sends taxi trip records into Neo4j using a Kafka Neo4j sink connector.

The graph model represents each taxi zone/location as a `Location` node. Trips between pickup and dropoff locations are represented as directed `TRIP` relationships.

## Technologies Used

* Docker
* Ubuntu 22.04
* Python 3
* Neo4j
* Neo4j Graph Data Science
* Apache Kafka
* Apache Zookeeper
* Kafka Connect
* Neo4j Kafka Connector
* Kubernetes
* Minikube
* Helm
* pandas
* pyarrow
* Neo4j Python Driver

## Repository Contents

* `Dockerfile` — main Docker configuration for setting up the Neo4j graph processing environment
* `Dockerfile.linux` — Docker configuration for Linux-based setup
* `Dockerfile.mac` — Docker configuration for Mac-based setup
* `data_loader.py` — loads NYC taxi trip data into Neo4j
* `data_producer.py` — publishes taxi trip records to Kafka
* `interface.py` — provides an interface for running graph-related operations or algorithms against Neo4j
* `init.sh` — starts Kafka Connect, configures internal Kafka Connect topics, and creates the Neo4j sink connector
* `kafka-neo4j-connector.yaml` — Kubernetes deployment configuration for Kafka Connect with the Neo4j connector
* `kafka-setup.yaml` — Kubernetes configuration for Kafka
* `zookeeper-setup.yaml` — Kubernetes configuration for Zookeeper
* `neo4j-service.yaml` — Kubernetes service configuration for exposing Neo4j
* `neo4j-values.yaml` — Helm values configuration for Neo4j
* `sink.neo4j.json` — Kafka Connect sink connector configuration for writing Kafka messages into Neo4j
* `mkesark1-Project-Phase2.pdf` — project report for Phase 2

## Dataset

This project uses the NYC Yellow Taxi trip data from March 2022.

The dataset is downloaded in Parquet format and used by the Python scripts to load or stream taxi trip records.

The dataset file should not be committed to GitHub because it is large and can be downloaded automatically during setup.

## Graph Data Model

Taxi pickup and dropoff locations are modeled as nodes:

`(:Location {name: PULocationID})`

`(:Location {name: DOLocationID})`

Trips are modeled as directed relationships:

`(:Location)-[:TRIP]->(:Location)`

Each `TRIP` relationship can store properties such as:

* `distance`
* `fare`

Example graph pattern:

`MERGE (p:Location {name: toInteger(event.PULocationID)}) MERGE (d:Location {name: toInteger(event.DOLocationID)}) MERGE (p)-[:TRIP {distance: toFloat(event.trip_distance), fare: toFloat(event.fare_amount)}]->(d)`

## Security Note

Do not commit real passwords, API keys, tokens, or private credentials to GitHub.

Before uploading this project publicly, replace any real Neo4j password in configuration files with a placeholder such as:

`CHANGE_ME`

Files that may contain credentials include:

* `neo4j-values.yaml`
* `sink.neo4j.json`
* `Dockerfile`

For public repositories, it is better to use example files such as:

* `neo4j-values.example.yaml`
* `sink.neo4j.example.json`

Then users can copy those files locally and add their own password.

## Build Docker Image

To build using the main Dockerfile:

`docker build -t event-driven-graph-analytics .`

To build using the Linux Dockerfile:

`docker build -f Dockerfile.linux -t event-driven-graph-analytics-linux .`

To build using the Mac Dockerfile:

`docker build -f Dockerfile.mac -t event-driven-graph-analytics-mac .`

## Run Neo4j Locally with Docker

Run the container with a local Neo4j password:

`docker run -e NEO4J_AUTH=neo4j/yourStrongPassword -p 127.0.0.1:7474:7474 -p 127.0.0.1:7687:7687 event-driven-graph-analytics`

The `127.0.0.1` binding keeps Neo4j accessible only from your local machine.

Open Neo4j Browser at:

`http://localhost:7474`

Login with:

Username: `neo4j`

Password: `yourStrongPassword`

## Kubernetes Setup

Start Minikube:

`minikube start`

Deploy Zookeeper:

`kubectl apply -f zookeeper-setup.yaml`

Deploy Kafka:

`kubectl apply -f kafka-setup.yaml`

Check that pods are running:

`kubectl get pods`

## Deploy Neo4j

Install Neo4j using Helm:

`helm repo add neo4j https://helm.neo4j.com/neo4j`

`helm repo update`

`helm install my-neo4j-release neo4j/neo4j -f neo4j-values.yaml`

Apply the Neo4j service configuration:

`kubectl apply -f neo4j-service.yaml`

Forward Neo4j ports:

`kubectl port-forward service/neo4j-service 7474:7474 7687:7687`

Neo4j Browser will be available at:

`http://localhost:7474`

## Deploy Kafka Connect and Neo4j Connector

Deploy the Kafka Neo4j connector:

`kubectl apply -f kafka-neo4j-connector.yaml`

Check that the pod is running:

`kubectl get pods`

Forward the Kafka Connect REST API port:

`kubectl port-forward deployment/kafka-neo4j-connector 8083:8083`

Check available connector plugins:

`curl http://localhost:8083/connector-plugins`

Create the Neo4j sink connector:

`curl -X POST http://localhost:8083/connectors/ -H "Content-Type:application/json" -H "Accept:application/json" -d @sink.neo4j.json`

## Run Kafka Connect Initialization Script

The `init.sh` script starts Kafka Connect, waits for the Kafka Connect REST API to become available, configures internal Kafka Connect topics, and creates the Neo4j sink connector.

Make sure `sink.neo4j.json` is configured correctly before running the script.

## Produce Taxi Data to Kafka

Run the data producer script:

`python3 data_producer.py`

The producer sends taxi trip records to the Kafka topic:

`nyc_taxicab_data`

Expected message fields include:

* `trip_distance`
* `PULocationID`
* `DOLocationID`
* `fare_amount`

## Load Data Directly into Neo4j

If using the direct Neo4j loading approach, run:

`python3 data_loader.py`

This loads taxi trip data into Neo4j without using the Kafka streaming pipeline.

## Run Graph Interface

If using the graph interface script, run:

`python3 interface.py`

This script can be used to interact with Neo4j and run graph-related operations such as traversal or ranking logic, depending on the implementation.

## Verify Data in Neo4j

Open Neo4j Browser and run:

`MATCH (n) RETURN count(n);`

View sample nodes:

`MATCH (n) RETURN n LIMIT 25;`

View sample trip relationships:

`MATCH (p:Location)-[r:TRIP]->(d:Location) RETURN p, r, d LIMIT 25;`

## Ports

This project uses the following ports:

* `7474` — Neo4j Browser HTTP interface
* `7687` — Neo4j Bolt protocol
* `9092` — Kafka local access
* `29092` — Kafka internal cluster access
* `8083` — Kafka Connect REST API



## Notes

* Make sure Docker, Minikube, kubectl, and Helm are installed before running the full pipeline.
* Do not commit downloaded datasets.
* Do not commit real passwords or private credentials.
* Use placeholder values in public configuration files.
* The first setup may take several minutes because Docker images, Neo4j, Kafka, and the dataset may need to be downloaded.
* The included PDF report explains the project design, implementation, and results.
