import api from './api.js';

// params: { search, status, location, sort_order, page, page_size }
export const getApplications = (params = {}) =>
  api.get('/api/applications', { params }).then((r) => r.data);
export const getApplication = (id) => api.get(`/api/applications/${id}`).then((r) => r.data);
export const createApplication = (data) => api.post('/api/applications', data).then((r) => r.data);
export const updateApplication = (id, data) => api.put(`/api/applications/${id}`, data).then((r) => r.data);
export const deleteApplication = (id) => api.delete(`/api/applications/${id}`).then((r) => r.data);
