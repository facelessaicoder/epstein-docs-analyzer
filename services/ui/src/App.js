import React, { useState, useEffect } from 'react';
import axios from 'axios';
import './App.css';

const API_URL = process.env.REACT_APP_API_URL || 'http://localhost:8000';

function App() {
  const [activeTab, setActiveTab] = useState('search');
  const [stats, setStats] = useState(null);
  const [searchQuery, setSearchQuery] = useState('');
  const [searchType, setSearchType] = useState('semantic');
  const [searchResults, setSearchResults] = useState([]);
  const [isSearching, setIsSearching] = useState(false);
  const [qaQuestion, setQaQuestion] = useState('');
  const [qaAnswer, setQaAnswer] = useState(null);
  const [isAsking, setIsAsking] = useState(false);

  // Load stats on mount
  useEffect(() => {
    loadStats();
  }, []);

  const loadStats = async () => {
    try {
      const response = await axios.get(`${API_URL}/stats`);
      setStats(response.data);
    } catch (error) {
      console.error('Error loading stats:', error);
    }
  };

  const handleSearch = async (e) => {
    e.preventDefault();
    if (!searchQuery.trim()) return;

    setIsSearching(true);
    setSearchResults([]);

    try {
      const endpoint = searchType === 'semantic' ? '/search/semantic' : '/search/keyword';
      const response = await axios.post(`${API_URL}${endpoint}`, {
        query: searchQuery,
        limit: 20
      });
      setSearchResults(response.data);
    } catch (error) {
      console.error('Error searching:', error);
      alert('Search failed. Make sure the API is running.');
    } finally {
      setIsSearching(false);
    }
  };

  const handleQA = async (e) => {
    e.preventDefault();
    if (!qaQuestion.trim()) return;

    setIsAsking(true);
    setQaAnswer(null);

    try {
      const response = await axios.post(`${API_URL}/qa`, {
        question: qaQuestion,
        context_limit: 10
      });
      setQaAnswer(response.data);
    } catch (error) {
      console.error('Error asking question:', error);
      alert('Q&A failed. Make sure the API and LLM are running.');
    } finally {
      setIsAsking(false);
    }
  };

  const formatBytes = (bytes) => {
    if (bytes === 0) return '0 Bytes';
    const k = 1024;
    const sizes = ['Bytes', 'KB', 'MB', 'GB', 'TB'];
    const i = Math.floor(Math.log(bytes) / Math.log(k));
    return Math.round(bytes / Math.pow(k, i) * 100) / 100 + ' ' + sizes[i];
  };

  return (
    <div className="App">
      <header className="header">
        <h1>Epstein Document Analyzer</h1>
        <p>Intelligent Document Search & Analysis</p>
      </header>

      {stats && (
        <div className="stats">
          <div className="stat-card">
            <div className="stat-value">{stats.total_files.toLocaleString()}</div>
            <div className="stat-label">Total Files</div>
          </div>
          <div className="stat-card">
            <div className="stat-value">{stats.completed_files.toLocaleString()}</div>
            <div className="stat-label">Processed</div>
          </div>
          <div className="stat-card">
            <div className="stat-value">{stats.processing_files.toLocaleString()}</div>
            <div className="stat-label">Processing</div>
          </div>
          <div className="stat-card">
            <div className="stat-value">{formatBytes(stats.total_size_bytes)}</div>
            <div className="stat-label">Total Size</div>
          </div>
        </div>
      )}

      <div className="tabs">
        <button
          className={`tab ${activeTab === 'search' ? 'active' : ''}`}
          onClick={() => setActiveTab('search')}
        >
          Search
        </button>
        <button
          className={`tab ${activeTab === 'qa' ? 'active' : ''}`}
          onClick={() => setActiveTab('qa')}
        >
          Q&A
        </button>
      </div>

      <div className="content">
        {activeTab === 'search' && (
          <div className="search-section">
            <form onSubmit={handleSearch} className="search-form">
              <div className="search-type-selector">
                <label>
                  <input
                    type="radio"
                    value="semantic"
                    checked={searchType === 'semantic'}
                    onChange={(e) => setSearchType(e.target.value)}
                  />
                  Semantic Search (AI-powered)
                </label>
                <label>
                  <input
                    type="radio"
                    value="keyword"
                    checked={searchType === 'keyword'}
                    onChange={(e) => setSearchType(e.target.value)}
                  />
                  Keyword Search
                </label>
              </div>

              <div className="search-input-group">
                <input
                  type="text"
                  className="search-input"
                  placeholder="Search documents..."
                  value={searchQuery}
                  onChange={(e) => setSearchQuery(e.target.value)}
                />
                <button type="submit" className="search-button" disabled={isSearching}>
                  {isSearching ? 'Searching...' : 'Search'}
                </button>
              </div>
            </form>

            <div className="results">
              {searchResults.length > 0 && (
                <div className="results-header">
                  Found {searchResults.length} result{searchResults.length !== 1 ? 's' : ''}
                </div>
              )}

              {searchResults.map((result, index) => (
                <div key={index} className="result-card">
                  <div className="result-header">
                    <span className="result-filename">{result.file_name}</span>
                    <span className="result-type">{result.file_type}</span>
                    <span className="result-score">
                      {(result.relevance_score * 100).toFixed(1)}% match
                    </span>
                  </div>
                  <div className="result-snippet">{result.content_snippet}</div>
                  <div className="result-path">{result.file_path}</div>
                </div>
              ))}
            </div>
          </div>
        )}

        {activeTab === 'qa' && (
          <div className="qa-section">
            <form onSubmit={handleQA} className="qa-form">
              <textarea
                className="qa-input"
                placeholder="Ask a question about the documents..."
                value={qaQuestion}
                onChange={(e) => setQaQuestion(e.target.value)}
                rows={3}
              />
              <button type="submit" className="qa-button" disabled={isAsking}>
                {isAsking ? 'Thinking...' : 'Ask Question'}
              </button>
            </form>

            {qaAnswer && (
              <div className="qa-answer">
                <div className="answer-section">
                  <h3>Answer:</h3>
                  <div className="answer-text">{qaAnswer.answer}</div>
                  <div className="answer-meta">
                    Response time: {qaAnswer.execution_time_ms.toFixed(0)}ms
                  </div>
                </div>

                {qaAnswer.sources && qaAnswer.sources.length > 0 && (
                  <div className="sources-section">
                    <h3>Sources:</h3>
                    <ul className="sources-list">
                      {qaAnswer.sources.map((source, index) => (
                        <li key={index}>
                          {source.file_name}
                          <span className="source-relevance">
                            ({(source.relevance * 100).toFixed(1)}% relevant)
                          </span>
                        </li>
                      ))}
                    </ul>
                  </div>
                )}
              </div>
            )}
          </div>
        )}
      </div>

      <footer className="footer">
        <p>Free & Local Document Analysis | Powered by Ollama</p>
      </footer>
    </div>
  );
}

export default App;
