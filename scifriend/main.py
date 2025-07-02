# ---------------------------------------------------------------------------------------------
# 添加项目的 sys path，使得 `uv run main.py` 能够正确运行
# ---------------------------------------------------------------------------------------------
import sys
import os
import time


sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))


# ---------------------------------------------------------------------------------------------
# 运行 Application
# ---------------------------------------------------------------------------------------------
import uvicorn
from loguru import logger

from scifriend.app import create_application
from scifriend.config import settings
from scifriend.config.settings import AppProfileEnum

def main():
    logger.info(settings.model_dump_json())
    
    # 如果是部署环境，则在开始前先 sleep 一会，等待 database 启动就绪
    sleep_time = 5
    if settings.profile == AppProfileEnum.dev:
        sleep_time = 0
    time.sleep(sleep_time)
    
    # 创建 application
    application = create_application()
    
    # 运行 application
    uvicorn.run(
        application,
        host=settings.server.host,
        port=settings.server.port,
        workers=settings.server.workers,
    )


if __name__ == "__main__":
    main()
