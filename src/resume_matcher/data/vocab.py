"""Raw vocabulary used only to generate synthetic data.

Each canonical skill maps to the spellings a real person might type.
The formal skill taxonomy is a separate deliverable (Week 1, Task 2).
"""

SKILL_VARIANTS: dict[str, list[str]] = {
    "Python": ["Python", "python3", "Python 3"],
    "SQL": ["SQL", "Structured Query Language"],
    "Machine Learning": ["Machine Learning", "ML"],
    "Deep Learning": ["Deep Learning", "DL"],
    "NLP": ["NLP", "Natural Language Processing"],
    "PyTorch": ["PyTorch", "torch"],
    "TensorFlow": ["TensorFlow", "TF"],
    "scikit-learn": ["scikit-learn", "sklearn", "Scikit Learn"],
    "Pandas": ["Pandas"],
    "FastAPI": ["FastAPI", "Fast API"],
    "REST APIs": ["REST APIs", "REST", "RESTful APIs"],
    "Git": ["Git", "Git/GitHub"],
    "LangChain": ["LangChain", "Lang Chain"],
    "RAG": ["RAG", "Retrieval Augmented Generation"],
    "JavaScript": ["JavaScript", "JS"],
    "React": ["React", "ReactJS", "React.js"],
    "Node.js": ["Node.js", "NodeJS", "Node"],
    "PostgreSQL": ["PostgreSQL", "Postgres"],
    "Excel": ["Excel", "MS Excel"],
    "Power BI": ["Power BI", "PowerBI"],
    "Statistics": ["Statistics", "Stats"],
    "AWS": ["AWS", "Amazon Web Services"],
}

ROLE_SKILLS: dict[str, list[str]] = {
    "ML Engineer": [
        "Python",
        "Machine Learning",
        "Deep Learning",
        "PyTorch",
        "TensorFlow",
        "scikit-learn",
        "Git",
        "AWS",
        "SQL",
    ],
    "AI Engineer": [
        "Python",
        "NLP",
        "LangChain",
        "RAG",
        "FastAPI",
        "REST APIs",
        "Git",
        "PyTorch",
    ],
    "Data Analyst": [
        "SQL",
        "Excel",
        "Power BI",
        "Statistics",
        "Python",
        "Pandas",
        "PostgreSQL",
    ],
    "Backend Developer": [
        "Python",
        "FastAPI",
        "REST APIs",
        "PostgreSQL",
        "SQL",
        "Git",
        "AWS",
        "Node.js",
    ],
    "Frontend Developer": [
        "JavaScript",
        "React",
        "Node.js",
        "REST APIs",
        "Git",
    ],
}

EDUCATION = [
    "BS Computer Science",
    "BS Software Engineering",
    "BS Data Science",
    "BS Information Technology",
    "MS Computer Science",
]
