from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field, validator
from pydantic_settings import BaseSettings, SettingsConfigDict
from typing import List, Optional, Dict, Set

class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_prefix="",
    )

    allowed_origins_raw: str = Field(default="*", alias="ALLOWED_ORIGINS")

    @property
    def allowed_origins(self) -> List[str]:
        return [v.strip() for v in self.allowed_origins_raw.split(",") if v.strip()]


settings = Settings()

app = FastAPI(title="Vector Pipeline Parser", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.allowed_origins,
    allow_methods=["*"],
    allow_headers=["*"],
)


class Edge(BaseModel):
    id: Optional[str]
    source: str
    target: str
    sourceHandle: Optional[str] = None
    targetHandle: Optional[str] = None


class Node(BaseModel):
    id: str
    type: str
    data: Optional[Dict] = {}


class PipelineParseRequest(BaseModel):
    nodes: List[Node] = Field(default_factory=list)
    edges: List[Edge] = Field(default_factory=list)

    @validator("nodes", "edges", pre=True, each_item=False)
    def default_to_list(cls, value):
        return value or []


class PipelineParseResponse(BaseModel):
    num_nodes: int
    num_edges: int
    is_dag: bool


def is_dag(nodes: List[Node], edges: List[Edge]) -> bool:
    adjacency: Dict[str, Set[str]] = {node.id: set() for node in nodes}
    indegree: Dict[str, int] = {node.id: 0 for node in nodes}

    for edge in edges:
        if edge.source not in adjacency or edge.target not in adjacency:
            continue
        adjacency[edge.source].add(edge.target)
        indegree[edge.target] += 1

    queue = [node_id for node_id, degree in indegree.items() if degree == 0]
    visited = 0

    while queue:
        current = queue.pop(0)
        visited += 1
        for neighbor in adjacency[current]:
            indegree[neighbor] -= 1
            if indegree[neighbor] == 0:
                queue.append(neighbor)

    return visited == len(nodes)


@app.get("/")
def read_root():
    return {"ping": "pong"}


@app.post("/pipelines/parse", response_model=PipelineParseResponse)
def parse_pipeline(request: PipelineParseRequest):
    if request.nodes is None or request.edges is None:
        raise HTTPException(status_code=400, detail="Nodes and edges are required")

    return PipelineParseResponse(
        num_nodes=len(request.nodes),
        num_edges=len(request.edges),
        is_dag=is_dag(request.nodes, request.edges),
    )
