"""Skills taxonomy for software-engineering roles.

Each canonical skill maps to a category and a list of aliases that are
recognised in free text (job descriptions and resumes). Matching is
case-insensitive and boundary-aware, so "sql" does not match inside
"mysql" and "c#" is recognised as a language of its own.

The taxonomy is intentionally focused on the roles this tool targets:
full-stack .NET, backend Python/FastAPI, frontend React, cloud on
Azure/AWS, and AI / RAG engineering.
"""

from __future__ import annotations

from typing import Dict, List, Tuple

# category -> {canonical skill: [aliases]}
TAXONOMY: Dict[str, Dict[str, List[str]]] = {
    "Languages": {
        "C#": ["c#", "c sharp", "csharp"],
        "Python": ["python"],
        "Java": ["java"],
        "JavaScript": ["javascript", "js", "ecmascript"],
        "TypeScript": ["typescript", "ts"],
        "SQL": ["sql", "t-sql", "tsql", "pl/sql"],
        "Go": ["golang"],
        "C++": ["c++"],
    },
    ".NET": {
        ".NET": [".net", "dotnet", ".net core", "dotnet core"],
        "ASP.NET Core": ["asp.net core", "asp.net", "aspnet"],
        "Web API": ["web api", "rest api", "restful api", "rest apis"],
        "Entity Framework Core": ["entity framework", "ef core", "entity framework core"],
        "LINQ": ["linq"],
        "Blazor": ["blazor"],
        "SignalR": ["signalr"],
        "xUnit": ["xunit"],
        "NUnit": ["nunit"],
    },
    "Frontend": {
        "React": ["react", "react.js", "reactjs"],
        "Angular": ["angular"],
        "HTML": ["html", "html5"],
        "CSS": ["css", "css3"],
        "Redux": ["redux"],
        "Responsive Design": ["responsive design", "responsive web design"],
    },
    "Backend & APIs": {
        "FastAPI": ["fastapi"],
        "Node.js": ["node.js", "nodejs", "node"],
        "Django": ["django"],
        "Flask": ["flask"],
        "Microservices": ["microservices", "micro-services", "microservice architecture"],
        "REST": ["rest", "restful"],
        "GraphQL": ["graphql"],
        "gRPC": ["grpc"],
        "Authentication": ["authentication", "oauth", "jwt", "identity", "authorization"],
        "Kafka": ["kafka", "apache kafka"],
        "RabbitMQ": ["rabbitmq"],
    },
    "Databases": {
        "SQL Server": ["sql server", "mssql", "microsoft sql server"],
        "PostgreSQL": ["postgresql", "postgres"],
        "MySQL": ["mysql"],
        "MongoDB": ["mongodb", "mongo"],
        "Redis": ["redis"],
        "Cosmos DB": ["cosmos db", "cosmosdb"],
        "Elasticsearch": ["elasticsearch", "elastic search"],
    },
    "Cloud & DevOps": {
        "Azure": ["azure", "microsoft azure"],
        "AWS": ["aws", "amazon web services"],
        "Docker": ["docker", "containers", "containerization"],
        "Kubernetes": ["kubernetes", "k8s"],
        "CI/CD": ["ci/cd", "cicd", "continuous integration", "continuous deployment"],
        "Azure DevOps": ["azure devops"],
        "GitHub Actions": ["github actions"],
        "Jenkins": ["jenkins"],
        "Terraform": ["terraform"],
        "Git": ["git", "github", "gitlab", "version control"],
    },
    "AI & Data": {
        "Machine Learning": ["machine learning", "ml models", "ml"],
        "Generative AI": ["generative ai", "genai", "gen ai"],
        "LLMs": ["llm", "llms", "large language model", "large language models"],
        "RAG": ["rag", "retrieval-augmented generation", "retrieval augmented generation"],
        "LangChain": ["langchain"],
        "Prompt Engineering": ["prompt engineering", "prompt design"],
        "Embeddings": ["embeddings", "embedding", "vector embeddings"],
        "Vector Databases": ["vector database", "vector databases", "vector store", "vector db"],
        "ChromaDB": ["chromadb", "chroma"],
        "Azure OpenAI": ["azure openai"],
        "AWS Bedrock": ["aws bedrock", "amazon bedrock", "bedrock"],
        "NLP": ["nlp", "natural language processing"],
        "TensorFlow": ["tensorflow"],
        "Data Pipelines": ["data pipelines", "data pipeline", "etl"],
        "Streamlit": ["streamlit"],
    },
    "Testing & Practices": {
        "Unit Testing": ["unit testing", "unit tests", "test coverage"],
        "Playwright": ["playwright"],
        "Selenium": ["selenium"],
        "Agile": ["agile", "scrum", "kanban"],
        "TDD": ["tdd", "test-driven development", "test driven development"],
        "System Design": ["system design", "distributed systems", "scalability"],
        "Splunk": ["splunk"],
        "Grafana": ["grafana"],
    },
}


def all_skills() -> List[Tuple[str, str, List[str]]]:
    """Return (canonical skill, category, aliases) for every skill."""
    out: List[Tuple[str, str, List[str]]] = []
    for category, skills in TAXONOMY.items():
        for canonical, aliases in skills.items():
            out.append((canonical, category, aliases))
    return out


def taxonomy_summary() -> Dict[str, List[str]]:
    """Category -> sorted canonical skill names (for the /skills endpoint)."""
    return {
        category: sorted(skills.keys()) for category, skills in TAXONOMY.items()
    }
