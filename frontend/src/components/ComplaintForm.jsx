import { useSelector, useDispatch } from "react-redux";
import { setField } from "../features/complaint/complaintSlice";

const FIELD_GROUPS = [
  {
    title: "Customer & Product Details",
    fields: [
      { key: "customer_name", label: "Customer Name" },
      { key: "product_name", label: "Product" },
      { key: "strength", label: "Strength" },
      { key: "batch_number", label: "Batch Number" },
    ],
  },
  {
    title: "Batch Dates & Quantity",
    fields: [
      { key: "manufacturing_date", label: "Manufacturing Date" },
      { key: "expiry_date", label: "Expiry Date" },
      { key: "affected_quantity", label: "Affected Quantity" },
    ],
  },
  {
    title: "Defect Analysis",
    fields: [
      { key: "complaint_category", label: "Complaint Category" },
      {
        key: "complaint_description",
        label: "Complaint Description",
        multiline: true,
      },
    ],
  },
];

export default function ComplaintForm() {
  const complaintData = useSelector((state) => state.complaint.complaintData);
  const dispatch = useDispatch();

  const handleChange = (key, value) => {
    dispatch(setField({ field: key, value }));
  };

  return (
    <div className="panel">
      <h2 className="panel-title">Log Customer Complaint</h2>
      <p className="panel-subtitle">
        Auto-filled by the AI Copilot. Edit directly here, or ask the copilot to change a field.
      </p>

      {FIELD_GROUPS.map((group) => (
        <div className="field-group" key={group.title}>
          <h3 className="field-group-title">{group.title}</h3>
          {group.fields.map((f) => (
            <div className="form-field" key={f.key}>
              <label htmlFor={f.key}>{f.label}</label>
              {f.multiline ? (
                <textarea
                  id={f.key}
                  rows={3}
                  value={complaintData[f.key] || ""}
                  onChange={(e) => handleChange(f.key, e.target.value)}
                  placeholder="—"
                />
              ) : (
                <input
                  id={f.key}
                  type="text"
                  value={complaintData[f.key] || ""}
                  onChange={(e) => handleChange(f.key, e.target.value)}
                  placeholder="—"
                />
              )}
            </div>
          ))}
        </div>
      ))}
    </div>
  );
}
