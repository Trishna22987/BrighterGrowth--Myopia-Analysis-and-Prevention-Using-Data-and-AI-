from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from typing import List
import pandas as pd
import numpy as np
import difflib
from supabase import create_client, Client
from fastapi.middleware.cors import CORSMiddleware
import joblib

# --- Supabase Credentials ---
SUPABASE_URL = "https://kyfyyxfsfjfixlbdehsq.supabase.co"
SUPABASE_KEY = "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJpc3MiOiJzdXBhYmFzZSIsInJlZiI6Imt5Znl5eGZzZmpmaXhsYmRlaHNxIiwicm9sZSI6ImFub24iLCJpYXQiOjE3NDM5MDA5NTgsImV4cCI6MjA1OTQ3Njk1OH0.IHGlNSLV7yKt2yKmuqqlUqjo1hNuexCFhNZB1i6EbS0"

supabase: Client = create_client(SUPABASE_URL, SUPABASE_KEY)

app = FastAPI()
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# --- Load datasets ---

# --- Updated Generic fetch function ---
def fetch_all_rows(table_name, step=1000, verbose=True):
    #print(f" Fetching all rows from '{table_name}' in batches...")
    offset = 0
    all_data = []

    while True:
        response = supabase.table(table_name).select("*").range(offset, offset + step - 1).execute()
        batch = response.data
        if not batch:
            break
        all_data.extend(batch)
        offset += step
        # if verbose:
        #     print(f" Fetched {len(batch)} rows (Total: {len(all_data)})")

    return pd.DataFrame(all_data)

# --- Fetch all three tables ---
df_food = fetch_all_rows("df_food")      # dataset with all food items
df_liquid = fetch_all_rows("df_liquid")  # dataset with all liquid items
kids_data = fetch_all_rows("kids_nutrient_checklist")      # dataset with the nutritional limits of the eye specific nutrients, age_Wise
df_all_labeled = fetch_all_rows("sample_food_liquid")    # dataet created to make the food and liquid combinations to make a full meal

# --- Load trained model ---
model = joblib.load("nutrition_model.pkl")

# --- Feature setup ---
nutrient_features = ['vitamin_a_mg', 'vitamin_c_mg', 'vitamin_d_mg', 'zinc_mg', 'omega_3_mg', 'folate_mg']
log_scaled = ['vitamin_a_mg', 'vitamin_c_mg', 'zinc_mg', 'omega_3_mg', 'folate_mg']

# --- Helper functions ---
def get_closest_match(name, choices, cutoff=0.4):
    cleaned_choices = [str(x).strip() for x in choices if pd.notna(x)]
    match = difflib.get_close_matches(name.lower().strip(), [x.lower() for x in cleaned_choices], n=1, cutoff=cutoff)
    if match:
        return next((x for x in cleaned_choices if x.lower() == match[0]), None)
    return None

def calculate_nutrients(food_items, liquid_items):
    totals = {nut: 0.0 for nut in nutrient_features}
    for name, qty in food_items:
        match = get_closest_match(name, df_food['cleaned_food_name'])
        if match:
            row = df_food[df_food['cleaned_food_name'] == match].iloc[0]
            for nut in nutrient_features:
                totals[nut] += (row.get(nut, 0) / 100) * qty
    for name, qty in liquid_items:
        match = get_closest_match(name, df_liquid['food name'])
        if match:
            row = df_liquid[df_liquid['food name'] == match].iloc[0]
            for nut in nutrient_features:
                totals[nut] += (row.get(nut, 0) / 100) * qty
    return totals

# --- Request Models ---
class Item(BaseModel):
    name: str
    quantity: float

class NutrientRequest(BaseModel):
    age: int
    food_items: List[Item]
    liquid_items: List[Item]

# --- API Endpoint ---
@app.get("/")
def root():
    return {"status": "ok"}

@app.post("/predict")
def predict_nutrients(data: NutrientRequest):
    try:
        if not (5 <= data.age <= 15):
            raise HTTPException(status_code=400, detail="Age must be between 5 and 15")

        food_inputs = [(item.name, item.quantity) for item in data.food_items]
        liquid_inputs = [(item.name, item.quantity) for item in data.liquid_items]
        totals = calculate_nutrients(food_inputs, liquid_inputs)

        filtered = kids_data[
            (kids_data['Age_lower years'] <= data.age) &
            (kids_data['Age_upper years'] >= data.age)
        ]
        if filtered.empty:
            raise HTTPException(status_code=404, detail="No RDI data found for the given age.")

        age_row = filtered.iloc[0]
        rdi_map = {
            'vitamin_a_mg': float(age_row['Vitamin A mg/day RDI']),
            'vitamin_c_mg': float(age_row['Vitamin C mg/day RDI']),
            'vitamin_d_mg': float(age_row['Vitamin D mg/day AI']),
            'zinc_mg': float(age_row['Zinc mg/day RDI']),
            'omega_3_mg': float(age_row['Omega 3 mg/day UL']),
            'folate_mg': float(age_row['Folate mg/day RDI'])
        }

        gaps = {}
        for nut in nutrient_features:
            intake = totals[nut]
            required = rdi_map[nut]
            gap = intake - required
            gaps[nut] = {
                "intake": round(intake, 2),
                "required": round(required, 2),
                "gap": round(gap, 2),
                "status": "FULFILL" if gap >= 0 else "LACKING"
            }

        # Predict
        X_input = {
            nut: np.log1p(totals[nut]) if nut in log_scaled else totals[nut]
            for nut in nutrient_features
        }
        X_input_df = pd.DataFrame([X_input])
        prediction = int(model.predict(X_input_df)[0])

        # Recommendations
        combo_recs = []
        if prediction == 0 and 'avg_coverage' in df_all_labeled.columns:
            valid_combos = df_all_labeled[
                (df_all_labeled['label'] == 1) &
                (df_all_labeled['avg_coverage'] > 0.8)
            ][['food', 'liquid', 'avg_coverage']].drop_duplicates()
            if not valid_combos.empty:
                sampled = valid_combos.sample(n=min(3, len(valid_combos)))
                combo_recs = sampled.to_dict(orient='records')

        return {
            "prediction": prediction,
            "nutrient_summary": gaps,
            "recommendations": combo_recs
        }

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Server error: {str(e)}")
