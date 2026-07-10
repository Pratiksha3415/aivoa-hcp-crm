import { createSlice, createAsyncThunk } from "@reduxjs/toolkit";
import { api } from "../../api/client";

export const fetchInteractions = createAsyncThunk(
  "interactions/fetch",
  async (hcpId) => {
    return await api.listInteractions(hcpId);
  }
);

export const submitInteraction = createAsyncThunk(
  "interactions/submit",
  async (payload) => {
    return await api.createInteraction(payload);
  }
);

const interactionsSlice = createSlice({
  name: "interactions",
  initialState: {
    items: [],
    status: "idle",
    submitStatus: "idle",
    error: null,
  },
  reducers: {},
  extraReducers: (builder) => {
    builder
      .addCase(fetchInteractions.pending, (state) => {
        state.status = "loading";
      })
      .addCase(fetchInteractions.fulfilled, (state, action) => {
        state.status = "succeeded";
        state.items = action.payload;
      })
      .addCase(fetchInteractions.rejected, (state, action) => {
        state.status = "failed";
        state.error = action.error.message;
      })
      .addCase(submitInteraction.pending, (state) => {
        state.submitStatus = "loading";
      })
      .addCase(submitInteraction.fulfilled, (state, action) => {
        state.submitStatus = "succeeded";
        state.items.unshift(action.payload);
      })
      .addCase(submitInteraction.rejected, (state, action) => {
        state.submitStatus = "failed";
        state.error = action.error.message;
      });
  },
});

export default interactionsSlice.reducer;
