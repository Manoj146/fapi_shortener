from fastapi import APIRouter, Depends, HTTPException,UploadFile,File
from sqlalchemy.orm import Session
from .schemas import URLCreate, URLResponse, URLUpdate
from .models import URL
from .database import get_db
from .auth import get_current_user
from . import utils
from cachetools import TTLCache
import pandas as pd
from fastapi.responses import StreamingResponse
import io


router = APIRouter(prefix='/urls',tags=["URLs"])
cache = TTLCache(maxsize=100, ttl=300)

# Create Short URL
@router.post("/shorten", response_model=URLResponse)
def create_url(data: URLCreate, db: Session = Depends(get_db), user=Depends(get_current_user)):
    short_code = utils.generate_code()
    new_url = URL(original_url=data.original_url, short_code=short_code,
                  alias=data.alias, expiry=data.expiry, password=data.password,
                  owner_id=user.id)
    db.add(new_url)
    db.commit()
    db.refresh(new_url)
    cache[short_code] = new_url.original_url
    return new_url

# Redirect
@router.get("/{short_code}")
def redirect(short_code: str, db: Session = Depends(get_db)):
    if short_code in cache:
        return {"redirect_to": cache[short_code]}

    url = db.query(URL).filter(URL.short_code == short_code, URL.is_deleted == False).first()
    if not url:
        raise HTTPException(status_code=404, detail="URL not found")
    cache[short_code] = url.original_url
    return {"redirect_to": url.original_url}

# Update
@router.put("/{id}", response_model=URLResponse)
def update_url(id: int, data: URLUpdate, db: Session = Depends(get_db), user=Depends(get_current_user)):
    url = db.query(URL).filter(URL.id == id, URL.owner_id == user.id).first()
    if not url:
        raise HTTPException(status_code=404, detail="Not found")
    for key, value in data.dict(exclude_unset=True).items():
        setattr(url, key, value)
    db.commit()
    db.refresh(url)
    return url

# Soft delete
@router.delete("/{id}")
def delete_url(id: int, db: Session = Depends(get_db), user=Depends(get_current_user)):
    url = db.query(URL).filter(URL.id == id, URL.owner_id == user.id).first()
    if not url:
        raise HTTPException(status_code=404, detail="Not found")
    url.is_deleted = True
    db.commit()
    return {"msg": "URL soft deleted. Can be recovered."}



# ----------------- Bulk Operations ----------------- #

# Export all user URLs as CSV
@router.get("/export/csv")
def export_urls(db: Session = Depends(get_db), user=Depends(get_current_user)):
    urls = db.query(URL).filter(URL.owner_id == user.id).all()
    if not urls:
        raise HTTPException(status_code=404, detail="No URLs found")
    
    # Convert to DataFrame
    data = [{
        "id": u.id,
        "original_url": u.original_url,
        "short_code": u.short_code,
        "alias": u.alias,
        "expiry": u.expiry,
        "is_deleted": u.is_deleted
    } for u in urls]

    df = pd.DataFrame(data)
    
    # Save to CSV in memory
    stream = io.StringIO()
    df.to_csv(stream, index=False)
    response = StreamingResponse(iter([stream.getvalue()]),
                                 media_type="text/csv")
    response.headers["Content-Disposition"] = "attachment; filename=urls.csv"
    return response


# Import URLs from CSV
@router.post("/import/csv")
def import_urls(file: UploadFile = File(...), db: Session = Depends(get_db), user=Depends(get_current_user)):
    try:
        df = pd.read_csv(file.file)
    except Exception:
        raise HTTPException(status_code=400, detail="Invalid CSV format")
    
    for _, row in df.iterrows():
        short_code = utils.generate_code()
        url = URL(
            original_url=row["original_url"],
            short_code=short_code,
            alias=row.get("alias"),
            expiry=row.get("expiry"),
            owner_id=user.id
        )
        db.add(url)
    db.commit()
    
    return {"msg": f"Imported {len(df)} URLs"}