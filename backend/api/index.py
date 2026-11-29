"""Ponto de entrada da API como função serverless (Vercel)."""
from app import create_app

app = create_app()
