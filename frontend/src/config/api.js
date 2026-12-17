/**
 * API配置文件
 * 包含API基础URL和AI问答功能所需的API参数
 */

// API基础URL配置
export const apiConfig = {
  // 后端API基础URL
  baseURL: 'http://127.0.0.1:8000',
}

// AI 问答不再直连大模型（key 放在后端 config/ai_conf.py，前端看不到）
// 前端只调自己的后端接口：POST /api/ai/chat
export const aiChatConfig = {
  apiEndpoint: `${apiConfig.baseURL}/api/ai/chat`,
}
