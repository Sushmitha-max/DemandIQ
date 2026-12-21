# DemandIQ AI Assistant

## Runtime

The assistant is implemented in `src/ai/groq_agent.py` and `src/ai/tools.py`. It sends natural-language questions to Groq and allows the model to request data through registered JSON-schema tools.

`GROQ_MODEL` selects the model. If it is missing, the default is `llama-3.3-70b-versatile`. GPT-OSS models use hidden reasoning and 16,384 maximum completion tokens.

## Security Boundary

The assistant has ten registered tools and no general code or shell execution. Tool arguments are parsed and validated. Requested tool names must exist in the allowlist. Tool execution is limited to five calls per answer.

## Tools

- Forecast summary
- Daily forecast
- Top and bottom stores
- Top and bottom product families
- Store performance
- Family performance
- Feature importance
- Historical validation metrics

## Safe Failure Behavior

Missing `GROQ_API_KEY`, missing SDK support, unavailable services and invalid model responses produce user-safe messages. API key values and detailed network or authentication exceptions are not returned to the UI.
