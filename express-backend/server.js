const express = require('express');
const cors = require('cors');
const axios = require('axios');

const app = express();
const PORT = process.env.PORT || 3000;
const PYTHON_API_URL = process.env.PYTHON_API_URL || 'http://localhost:8000';

app.use(cors());
app.use(express.json());

// Health check
app.get('/api/health', (req, res) => {
  res.json({ status: 'ok', message: 'Express backend is running' });
});

// Route POST /api/review to the Python ML Service
app.post('/api/review', async (req, res) => {
  try {
    const { code, comment } = req.body;
    
    if (!code || !comment) {
      return res.status(400).json({ error: 'Code and comment are required' });
    }

    // Forward request to Python API
    const response = await axios.post(`${PYTHON_API_URL}/review`, {
      code,
      comment
    });

    // Return the response back to the frontend
    res.json(response.data);

  } catch (error) {
    console.error('Error proxying to ML service:', error.message);
    if (error.response) {
      return res.status(error.response.status).json(error.response.data);
    }
    res.status(500).json({ error: 'Failed to connect to ML service' });
  }
});

app.post('/api/analyze-complexity', async (req, res) => {
  try {
    const { code } = req.body;
    
    if (!code) {
      return res.status(400).json({ error: 'Code is required' });
    }

    // Forward request to Python API complexity endpoint
    const response = await axios.post(`${PYTHON_API_URL}/complexity`, {
      code
    });

    // Return the response back to the frontend
    res.json(response.data);

  } catch (error) {
    console.error('Error proxying to ML service:', error.message);
    if (error.response) {
      return res.status(error.response.status).json(error.response.data);
    }
    res.status(500).json({ error: 'Failed to connect to ML service' });
  }
});

app.listen(PORT, () => {
  console.log(`Backend Express server listening on http://localhost:${PORT}`);
  console.log(`Routing /api/review to ${PYTHON_API_URL}/review`);
});
