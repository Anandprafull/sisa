import React from 'react';
import '../styles/InsightsList.css';

function InsightsList({ insights, recommendations }) {
  return (
    <div className="insights-container">
      {insights.length > 0 && (
        <div className="insights-section">
          <h3>[!] AI-Generated Insights</h3>
          <ul className="insights-list">
            {insights.map((insight, idx) => (
              <li key={idx} className="insight-item">
                {insight}
              </li>
            ))}
          </ul>
        </div>
      )}

      {recommendations.length > 0 && (
        <div className="recommendations-section">
          <h3>[*] Recommendations</h3>
          <ul className="recommendations-list">
            {recommendations.map((rec, idx) => (
              <li key={idx} className="recommendation-item">
                {rec}
              </li>
            ))}
          </ul>
        </div>
      )}

      {insights.length === 0 && recommendations.length === 0 && (
        <p className="no-insights">No AI insights available</p>
      )}
    </div>
  );
}

export default InsightsList;
