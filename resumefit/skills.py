"""A small, transparent skill taxonomy used by the local matcher.

This is deliberately editable. ResumeFit does not claim to reproduce a
company's ATS; it provides an explainable first-pass comparison.
"""

from typing import Dict, Set


SKILL_ALIASES: Dict[str, Set[str]] = {
    "Python": {"python"},
    "R": {"r programming", "r language", "r studio", "rstudio"},
    "SQL": {"sql", "mysql", "postgresql", "postgres", "sqlite"},
    "Excel": {"excel", "microsoft excel", "vlookup", "pivot table", "pivot tables"},
    "Power BI": {"power bi", "powerbi"},
    "Tableau": {"tableau"},
    "AWS": {"aws", "amazon web services"},
    "Azure": {"azure", "microsoft azure"},
    "GCP": {"gcp", "google cloud", "google cloud platform"},
    "Git": {"git", "github", "version control"},
    "Docker": {"docker", "containerization", "containers"},
    "Linux": {"linux", "unix", "bash", "shell scripting"},
    "Java": {"java"},
    "C++": {"c++", "cpp"},
    "JavaScript": {"javascript", "typescript", "node.js", "nodejs"},
    "Streamlit": {"streamlit"},
    "FastAPI": {"fastapi"},
    "Flask": {"flask"},
    "Django": {"django"},
    "Pandas": {"pandas"},
    "NumPy": {"numpy"},
    "scikit-learn": {"scikit-learn", "sklearn"},
    "PyTorch": {"pytorch", "torch"},
    "TensorFlow": {"tensorflow", "keras"},
    "Spark": {"apache spark", "pyspark", "spark"},
    "SAS": {"sas"},
    "MATLAB": {"matlab"},
    "Machine Learning": {"machine learning", "ml models", "predictive modeling"},
    "Deep Learning": {"deep learning", "neural networks", "neural network"},
    "Natural Language Processing": {"natural language processing", "nlp", "text mining"},
    "Large Language Models": {"large language models", "large language model", "llm", "llms", "generative ai", "genai"},
    "Statistical Modeling": {
        "statistical modeling",
        "statistical modelling",
        "regression analysis",
        "regression models",
        "logistic regression",
        "conditional logistic regression",
    },
    "Time Series": {"time series", "forecasting"},
    "A/B Testing": {"a/b testing", "ab testing", "experimentation"},
    "Data Visualization": {"data visualization", "data visualisation", "dashboarding", "dashboards"},
    "Data Analysis": {"data analysis", "data analytics", "data analyst", "analytics"},
    "Data Engineering": {"data engineering", "etl", "data pipelines", "data pipeline"},
    "Data Cleaning": {"data cleaning", "data wrangling", "data preprocessing"},
    "Optimization": {"optimization", "optimisation", "linear programming"},
    "Risk Analysis": {"risk analysis", "risk management", "risk modeling", "risk modelling"},
    "Financial Modeling": {"financial modeling", "financial modelling", "valuation"},
    "Quantitative Research": {"quantitative research", "quantitative analysis", "quantitative modeling"},
    "Communication": {
        "communication skills",
        "written communication",
        "verbal communication",
        "presentation skills",
        "communicate findings",
        "communicate trends",
        "presented findings",
    },
    "Leadership": {"leadership", "team lead", "led a team"},
    "Project Management": {"project management", "stakeholder management", "agile", "scrum"},
}

