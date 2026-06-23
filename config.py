import os
from dotenv import load_dotenv

load_dotenv()

class Config:
    RAPIDAPI_KEY = os.getenv("RAPIDAPI_KEY")
    RAPIDAPI_HOST = "streaming-availability.p.rapidapi.com"
    BASE_URL = "https://streaming-availability.p.rapidapi.com"
    
    # India region code for OTT filtering
    COUNTRY = "in"
    
    # How many titles to fetch per genre from API
    # More = better ML matching, but costs API calls
    RESULTS_LIMIT = 20
    
    # Top N recommendations to show user
    TOP_N = 10