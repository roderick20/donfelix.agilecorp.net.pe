from datetime import datetime
from flask_sqlalchemy import SQLAlchemy
from sqlalchemy import text

db = SQLAlchemy()
from sqlalchemy import Column, Integer, DateTime, Text
from sqlalchemy.dialects.mysql import TINYINT, DECIMAL, TIMESTAMP, CHAR, ForeignKey
from sqlalchemy.orm import relationship



