from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import Optional
import json, os, datetime

app = FastAPI(title="NourishBridge API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

DATA_FILE = os.path.join(os.path.dirname(__file__), "food_data.json")

def load_data():
    with open(DATA_FILE, "r") as f:
        return json.load(f)

def save_data(data):
    with open(DATA_FILE, "w") as f:
        json.dump(data, f, indent=2)

class Donation(BaseModel):
    restaurant: str
    food_item: str
    quantity: str
    prepared_time: str
    pickup_deadline: str
    address: str
    phone: str

class AcceptPickup(BaseModel):
    centre_name: str

class StatusUpdate(BaseModel):
    status: str

@app.get("/")
def root():
    return {"message": "NourishBridge API is running"}

@app.get("/stats")
def get_stats():
    data = load_data()
    donations = data["donations"]
    return {
        **data["stats"],
        "total_donations": len(donations),
        "available": sum(1 for d in donations if d["status"] == "available"),
        "picked": sum(1 for d in donations if d["status"] == "picked"),
        "delivered": sum(1 for d in donations if d["status"] == "delivered")
    }

@app.get("/donations")
def get_donations(status: Optional[str] = None):
    data = load_data()
    donations = data["donations"]
    if status:
        donations = [d for d in donations if d["status"] == status]
    return donations

@app.post("/donations")
def add_donation(donation: Donation):
    data = load_data()
    new_id = max((d["id"] for d in data["donations"]), default=0) + 1
    restaurant_info = next((r for r in data["restaurants"] if r["name"] == donation.restaurant), None)
    maps_link = restaurant_info["maps_link"] if restaurant_info else "https://maps.google.com/?q=" + donation.restaurant.replace(" ", "+")
    new_donation = {
        "id": new_id,
        **donation.dict(),
        "status": "available",
        "maps_link": maps_link,
        "accepted_by": None,
        "timestamp": datetime.datetime.now().isoformat()
    }
    data["donations"].append(new_donation)
    save_data(data)
    return {"message": "Donation added", "donation": new_donation}

@app.put("/donations/{donation_id}/accept")
def accept_donation(donation_id: int, body: AcceptPickup):
    data = load_data()
    for d in data["donations"]:
        if d["id"] == donation_id:
            if d["status"] != "available":
                raise HTTPException(status_code=400, detail="Donation not available")
            d["status"] = "picked"
            d["accepted_by"] = body.centre_name
            save_data(data)
            restaurant_info = next((r for r in data["restaurants"] if r["name"] == d["restaurant"]), {})
            return {
                "message": "Pickup accepted",
                "donation": d,
                "restaurant_phone": restaurant_info.get("phone", d.get("phone")),
                "maps_link": d["maps_link"]
            }
    raise HTTPException(status_code=404, detail="Donation not found")

@app.put("/donations/{donation_id}/status")
def update_status(donation_id: int, body: StatusUpdate):
    data = load_data()
    for d in data["donations"]:
        if d["id"] == donation_id:
            d["status"] = body.status
            if body.status == "delivered":
                data["stats"]["food_rescued_kg"] += 2
            save_data(data)
            return {"message": "Status updated", "donation": d}
    raise HTTPException(status_code=404, detail="Donation not found")

@app.delete("/donations/{donation_id}")
def delete_donation(donation_id: int):
    data = load_data()
    before = len(data["donations"])
    data["donations"] = [d for d in data["donations"] if d["id"] != donation_id]
    if len(data["donations"]) == before:
        raise HTTPException(status_code=404, detail="Donation not found")
    save_data(data)
    return {"message": "Donation deleted"}

@app.get("/restaurants")
def get_restaurants():
    return load_data()["restaurants"]

@app.get("/centres")
def get_centres():
    return load_data()["centres"]
