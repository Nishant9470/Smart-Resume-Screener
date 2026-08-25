SKILL_TAXONOMY = {
    "sql": {"equivalents": ["postgresql", "mysql", "sqlite", "sql server", "oracle"], "signals": ["queried", "query", "database", "relational data"]},
    "tableau": {"equivalents": ["power bi", "looker", "lookml"], "signals": ["dashboard", "visualized", "kpi", "reporting"]},
    "dashboarding": {"equivalents": ["tableau", "power bi", "looker"], "signals": ["dashboard", "visualized", "kpi", "reporting"]},
    "data cleaning": {"equivalents": ["data wrangling", "data preparation"], "signals": ["cleaned data", "cleaning data", "validated data", "standardized data", "data quality"]},
    "stakeholder communication": {"equivalents": ["stakeholder management"], "signals": ["presented", "leadership", "managers", "recommendations", "stakeholders"]},
    "python": {"equivalents": ["pandas", "jupyter"], "signals": ["python script", "pandas", "notebook"]},
    "excel": {"equivalents": ["microsoft excel"], "signals": ["pivot table", "vlookup", "excel"]},
    "relevant analytics experience": {"equivalents": ["business intelligence analyst", "operations analyst"], "signals": ["operational reports", "performance insights", "kpi", "reporting"]},
}


def taxonomy_for(skill: str):
    return SKILL_TAXONOMY.get((skill or "").lower(), {"equivalents": [], "signals": []})
