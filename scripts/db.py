"""Shared MySQL connection helper reading credentials from .env."""

import os
from pathlib import Path
from dotenv import load_dotenv
import pymysql

ROOT_DIR = Path(__file__).resolve().parent.parent
load_dotenv(ROOT_DIR / ".env")


def get_config() -> dict:
    return {
        "host": os.getenv("DB_HOST", "127.0.0.1"),
        "port": int(os.getenv("DB_PORT", "3306")),
        "user": os.getenv("DB_USER", "root"),
        "password": os.getenv("DB_PASSWORD", ""),
        "database": os.getenv("DB_NAME", "retail_sales"),
    }


def get_connection(include_db: bool = True) -> pymysql.Connection:
    cfg = get_config()
    kwargs = {
        "host": cfg["host"],
        "port": cfg["port"],
        "user": cfg["user"],
        "password": cfg["password"],
        "charset": "utf8mb4",
        "autocommit": False,
    }
    if include_db:
        kwargs["database"] = cfg["database"]
    return pymysql.connect(**kwargs)
