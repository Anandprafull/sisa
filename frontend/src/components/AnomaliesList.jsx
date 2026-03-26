import React from 'react';
import '../styles/AnomaliesList.css';

function AnomaliesList({ anomalies }) {
  if (anomalies.length === 0) {
    return <p className="no-anomalies">[OK] No log anomalies detected</p>;       
  }

  return (
    <div className="anomalies-list">
      {anomalies.map((anomaly, idx) => (
        <div key={idx} className={`anomaly-item severity-${anomaly.severity}`}>
          <div className="anomaly-header">
            <span className="anomaly-label">{anomaly.label}</span>
            <span className={`severity-badge ${anomaly.severity}`}>
              {anomaly.severity.toUpperCase()}
            </span>
            <span className="count-badge">{anomaly.count}x</span>
          </div>
          <div className="anomaly-details">
            <span>Type: <strong>{anomaly.anomaly_type}</strong></span>
            {anomaly.first_occurrence && (
              <span>First at line <strong>{anomaly.first_occurrence}</strong></span>
            )}
            {anomaly.details && Object.keys(anomaly.details).length > 0 && (
              <div className="anomaly-details-list">
                {Object.entries(anomaly.details).map(([key, value]) => (
                  <span key={key} className="detail">
                    {key}: <code>{String(value).substring(0, 50)}</code>
                  </span>
                ))}
              </div>
            )}
          </div>
        </div>
      ))}
    </div>
  );
}

export default AnomaliesList;
