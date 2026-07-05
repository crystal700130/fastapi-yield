from fastapi import FastAPI, UploadFile, File
from fastapi.staticfiles import StaticFiles

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt

import io
import os

app = FastAPI()

# =========================
# Zeabur 網址
# =========================

BASE_URL = "https://20260705fastapitest.zeabur.app"

# =========================
# 建立 static 資料夾
# =========================

if not os.path.exists("static"):
    os.makedirs("static")

# =========================
# 開放 static 圖片存取
# =========================

app.mount(
    "/static",
    StaticFiles(directory="static"),
    name="static"
)

# =========================
# 共用畫圖函式
# =========================

def create_map(
    df,
    value_col,
    title,
    file_name,
    vmin,
    vmax
):

    matrix = np.full(
        (320, 320),
        np.nan
    )

    for _, row in df.iterrows():

        x = int(row["X"])
        y = int(row["Y"])

        matrix[y, x] = row[value_col]

    plt.figure(figsize=(8, 8))

    plt.imshow(
        matrix,
        cmap="rainbow",
        vmin=vmin,
        vmax=vmax
    )

    plt.colorbar()

    plt.title(title)

    save_path = f"static/{file_name}"

    plt.savefig(
        save_path,
        bbox_inches="tight"
    )

    plt.close()

    return f"{BASE_URL}/static/{file_name}"

# =========================
# 首頁
# =========================

@app.get("/")
def home():

    return {
        "message": "Yield Map API Running"
    }

# =========================
# Yield API
# =========================

@app.post("/yield")
async def yieldmap(
    file: UploadFile = File(...)
):

    content = await file.read()

    df = pd.read_csv(
        io.BytesIO(content),
        skiprows=7,
        encoding="cp950"
    )

    # =====================
    # Yield
    # =====================

    total_qty = len(df)

    good_df = df[
        (df["Ir1"] >= 0)
        & (df["Ir1"] <= 0.2)
        & (df["Vf1"] >= 2.2)
        & (df["Vf1"] <= 3.5)
        & (df["Vf2"] >= 2.9)
        & (df["Vf2"] <= 3.3)
    ]

    good_qty = len(good_df)

    yield_value = round(
        good_qty / total_qty * 100,
        2
    )

    # =====================
    # POD MAP
    # =====================

    pod_map = create_map(
        df,
        "Iv2",
        "POD MAP",
        "pod_map.png",
        400,
        1000
    )

    # =====================
    # VF1 MAP
    # =====================

    vf1_map = create_map(
        df,
        "Vf1",
        "VF1 MAP",
        "vf1_map.png",
        2.2,
        3.5
    )

    # =====================
    # VF2 MAP
    # =====================

    vf2_map = create_map(
        df,
        "Vf2",
        "VF2 MAP",
        "vf2_map.png",
        2.8,
        3.3
    )

    # =====================
    # IR1 MAP
    # =====================

    ir1_map = create_map(
        df,
        "Ir1",
        "IR1 MAP",
        "ir1_map.png",
        0,
        0.2
    )

    # =====================
    # 回傳
    # =====================

    return {
        "total_qty": total_qty,
        "good_qty": good_qty,
        "yield": yield_value,
        "pod_map": pod_map,
        "vf1_map": vf1_map,
        "vf2_map": vf2_map,
        "ir1_map": ir1_map
    }