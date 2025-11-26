from models.user import UserModel
from models.queue import MatchQueue
import random
from models.match import Match, MatchPlayer
from datetime import datetime
import sqlite3

DB_PATH = "example.db"
