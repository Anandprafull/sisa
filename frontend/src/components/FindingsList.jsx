import React from 'react';
import '../styles/FindingsList.css';

function FindingsList({ findings }) {
  const severityOrder = { critical: 0, high: 1, medium: 2, low: 3 };
  const sorted = [...findings].sort((a, b) => 
    severityOrder[a.severity] - severityOrder[b.severity]
  );

  return (
    <div className="findings-list">
      {sorted.length === 0 ? (
        <p className="no-findings">[OK] No sensitive data detected</p>
      ) : (
        sorted.map((finding, idx) => (
          <div key={idx} className={`finding-item severity-${finding.severity}`}>
            <div className="finding-header">
              <span className="finding-label">{finding.label}</span>
              <span className={`severity-badge ${finding.severity}`}>
                {finding.severity.toUpperCase()}
              </span>
            </div>
            <div className="finding-details">
              {finding.line && (
                <span className="detail-item">Line {finding.line}</span>
              )}
              <span className="detail-item">{finding.finding_type}</span>
              {finding.value && (
                <span className="detail-item detail-value">
                  Value: <code>{finding.value.substring(0, 50)}</code>
                  {finding.masked_value && (
                    <> {'->'} Masked: <code>{finding.masked_value}</code></>   
                  )}
                </span>
              )}
            </div>
            {finding.context && (
              <div className="context">
                <small>Context: {finding.context.substring(0, 100)}</small>
              </div>
            )}
          </div>
        ))
      )}
    </div>
  );
}

export default FindingsList;
