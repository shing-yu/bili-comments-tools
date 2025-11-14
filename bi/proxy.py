import fastapi
import httpx
from fastapi.middleware.cors import CORSMiddleware
import time

app = fastapi.FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/api")
async def get_data(oid: int, type: int):
    """通过代理获取B站评论数量数据以绕过CORS限制"""
    API_URL = "https://api.bilibili.com/x/v2/reply/count"
    
    async with httpx.AsyncClient() as client:
        try:
            response = await client.get(
                API_URL,
                params={"oid": oid, "type": type},
                headers={
                    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/58.0.3029.110 Safari/537.3"
                },
                timeout=10
            )
            response.raise_for_status()
            data = response.json()
            data["time"] = int(time.time()) * 1000  # 添加时间戳
            return data
        except httpx.HTTPError as e:
            return {"error": str(e)}
        
if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)