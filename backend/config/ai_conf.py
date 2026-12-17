import os

# ============================================================
# 大模型配置（智谱 BigModel，OpenAI 兼容格式的接口）
# 真实 key 不要写进代码：通过环境变量 AI_API_KEY 提供
#   PowerShell:  $env:AI_API_KEY = "你的key"
# ============================================================
AI_BASE_URL = os.getenv("AI_BASE_URL", "https://open.bigmodel.cn/api/paas/v4")
AI_API_KEY = os.getenv("AI_API_KEY", "")
AI_MODEL = os.getenv("AI_MODEL", "glm-5.3-flashx")
