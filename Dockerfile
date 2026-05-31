FROM ubuntu:22.04

ARG TARGETPLATFORM=linux/amd64,linux/arm64
ARG DEBIAN_FRONTEND=noninteractive
ARG NEO4J_PASSWORD
ENV NEO4J_PASSWORD=${NEO4J_PASSWORD}

RUN apt-get update && \
    apt-get install -y wget gnupg software-properties-common && \
    wget -O - https://debian.neo4j.com/neotechnology.gpg.key | apt-key add - && \
    echo 'deb https://debian.neo4j.com stable latest' > /etc/apt/sources.list.d/neo4j.list && \
    add-apt-repository universe && \
    apt-get update && \
    apt-get install -y nano unzip neo4j=1:2025.08.0 python3-pip && \
    apt-get autoremove -y && \
    apt-get clean && \
    rm -rf /var/lib/apt/lists/* /tmp/* /var/tmp/*

WORKDIR /cse511/

RUN apt-get update && apt-get install -y openjdk-21-jdk
ENV JAVA_HOME=/usr/lib/jvm/java-21-openjdk-amd64

RUN pip install --upgrade pip && pip install neo4j pandas pyarrow

RUN wget https://d37ci6vzurychx.cloudfront.net/trip-data/yellow_tripdata_2022-03.parquet -O /cse511/yellow_tripdata_2022-03.parquet

COPY data_loader.py /cse511/data_loader.py

RUN wget https://github.com/neo4j/graph-data-science/releases/download/2.21.0/neo4j-graph-data-science-2.21.0.jar -O /var/lib/neo4j/plugins/neo4j-graph-data-science-2.21.0.jar

RUN echo 'dbms.security.procedures.unrestricted=gds.*' >> /etc/neo4j/neo4j.conf && \
    echo 'dbms.security.procedures.allowlist=gds.*' >> /etc/neo4j/neo4j.conf && \
    echo 'dbms.default_listen_address=0.0.0.0' >> /etc/neo4j/neo4j.conf

RUN chown -R neo4j:neo4j /var/lib/neo4j /var/log/neo4j /etc/neo4j && \
    chmod -R 755 /var/lib/neo4j /var/log/neo4j /etc/neo4j && \
    test -n "$NEO4J_PASSWORD" && \
    neo4j-admin dbms set-initial-password "$NEO4J_PASSWORD"

RUN chmod +x /cse511/data_loader.py && \
    neo4j start && \
    python3 data_loader.py && \
    neo4j stop

EXPOSE 7474 7687

CMD ["/bin/bash", "-c", "neo4j start && tail -f /dev/null"]