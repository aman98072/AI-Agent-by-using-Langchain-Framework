import requests
from langchain.agents import create_agent # create agent
from langchain.tools import tool # call python function as tools for LLM
from dataclasses import dataclass # for structured output like JSON
from langchain.chat_models import init_chat_model # initilize LLM model
from langchain.agents.structured_output import ToolStrategy # it will create schema of dataclass and pass to LLM
from langgraph.checkpoint.memory import InMemorySaver # for agency memory
from src.config.constant import MODEL_NAME, TEMPERATURE
from src.prompts.chatPrompt import system_prompt

@tool
def get_day() -> str:
    """ Return the current working day status. """ # it's must be define when we use tool calling because langchain wants
    return "Today is a working day"

@tool
def get_weather(city: str) -> str:
    """ Return the weather of city. """ # it's must be define when we use tool calling because langchain wants
    latLongData = {
        'delhi': [28.6139, 77.2090],
        "mumbai": [19.0760, 72.8777],
        "london": [51.5072, -0.1276],
        "new york": [40.7128, -74.0060],
    }

    isCityExist = city.lower()
    if isCityExist not in latLongData:
        return f"Weather data for {city} is not available"
    
    lat, lon = latLongData[isCityExist]
    url = "https://api.open-meteo.com/v1/forecast"
    params = {
        "latitude": lat,
        "longitude": lon,
        "current_weather": True
    }

    # Tool Error Handling
    try:
        r = requests.get(url, params = params, timeout = 10)
        data = r.json()

        weather = data["current_weather"]
        temp = weather["temperature"]
        wind = weather["windspeed"]

        return f"Current temperature in {city} is {temp}°C with wind speed {wind} km/h."
    except Exception as e:
        return f"Failed to fetch weather tool due to error : {str(e)}"


@dataclass
class AgentResponse:
    answer: str
    used_tool: bool

# for save short term memory
memory = InMemorySaver()    

# model initialization
model = init_chat_model(
    MODEL_NAME,
    model_provider = "groq", # ProviderStrategy
    temperature = TEMPERATURE,
    # streaming = True # streaming
)

# create agent
def callAgent(input):
    # model = init_chat_model(
    #     MODEL_NAME,
    #     model_provider = "groq", # ProviderStrategy
    #     temperature = TEMPERATURE,
    #     # streaming = True # streaming
    # )

    agent = create_agent( # ReAct -> Reasoning + acting
        model = model,
        tools = [get_day, get_weather],
        system_prompt = system_prompt,
        response_format = ToolStrategy(AgentResponse),
        checkpointer = memory
    )

    # LangChain runtime configuration
    config = {
        "configurable": { "thread_id" : input.chat_id }
    }

    result = agent.invoke(
        { "messages": [{ "role" : "user", "content": input.message  }] },
        config = config
    )

    return {
        "response": result["structured_response"]
    }
