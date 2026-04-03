import { useState } from 'react';
import './index.css';

function App() {
  const [code, setCode] = useState('');
  const [comment, setComment] = useState('');
  const [loading, setLoading] = useState(false);
  const [result, setResult] = useState(null);
  const [error, setError] = useState('');

  const handleAnalyze = async () => {
    if (!code.trim() || !comment.trim()) {
      setError('Please provide both code snippet and a review comment.');
      return;
    }

    setLoading(true);
    setError('');
    setResult(null);

    try {
      const response = await fetch('http://localhost:3000/api/review', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ code, comment })
      });

      if (!response.ok) {
        const errData = await response.json();
        throw new Error(errData.error || errData.detail || 'Failed to analyze code.');
      }

      const data = await response.json();
      setResult(data);
    } catch (err) {
      setError(err.message === 'Failed to fetch' ? 'Cannot connect to backend server. Is it running?' : err.message);
    } finally {
      setLoading(false);
    }
  };

  const getColorClass = (label) => {
    if (label === 'Critical') return 'var(--crit-color)';
    if (label === 'Moderate') return 'var(--mod-color)';
    if (label === 'Minor') return 'var(--min-color)';
    return 'var(--text-secondary)';
  };

  return (
    <div className="app-container">
      <div className="header">
        <h1>AI Code Review</h1>
        <p>Instant severity prediction for code review comments</p>
      </div>

      <div className="input-section">
        <div className="input-group">
          <label htmlFor="code">Code Snippet</label>
          <textarea
            id="code"
            rows={5}
            placeholder="Paste the code block here..."
            value={code}
            onChange={(e) => setCode(e.target.value)}
          />
        </div>

        <div className="input-group">
          <label htmlFor="comment">Review Comment</label>
          <textarea
            id="comment"
            rows={2}
            placeholder="What needs to be fixed or improved?"
            value={comment}
            onChange={(e) => setComment(e.target.value)}
          />
        </div>
      </div>

      <button 
        className="submit-btn" 
        onClick={handleAnalyze} 
        disabled={loading}
      >
        {loading ? 'Analyzing...' : 'Analyze Severity'}
      </button>

      {error && <div className="error-msg">{error}</div>}

      {result && (
        <div className="results-section">
          <div className={`severity-badge sev-${result.severity}`}>
            {result.severity} Issue
          </div>
          
          <div className="confidence-list">
            {Object.entries(result.confidence)
              .sort(([, a], [, b]) => b - a)
              .map(([label, score]) => (
              <div key={label} className="confidence-item">
                <div className="conf-label">{label}</div>
                <div className="conf-bar-bg">
                  <div 
                    className="conf-bar-fill" 
                    style={{ 
                      width: `${score * 100}%`,
                      backgroundColor: getColorClass(label)
                    }} 
                  />
                </div>
                <div className="conf-value">{(score * 100).toFixed(1)}%</div>
              </div>
            ))}
          </div>
        </div>
      )}
    </div>
  );
}

export default App;
