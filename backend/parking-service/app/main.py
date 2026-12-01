from fastapi import FastAPI

app = FastAPI(
    title="NEXORA Parking Service",
    version="1.0.0"
)

@app.get("/health")
def health():
    return {
        "service": "parking-service",
        "status": "healthy"
    }

@app.get("/api/v1/parking/status")
def status():
    return {
        "module": "parking",
        "status": "operational"
    }
