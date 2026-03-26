import React, { useState } from 'react';
import './styles/App.css';
import AnalyzeForm from './components/AnalyzeForm';
import ResultsPanel from './components/ResultsPanel';
import RiskGauge from './components/RiskGauge';
import Header from './components/Header';

function App() {
  const [analysisResult, setAnalysisResult] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);
  const [darkMode, setDarkMode] = useState(true);

  const handleAnalyze = async (formData) => {
    setLoading(true);
    setError(null);

    try {
      const response = await fetch('/api/analyze', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify(formData),
      });

      if (!response.ok) {
        throw new Error('Analysis failed');
      }

      const result = await response.json();
      setAnalysisResult(result);
    } catch (err) {
      setError(err.message || 'An error occurred');
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className={`app ${darkMode ? 'dark' : 'light'}`}>
      <div className="app-container">
        <Header darkMode={darkMode} toggleDarkMode={() => setDarkMode(!darkMode)} />

        <div className="input-panel">
          <AnalyzeForm onAnalyze={handleAnalyze} loading={loading} />
        </div>

        {loading && (
          <div className="loading-panel">
            <div className="spinner"></div>
            <p>Analyzing content...</p>
          </div>
        )}

        {error && (
          <div className="error-panel">
            <h3>Error</h3>
            <p>{error}</p>
          </div>
        )}

        {analysisResult && !loading && (
          <div className="results-panel">
            <RiskGauge score={analysisResult.risk_score} level={analysisResult.risk_level} />
            <ResultsPanel result={analysisResult} />
          </div>
        )}
      </div>
    </div>
  );
}

export default App;
