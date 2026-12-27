# Architecture 
 
Frontend: React + Vite in frontend/, deployed as a Render Static Site. 
Backend: FastAPI in backend/main.py, deployed as a Render Web Service with uvicorn. 
Flow: User chats in the React UI, the frontend calls the FastAPI backend over HTTPS, the backend returns ranked dish recommendations, and the UI renders them as cards. 
CORS is enabled on the backend so the live frontend can call the live API. 
 
## Diagram 
User -> React frontend -> FastAPI backend -> Recommendation logic -> Dish cards in UI 
## Data model 
Dish: name, restaurant, price, cuisine, tags. Request: craving text, budget, diet preference. Response: ranked list of dishes. 
## Trade-offs 
