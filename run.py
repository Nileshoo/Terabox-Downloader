import uvicorn
import os
import shutil

if __name__ == "__main__":
    # Check if .env exists, if not copy from example
    if not os.path.exists(".env"):
        print("⚠️ .env file not found. Using environment variables from host.")
    
    # Get port from environment (Render/Railway provides PORT env var)
    port = int(os.getenv("PORT", "8000"))
    host = os.getenv("HOST", "0.0.0.0")
    
    print(f"🚀 Starting TeraBox Bot & Server on {host}:{port}...")
    print("📝 Make sure your environment variables are set correctly!")
    
    # Run the server
    # reload=False for production (more stable)
    uvicorn.run("server.main:app", host=host, port=port, reload=False)

