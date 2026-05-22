"""
ClearCut — background remover API.

A tiny FastAPI service that strips the background from an uploaded image
using rembg (U2Net) entirely on-device — no external API, no per-image cost.
"""
from __future__ import annotations

import io
import secrets
from contextlib import asynccontextmanager

from fastapi import FastAPI, File, HTTPException, Query, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import Response
from PIL import Image
from rembg import new_session, remove
from sqlmodel import select

from db import Unlock, UsageEvent, _utcnow, get_session, init_db


@asynccontextmanager
async def lifespan(app: FastAPI):
    init_db()  # create tables on startup
    yield


app = FastAPI(title="ClearCut API", version="0.2.0", lifespan=lifespan)

# Allow the Nuxt dev server (and a couple of common ports) to call us.
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:3000",
        "http://127.0.0.1:3000",
    ],
    allow_methods=["*"],
    allow_headers=["*"],
    expose_headers=["X-Tier"],
)

# Load the model once at startup and reuse the session for every request —
# this is what keeps subsequent removals fast.
_session = new_session("u2net")

MAX_BYTES = 10 * 1024 * 1024  # 10 MB upload cap
ALLOWED_TYPES = {"image/png", "image/jpeg", "image/jpg", "image/webp"}
PREVIEW_HEIGHT = 144  # free tier: low-res preview only


def _downscale(png_bytes: bytes, height: int) -> bytes:
    """Shrink a transparent PNG to `height` px tall, preserving aspect + alpha."""
    im = Image.open(io.BytesIO(png_bytes)).convert("RGBA")
    if im.height > height:
        width = max(1, round(im.width * height / im.height))
        im = im.resize((width, height), Image.LANCZOS)
    out = io.BytesIO()
    im.save(out, format="PNG")
    return out.getvalue()


@app.get("/api/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


@app.post("/api/checkout")
def checkout() -> dict[str, str]:
    """STUB payment. Pretends a charge succeeded and persists an unlock token.

    Replace the body with: create a Stripe Checkout/PaymentIntent, then write
    this row from the webhook once payment is confirmed.
    """
    unlock = Unlock(token=secrets.token_urlsafe(16))
    with get_session() as s:
        s.add(unlock)
        s.commit()
        s.refresh(unlock)
    return {"token": unlock.token, "amount": unlock.amount, "currency": unlock.currency}


@app.post("/api/remove-bg")
async def remove_bg(
    file: UploadFile = File(...),
    tier: str = Query("preview", pattern="^(preview|full)$"),
    token: str | None = Query(None),
) -> Response:
    if file.content_type not in ALLOWED_TYPES:
        raise HTTPException(415, f"Unsupported type: {file.content_type}")

    data = await file.read()
    if len(data) > MAX_BYTES:
        raise HTTPException(413, "Image exceeds the 10 MB limit.")

    try:
        # Validate it really is an image before handing it to the model.
        Image.open(io.BytesIO(data)).verify()
    except Exception:
        raise HTTPException(400, "File is not a valid image.")

    cutout = remove(data, session=_session)  # full-res transparent PNG bytes

    if tier == "full":
        with get_session() as s:
            unlock = s.exec(
                select(Unlock).where(Unlock.token == token)
            ).first() if token else None
            if not unlock or unlock.used_at is not None:
                raise HTTPException(402, "Payment required for full-quality export.")
            # Single-use: burn the token now that we're serving full-res.
            unlock.used_at = _utcnow()
            s.add(unlock)
            s.add(UsageEvent(kind="full"))
            s.commit()
        return Response(cutout, media_type="image/png", headers={"X-Tier": "full"})

    # Free tier: hand back a low-res preview only.
    preview = _downscale(cutout, PREVIEW_HEIGHT)
    with get_session() as s:
        s.add(UsageEvent(kind="preview"))
        s.commit()
    return Response(preview, media_type="image/png", headers={"X-Tier": "preview"})
