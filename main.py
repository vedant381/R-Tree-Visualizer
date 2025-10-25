from fastapi import FastAPI, HTTPException
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from rtree import RTree, Point
import json
from api.schemas import PointModel

# Initialize FastAPI app
app = FastAPI()

# In-memory R-Tree instance
tree = RTree()

# Load initial data from the JSON file
try:
    with open("data/sample_points.json", 'r') as f:
        points_data = json.load(f)
    for p in points_data:
        tree.insert(Point(p['x'], p['y']))
except (FileNotFoundError, json.JSONDecodeError):
    # Handle cases where the file doesn't exist or is empty/corrupted
    pass

# API to get the entire tree structure
@app.get("/api/tree")
def get_tree_structure():
    if not tree.root:
        return {"nodes": [], "links": []}
    return tree.to_dict()

# API to add a new point
@app.post("/api/points")
def add_point(point: PointModel):
    try:
        p = Point(point.x, point.y)
        tree.insert(p)
        return {"message": "Point added successfully"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

# API to remove a point
@app.delete("/api/points")
def delete_point(point: PointModel):
    try:
        p = Point(point.x, point.y)
        if tree.remove(p):
            return {"message": "Point removed successfully"}
        else:
            raise HTTPException(status_code=404, detail="Point not found")
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

# Serve the main HTML file and mount static files
@app.get("/")
async def read_index():
    return FileResponse('static/index.html')

app.mount("/", StaticFiles(directory="static"), name="static")
