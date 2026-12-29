import os

import psycopg
from dotenv import load_dotenv

load_dotenv()


def get_connection():
    """Open a connection to the Postgres database."""
    return psycopg.connect(os.getenv("DATABASE_URL"))