from crewai import CrewConfig

CrewConfig.openai = {
    "api_key": "disabled",   # matikan OpenAI
    "model": None,
    "temperature": 0,
}

# MATIKAN tracing untuk mencegah request ke server CrewAI
CrewConfig.tracing = {
    "enabled": False
}

# MATIKAN TELEMETRY
CrewConfig.telemetry = {
    "enabled": False
}