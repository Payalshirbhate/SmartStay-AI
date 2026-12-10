import axios from "axios";

const api = axios.create({
  baseURL: import.meta.env.VITE_API_URL,
  timeout: 240000,
  headers: {
    "Content-Type": "application/json",
  },
});

export const sendMessage = async (
  message,
  sessionId,
  clientId
) => {
  const response = await api.post("/chat", {
    message: message,
    session_id: sessionId,
    client_id: clientId,
  });

  return response.data;
};

export const getChatSessions = async (clientId) => {
  const response = await api.get("/chats", {
    params: {
      client_id: clientId,
    },
  });

  return response.data;
};

export const getChatSession = async (
  sessionId,
  clientId
) => {
  const response = await api.get(
    `/chats/${sessionId}`,
    {
      params: {
        client_id: clientId,
      },
    }
  );

  return response.data;
};

export const deleteChatSession = async (
  sessionId,
  clientId
) => {
  const response = await api.delete(
    `/chats/${sessionId}`,
    {
      params: {
        client_id: clientId,
      },
    }
  );

  return response.data;
};

export default api;