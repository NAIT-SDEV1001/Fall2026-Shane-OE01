from fastapi import FastAPI, Body, HTTPException #creates FastAPI object
from fastapi.responses import HTMLResponse #Send HTML to the browser
import csv
from pydantic import BaseModel, Field, ConfigDict

app = FastAPI()#A fastAPI object

#When the browser request the home page(/), call the home function and send its response as HTML
#pages are often called routes
@app.get("/", response_class=HTMLResponse)
def home() -> str:
    return "<h1>Welcome to the UFO Sightings API!</h1>"

def load_data(filepath: str) ->list[dict]:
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

#change get_sightings to return 
#ALL if not query parameter
#Matches for country (if country query parameter)
#Matches for country AND state if both are query parameters
def get_sightings(country: str = "", state: str = "", page: int = 1, per_page: int = 10)->list[dict]:
    #read the CSV file into a list.
    sightings = load_data('data/sightings.csv')    
    
    # if country:
    #     sightings = [sighting for sighting in sightings if sighting['country'].strip().lower() == country.strip().lower()]
    #     if state:
    #         sightings = [sighting for sighting in sightings if sighting['state'].strip().lower() == state.strip().lower()]

    #Change to loop through the data only ONCE using ONE list comprehension
    if country:
        sightings = [sighting for sighting in sightings if sighting["country"].strip().lower() == country.strip().lower() 
                     and (not state or sighting["state"].strip().lower() == state)]
    #paging
    start = (page - 1) * per_page
    end = start + per_page

    # FastAPI sends them as JSON
    return sightings [start:end]#return the list items (dictionaries) from the start index, up to the end index



#create a new route called research_stations that will return all the research stations
@app.get("/research_stations")
def get_research_stations()->list[dict]: 
    return load_data("data/research_stations.csv")


#pydantic is a library that allows us to describe and validate data
#Create a pydantic class for research station
class ResearchStation(BaseModel):
    name: str = Field(min_length=4, max_length=20)
    location: str = Field(min_length=4, max_length=30)
    model_config = ConfigDict(str_strip_whitespace=True)
    capacity: int = Field(ge=1, le=40)#range of 1-40 inclusive

    
#Create a post to add a research station #201 means data post success
@app.post("/add_research_station", status_code = 201)  #Body defines that the param values are coming from JSON
def add_research_station(station:ResearchStation)->dict:
    # if not name or not location:
    #     raise HTTPException(status_code=400, detail = "Name and Location are required")
    with open("data/research_stations.csv", mode = "a", newline="", encoding = "utf-8") as file:
        field_names = ["name","location"]
        writer = csv.DictWriter(file, fieldnames= field_names)
        writer.writerow({"name":station.name,"location":station.location,"capacity":station.capacity})
    return {"message":"Research station added!"}


@app.post('/report_sighting', status_code = 201)
def report_sighting(city: str = Body(default=''), state: str = Body(default=''),country:str = Body(default=''))->dict:
    if not city.strip():
        raise HTTPException(status_code=400, detail="City is required")
    if not state.strip():
        raise HTTPException(status_code=400, detail="State is required")
    if not country.strip():
        raise HTTPException(status_code=400, detail="Country is required")

    with open("data/reported_sightings.csv",mode='a',newline='', encoding = 'utf-8')as file:
        fieldnames = ['city', 'state', 'country']
        writer = csv.DictWriter(file, fieldnames=fieldnames)           
        writer.writerow({'city':city.strip(),'state':state.strip(),'country':country.strip()})

    return {"message": "Sighting has been reported!"}



