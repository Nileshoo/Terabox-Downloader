import datetime
from pymongo import MongoClient
from config import MONGO_URI, DAILY_LIMIT

class Database:
    def __init__(self, uri):
        self.client = MongoClient(uri)
        self.db = self.client['terabox_bot']
        self.users = self.db['users']

    def add_user(self, user_id):
        if not self.users.find_one({'_id': user_id}):
            self.users.insert_one({
                '_id': user_id,
                'join_date': datetime.datetime.now(),
                'daily_requests': 0,
                'last_request_date': datetime.datetime.now().date().isoformat(),
                'is_premium': False,
                'premium_expiry': None
            })

    def check_user(self, user_id):
        return self.users.find_one({'_id': user_id})

    def get_daily_usage(self, user_id):
        user = self.users.find_one({'_id': user_id})
        if not user:
            self.add_user(user_id)
            return 0
        
        today = datetime.datetime.now().date().isoformat()
        if user.get('last_request_date') != today:
            # Reset if new day
            self.users.update_one(
                {'_id': user_id},
                {'$set': {'daily_requests': 0, 'last_request_date': today}}
            )
            return 0
        
        return user.get('daily_requests', 0)

    def update_usage(self, user_id):
        self.users.update_one(
            {'_id': user_id},
            {'$inc': {'daily_requests': 1}}
        )

    def check_premium(self, user_id):
        user = self.users.find_one({'_id': user_id})
        if not user:
            return False
        
        if user.get('is_premium'):
            expiry = user.get('premium_expiry')
            if expiry:
                if isinstance(expiry, str):
                    expiry = datetime.datetime.fromisoformat(expiry)
                if expiry > datetime.datetime.now():
                    return True
                else:
                    # Expired
                    self.users.update_one(
                        {'_id': user_id},
                        {'$set': {'is_premium': False, 'premium_expiry': None}}
                    )
                    return False
            return True # Permanent premium if no expiry? Or just error. Assuming valid expiry.
        return False

    def add_premium(self, user_id, days):
        expiry = datetime.datetime.now() + datetime.timedelta(days=days)
        self.users.update_one(
            {'_id': user_id},
            {'$set': {
                'is_premium': True, 
                'premium_expiry': expiry.isoformat()
            }},
            upsert=True
        )

# Initialize global db instance (will be used in bot.py)
# We need to handle the case where MONGO_URI is not set yet
db = None
if MONGO_URI:
    try:
        db = Database(MONGO_URI)
    except Exception as e:
        print(f"Failed to connect to MongoDB: {e}")
