import React, { useState } from 'react';
import '../styles/DropZone.css';

function DropZone({ onFileSelect }) {
  const [dragActive, setDragActive] = useState(false);

  const handleDrag = (e) => {
    e.preventDefault();
    e.stopPropagation();
    setDragActive(e.type === 'dragenter' || e.type === 'dragover');
  };

  const handleDrop = (e) => {
    e.preventDefault();
    e.stopPropagation();
    setDragActive(false);

    const files = e.dataTransfer.files;
    if (files && files[0]) {
      readFile(files[0]);
    }
  };

  const handleChange = (e) => {
    const files = e.target.files;
    if (files && files[0]) {
      readFile(files[0]);
    }
  };

  const readFile = (file) => {
    const reader = new FileReader();
    reader.onload = (e) => {
      const content = e.target.result;
      onFileSelect(file, content);
    };
    reader.readAsDataURL(file);
  };

  return (
    <div className="form-group">
      <label>File Upload</label>
      <div
        className={`dropzone ${dragActive ? 'active' : ''} `}
        onDragEnter={handleDrag}
        onDragLeave={handleDrag}
        onDragOver={handleDrag}
        onDrop={handleDrop}
      >
        <input
          type="file"
          id="file-input"
          onChange={handleChange}
          className="file-input"
          accept=".txt,.log,.pdf,.docx,.xlsx,.sql,.json,.csv"
        />
        <label htmlFor="file-input" className="dropzone-label">
          <div className="dropzone-icon">[ FILE ]</div>
          <p>Drag and drop your file here, or click to select</p>
          <span className="file-types">
            Supported: TXT, LOG, PDF, DOCX, XLSX, SQL, JSON, CSV
          </span>
        </label>
      </div>
    </div>
  );
}

export default DropZone;
