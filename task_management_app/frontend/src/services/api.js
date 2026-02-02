import axios from 'axios';

const API_BASE_URL = process.env.REACT_APP_API_URL || '/api';

const api = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    'Content-Type': 'application/json',
  },
});

// Request interceptor to add JWT token
api.interceptors.request.use((config) => {
  const token = localStorage.getItem('token');
  if (token) {
    config.headers.Authorization = `Bearer ${token}`;
  }
  return config;
});

// Response interceptor for error handling
api.interceptors.response.use(
  (response) => response,
  (error) => {
    if (error.response?.status === 401) {
      localStorage.removeItem('token');
      localStorage.removeItem('user');
      window.location.href = '/login';
    }
    return Promise.reject(error);
  }
);

export const authService = {
  register: (username, password) =>
    api.post('/register', { username, password }),
  login: (username, password) =>
    api.post('/login', { username, password }),
};

export const taskService = {
  getTasks: (status) =>
    api.get('/tasks', { params: status ? { status } : {} }),
  getTask: (id) =>
    api.get(`/tasks/${id}`),
  createTask: (task) =>
    api.post('/tasks', task),
  updateTask: (id, task) =>
    api.put(`/tasks/${id}`, task),
  deleteTask: (id) =>
    api.delete(`/tasks/${id}`),
};

export const userService = {
  getUsers: () => api.get('/users'),
  getUser: (id) => api.get(`/users/${id}`),
};

export default api;
