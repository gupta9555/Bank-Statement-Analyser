import axios from 'axios';

export const api = axios.create({
  baseURL: import.meta.env.VITE_API_BASE_URL || 'http://localhost:8000',
  timeout: 180000,
});

export function uploadStatement(file, onUploadProgress) {
  const formData = new FormData();
  formData.append('file', file);
  return api.post('/upload', formData, {
    headers: { 'Content-Type': 'multipart/form-data' },
    onUploadProgress,
  });
}

export function downloadReport(format = 'xlsx') {
  return api.get(`/download?format=${format}`, { responseType: 'blob' });
}
