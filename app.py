import pandas as pd
from fastapi import FastAPI, Request, UploadFile, Form
from fastapi.responses import HTMLResponse
from fastapi.templating import Jinja2Templates
import io

app = FastAPI()
templates = Jinja2Templates(directory="templates")

@app.get("/", response_class=HTMLResponse)
async def home(request: Request):
    return templates.TemplateResponse("index.html", {
        "request": request,
        "results": [],
        "message": ""
    })

@app.post("/upload", response_class=HTMLResponse)
async def upload_file(request: Request, file: UploadFile, tote_id: str = Form(...)):
    if not file.filename.endswith(".csv"):
        return templates.TemplateResponse("index.html", {
            "request": request,
            "results": [],
            "message": "❌ Please upload a valid CSV file"
        })

    try:
        # Read CSV into pandas DataFrame
        contents = await file.read()
        df = pd.read_csv(io.BytesIO(contents), dtype=str)  # Ensure all data read as string

        # Normalize column names
        df.columns = df.columns.str.strip().str.lower().str.replace(" ", "_")

        # Required columns
        required_cols = ['stock_pick_tote', 'item_nr', 'wms_barcode', 'stock_pick_location', 'idp_stock_pick_user']

        # Keep only existing required columns
        df = df[[col for col in required_cols if col in df.columns]]

        # Check if 'stock_pick_tote' exists
        if 'stock_pick_tote' not in df.columns:
            return templates.TemplateResponse("index.html", {
                "request": request,
                "results": [],
                "message": "❌ Uploaded CSV does not contain 'stock_pick_tote' column"
            })

        # Filter by Tote ID
        df_filtered = df[df['stock_pick_tote'] == tote_id]

        if df_filtered.empty:
            message = f"❌ No results found for Tote ID {tote_id}"
        else:
            message = f"✅ Showing results for Tote ID {tote_id}"

        return templates.TemplateResponse("index.html", {
            "request": request,
            "results": df_filtered.to_dict(orient="records"),
            "message": message
        })

    except Exception as e:
        return templates.TemplateResponse("index.html", {
            "request": request,
            "results": [],
            "message": f"❌ Error processing file: {str(e)}"
        })

