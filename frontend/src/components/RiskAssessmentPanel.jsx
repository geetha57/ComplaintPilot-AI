import { useSelector, useDispatch } from "react-redux";
import { setField } from "../features/complaint/complaintSlice";

const RISK_FIELDS = [
  { key: "severity", label: "Severity (Suggested)" },
  { key: "priority", label: "Priority (Suggested)" },
  { key: "next_action", label: "Suggested Next Action" },
];

export default function RiskAssessmentPanel() {
  const riskAssessment = useSelector((state) => state.complaint.riskAssessment);
  const dispatch = useDispatch();

  const handleChange = (key, value) => {
    dispatch(setField({ field: key, value }));
  };

  return (
    <div className="panel risk-panel">
      <div className="risk-panel-header">
        <span className="risk-icon">&#9906;</span>
        <h3>AI Copilot Risk Assessment</h3>
      </div>

      <div className="risk-grid">
        {RISK_FIELDS.map((f) => (
          <div className="form-field" key={f.key}>
            <label htmlFor={f.key}>{f.label}</label>
            <input
              id={f.key}
              type="text"
              value={riskAssessment[f.key] || ""}
              onChange={(e) => handleChange(f.key, e.target.value)}
              placeholder="—"
            />
          </div>
        ))}
      </div>

      <div className="form-field">
        <label htmlFor="possible_root_cause">Initial Risk Assessment</label>
        <textarea
          id="possible_root_cause"
          rows={3}
          value={riskAssessment.possible_root_cause || ""}
          onChange={(e) => handleChange("possible_root_cause", e.target.value)}
          placeholder="—"
        />
      </div>

      <div className="form-field">
        <label htmlFor="summary">Complaint Summary</label>
        <textarea
          id="summary"
          rows={2}
          value={riskAssessment.summary || ""}
          onChange={(e) => handleChange("summary", e.target.value)}
          placeholder="—"
        />
      </div>
    </div>
  );
}
