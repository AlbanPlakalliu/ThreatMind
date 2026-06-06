import axios from 'axios';

const API = axios.create({
  baseURL: 'http://127.0.0.1:8000',
  timeout: 300000,
});

export const queryAI = (question) =>
  API.post('/query', { question });

export const uploadDocument = (file) => {
  const formData = new FormData();
  formData.append('file', file);
  return API.post('/upload', formData);
};

export const checkIP = (ip) => API.get(`/threat/ip/${ip}`);
export const checkHash = (hash) => API.get(`/threat/hash/${hash}`);
export const checkURL = (url) => API.get('/threat/url', { params: { url } });

export const generateReport = (data) => API.post('/report/generate', data);
export const getStats = () => API.get('/stats');
export const getHealth = () => API.get('/health');
export const deleteDocument = (filename) => API.delete(`/document/${filename}`);