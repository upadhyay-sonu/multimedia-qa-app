import { createSlice, createAsyncThunk } from '@reduxjs/toolkit';
import { filesApi } from '../api/filesApi';

export const fetchFiles = createAsyncThunk('files/fetchFiles', async (_, { rejectWithValue }) => {
  try {
    const response = await filesApi.getFiles();
    return response.data;
  } catch (error) {
    return rejectWithValue(error.response?.data);
  }
});

const filesSlice = createSlice({
  name: 'files',
  initialState: {
    items: [],
    loading: false,
    error: null,
  },
  reducers: {
    addFile(state, action) {
      state.items.unshift(action.payload);
    },
    updateFileStatus(state, action) {
      const { id, status, error_message } = action.payload;
      const file = state.items.find(f => f.id === id);
      if (file) {
        file.status = status;
        if (error_message) file.error_message = error_message;
      }
    },
    removeFile(state, action) {
      state.items = state.items.filter(f => f.id !== action.payload);
    }
  },
  extraReducers: (builder) => {
    builder
      .addCase(fetchFiles.pending, (state) => { state.loading = true; })
      .addCase(fetchFiles.fulfilled, (state, action) => {
        state.loading = false;
        state.items = action.payload;
      })
      .addCase(fetchFiles.rejected, (state, action) => {
        state.loading = false;
        state.error = action.payload;
      });
  },
});

export const { addFile, updateFileStatus, removeFile } = filesSlice.actions;
export default filesSlice.reducer;
