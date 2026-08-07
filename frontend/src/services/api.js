import axios from "axios";

const API_BASE_URL = import.meta.env.VITE_API_URL || "http://localhost:8000/api";

const client = axios.create({ baseURL: API_BASE_URL });

export async function sendChatMessage(message, currentState, currentRisk) {
  const { data } = await client.post("/chat", {
    message,
    current_state: currentState,
    current_risk: currentRisk,
  });
  return data; // { reply, complaint_data, risk_assessment }
}

export async function uploadComplaintPdf(file) {
  const formData = new FormData();
  formData.append("file", file);
  const { data } = await client.post("/upload-pdf", formData, {
    headers: { "Content-Type": "multipart/form-data" },
  });
  return data;
}

export async function saveComplaint(complaintData, riskAssessment, pdfName) {
  const { data } = await client.post("/complaints", {
    complaint_data: complaintData,
    risk_assessment: riskAssessment,
    pdf_name: pdfName,
  });
  return data;
}

export async function fetchComplaints() {
  const { data } = await client.get("/complaints");
  return data;
}
