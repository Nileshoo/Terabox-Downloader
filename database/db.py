import motor.motor_asyncio
from config import config

class Database:
    client: motor.motor_asyncio.AsyncIOMotorClient = None
    db = None

    def connect(self):
        if not config.MONGO_URI:
            return
        self.client = motor.motor_asyncio.AsyncIOMotorClient(config.MONGO_URI)
        self.db = self.client[config.DATABASE_NAME]

    def close(self):
        if self.client:
            self.client.close()

db = Database()
