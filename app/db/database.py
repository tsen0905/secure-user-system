import logging
from motor.motor_asyncio import AsyncIOMotorClient
from beanie import init_beanie
from app.core.config import settings
from app.models.user import User

logger = logging.getLogger(__name__)

async def init_db():
    try:
        # 設定 5 秒連線超時，避免 MongoDB 沒開時程式無限等待
        client = AsyncIOMotorClient(
            settings.MONGODB_URI,
            serverSelectionTimeoutMS=5000
        )
        
        # 檢查連線是否成功
        await client.admin.command('ping')
        
        await init_beanie(
            database=client[settings.MONGODB_DB_NAME],
            document_models=[User]
        )
        logger.info("✅ 成功連線至 MongoDB 並初始化 Beanie")
    except Exception as e:
        logger.error(f"❌ MongoDB 連線失敗: {e}")
        # 在開發階段，如果資料庫沒開，我們拋出異常讓容器重啟或報錯
        raise e
