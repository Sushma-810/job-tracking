import api from './api.js';

// Expected: login returns { access_token, token_type }
export const register = ({ full_name, email, password }) =>
  api.post('/api/auth/register', { full_name, email, password }).then((r) => r.data);

export const login = ({ email, password }) =>
  api.post('/api/auth/login', { email, password }).then((r) => r.data);

export const getCurrentUser = () => api.get('/api/users/me').then((r) => r.data);
