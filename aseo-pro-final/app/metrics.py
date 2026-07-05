from prometheus_client import Counter, Gauge

PROJECTS_CREATED = Counter('aseo_projects_created_total', 'Total projects created')
AGENT_RUNS = Counter('aseo_agent_runs_total', 'Total agent runs')
AVG_SCORE = Gauge('aseo_average_score', 'Average tech lead score')
