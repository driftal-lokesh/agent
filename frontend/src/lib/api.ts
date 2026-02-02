/**
 * API client for communicating with the URL Generator Agent backend.
 */

// In production, use relative URLs. In development, use the env var or default to localhost
const API_BASE_URL = import.meta.env.VITE_API_URL || 
  (import.meta.env.PROD ? '' : 'http://localhost:8000');

interface ChatResponse {
  response: string;
  chat_id: string;
}

/**
 * Send a message to the chat agent and get a response.
 */
export async function sendMessage(chatId: string, message: string, isNewChat: boolean = false): Promise<string> {
  const response = await fetch(`${API_BASE_URL}/api/chat`, {
    method: 'POST',
    headers: {
      'Content-Type': 'application/json',
    },
    body: JSON.stringify({
      chat_id: chatId,
      message: message,
      is_new_chat: isNewChat,
    }),
  });

  if (!response.ok) {
    const errorData = await response.json().catch(() => ({}));
    throw new Error(errorData.detail || `Failed to send message: ${response.statusText}`);
  }

  const data: ChatResponse = await response.json();
  return data.response;
}
