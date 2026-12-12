import { useState, useRef, useEffect } from "react";
import { useSelector, useDispatch } from "react-redux";
import { addMessage, setProcessing } from "../features/chat/chatSlice";
import {
  setComplaintData,
  setRiskAssessment,
  setPdfName,
} from "../features/complaint/complaintSlice";
import { sendChatMessage, uploadComplaintPdf } from "../services/api";

export default function ChatPanel({ onError }) {
  const [input, setInput] = useState("");
  const messages = useSelector((state) => state.chat.messages);
  const isProcessing = useSelector((state) => state.chat.isProcessing);
  const complaintData = useSelector((state) => state.complaint.complaintData);
  const riskAssessment = useSelector((state) => state.complaint.riskAssessment);
  const dispatch = useDispatch();
  const fileInputRef = useRef(null);
  const scrollRef = useRef(null);

  useEffect(() => {
    scrollRef.current?.scrollTo({ top: scrollRef.current.scrollHeight, behavior: "smooth" });
  }, [messages, isProcessing]);

  const hasExistingComplaint = Object.values(complaintData).some((v) => v);

  const handleSend = async () => {
    const message = input.trim();
    if (!message || isProcessing) return;

    dispatch(addMessage({ role: "user", text: message }));
    setInput("");
    dispatch(setProcessing(true));

    try {
      const result = await sendChatMessage(
        message,
        hasExistingComplaint ? complaintData : null,
        hasExistingComplaint ? riskAssessment : null
      );
      dispatch(setComplaintData(result.complaint_data));
      dispatch(setRiskAssessment(result.risk_assessment));
      dispatch(addMessage({ role: "assistant", text: result.reply }));
    } catch (err) {
      const detail = err?.response?.data?.detail || "Something went wrong processing that message.";
      dispatch(addMessage({ role: "assistant", text: `⚠️ ${detail}` }));
      onError?.(detail);
    } finally {
      dispatch(setProcessing(false));
    }
  };

  const handleKeyDown = (e) => {
    if (e.key === "Enter" && !e.shiftKey) {
      e.preventDefault();
      handleSend();
    }
  };

  const handleFileChange = async (e) => {
    const file = e.target.files?.[0];
    if (!file) return;
    e.target.value = ""; // reset so the same file can be re-selected later

    dispatch(addMessage({ role: "user", text: `📎 Uploaded ${file.name}` }));
    dispatch(setProcessing(true));

    try {
      const result = await uploadComplaintPdf(file);
      dispatch(setComplaintData(result.complaint_data));
      dispatch(setRiskAssessment(result.risk_assessment));
      dispatch(setPdfName(file.name));
      dispatch(addMessage({ role: "assistant", text: result.reply }));
    } catch (err) {
      const detail = err?.response?.data?.detail || "Could not process that PDF.";
      dispatch(addMessage({ role: "assistant", text: `⚠️ ${detail}` }));
      onError?.(detail);
    } finally {
      dispatch(setProcessing(false));
    }
  };

  return (
    <div className="panel chat-panel">
      <div className="chat-header">
        <div>
          <h2 className="panel-title">🧪 ComplaintPilot</h2>
          <p className="panel-subtitle">Drop complaint files or paste text below.</p>
        </div>
        <span className="online-dot" title="Online" />
      </div>

      <div className="chat-messages" ref={scrollRef}>
        {messages.map((m, i) => (
          <div key={i} className={`chat-bubble ${m.role}`}>
            {m.text}
          </div>
        ))}
        {isProcessing && (
          <div className="chat-bubble assistant loading">
            <span className="spinner" /> Thinking…
          </div>
        )}
      </div>

      <div className="chat-input-row">
        <button
          className="icon-button"
          title="Upload complaint PDF"
          onClick={() => fileInputRef.current?.click()}
          disabled={isProcessing}
        >
          📎
        </button>
        <input
          type="file"
          accept="application/pdf"
          ref={fileInputRef}
          style={{ display: "none" }}
          onChange={handleFileChange}
        />
        <input
          type="text"
          className="chat-text-input"
          placeholder="Type a message or paste a complaint…"
          value={input}
          onChange={(e) => setInput(e.target.value)}
          onKeyDown={handleKeyDown}
          disabled={isProcessing}
        />
        <button className="send-button" onClick={handleSend} disabled={isProcessing || !input.trim()}>
          ➤
        </button>
      </div>
      <p className="powered-by">POWERED BY LANGGRAPH</p>
    </div>
  );
}
