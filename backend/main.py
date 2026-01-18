"""
Project Celestial - Backend Entry Point
Starts the FastAPI server with Uvicorn.
"""

import uvicorn
import sys
import os

# Ensure package imports work
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from config.settings import get_settings


def main():
    """Ana giriş noktası"""
    settings = get_settings()
    
    print("""
    ╔═══════════════════════════════════════════════╗
    ║     🌌 Project Celestial - Backend            ║
    ║     AI-Powered Particle Control System        ║
    ╚═══════════════════════════════════════════════╝
    """)
    
    print(f"📡 Server başlatılıyor: http://{settings.host}:{settings.port}")
    print(f"📝 API Docs: http://localhost:{settings.port}/docs")
    print(f"🔌 WebSocket: ws://localhost:{settings.port}/ws")
    print("-" * 50)
    
    uvicorn.run(
        "interface.server:app",
        host=settings.host,
        port=settings.port,
        reload=settings.debug,
        log_level="info"
    )


if __name__ == "__main__":
    main()
