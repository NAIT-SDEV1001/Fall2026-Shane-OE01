from fastapi import FastAPI #creates FastAPI object
from fastapi.responses import HTMLResponse #Send HTML to the browser
import csv

app = FastAPI()#A fastAPI object

#When the browser request the home page(/), call the home function and send its response as HTML
#pages are often called routes
@app.get("/", response_class=HTMLResponse)
def home() -> str:
    return "<h1>Welcome to the UFO Sightings API!</h1>"

def load_ufo_data(filepath: str) ->list[dict]:
    sightings =[]
    with open(filepath,mode = 'r', encoding='utf-8') as file:
        reader = csv.DictReader(file)
        for row in reader:
            sightings.append(row)
        return sightings

@app.get("/ufo_sightings")
# def get_sightings()->list[dict]:
#     return  load_ufo_data('data/sightings.csv')

# FastAPI sends the list of dictionaries back as a JSON list

#change get_sightings so if a query param is provided it is used in a search. We will code one for country

#if there is a country in the url it populates country param, otherwise it remains ""
def get_sightings(country: str = "")->list[dict]:
    #read the CSV file into a list.
    sightings = load_ufo_data('data/sightings.csv')    
    
    if country:
        sightings = [sighting for sighting in sightings if sighting['country'].strip().lower() == country.strip().lower()]
    # FastAPI sends them as JSON
    return sightings


