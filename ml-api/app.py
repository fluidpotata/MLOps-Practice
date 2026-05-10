import io
import os
import uuid
import hashlib

import redis
import numpy as np
import mysql.connector

from PIL import Image

from fastapi import (
    FastAPI,
    UploadFile,
    File,
    Form,
    Request,
    Response
)
from fastapi.middleware.cors import CORSMiddleware

import torch
import torch.nn as nn

from torchvision import transforms


class MNISTModel(nn.Module):

    def __init__(self):
        super().__init__()

        self.flatten = nn.Flatten()

        self.net = nn.Sequential(
            nn.Linear(28 * 28, 128),
            nn.ReLU(),
            nn.Linear(128, 10)
        )

    def forward(self, x):

        x = self.flatten(x)

        return self.net(x)


app = FastAPI()
app.add_middleware(
    CORSMiddleware,

    allow_origins=[
        "http://localhost:3000"
    ],

    allow_credentials=True,

    allow_methods=["*"],

    allow_headers=["*"],
)


device = torch.device(
    "cuda" if torch.cuda.is_available() else "cpu"
)

if torch.cuda.is_available():

    DEVICE_NAME = torch.cuda.get_device_name(0)

else:

    DEVICE_NAME = "cpu"

print("Using device:", DEVICE_NAME)


model = MNISTModel().to(device)

model.load_state_dict(
    torch.load(
        "mnist_model.pth",
        map_location=device
    )
)

model.eval()


r = redis.Redis(
    host=os.getenv("REDIS_HOST"),
    port=6379,
    decode_responses=True
)


db = mysql.connector.connect(
    host=os.getenv("MYSQL_HOST"),
    user=os.getenv("MYSQL_USER"),
    password=os.getenv("MYSQL_PASSWORD"),
    database=os.getenv("MYSQL_DB")
)

cursor = db.cursor()


transform = transforms.Compose([
    transforms.Grayscale(),
    transforms.Resize((28, 28)),
    transforms.ToTensor()
])


def preprocess(image_bytes):

    image = Image.open(
        io.BytesIO(image_bytes)
    )

    image = transform(image)

    # invert colors
    image = 1 - image

    image = image.unsqueeze(0)

    return image.to(device)


def get_session_id(request: Request):

    return request.cookies.get("session_id")


def get_username(session_id):

    if not session_id:
        return None

    return r.get(f"session:{session_id}")


@app.post("/register")
async def register_user(
    response: Response,
    username: str = Form(...)
):

    session_id = str(uuid.uuid4())

    redis_key = f"session:{session_id}"

    r.set(redis_key, username)

    response.set_cookie(
        key="session_id",
        value=session_id,
        httponly=True
    )

    return {
        "message": "user registered",
        "username": username,
        "session_id": session_id
    }


@app.post("/predict")
async def predict(
    request: Request,
    file: UploadFile = File(...)
):

    session_id = get_session_id(request)

    username = get_username(session_id)

    if not username:

        return {
            "error": "username_required",
            "message": (
                "Register first using "
                "POST /register"
            )
        }

    image_bytes = await file.read()

    image_hash = hashlib.sha256(
        image_bytes
    ).hexdigest()

    cursor.execute(
        """
        SELECT prediction, device_used
        FROM predictions
        WHERE image_hash=%s
        """,
        (image_hash,)
    )

    cached = cursor.fetchone()

    if cached:

        return {
            "cached": True,
            "username": username,
            "session_id": session_id,
            "prediction": cached[0],
            "device_used": cached[1]
        }

    image_tensor = preprocess(image_bytes)

    with torch.no_grad():

        outputs = model(image_tensor)

        prediction = int(
            torch.argmax(outputs, dim=1).item()
        )

    cursor.execute(
        """
        INSERT INTO predictions
        (
            session_id,
            username,
            image_hash,
            prediction,
            device_used
        )
        VALUES (%s, %s, %s, %s, %s)
        """,
        (
            session_id,
            username,
            image_hash,
            prediction,
            DEVICE_NAME
        )
    )

    db.commit()

    return {
        "cached": False,
        "username": username,
        "session_id": session_id,
        "prediction": prediction,
        "device_used": DEVICE_NAME
    }


@app.get("/me")
async def me(request: Request):

    session_id = get_session_id(request)

    username = get_username(session_id)

    if not username:

        return {
            "authenticated": False
        }

    return {
        "authenticated": True,
        "username": username,
        "session_id": session_id
    }