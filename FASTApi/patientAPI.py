from fastapi import FastAPI, Path, HTTPException, Query
from fastapi.responses import JSONResponse
from pydantic import BaseModel, EmailStr, Field, computed_field
from typing import Annotated, Optional, Literal
import json

class update_Patient(BaseModel):
    name: Annotated[Optional[str], Field(None, description="The name of the patient", example="John Doe")] 
    gender: Annotated[Optional[Literal["Male", "Female"]], Field(None, description="The gender of the patient", example="Male")]
    city: Annotated[Optional[str], Field(None, description="The city of the patient", example="New York")]
    age: Annotated[Optional[int], Field(None, gt=0, lt=120, description="Age must be greater than 0 and less than 120")]
    height: Annotated[Optional[float], Field(None, gt=0, description="Height must be greater than 0")]
    weight: Annotated[Optional[float], Field(None, gt=0, description="Weight must be greater than 0")]

class Patient(BaseModel):
    id: Annotated[str, Field(..., description="The unique ID of the patient", example="P001")]
    name: Annotated[str, Field(..., description="The name of the patient", example="John Doe")] 
    gender: Annotated[Literal["Male", "Female"], Field(..., description="The gender of the patient", example="Male")]
    city: Annotated[str, Field(..., description="The city of the patient", example="New York")]
    age: Annotated[int, Field(..., gt=0, lt=120, description="Age must be greater than 0 and less than 120")]
    height: Annotated[float, Field(..., gt=0, description="Height must be greater than 0")]
    weight: Annotated[float, Field(..., gt=0, description="Weight must be greater than 0")]

    @computed_field
    @property
    def BMI(self) -> float:
        if self.height > 0 and self.weight > 0:
            return self.weight / (self.height ** 2)
        return 0.0
    
    @computed_field
    @property
    def verdict(self) -> str:
        bmi = self.BMI
        if bmi < 18.5:
            return "Underweight"
        elif 18.5 <= bmi < 24.9:
            return "Normal weight"
        elif 25 <= bmi < 29.9:
            return "Overweight"
        else:
            return "Obesity"

app = FastAPI()

def load_data():
    with open("patients.json", "r") as file:
        data = file.read()

    return data

def save_data(data):
    with open("patients.json", "w") as file:
        json.dump(data, file, indent=4)
    

@app.get("/")
def hello_world():
    return {"message": "Patient Management API is running!"}

@app.get("/about")
def about():
    return {"message": "Fully working FastAPI application for managing patient data."}

@app.get("/view_patients")
def view_patients():
    data = load_data()
    return {"patients": data}

@app.get("/view_patient/sort")
def view_patient_sort(sort_by: str = Query(..., description="The field to sort patients by", example="name"), Order: str = Query(default="asc", description="The order of sorting (asc or desc)", example="asc")):
    print(f"Sorting patients by {sort_by} in {Order} order")
    valid_fields = ['name','height','weight','BMI']

    if sort_by not in valid_fields:
        raise HTTPException(status_code=400, detail=f"Invalid sort field: {sort_by}. Valid fields are: {', '.join(valid_fields)}")

    if Order not in ["asc", "desc"]:
        raise HTTPException(status_code=400, detail=f"Invalid order: {Order}. Valid orders are: asc, desc")
    
    data = load_data()
    patients = json.loads(data)

    sorted_patients = sorted(patients, key=lambda x: x[sort_by], reverse=(Order == "desc"))
    
    return {"sorted_patients": sorted_patients}


@app.get("/view_patient/{patient_id}")
def view_patient(patient_id: str = Path(..., description="The ID of the patient to retrieve",example="1")):
    data = load_data()
    patients = json.loads(data)
    patient = next((p for p in patients if p["id"] == patient_id), None)

    if patient:
        return {"patient": patient}
    else:
        raise HTTPException(status_code=404, detail=f"Patient with ID {patient_id} not found.")

@app.post("/add_patient")
def add_patient(patient: Patient):
    data = load_data()

    if data.strip():
        patients = json.loads(data)
        if any(p["id"] == patient.id for p in patients):
            raise HTTPException(status_code=400, detail=f"Patient with ID {patient.id} already exists.")
    else:
        patients = []

    
    patients.append(patient.model_dump())
    
    save_data(patients)

    return JSONResponse(status_code=201, content={"message": f"Patient with ID {patient.id} added successfully."})

@app.put("/update_patient/{patient_id}")
def update_patient(patient_id: str, updated_patient: update_Patient):
    data = load_data()
    patients = json.loads(data)

    existing_patient = next((p for p in patients if p["id"] == patient_id), None)
    if existing_patient:
        for field, value in updated_patient.model_dump(exclude_unset=True).items():
            existing_patient[field] = value
        
        updated_patient = Patient(**existing_patient)  # Validate the updated patient data using the Patient model, calculate BMI and verdict, and update the existing_patient dictionary with the computed values.
        print(f"Updated patient data: {updated_patient.model_dump()}")  # Print the updated patient data for debugging purposes.
        
        patient_index = patients.index(existing_patient)
        patients[patient_index] = updated_patient.model_dump()
         
        save_data(patients) 
        return {"message": f"Patient with ID {patient_id} updated successfully."}
    else:
        raise HTTPException(status_code=404, detail=f"Patient with ID {patient_id} not found.")

@app.delete("/delete_patient/{patient_id}")
def delete_patient(patient_id: str):
    data = load_data()
    patients = json.loads(data)

    existing_patient = next((p for p in patients if p["id"] == patient_id), None)
    if existing_patient:
        patients.remove(existing_patient)
        save_data(patients)
        return {"message": f"Patient with ID {patient_id} deleted successfully."}
    else:
        raise HTTPException(status_code=404, detail=f"Patient with ID {patient_id} not found.")