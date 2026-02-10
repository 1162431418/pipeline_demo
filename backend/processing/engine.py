from typing import Dict, List, Any
from .nodes import create_node, BaseNode, CSVWriterNode


class DataFlowEngine:
    def __init__(self, dataflow: Dict[str, Any]):
        self.dataflow = dataflow
        self.nodes: Dict[str, BaseNode] = {}
        self.execution_order: List[str] = []
        self.results: Dict[str, Any] = {}

    def _build_execution_order(self):
        nodes = self.dataflow.get("nodes", [])
        connections = self.dataflow.get("connections", [])

        node_ids = {node["id"] for node in nodes}
        node_map = {node["id"]: node for node in nodes}

        adjacency = {nid: [] for nid in node_ids}
        in_degree = {nid: 0 for nid in node_ids}

        for conn in connections:
            source = (
                conn.get("source", {}).get("nodeId")
                if isinstance(conn.get("source"), dict)
                else conn.get("source")
            )
            target = (
                conn.get("target", {}).get("nodeId")
                if isinstance(conn.get("target"), dict)
                else conn.get("target")
            )
            if source in node_ids and target in node_ids:
                adjacency[source].append(target)
                in_degree[target] += 1

        from collections import deque

        queue = deque([nid for nid in node_ids if in_degree[nid] == 0])

        while queue:
            current = queue.popleft()
            self.execution_order.append(current)
            for neighbor in adjacency[current]:
                in_degree[neighbor] -= 1
                if in_degree[neighbor] == 0:
                    queue.append(neighbor)

        if len(self.execution_order) != len(node_ids):
            raise ValueError("存在循环依赖或孤立的节点")

    def _initialize_nodes(self):
        nodes = self.dataflow.get("nodes", [])
        for node in nodes:
            node_id = node["id"]
            node_type = node.get("type")
            config = node.get("config", {})
            self.nodes[node_id] = create_node(node_type, node_id, config)

    def execute(self) -> Dict[str, Any]:
        self._initialize_nodes()
        self._build_execution_order()

        for node_id in self.execution_order:
            node = self.nodes[node_id]
            config = node.config

            input_data = None
            if config.get("has_input", True):
                predecessors = []
                connections = self.dataflow.get("connections", [])
                for conn in connections:
                    if conn.get("target") == node_id:
                        predecessors.append(conn.get("source"))

                if len(predecessors) == 1:
                    input_data = self.results.get(predecessors[0])
                elif len(predecessors) > 1:
                    input_data = [self.results.get(p) for p in predecessors]

            try:
                result = node.process(input_data)
                self.results[node_id] = result
            except Exception as e:
                raise RuntimeError(f"节点 {node_id} 执行失败: {str(e)}")

        return {
            "success": True,
            "results": {
                node_id: (
                    result.to_dict(orient="records")
                    if hasattr(result, "to_dict")
                    else result
                )
                for node_id, result in self.results.items()
            },
        }

    def execute_to_file(self, output_path: str, output_format: str = "csv") -> str:
        execution_result = self.execute()

        if not execution_result["success"]:
            raise RuntimeError("执行失败")

        last_node_id = self.execution_order[-1] if self.execution_order else None
        if not last_node_id:
            raise RuntimeError("没有可输出的节点")

        last_node = self.nodes.get(last_node_id)
        if isinstance(last_node, CSVWriterNode) and last_node.output_file_path:
            return last_node.output_file_path

        result_data = self.results.get(last_node_id)

        if hasattr(result_data, "to_csv"):
            if output_format == "csv":
                result_data.to_csv(output_path, index=False)
            elif output_format == "json":
                result_data.to_json(
                    output_path, orient="records", force_ascii=False, indent=2
                )
            elif output_format == "excel":
                result_data.to_excel(output_path, index=False)
        else:
            import json

            with open(output_path, "w", encoding="utf-8") as f:
                json.dump(result_data, f, ensure_ascii=False, indent=2)

        return output_path


def run_dataflow(dataflow: Dict[str, Any]) -> Dict[str, Any]:
    engine = DataFlowEngine(dataflow)
    return engine.execute()
