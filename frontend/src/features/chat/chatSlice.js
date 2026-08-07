import { createSlice } from "@reduxjs/toolkit";

const initialState = {
  messages: [
    {
      role: "assistant",
      text: "Ready to process new complaints. You can paste the raw email from the customer, or upload a PDF of the complaint report. I will extract the data and run the initial risk assessment.",
    },
  ],
  isProcessing: false,
};

const chatSlice = createSlice({
  name: "chat",
  initialState,
  reducers: {
    addMessage(state, action) {
      state.messages.push(action.payload);
    },
    setProcessing(state, action) {
      state.isProcessing = action.payload;
    },
    resetChat(state) {
      state.messages = initialState.messages;
      state.isProcessing = false;
    },
  },
});

export const { addMessage, setProcessing, resetChat } = chatSlice.actions;
export default chatSlice.reducer;
