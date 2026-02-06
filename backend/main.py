from fastapi import FastAPI, HTTPException, UploadFile, File, Form, Query
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from pydantic import BaseModel
from typing import List, Optional, Dict, Any
import pandas as pd
import json
import uuid
import os
import shutil
from datetime import datetime

app = FastAPI(title="数据流编排工具")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TEMP_DIR = os.path.join(BASE_DIR, "temp")
os.makedirs(TEMP_DIR, exist_ok=True)

UPLOAD_DIR = os.path.abspath(os.path.join(TEMP_DIR, "uploads"))
os.makedirs(UPLOAD_DIR, exist_ok=True)

OUTPUT_DIR = os.path.abspath(os.path.join(TEMP_DIR, "outputs"))
os.makedirs(OUTPUT_DIR, exist_ok=True)

dataflows: Dict[str, dict] = {}


class NodeConfig(BaseModel):
    id: str
    type: str
    config: Dict[str, Any] = {}


class ConnectionConfig(BaseModel):
    source: str
    target: str


class DataFlow(BaseModel):
    id: Optional[str] = None
    name: str = "未命名数据流"
    nodes: List[NodeConfig]
    connections: List[ConnectionConfig] = []


class ExecuteRequest(BaseModel):
    dataflow_id: Optional[str] = None
    dataflow: Optional[Dict[str, Any]] = None


@app.get("/")
async def root():
    return {"message": "数据流编排工具 API", "version": "1.0.0"}


@app.post("/api/upload")
async def upload_file(file: UploadFile = File(...)):
    original_filename = file.filename or "unknown"
    safe_filename = original_filename.replace(" ", "_")
    file_path = os.path.join(UPLOAD_DIR, safe_filename)

    counter = 1
    while os.path.exists(file_path):
        name, ext = os.path.splitext(safe_filename)
        safe_filename = f"{name}_{counter}{ext}"
        file_path = os.path.join(UPLOAD_DIR, safe_filename)
        counter += 1

    content = await file.read()
    with open(file_path, "wb") as f:
        f.write(content)

    return {
        "file_id": str(uuid.uuid4()),
        "filename": original_filename,
        "file_path": file_path,
        "size": len(content),
    }


@app.post("/api/dataflows")
async def save_dataflow(dataflow: DataFlow):
    if not dataflow.id:
        dataflow.id = str(uuid.uuid4())

    dataflow_dict = {
        "id": dataflow.id,
        "name": dataflow.name,
        "nodes": [n.dict() for n in dataflow.nodes],
        "connections": [c.dict() for c in dataflow.connections],
    }

    dataflows[dataflow.id] = dataflow_dict

    storage_path = os.path.join(TEMP_DIR, f"dataflow_{dataflow.id}.json")
    with open(storage_path, "w", encoding="utf-8") as f:
        json.dump(dataflow_dict, f, ensure_ascii=False, indent=2)

    return {
        "id": dataflow.id,
        "message": "数据流保存成功",
        "storage_path": storage_path,
    }


@app.get("/api/dataflows/{dataflow_id}")
async def get_dataflow(dataflow_id: str):
    if dataflow_id not in dataflows:
        raise HTTPException(status_code=404, detail="数据流不存在")

    storage_path = os.path.join(TEMP_DIR, f"dataflow_{dataflow_id}.json")
    if os.path.exists(storage_path):
        with open(storage_path, "r", encoding="utf-8") as f:
            return json.load(f)

    return dataflows[dataflow_id]


@app.get("/api/dataflows")
async def list_dataflows():
    results = []
    for k, v in dataflows.items():
        storage_path = os.path.join(TEMP_DIR, f"dataflow_{k}.json")
        if os.path.exists(storage_path):
            with open(storage_path, "r", encoding="utf-8") as f:
                data = json.load(f)
                results.append(
                    {
                        "id": k,
                        "name": data.get("name", "未命名"),
                        "node_count": len(data.get("nodes", [])),
                        "connection_count": len(data.get("connections", [])),
                    }
                )
        else:
            results.append(
                {
                    "id": k,
                    "name": v.get("name", "未命名"),
                    "node_count": len(v.get("nodes", [])),
                    "connection_count": len(v.get("connections", [])),
                }
            )
    return results


@app.delete("/api/dataflows/{dataflow_id}")
async def delete_dataflow(dataflow_id: str):
    if dataflow_id not in dataflows:
        raise HTTPException(status_code=404, detail="数据流不存在")

    storage_path = os.path.join(TEMP_DIR, f"dataflow_{dataflow_id}.json")
    if os.path.exists(storage_path):
        os.remove(storage_path)

    del dataflows[dataflow_id]
    return {"message": "数据流删除成功"}


@app.post("/api/execute")
async def execute_dataflow(request: ExecuteRequest):
    import sys
    import os

    sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    from processing.engine import run_dataflow

    if request.dataflow_id:
        if request.dataflow_id not in dataflows:
            raise HTTPException(status_code=404, detail="数据流不存在")
        dataflow = dataflows[request.dataflow_id]
    elif request.dataflow:
        dataflow = request.dataflow
    else:
        raise HTTPException(status_code=400, detail="请提供dataflow_id或dataflow")

    try:
        result = run_dataflow(dataflow)

        output_id = str(uuid.uuid4())
        output_filename = f"output_{output_id}.csv"

        if result["success"]:
            csv_writer_node = None
            for node in dataflow.get("nodes", []):
                if node.get("type") == "csv_writer":
                    csv_writer_node = node
                    break

            if csv_writer_node and csv_writer_node.get("config", {}).get("filename"):
                output_filename = csv_writer_node["config"]["filename"]
                if not output_filename.endswith(".csv"):
                    output_filename += ".csv"

            output_path = os.path.join(OUTPUT_DIR, output_filename)

            last_node_id = None
            for node in reversed(dataflow.get("nodes", [])):
                if node.get("type") != "csv_reader":
                    last_node_id = node.get("id")
                    break

            if last_node_id and last_node_id in result["results"]:
                df = pd.DataFrame(result["results"][last_node_id])
                if not df.empty:
                    df.to_csv(output_path, index=False, encoding="utf-8-sig")

            result["output_file"] = output_filename

        return result

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"执行失败: {str(e)}")


@app.get("/download/{filename}")
async def download_file(filename: str):
    script_dir = os.path.dirname(os.path.abspath(__file__))
    project_root = os.path.dirname(script_dir)
    output_dir = os.path.join(project_root, "temp", "outputs")

    file_path = os.path.join(output_dir, filename)
    if not os.path.exists(file_path):
        raise HTTPException(status_code=404, detail=f"文件不存在: {file_path}")

    return FileResponse(
        path=file_path, filename=filename, media_type="application/octet-stream"
    )


@app.get("/api/files")
async def list_files():
    files = []
    for filename in os.listdir(UPLOAD_DIR):
        file_path = os.path.join(UPLOAD_DIR, filename)
        if os.path.isfile(file_path):
            stat = os.stat(file_path)
            files.append(
                {
                    "filename": filename,
                    "size": stat.st_size,
                    "created_time": datetime.fromtimestamp(stat.st_ctime).isoformat(),
                }
            )
    return files


@app.delete("/api/files/{filename}")
async def delete_file(filename: str):
    file_path = os.path.join(UPLOAD_DIR, filename)
    if not os.path.exists(file_path):
        raise HTTPException(status_code=404, detail="文件不存在")

    os.remove(file_path)
    return {"message": "文件删除成功"}


@app.post("/api/preview")
async def preview_file(file: UploadFile = File(...)):
    content = await file.read()

    try:
        if file.filename.endswith(".csv"):
            from io import StringIO

            df = pd.read_csv(StringIO(content.decode("utf-8")), nrows=5)
        elif file.filename.endswith((".xls", ".xlsx")):
            df = pd.read_excel(content, nrows=5)
        else:
            raise HTTPException(status_code=400, detail="不支持的文件格式")

        return {
            "columns": [
                {"name": col, "dtype": str(dtype)} for col, dtype in df.dtypes.items()
            ],
            "rows": len(df),
            "preview": df.to_dict(orient="records"),
        }
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"预览失败: {str(e)}")


@app.post("/api/preview/path")
async def preview_by_path(path: str = Form(...)):
    if not os.path.exists(path):
        raise HTTPException(status_code=400, detail="文件不存在")

    try:
        filename = os.path.basename(path)
        if filename.endswith(".csv"):
            df = pd.read_csv(path, nrows=5)
        elif filename.endswith((".xls", ".xlsx")):
            df = pd.read_excel(path, nrows=5)
        else:
            raise HTTPException(status_code=400, detail="不支持的文件格式")

        return {
            "columns": [
                {"name": col, "dtype": str(dtype)} for col, dtype in df.dtypes.items()
            ],
            "rows": len(df),
            "preview": df.to_dict(orient="records"),
        }
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"预览失败: {str(e)}")


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(app, host="0.0.0.0", port=8000)
