import pandas as pd
import uuid
import os
from typing import Any, Dict, List


class BaseNode:
    def __init__(self, node_id: str, config: Dict[str, Any]):
        self.node_id = node_id
        self.config = config
        self.input_data = None
        self.output_data = None

    def process(self, input_data: Any = None) -> Any:
        raise NotImplementedError


class CSVReaderNode(BaseNode):
    def __init__(self, node_id: str, config: Dict[str, Any]):
        super().__init__(node_id, config)

    def process(self, input_data: Any = None) -> pd.DataFrame:
        file_path = self.config.get("file_path")
        if not file_path or not os.path.exists(file_path):
            raise ValueError(f"文件不存在: {file_path}")

        encoding = self.config.get("encoding", "utf-8")
        df = pd.read_csv(file_path, encoding=encoding)
        self.output_data = df
        return df


class RenameColumnNode(BaseNode):
    def __init__(self, node_id: str, config: Dict[str, Any]):
        super().__init__(node_id, config)

    def process(self, input_data: pd.DataFrame) -> pd.DataFrame:
        if not isinstance(input_data, pd.DataFrame):
            raise ValueError("输入必须是DataFrame")

        renames = self.config.get("renames", {})
        df = input_data.rename(columns=renames)
        self.output_data = df
        return df


class DropColumnNode(BaseNode):
    def __init__(self, node_id: str, config: Dict[str, Any]):
        super().__init__(node_id, config)

    def process(self, input_data: pd.DataFrame) -> pd.DataFrame:
        if not isinstance(input_data, pd.DataFrame):
            raise ValueError("输入必须是DataFrame")

        columns = self.config.get("columns", [])
        df = input_data.drop(columns=columns)
        self.output_data = df
        return df


class DropDuplicatesNode(BaseNode):
    def __init__(self, node_id: str, config: Dict[str, Any]):
        super().__init__(node_id, config)

    def process(self, input_data: pd.DataFrame) -> pd.DataFrame:
        if not isinstance(input_data, pd.DataFrame):
            raise ValueError("输入必须是DataFrame")

        columns = self.config.get("columns", None)
        if columns:
            df = input_data.drop_duplicates(subset=columns)
        else:
            df = input_data.drop_duplicates()
        self.output_data = df
        return df


class FilterNode(BaseNode):
    def __init__(self, node_id: str, config: Dict[str, Any]):
        super().__init__(node_id, config)

    def process(self, input_data: pd.DataFrame) -> pd.DataFrame:
        if not isinstance(input_data, pd.DataFrame):
            raise ValueError("输入必须是DataFrame")

        conditions = self.config.get("conditions", [])
        if not conditions:
            return input_data

        mask = pd.Series([True] * len(input_data))
        for condition in conditions:
            column = condition.get("column")
            operator = condition.get("operator", "==")
            value = condition.get("value")

            if column not in input_data.columns:
                continue

            if operator == "==":
                mask &= input_data[column] == value
            elif operator == "!=":
                mask &= input_data[column] != value
            elif operator == ">":
                mask &= input_data[column] > value
            elif operator == "<":
                mask &= input_data[column] < value
            elif operator == ">=":
                mask &= input_data[column] >= value
            elif operator == "<=":
                mask &= input_data[column] <= value
            elif operator == "contains":
                mask &= input_data[column].astype(str).str.contains(str(value))
            elif operator == "startswith":
                mask &= input_data[column].astype(str).str.startswith(str(value))
            elif operator == "endswith":
                mask &= input_data[column].astype(str).str.endswith(str(value))

        df = input_data[mask]
        self.output_data = df
        return df


class ChangeDtypeNode(BaseNode):
    def __init__(self, node_id: str, config: Dict[str, Any]):
        super().__init__(node_id, config)

    def process(self, input_data: pd.DataFrame) -> pd.DataFrame:
        if not isinstance(input_data, pd.DataFrame):
            raise ValueError("输入必须是DataFrame")

        dtype_mappings = self.config.get("dtype_mappings", {})
        df = input_data.copy()

        for column, dtype in dtype_mappings.items():
            if column not in df.columns:
                continue

            try:
                if dtype == "int":
                    df[column] = pd.to_numeric(df[column], errors="coerce").astype(
                        "Int64"
                    )
                elif dtype == "float":
                    df[column] = pd.to_numeric(df[column], errors="coerce")
                elif dtype == "str":
                    df[column] = df[column].astype(str)
                elif dtype == "bool":
                    df[column] = df[column].astype(bool)
                elif dtype == "datetime":
                    df[column] = pd.to_datetime(df[column], errors="coerce")
            except Exception as e:
                raise ValueError(f"列 {column} 类型转换失败: {str(e)}")

        self.output_data = df
        return df


class SelectColumnsNode(BaseNode):
    def __init__(self, node_id: str, config: Dict[str, Any]):
        super().__init__(node_id, config)

    def process(self, input_data: pd.DataFrame) -> pd.DataFrame:
        if not isinstance(input_data, pd.DataFrame):
            raise ValueError("输入必须是DataFrame")

        columns = self.config.get("columns", [])
        if not columns:
            return input_data

        df = input_data[columns]
        self.output_data = df
        return df


class SortNode(BaseNode):
    def __init__(self, node_id: str, config: Dict[str, Any]):
        super().__init__(node_id, config)

    def process(self, input_data: pd.DataFrame) -> pd.DataFrame:
        if not isinstance(input_data, pd.DataFrame):
            raise ValueError("输入必须是DataFrame")

        sort_columns = self.config.get("sort_columns", [])
        ascending = self.config.get("ascending", True)

        if not sort_columns:
            return input_data

        df = input_data.sort_values(by=sort_columns, ascending=ascending)
        self.output_data = df
        return df


class LimitNode(BaseNode):
    def __init__(self, node_id: str, config: Dict[str, Any]):
        super().__init__(node_id, config)

    def process(self, input_data: pd.DataFrame) -> pd.DataFrame:
        if not isinstance(input_data, pd.DataFrame):
            raise ValueError("输入必须是DataFrame")

        limit = self.config.get("limit", 0)
        if limit > 0:
            df = input_data.head(limit)
        else:
            df = input_data
        self.output_data = df
        return df


class CSVWriterNode(BaseNode):
    def __init__(self, node_id: str, config: Dict[str, Any]):
        super().__init__(node_id, config)
        self.output_file_path = None

    def process(self, input_data: pd.DataFrame) -> pd.DataFrame:
        if not isinstance(input_data, pd.DataFrame):
            raise ValueError("输入必须是DataFrame")

        filename = self.config.get("filename", "output.csv")
        if not filename.endswith(".csv"):
            filename += ".csv"

        import tempfile

        temp_dir = tempfile.gettempdir()
        output_path = os.path.join(temp_dir, filename)

        counter = 1
        base_name = filename[:-4] if filename.endswith(".csv") else filename
        while os.path.exists(output_path):
            output_path = os.path.join(temp_dir, f"{base_name}_{counter}.csv")
            counter += 1

        input_data.to_csv(output_path, index=False, encoding="utf-8-sig")
        self.output_file_path = output_path
        self.output_data = input_data
        return input_data


NODE_TYPES = {
    "csv_reader": CSVReaderNode,
    "rename_column": RenameColumnNode,
    "drop_column": DropColumnNode,
    "drop_duplicates": DropDuplicatesNode,
    "filter": FilterNode,
    "change_dtype": ChangeDtypeNode,
    "select_columns": SelectColumnsNode,
    "sort": SortNode,
    "limit": LimitNode,
    "csv_writer": CSVWriterNode,
}


def create_node(node_type: str, node_id: str, config: Dict[str, Any]) -> BaseNode:
    if node_type not in NODE_TYPES:
        raise ValueError(f"未知的节点类型: {node_type}")
    return NODE_TYPES[node_type](node_id, config)
