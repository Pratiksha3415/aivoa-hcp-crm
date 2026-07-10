import { createSlice, createAsyncThunk } from "@reduxjs/toolkit";
import { api } from "../../api/client";

export const sendMessage = createAsyncThunk(
  "chat/sendMessage",
  async ({ message, hcpId, sessionId }) => {
    const res = await api.sendChatMessage({
      message,
      hcp_id: hcpId,
      session_id: sessionId,
    });
    return res;
  }
);

const chatSlice = createSlice({
  name: "chat",
  initialState: {
    sessionId: `session-${Date.now()}`,
    messages: [], // { role: 'user' | 'agent', text, toolCalls? }
    status: "idle",
    error: null,
  },
  reducers: {
    addUserMessage(state, action) {
      state.messages.push({ role: "user", text: action.payload });
    },
  },
  extraReducers: (builder) => {
    builder
      .addCase(sendMessage.pending, (state) => {
        state.status = "loading";
      })
      .addCase(sendMessage.fulfilled, (state, action) => {
        state.status = "succeeded";
        state.messages.push({
          role: "agent",
          text: action.payload.reply,
          toolCalls: action.payload.tool_calls,
        });
      })
      .addCase(sendMessage.rejected, (state, action) => {
        state.status = "failed";
        state.error = action.error.message;
        state.messages.push({
          role: "agent",
          text: "Sorry, something went wrong reaching the agent. Please try again.",
        });
      });
  },
});

export const { addUserMessage } = chatSlice.actions;
export default chatSlice.reducer;
