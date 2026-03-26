import React from 'react';
import '../styles/RiskGauge.css';

function RiskGauge({ score, level }) {
  return (
    <div className="risk-gauge">
      <div className="risk-header">
        <h2>RISK LEVEL</h2>
      </div>

      <div className={`risk-display ${level.toLowerCase()}`}>
        <div className="risk-score-box">
          <span className="risk-score-value">{score}</span>
          <span className="risk-score-label">/ 100</span>
        </div>
        <div className="risk-level-box">
          {level}
        </div>
      </div>

      <div className="risk-info">
        <div className="risk-description">
          {level === 'CRITICAL' && (
            <>
              <p className="action">[!] IMMEDIATE ACTION REQUIRED</p>
              <p className="detail">Critical security issues detected. Content should be quarantined.</p>
            </>
          )}
          {level === 'HIGH' && (
            <>
              <p className="action">[-] REVIEW REQUIRED</p>
              <p className="detail">Significant security exposure detected.</p> 
            </>
          )}
          {level === 'MEDIUM' && (
            <>
              <p className="action">[~] REVIEW RECOMMENDED</p>
              <p className="detail">Some security concerns found.</p>
            </>
          )}
          {level === 'LOW' && (
            <>
              <p className="action">[+] MINIMAL RISK</p>
              <p className="detail">Content appears mostly safe.</p>
            </>
          )}
          {level === 'SAFE' && (
            <>
              <p className="action">[OK] NO ISSUES FOUND</p>
              <p className="detail">Content is secure.</p>
            </>
          )}
        </div>
      </div>
    </div>
  );
}

export default RiskGauge;
