import api from './api.js';

export const getResumes = () => api.get('/api/resumes').then((r) => r.data);

// Sends multipart/form-data with the file in the "file" field.
export const uploadResume = (file, onProgress) => {
  const form = new FormData();
  form.append('file', file);
  return api
    .post('/api/resumes', form, {
      onUploadProgress: (e) => {
        if (onProgress && e.total) onProgress(Math.round((e.loaded * 100) / e.total));
      },
    })
    .then((r) => r.data);
};

// Returns a Blob (GET /api/resumes/{id} should return the file).
export const downloadResume = (id) =>
  api.get(`/api/resumes/${id}`, { responseType: 'blob' }).then((r) => r.data);

export const deleteResume = (id) => api.delete(`/api/resumes/${id}`).then((r) => r.data);
