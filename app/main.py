from fastapi import FastAPI
from app.api.routes import router as api_router

# Create the FastAPI application instance.
app = FastAPI()

# Include the API routes defined in routes.py under the /api prefix.
app.include_router(api_router, prefix="/api")

# Root endpoint for basic sanity check or welcome message.
@app.get("/")
def read_root():
    """
    Root endpoint that returns a simple welcome message.

    :return: A JSON response with a welcome message.
    """
    return {"message": "Welcome to the Algo Trading Bot"}
