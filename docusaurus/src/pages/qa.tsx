import React, { useState } from 'react';
import Layout from '@theme/Layout';
import axios from 'axios';

// Use browser-safe API URL configuration
const API_URL = typeof window !== 'undefined' && (window as any).env?.REACT_APP_API_URL
  ? (window as any).env.REACT_APP_API_URL
  : 'http://localhost:8000';

interface QAAnswer {
  answer: string;
  execution_time_ms: number;
  sources?: Array<{
    file_name: string;
    relevance: number;
  }>;
}

export default function QAPage() {
  const [qaQuestion, setQaQuestion] = useState('');
  const [qaAnswer, setQaAnswer] = useState<QAAnswer | null>(null);
  const [isAsking, setIsAsking] = useState(false);

  const handleQA = async (e: React.FormEvent) => {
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
      alert('Q&A failed. Make sure the API and LLM (Ollama) are running.');
    } finally {
      setIsAsking(false);
    }
  };

  return (
    <Layout title="Ask Questions" description="Ask questions about the documents">
      <div className="qa-page">
        <h1>Document Q&A</h1>
        <p className="margin-bottom--lg">
          Ask questions and get AI-powered answers based on the document collection.
          Powered by local LLM via Ollama.
        </p>

        <form onSubmit={handleQA} className="qa-form">
          <textarea
            placeholder="Ask a question about the documents..."
            value={qaQuestion}
            onChange={(e) => setQaQuestion(e.target.value)}
            rows={3}
            className="qa-input"
          />
          <button type="submit" disabled={isAsking} className="button button--primary button--lg">
            {isAsking ? 'Thinking...' : 'Ask Question'}
          </button>
        </form>

        {qaAnswer && (
          <div className="qa-answer card margin-top--lg">
            <div className="card__body">
              <div className="answer-section">
                <h3>Answer:</h3>
                <div className="answer-text">{qaAnswer.answer}</div>
                <div className="answer-meta">
                  Response time: {qaAnswer.execution_time_ms.toFixed(0)}ms
                </div>
              </div>

              {qaAnswer.sources && qaAnswer.sources.length > 0 && (
                <div className="sources-section margin-top--md">
                  <h3>Sources:</h3>
                  <ul className="sources-list">
                    {qaAnswer.sources.map((source, index) => (
                      <li key={index}>
                        <strong>{source.file_name}</strong>
                        <span className="source-relevance badge badge--info">
                          {(source.relevance * 100).toFixed(1)}% relevant
                        </span>
                      </li>
                    ))}
                  </ul>
                </div>
              )}
            </div>
          </div>
        )}
      </div>
    </Layout>
  );
}
