import { createSlice } from "@reduxjs/toolkit";

const emptyComplaint = {
  customer_name: "",
  product_name: "",
  strength: "",
  batch_number: "",
  manufacturing_date: "",
  expiry_date: "",
  affected_quantity: "",
  complaint_category: "",
  complaint_description: "",
};

const emptyRisk = {
  severity: "",
  priority: "",
  possible_root_cause: "",
  next_action: "",
  summary: "",
};

const initialState = {
  complaintData: emptyComplaint,
  riskAssessment: emptyRisk,
  pdfName: null,
  saveStatus: "idle", // idle | saving | saved | error
};

const complaintSlice = createSlice({
  name: "complaint",
  initialState,
  reducers: {
    setComplaintData(state, action) {
      state.complaintData = { ...state.complaintData, ...action.payload };
    },
    setRiskAssessment(state, action) {
      state.riskAssessment = { ...state.riskAssessment, ...action.payload };
    },
    setField(state, action) {
      const { field, value } = action.payload;
      if (field in state.complaintData) state.complaintData[field] = value;
      if (field in state.riskAssessment) state.riskAssessment[field] = value;
    },
    setPdfName(state, action) {
      state.pdfName = action.payload;
    },
    setSaveStatus(state, action) {
      state.saveStatus = action.payload;
    },
    resetComplaint(state) {
      state.complaintData = emptyComplaint;
      state.riskAssessment = emptyRisk;
      state.pdfName = null;
      state.saveStatus = "idle";
    },
  },
});

export const {
  setComplaintData,
  setRiskAssessment,
  setField,
  setPdfName,
  setSaveStatus,
  resetComplaint,
} = complaintSlice.actions;

export default complaintSlice.reducer;
