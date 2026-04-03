import { useState } from 'react'

function App() {
  const [code, setCode] = useState('');
  const [loading, setLoading] = useState(false);
  const [result, setResult] = useState(null);
  const [error, setError] = useState('');

  const handleExtract = async () => {
    try {
      const tabs = await chrome.tabs.query({ active: true, currentWindow: true });
      if (tabs.length === 0) return;

      chrome.tabs.sendMessage(tabs[0].id, { action: 'GET_CODE' }, (response) => {
        if (chrome.runtime.lastError) {
          setError('Could not read code. Are you on LeetCode/NeetCode?');
          return;
        }
        if (response && response.code) {
          setCode(response.code);
          setError('');
        } else {
          setError('No code found. Please ensure the editor is visible or highlight the code manually.');
        }
      });
    } catch (err) {
      setError(err.message);
    }
  };

  const handleAnalyze = async () => {
    if (!code) {
      setError('Please extract or paste code first.');
      return;
    }

    setLoading(true);
    setError('');
    setResult(null);

    try {
      const res = await fetch('http://localhost:3000/api/analyze-complexity', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ code })
      });
      
      const data = await res.json();
      if (!res.ok) throw new Error(data.error || 'Analysis failed');
      
      setResult(data);
    } catch (err) {
      setError(err.message === 'Failed to fetch' ? 'Server offline. Please start the backend.' : err.message);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div style={{ padding: '16px', width: '350px', fontFamily: 'system-ui, sans-serif' }}>
      <h2 style={{ marginTop: 0, color: '#2563eb' }}>Algo Assistant</h2>
      <p style={{ fontSize: '12px', color: '#6b7280' }}>
        Extracts your code from LeetCode/NeetCode and analyzes its complexity.
      </p>
      <p style={{ fontSize: '11px', color: '#b45309', background: '#fef3c7', padding: '6px', borderRadius: '4px' }}>
        <strong>Warning:</strong> LeetCode hides code you scroll past. To get the full code, <strong>highlight all text (Cmd+A)</strong> before clicking <em>Extract Code</em>, or paste it directly below!
      </p>
      
      <div style={{ display: 'flex', gap: '8px', marginBottom: '12px' }}>
        <button 
          onClick={handleExtract}
          style={{ padding: '6px 12px', background: '#374151', color: 'white', border: 'none', borderRadius: '4px', cursor: 'pointer' }}
        >
          Extract Code
        </button>
      </div>

      <textarea
        value={code}
        onChange={(e) => setCode(e.target.value)}
        rows={6}
        placeholder="Code will appear here..."
        style={{ width: '100%', padding: '8px', boxSizing: 'border-box', marginBottom: '12px', fontFamily: 'monospace', fontSize: '11px' }}
      />

      <button 
        onClick={handleAnalyze}
        disabled={loading}
        style={{ width: '100%', padding: '10px', background: '#2563eb', color: 'white', border: 'none', borderRadius: '6px', cursor: 'pointer', fontWeight: 'bold' }}
      >
        {loading ? 'Analyzing Complexity...' : 'Analyze Complexity'}
      </button>

      {error && <div style={{ color: 'red', fontSize: '12px', marginTop: '12px' }}>{error}</div>}

      {result && (
        <div style={{ marginTop: '16px', padding: '12px', background: '#e0f2fe', borderRadius: '6px', border: '1px solid #bae6fd' }}>
          <div style={{ display: 'flex', justifyContent: 'space-between', marginBottom: '8px' }}>
            <strong>Time:</strong> <span style={{ color: '#b45309', fontFamily: 'monospace', fontWeight: 'bold' }}>{result.time_complexity}</span>
          </div>
          <div style={{ display: 'flex', justifyContent: 'space-between', marginBottom: '12px' }}>
            <strong>Space:</strong> <span style={{ color: '#b45309', fontFamily: 'monospace', fontWeight: 'bold' }}>{result.space_complexity}</span>
          </div>
          <strong>Suggestions:</strong>
          <ul style={{ paddingLeft: '20px', fontSize: '13px', margin: '8px 0 0 0', color: '#334155' }}>
            {result.suggestions?.map((s, i) => <li key={i} style={{ marginBottom: '4px' }}>{s}</li>)}
          </ul>
        </div>
      )}
    </div>
  )
}

export default App
