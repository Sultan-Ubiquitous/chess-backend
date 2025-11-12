.venv\Scripts\activate

uv pip install -r requirements.txt

uv pip freeze > requirements.txt

uvicorn main:app --reload --port 8000
