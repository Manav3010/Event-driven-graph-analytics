from neo4j import GraphDatabase
import logging

logging.getLogger("neo4j").setLevel(logging.ERROR)

class Interface:
    def __init__(self, uri, user, password):
        self.conn = GraphDatabase.driver(uri, auth=(user, password), encrypted=False)
        self.conn.verify_connectivity()

    def close(self):
        self.conn.close()

    def bfs(self, start_loc, end_loc):
        with self.conn.session() as neo:
            check_query = "CALL gds.graph.exists('bfs_graph') YIELD exists RETURN exists"
            if neo.run(check_query).single()["exists"]:
                neo.run("CALL gds.graph.drop('bfs_graph')")

            create_graph = """
            MATCH (a:Location)-[t:TRIP]->(b:Location)
            RETURN gds.graph.project(
              'bfs_graph',
              a,
              b
            );
            """
            neo.run(create_graph)

            bfs_exec = """
            MATCH (s:Location{name:$start}), (e:Location{name:$end})
            WITH s, [e] AS targets
            CALL gds.bfs.stream('bfs_graph', {
                sourceNode: s,
                targetNodes: targets
            })
            YIELD path
            RETURN [n IN nodes(path)] AS route
            """
            res = neo.run(bfs_exec, parameters={"start": start_loc, "end": end_loc})
            return [{"path": r["route"]} for r in res]

    def pagerank(self, max_iter, weight_key):
        with self.conn.session() as neo:
            check_query = "CALL gds.graph.exists('pagerank_graph') YIELD exists RETURN exists"
            if neo.run(check_query).single()["exists"]:
                neo.run("CALL gds.graph.drop('pagerank_graph')")

            create_graph = """
            MATCH (a:Location)-[r:TRIP]->(b:Location)
            RETURN gds.graph.project(
              'pagerank_graph',
              a,
              b,
              { relationshipProperties: r { .distance } }
            );
            """
            neo.run(create_graph)

            rank_query = """
            CALL gds.pageRank.stream('pagerank_graph', {
                maxIterations: $it,
                relationshipWeightProperty: $prop
            })
            YIELD nodeId, score
            RETURN gds.util.asNode(nodeId) AS node, score
            ORDER BY score DESC
            """
            result = neo.run(rank_query, parameters={"it": max_iter, "prop": weight_key})
            rows = [r for r in result]

            if not rows:
                return None

            top_node = {"name": rows[0]["node"]["name"], "score": rows[0]["score"]}
            low_node = {"name": rows[-1]["node"]["name"], "score": rows[-1]["score"]}
            return [top_node, low_node]
