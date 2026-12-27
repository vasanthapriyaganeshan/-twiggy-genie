import hashlib
import secrets

from fastapi import Depends, HTTPException, Header
from pydantic import BaseModel, EmailStr
from sqlalchemy.orm import Session

from database import Base, engine, get_db
from models import User

Base.metadata.create_all(bind=engine)

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
import json
from pathlib import Path

app = FastAPI(
    title="Twiggy Genie API",
    description="AI Food Ordering Application",
    version="1.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Dataset file location
BASE_DIR = Path(__file__).resolve().parent.parent
DATASET_DIR = BASE_DIR / "dataset"

# Load restaurant data
with open(DATASET_DIR / "restaurants.json", "r", encoding="utf-8") as file:
    restaurants = json.load(file)

# Load dishes data
with open(DATASET_DIR / "dishes.json", "r", encoding="utf-8") as file:
    dishes = json.load(file)

@app.get("/")
def home():
    return {
        "message": "Welcome to Twiggy Genie!",
        "status": "Backend is running successfully"
    }

@app.get("/health")
def health():
    return {"status": "healthy"}

@app.get("/restaurants")
def get_restaurants():
    return {
        "total": len(restaurants),
        "restaurants": restaurants
    }

@app.get("/dishes")
def get_dishes():
    return {
        "total": len(dishes),
        "dishes": dishes
    }

# Search restaurants by city and cuisine

@app.get("/restaurants/search")
def search_restaurants(city: str = None, cuisine: str = None):

    results = restaurants

    if city:
        results = [
            r for r in results
            if r["city"].lower() == city.lower()
        ]

    if cuisine:
        results = [
            r for r in results
            if cuisine.lower() in r["cuisine"].lower()
        ]

    return {
        "total": len(results),
        "restaurants": results
    }

# Get menu of a particular restaurant

@app.get("/restaurants/{restaurant_id}/menu")
def get_restaurant_menu(restaurant_id: str):

    menu = [
        d for d in dishes
        if d["restaurant_id"] == restaurant_id
    ]

    return {
        "restaurant_id": restaurant_id,
        "total_dishes": len(menu),
        "menu": menu
    }

# Food search with filters

@app.get("/dishes/search")
def search_dishes(
    city: str = None,
    veg_type: str = None,
    max_price: int = None,
    spice_level: int = None,
    jain_friendly: bool = None,
    exclude_allergens: str = None
):
    results = dishes

    # Filter by city
    if city:
        city_restaurant_ids = [
            r["id"] for r in restaurants
            if r["city"].lower() == city.lower()
        ]

        results = [
            d for d in results
            if d["restaurant_id"] in city_restaurant_ids
        ]

    # Filter vegetarian / non-vegetarian
    if veg_type:
        results = [
            d for d in results
            if d["veg_type"].lower() == veg_type.lower()
        ]

    # Filter by maximum price
    if max_price is not None:
        results = [
            d for d in results
            if d["price"] <= max_price
        ]

    # Filter by spice level
    if spice_level is not None:
        results = [
            d for d in results
            if d["spice_level"] <= spice_level
        ]

    # Filter Jain-friendly food
    if jain_friendly is not None:
        results = [
            d for d in results
            if d["jain_friendly"] == jain_friendly
        ]

    # Exclude allergy ingredients
    if exclude_allergens:
        allergens = [
            a.strip().lower()
            for a in exclude_allergens.split(",")
        ]

        results = [
            d for d in results
            if not any(
                a in [x.lower() for x in d["allergens"]]
                for a in allergens
            )
        ]

    return {
        "total": len(results),
        "dishes": results
    }

# USER AUTHENTICATION

class SignupRequest(BaseModel):
    name: str
    email: EmailStr
    password: str
    city: str = "Chennai"
    diet: str = "veg"
    allergens: str = ""
    budget: int = 500

class LoginRequest(BaseModel):
    email: EmailStr
    password: str

# Password hashing
def hash_password(password: str):
    salt = secrets.token_hex(16)

    hashed = hashlib.pbkdf2_hmac(
        "sha256",
        password.encode(),
        salt.encode(),
        100000
    )

    return salt + "$" + hashed.hex()

def verify_password(password: str, stored_hash: str):
    salt, original_hash = stored_hash.split("$")

    new_hash = hashlib.pbkdf2_hmac(
        "sha256",
        password.encode(),
        salt.encode(),
        100000
    ).hex()

    return secrets.compare_digest(new_hash, original_hash)

# Signup API
@app.post("/api/signup")
def signup(data: SignupRequest, db: Session = Depends(get_db)):

    if db.query(User).filter(User.email == data.email).first():
        raise HTTPException(
            status_code=400,
            detail="Email already registered"
        )

    if data.budget < 0:
        raise HTTPException(status_code=400, detail="Invalid budget")

    user = User(
        name=data.name,
        email=data.email,
        password_hash=hash_password(data.password),
        city=data.city,
        diet=data.diet,
        allergens=data.allergens,
        budget=data.budget,
        token=secrets.token_urlsafe(32)
    )

    db.add(user)
    db.commit()
    db.refresh(user)

    return {
        "message": "Signup successful",
        "token": user.token,
        "user_id": user.id
    }

# Login API
@app.post("/api/login")
def login(data: LoginRequest, db: Session = Depends(get_db)):

    user = db.query(User).filter(
        User.email == data.email
    ).first()

    if not user or not verify_password(
        data.password, user.password_hash
    ):
        raise HTTPException(
            status_code=401,
            detail="Invalid email or password"
        )

    user.token = secrets.token_urlsafe(32)
    db.commit()

    return {
        "message": "Login successful",
        "token": user.token
    }

# Authentication check
def get_current_user(
    authorization: str = Header(None),
    db: Session = Depends(get_db)
):
    if not authorization or not authorization.startswith("Bearer "):
        raise HTTPException(status_code=401, detail="Login required")

    token = authorization.replace("Bearer ", "", 1)

    user = db.query(User).filter(User.token == token).first()

    if not user:
        raise HTTPException(status_code=401, detail="Invalid token")

    return user

# User profile API
@app.get("/api/profile")
def get_profile(user: User = Depends(get_current_user)):

    return {
        "id": user.id,
        "name": user.name,
        "email": user.email,
        "city": user.city,
        "diet": user.diet,
        "allergens": user.allergens,
        "budget": user.budget
    }

# CHAT API

class ChatRequest(BaseModel):
    message: str

@app.post("/api/chat")
def chat(data: ChatRequest, user: User = Depends(get_current_user)):
    msg = data.message.lower()
    results = dishes

    # Veg / Non-veg
    if "non veg" in msg or "non-veg" in msg or "chicken" in msg or "mutton" in msg:
        results = [d for d in results if d["veg_type"] == "non-veg"]
    elif "veg" in msg:
        results = [d for d in results if d["veg_type"] == "veg"]

    # Budget: user profile budget use pannum
    results = [d for d in results if d["price"] <= user.budget]

    # Allergens exclude
    if user.allergens and user.allergens != "none":
        allergens = [a.strip().lower() for a in user.allergens.split(",")]
        results = [
            d for d in results
            if not any(a in [x.lower() for x in d["allergens"]] for a in allergens)
        ]

    # Dish name search: dosa, idli, biryani...
    keywords = ["dosa", "idli", "biryani", "pizza", "burger", "chicken", "rice", "vada", "upma", "noodles", "paneer"]
    for k in keywords:
        if k in msg:
            matched = [d for d in results if k in d["name"].lower()]
            if matched:
                results = matched
            break

    # Best rating first
    results = sorted(results, key=lambda d: d["rating"], reverse=True)[:5]

    if not results:
        return {"reply": "Sorry, unga budget kulla dish kedakala 😔", "dishes": []}

    names = ", ".join([f"{d['name']} (₹{d['price']})" for d in results])
    return {
        "reply": f"Ungalukku indha dishes recommend pandren: {names}",
        "dishes": results
    }