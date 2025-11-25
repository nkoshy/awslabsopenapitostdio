"""
Type definitions for the API.

This file was automatically generated from an OpenAPI specification.
"""

from pydantic import BaseModel, Field
from typing import Any, Dict, List, Optional


class User(BaseModel):
    """"""
    id: str = Field(..., description='Unique identifier for the user')
    email: str = Field(..., description='User's email address')
    name: str = Field(..., description='User's full name')
    createdAt: Optional[str] = Field(None, description='ISO 8601 timestamp of when the user was created')


class NewUser(BaseModel):
    """"""
    email: str = Field(..., description='User's email address')
    name: str = Field(..., description='User's full name')

