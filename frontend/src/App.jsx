import { useState } from "react";
import { useSelector, useDispatch } from "react-redux";
import ComplaintForm from "./components/ComplaintForm";
import RiskAssessmentPanel from "./components/RiskAssessmentPanel";
import ChatPanel from "./components/ChatPanel";
import Toast from "./components/Toast";
import { resetComplaint, setSaveStatus } from "./features/complaint/complaintSlice";
import { resetChat } from "./features/chat/chatSlice";
import { saveComplaint } from "./services/api";

export default function App() {
  const complaintData = useSelector((state) => state.complaint.complaintData);
  const riskAssessment = useSelector((state) => state.complaint.riskAssessment);
  const pdfName = useSelector((state) => state.complaint.pdfName);
  const saveStatus = useSelector((state) => state.complaint.saveStatus);
  const dispatch = useDispatch();
  const [toast, setToast] = useState(null);

  const showToast = (message, type = "success") => {
    setToast({ message, type });
    setTimeout(() => setToast(null), 3500);
  };

  const hasData = Object.values(complaintData).some((v) => v);

  const handleCommit = async () => {
    dispatch(setSaveStatus("saving"));
    try {
      await saveComplaint(complaintData, riskAssessment, pdfName);
      dispatch(setSaveStatus("saved"));
      showToast("Complaint committed to QMS Ledger", "success");
      dispatch(resetComplaint());
      dispatch(resetChat());
    } catch (err) {
      dispatch(setSaveStatus("error"));
      const detail = err?.response?.data?.detail || "Could not save complaint.";
      showToast(detail, "error");
    }
  };

  return (
    <div className="app-shell">
      <Toast toast={toast} />
      <header className="app-header">
        <h1>AIVOA Complaint Copilot</h1>
        <p>AI-powered customer complaint management for pharmaceutical QMS</p>
      </header>

      <main className="app-grid">
        <section className="left-column">
          <ComplaintForm />
          <RiskAssessmentPanel />
          <button
            className="commit-button"
            onClick={handleCommit}
            disabled={!hasData || saveStatus === "saving"}
          >
            {saveStatus === "saving" ? "Committing..." : "Commit to QMS Ledger"}
          </button>
        </section>

        <section className="right-column">
          <ChatPanel onError={(msg) => showToast(msg, "error")} />
        </section>
      </main>
    </div>
  );
}
