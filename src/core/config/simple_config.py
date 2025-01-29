# Simple configuration without external dependencies
import os

# Medical specialties list
MEDICAL_SPECIALTIES = [
    "Internal Medicine",
    "Family Medicine",
    "Pediatrics",
    "Emergency Medicine",
    "Anesthesiology",
    "Radiology",
    "Pathology",
    "Psychiatry",
    "Neurology",
    "Cardiology",
    "Gastroenterology",
    "Pulmonology",
    "Endocrinology",
    "Rheumatology",
    "Oncology",
    "Hematology",
    "Nephrology",
    "Infectious Diseases",
    "Dermatology",
    "Ophthalmology",
    "Otolaryngology",
    "Orthopedic Surgery",
    "General Surgery",
    "Neurosurgery",
    "Plastic Surgery",
    "Urology",
    "Obstetrics and Gynecology",
    "Radiation Oncology",
    "Physical Medicine and Rehabilitation",
    "Allergy and Immunology"
]

# US States list
US_STATES = [
    "AL", "AK", "AZ", "AR", "CA", "CO", "CT", "DE", "FL", "GA",
    "HI", "ID", "IL", "IN", "IA", "KS", "KY", "LA", "ME", "MD",
    "MA", "MI", "MN", "MS", "MO", "MT", "NE", "NV", "NH", "NJ",
    "NM", "NY", "NC", "ND", "OH", "OK", "OR", "PA", "RI", "SC",
    "SD", "TN", "TX", "UT", "VT", "VA", "WA", "WV", "WI", "WY"
]

# Insurance networks
INSURANCE_NETWORKS = [
    "Aetna",
    "Anthem",
    "Blue Cross Blue Shield",
    "Cigna",
    "Humana",
    "United Healthcare",
    "Kaiser Permanente",
    "Molina Healthcare",
    "Centene",
    "WellCare",
    "Medicare",
    "Medicaid"
]

# Common hospital chains
HOSPITAL_AFFILIATIONS = [
    "HCA Healthcare",
    "CommonSpirit Health",
    "Ascension",
    "Kaiser Foundation Hospitals",
    "NYU Langone Hospitals",
    "Cleveland Clinic",
    "Mayo Clinic",
    "Johns Hopkins Hospital",
    "Massachusetts General Hospital",
    "Cedars-Sinai Medical Center",
    "Houston Methodist",
    "Scripps Health",
    "Northwell Health",
    "Intermountain Healthcare",
    "Adventist Health System"
]

# Simple settings class
class Settings:
    synthetic_data_count = 200

settings = Settings()