import axios from 'axios';

const API_BASE = import.meta.env.VITE_API_URL || 'http://localhost:8000/api';

const api = axios.create({
  baseURL: API_BASE,
  headers: { 'Content-Type': 'application/json' },
});

api.interceptors.response.use(
  (res) => res,
  (err) => {
    const message = err.response?.data?.detail || err.message || 'An error occurred';
    return Promise.reject(new Error(message));
  }
);

// Products
export const productService = {
  getAll: (params = {}) => api.get('/products', { params }).then(r => r.data),
  getById: (id) => api.get(`/products/${id}`).then(r => r.data),
  create: (data) => api.post('/products', data).then(r => r.data),
  update: (id, data) => api.put(`/products/${id}`, data).then(r => r.data),
  delete: (id) => api.delete(`/products/${id}`),
};

// Customers
export const customerService = {
  getAll: (params = {}) => api.get('/customers', { params }).then(r => r.data),
  getById: (id) => api.get(`/customers/${id}`).then(r => r.data),
  create: (data) => api.post('/customers', data).then(r => r.data),
  delete: (id) => api.delete(`/customers/${id}`),
};

// Orders
export const orderService = {
  getAll: (params = {}) => api.get('/orders', { params }).then(r => r.data),
  getById: (id) => api.get(`/orders/${id}`).then(r => r.data),
  create: (data) => api.post('/orders', data).then(r => r.data),
  delete: (id) => api.delete(`/orders/${id}`),
};

// Dashboard
export const dashboardService = {
  getStats: () => api.get('/dashboard/stats').then(r => r.data),
};

export default api;
