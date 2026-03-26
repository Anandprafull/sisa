import React, { useState } from 'react';
import DropZone from './DropZone';
import '../styles/AnalyzeForm.css';

function AnalyzeForm({ onAnalyze, loading }) {
  const [formData, setFormData] = useState({
    input_type: 'text',
    content: '',
    filename: null,
    options: {
      mask_output: false,
      use_ai: true,
      block_on_critical: true,
      enable_log_analysis: true,
    },
  });

  const handleContentChange = (e) => {
    setFormData({
      ...formData,
      content: e.target.value,
    });
  };

  const handleFileSelect = (file, content) => {
    setFormData({
      ...formData,
      input_type: 'file',
      filename: file.name,
      content: content,
    });
  };

  const handleInputTypeChange = (e) => {
    setFormData({
      ...formData,
      input_type: e.target.value,
      content: '',
    });
  };

  const handleOptionChange = (optionKey) => {
    setFormData({
      ...formData,
      options: {
        ...formData.options,
        [optionKey]: !formData.options[optionKey],
      },
    });
  };

  const loadSampleData = () => {
    let sampleContent = '';
    switch (formData.input_type) {
      case 'text':
        sampleContent = 'Hello team, the new database password is: p@ssw0rd123!\nPlease do not share the API Key: sk-live-abc123xyz.\nContact John at 555-010-2020 if there are issues.';
        break;
      case 'log':
        sampleContent = '[2024-03-26 12:34:56] ERROR: Failed login attempt from 192.168.1.100\n[2024-03-26 12:35:10] ERROR: Failed login attempt from 192.168.1.100\n[2024-03-26 12:35:24] ERROR: Failed login attempt from 192.168.1.100\n[2024-03-26 12:35:50] WARN: Exposed token eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9';
        break;
      case 'sql':
        sampleContent = "SELECT * FROM users WHERE password = 'p@ssw0rd123' AND email = 'admin@company.com'; -- Exposed string";
        break;
      case 'chat':
        sampleContent = 'Alice: Hey, can you send me the GCP credentials?\nBob: Sure, here is the service account key: {"type": "service_account", "project_id": "production-123", "private_key_id": "a1b2c3d4e5", "private_key": "-----BEGIN PRIVATE KEY-----..."}';
        break;
      default:
        sampleContent = 'Sample data only works for text, log, sql, and chat currently.';
    }
    setFormData(prev => ({ ...prev, content: sampleContent }));
  };

  const handleSubmit = (e) => {
    e.preventDefault();
    if (formData.content.trim()) {
      onAnalyze(formData);
    }
  };

  return (
    <form className="analyze-form" onSubmit={handleSubmit}>      
      <h2>[ ANALYZE_ ]</h2>
      {/* Input Type Selection */}
      <div className="form-group">
        <label>Input Type</label>
        <div className="input-type-tabs">
          {['text', 'file', 'log', 'sql', 'chat'].map(type => (
            <button
              key={type}
              type="button"
              className={`tab-btn ${formData.input_type === type ? 'active' : ''}`}
              onClick={() => setFormData({ ...formData, input_type: type, content: '' })}
            >
              {type.toUpperCase()}
            </button>
          ))}
        </div>
      </div>

      {/* Content Input */}
      {formData.input_type === 'file' ? (
        <DropZone onFileSelect={handleFileSelect} />
      ) : (
        <div className="form-group">
          <div className="content-label-row">
            <label>Content to Analyze</label>
            <button type="button" className="sample-data-btn" onClick={loadSampleData}>
              Load Sample Data
            </button>
          </div>
          <textarea
            value={formData.content}
            onChange={handleContentChange}
            placeholder={`Paste your ${formData.input_type} content here...`}
            rows="12"
            className="textarea-input"
          />
          <span className="char-count">{formData.content.length} characters</span>
        </div>
      )}

      {/* Options */}
      <div className="form-group">
        <h3>Analysis Options</h3>
        <div className="checkbox-group">
          <label className="checkbox-label">
            <input
              type="checkbox"
              checked={formData.options.mask_output}
              onChange={() => handleOptionChange('mask_output')}
            />
            Mask Sensitive Data
          </label>

          <label className="checkbox-label">
            <input
              type="checkbox"
              checked={formData.options.use_ai}
              onChange={() => handleOptionChange('use_ai')}
            />
            Use AI for Insights
          </label>

          <label className="checkbox-label">
            <input
              type="checkbox"
              checked={formData.options.block_on_critical}
              onChange={() => handleOptionChange('block_on_critical')}
            />
            Block Critical Risk
          </label>

          <label className="checkbox-label">
            <input
              type="checkbox"
              checked={formData.options.enable_log_analysis}
              onChange={() => handleOptionChange('enable_log_analysis')}
            />
            Analyze for Log Anomalies
          </label>
        </div>
      </div>

      {/* Submit Button */}
      <button
        type="submit"
        disabled={loading || !formData.content.trim()}
        className="submit-btn"
      >
        {loading ? 'Analyzing...' : 'Analyze'}
      </button>
    </form>
  );
}

export default AnalyzeForm;
