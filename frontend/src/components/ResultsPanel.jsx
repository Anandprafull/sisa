import React, { useState } from 'react';
import FindingsList from './FindingsList';
import AnomaliesList from './AnomaliesList';
import InsightsList from './InsightsList';
import '../styles/ResultsPanel.css';

function ResultsPanel({ result }) {
  const [activeTab, setActiveTab] = useState('findings');

  return (
    <div className="results-container">
      <div className="results-header">
        <h2>Analysis Results</h2>
        <p className="summary-text">{result.summary}</p>
        <p className="action-text">
          <strong>Recommended Action:</strong> {result.action}
        </p>
      </div>

      <div className="results-tabs">
        <button
          className={`tab-btn ${activeTab === 'findings' ? 'active' : ''}`}
          onClick={() => setActiveTab('findings')}
        >
          Findings ({result.findings.length})
        </button>
        {result.anomalies.length > 0 && (
          <button
            className={`tab-btn ${activeTab === 'anomalies' ? 'active' : ''}`}
            onClick={() => setActiveTab('anomalies')}
          >
            Anomalies ({result.anomalies.length})
          </button>
        )}
        {result.insights.length > 0 && (
          <button
            className={`tab-btn ${activeTab === 'insights' ? 'active' : ''}`}
            onClick={() => setActiveTab('insights')}
          >
            AI Insights ({result.insights.length})
          </button>
        )}
      </div>

      <div className="results-content">
        {activeTab === 'findings' && (
          <FindingsList findings={result.findings} />
        )}
        {activeTab === 'anomalies' && (
          <AnomaliesList anomalies={result.anomalies} />
        )}
        {activeTab === 'insights' && (
          <InsightsList 
            insights={result.insights} 
            recommendations={result.recommendations}
          />
        )}
      </div>

      {result.masked_content && (
        <div className="masked-content-section">
          <h3>Masked Content</h3>
          <details>
            <summary>Click to view masked content</summary>
            <pre className="masked-content">{result.masked_content}</pre>
          </details>
        </div>
      )}

      <div className="metadata-section">
        <p>
          <small>
            Analyzed by: <strong>{result.metadata.ai_provider || 'fallback'}</strong> | 
            Time: <strong>{result.metadata.duration_ms.toFixed(0)}ms</strong> | 
            Size: <strong>{(result.metadata.input_size_bytes / 1024).toFixed(1)}KB</strong>
          </small>
        </p>
      </div>
    </div>
  );
}

export default ResultsPanel;
