# Template API: list and load (async).
from pathlib import Path
from fastapi import APIRouter, HTTPException
import aiofiles
import asyncio
import json

BASE_DIR = Path(__file__).resolve().parent.parent
TEMPLATES_DIR = BASE_DIR / "storage" / "templates"

router = APIRouter()


# Dir listing is sync; running in thread to avoid blocking.
def _list_templates_sync():
    if not TEMPLATES_DIR.exists():
        return []
    return [
        {"id": p.stem, "name": p.stem}
        for p in TEMPLATES_DIR.iterdir()
        if p.suffix.lower() == ".json"
    ]


@router.get("")
async def list_templates():
    return await asyncio.to_thread(_list_templates_sync)


@router.get("/{template_id}")
async def get_template(template_id: str):
    if ".." in template_id or "/" in template_id or "\\" in template_id:
        raise HTTPException(status_code=400, detail="Invalid template id")
    path = TEMPLATES_DIR / f"{template_id}.json"
    if not path.exists():
        raise HTTPException(status_code=404, detail="Template not found")
    async with aiofiles.open(path, "r") as f:
        return json.loads(await f.read())
