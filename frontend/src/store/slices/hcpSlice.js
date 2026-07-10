import { createSlice, createAsyncThunk } from "@reduxjs/toolkit";
import { api } from "../../api/client";

export const fetchHCPs = createAsyncThunk("hcps/fetch", async () => {
  return await api.listHCPs();
});

const hcpSlice = createSlice({
  name: "hcps",
  initialState: {
    items: [],
    selectedId: null,
    status: "idle",
    error: null,
  },
  reducers: {
    selectHCP(state, action) {
      state.selectedId = action.payload;
    },
  },
  extraReducers: (builder) => {
    builder
      .addCase(fetchHCPs.pending, (state) => {
        state.status = "loading";
      })
      .addCase(fetchHCPs.fulfilled, (state, action) => {
        state.status = "succeeded";
        state.items = action.payload;
        if (!state.selectedId && action.payload.length) {
          state.selectedId = action.payload[0].id;
        }
      })
      .addCase(fetchHCPs.rejected, (state, action) => {
        state.status = "failed";
        state.error = action.error.message;
      });
  },
});

export const { selectHCP } = hcpSlice.actions;
export default hcpSlice.reducer;
