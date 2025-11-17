import React, { useState } from 'react';
import Layout from '@theme/Layout';
import axios from 'axios';

// Use browser-safe API URL configuration
const API_URL = typeof window !== 'undefined' && (window as any).env?.REACT_APP_API_URL
  ? (window as any).env.REACT_APP_API_URL
  : 'http://localhost:8000';

interface SearchResult {
  file_name: string;
  file_type: string;
  file_path: string;
  content_snippet: string;
  relevance_score: number;
}

export default function SearchPage() {
  const [searchQuery, setSearchQuery] = useState('');
  const [searchType, setSearchType] = useState<'semantic' | 'keyword'>('semantic');
  const [searchResults, setSearchResults] = useState<SearchResult[]>([]);
  const [isSearching, setIsSearching] = useState(false);

  const handleSearch = async (e: React.FormEvent) => {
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
      alert('Search failed. Make sure the API is running at ' + API_URL);
    } finally {
      setIsSearching(false);
    }
  };

  return (
    <Layout title="Search Documents" description="Search through Epstein documents">
      <div className="search-page">
        <h1>Document Search</h1>
        <p className="margin-bottom--lg">
          Search through {searchType === 'semantic' ? 'AI-powered semantic' : 'keyword-based'} search
        </p>

        <form onSubmit={handleSearch} className="search-form">
          <div className="search-type-selector">
            <label>
              <input
                type="radio"
                value="semantic"
                checked={searchType === 'semantic'}
                onChange={(e) => setSearchType(e.target.value as 'semantic')}
              />
              Semantic Search (AI-powered)
            </label>
            <label>
              <input
                type="radio"
                value="keyword"
                checked={searchType === 'keyword'}
                onChange={(e) => setSearchType(e.target.value as 'keyword')}
              />
              Keyword Search
            </label>
          </div>

          <div className="search-input-group">
            <input
              type="text"
              placeholder="Search documents..."
              value={searchQuery}
              onChange={(e) => setSearchQuery(e.target.value)}
              className="search-input"
            />
            <button type="submit" disabled={isSearching} className="button button--primary">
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
                <span className="result-type badge badge--secondary">{result.file_type}</span>
                <span className="result-score">
                  {(result.relevance_score * 100).toFixed(1)}% match
                </span>
              </div>
              <div className="result-snippet">{result.content_snippet}</div>
              <div className="result-path"><code>{result.file_path}</code></div>
            </div>
          ))}
        </div>
      </div>
    </Layout>
  );
}
