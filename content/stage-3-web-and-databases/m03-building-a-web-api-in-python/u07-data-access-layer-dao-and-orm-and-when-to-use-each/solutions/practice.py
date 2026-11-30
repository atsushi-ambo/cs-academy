def find_node(db, name):
    sql = "SELECT id, name, zone FROM nodes WHERE name = ?"
    return db.execute(sql, (name,)).fetchone()


def map_nodes(rows, make_node):
    nodes = []
    for node_id, name, zone in rows:
        nodes.append(make_node(node_id, name, zone))
    return nodes


def list_nodes(db, zone, make_node):
    sql = "SELECT id, name, zone FROM nodes WHERE zone = ? ORDER BY id"
    nodes = []
    for node_id, name, row_zone in db.execute(sql, (zone,)):
        nodes.append(make_node(node_id, name, row_zone))
    return nodes
