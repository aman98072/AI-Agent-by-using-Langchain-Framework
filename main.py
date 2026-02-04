from dotenv import load_dotenv
load_dotenv()

from fastapi import FastAPI
from src.config.constant import PROJECT_NAME
from src.routers.route import router
import warnings
warnings.filterwarnings("ignore")

app = FastAPI(
    title = PROJECT_NAME
)

app.include_router(router)