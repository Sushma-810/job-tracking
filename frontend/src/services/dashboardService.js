import api from './api.js';

export const getDashboardStats = () => api.get('/api/dashboard/stats').then((r) => r.data);
export const getHealth = () => api.get('/api/health').then((r) => r.data);
