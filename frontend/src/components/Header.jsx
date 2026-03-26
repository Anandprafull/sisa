import React from 'react';
import '../styles/Header.css';

function Header({ darkMode, toggleDarkMode }) {
  return (
    <div className="header-wrapper">
      <div className="utility-bar">
        <button className="theme-toggle" onClick={toggleDarkMode}>
          {darkMode ? '[+] LIGHT MODE' : '[-] DARK MODE'}
        </button>
      </div>
      <header className="hero-header">
        <h1>RAW <span className="highlight-text">SECURE DATA</span> INTEL</h1>
        <p className="hero-subtitle">
          {'>>'} Ingest text, files, logs. Detect secrets, track security posture.
        </p>
      </header>

      <div className="status-bar">
        <div className="status-brand">
          <div className="status-icon">[!]</div>
          <div>
            <strong>SISA CORE_</strong>
            <span>DATA ANALYSIS PLATFORM</span>
          </div>
        </div>

        <div className="status-pills">
          <div className="status-pill">[ ] Scanner</div>
          <div className="status-pill active">[x] Analysis</div>
          <div className="status-pill">[ ] AI Insights</div>
        </div>

        <div className="status-system">
          <div className="system-badge ai-active">{'>>'} Gemini AI Active</div>
          <div className="system-badge live">{'>>'} System Live</div>
        </div>
      </div>

      <div className="feature-badges">
        <span className="feature-badge"># Data Scanner</span>
        <span className="feature-badge"># Log Analyzer</span>
        <span className="feature-badge"># Risk Engine</span>
        <span className="feature-badge"># AI Insights</span>
        <span className="feature-badge"># Policy Engine</span>
      </div>
    </div>
  );
}

export default Header;
