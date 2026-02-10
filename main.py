from fastapi import FastAPI, HTTPException
from typing import List, Dict, Any
import os
import requests
from dotenv import load_dotenv
from math import gcd

load_dotenv()

app = FastAPI()

OFFICIAL_EMAIL = "suryansh3940.beai23@chitkara.edu.in"


# ---------------- HEALTH API ----------------
@app.get("/health")
def health():
    return {
        "is_success": True,
        "official_email": OFFICIAL_EMAIL
    }


# ---------------- HELPER FUNCTIONS ----------------
def fibonacci(n: int) -> List[int]:
    if n < 0:
        raise ValueError("Invalid input")
    a, b = 0, 1
    res = []
    for _ in range(n):
        res.append(a)
        a, b = b, a + b
    return res


def is_prime(n: int) -> bool:
    if n <= 1:
        return False
    for i in range(2, int(n ** 0.5) + 1):
        if n % i == 0:
            return False
    return True


def hcf(nums: List[int]) -> int:
    if not nums:
        raise ValueError("Empty list")
    result = nums[0]
    for n in nums[1:]:
        result = gcd(result, n)
    return result


def lcm(nums: List[int]) -> int:
    if not nums:
        raise ValueError("Empty list")
    result = nums[0]
    for n in nums[1:]:
        result = result * n // gcd(result, n)
    return result

def ask_ai(question: str) -> str:
    api_key = os.getenv("GEMINI_API_KEY")
    if not api_key:
        raise Exception("API key missing")

    url = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-2.5-flash:generateContent?key={api_key}"

    # 🔴 FORCE ONE-WORD ANSWER
    prompt = f"Answer in one word only. {question}"

    payload = {
        "contents": [{
            "parts": [{"text": prompt}]
        }]
    }

    response = requests.post(url, json=payload, timeout=10)
    data = response.json()

    if "candidates" not in data or not data["candidates"]:
        raise Exception(f"AI response error: {data}")

    text = data["candidates"][0]["content"]["parts"][0]["text"]

    # Extra safety
    return text.strip().split()[0]





# ---------------- BFHL API ----------------
@app.post("/bfhl")
def bfhl(payload: Dict[str, Any]):

    if len(payload) != 1:
        raise HTTPException(
            status_code=400,
            detail={
                "is_success": False,
                "error": "Only one key allowed"
            }
        )

    key = list(payload.keys())[0]
    value = payload[key]

    try:
        if key == "fibonacci":
            data = fibonacci(int(value))

        elif key == "prime":
            data = [x for x in value if is_prime(x)]

        elif key == "hcf":
            data = hcf(value)

        elif key == "lcm":
            data = lcm(value)

        elif key == "AI":
            data = ask_ai(value)

        else:
            raise HTTPException(
                status_code=422,
                detail={
                    "is_success": False,
                    "error": "Invalid key"
                }
            )

        return {
            "is_success": True,
            "official_email": OFFICIAL_EMAIL,
            "data": data
        }

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail={
                "is_success": False,
                "error": str(e)
            }
        )
