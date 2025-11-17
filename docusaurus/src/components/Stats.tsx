import React, { useState, useEffect } from 'react';
import axios from 'axios';

const API_URL = process.env.REACT_APP_API_URL || 'http://localhost:8000';

interface StatsData {
  total_files: number;
  completed_files: number;
  processing_files: number;
  failed_files: number;
  total_size_bytes: number;
  unique_file_types: number;
}

export default function Stats() {
  const [stats, setStats] = useState<StatsData | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    loadStats();
    const interval = setInterval(loadStats, 30000); // Refresh every 30s
    return () => clearInterval(interval);
  }, []);

  const loadStats = async () => {
    try {
      const response = await axios.get(`${API_URL}/stats`);
      setStats(response.data);
      setError(null);
    } catch (err) {
      console.error('Error loading stats:', err);
      setError('Failed to load stats. Is the API running?');
    } finally {
      setLoading(false);
    }
  };

  const formatBytes = (bytes: number) => {
    if (bytes === 0) return '0 Bytes';
    const k = 1024;
    const sizes = ['Bytes', 'KB', 'MB', 'GB', 'TB'];
    const i = Math.floor(Math.log(bytes) / Math.log(k));
    return Math.round(bytes / Math.pow(k, i) * 100) / 100 + ' ' + sizes[i];
  };

  if (loading) return <div className="text--center">Loading stats...</div>;
  if (error) return <div className="alert alert--danger">{error}</div>;
  if (!stats) return null;

  return (
    <div className="stats-dashboard margin-vert--lg">
      <div className="stat-card card">
        <div className="card__body text--center">
          <div className="stat-value">{stats.total_files.toLocaleString()}</div>
          <div className="stat-label">Total Files</div>
        </div>
      </div>
      <div className="stat-card card">
        <div className="card__body text--center">
          <div className="stat-value">{stats.completed_files.toLocaleString()}</div>
          <div className="stat-label">Processed</div>
        </div>
      </div>
      <div className="stat-card card">
        <div className="card__body text--center">
          <div className="stat-value">{stats.processing_files.toLocaleString()}</div>
          <div className="stat-label">Processing</div>
        </div>
      </div>
      <div className="stat-card card">
        <div className="card__body text--center">
          <div className="stat-value">{formatBytes(stats.total_size_bytes)}</div>
          <div className="stat-label">Total Size</div>
        </div>
      </div>
    </div>
  );
}
