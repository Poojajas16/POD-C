import sys
import os
from dotenv import load_dotenv
from logging.config import fileConfig

# Load environment variables
load_dotenv()

# Add the 'app' folder to PYTHONPATH
sys.path.append(os.path.join(os.path.dirname(__file__), '..'))

from app.models import Base  # Import SQLAlchemy Base

# Database URL from .env
DATABASE_URL = os.getenv("DATABASE_URL")
from app.models import Base  # your models
from app.models_vector import MessageEmbedding 
target_metadata = Base.metadata