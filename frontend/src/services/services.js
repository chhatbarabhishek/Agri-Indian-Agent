import api from './api'

export const authService = {
  register: (data) => api.post('/auth/register', data).then(r => r.data),
  login:    (data) => api.post('/auth/login',    data).then(r => r.data),
  refresh:  (token) => api.post('/auth/refresh', { refresh_token: token }).then(r => r.data),
  logout:   ()     => api.post('/auth/logout').then(r => r.data),
}

export const farmerService = {
  getMe:       () => api.get('/farmers/me').then(r => r.data),
  getDashboard:() => api.get('/farmers/me/dashboard').then(r => r.data),
}

export const priceService = {
  getCurrent:  (params) => api.get('/prices/current',  { params }).then(r => r.data),
  getHistory:  (params) => api.get('/prices/history',  { params }).then(r => r.data),
  getForecast: (params) => api.get('/prices/forecast', { params }).then(r => r.data),
  compare:     (params) => api.get('/prices/compare',  { params }).then(r => r.data),
}

export const listingService = {
  create:  (data) => api.post('/listings',     data).then(r => r.data),
  browse:  (params) => api.get('/listings',    { params }).then(r => r.data),
  remove:  (id)   => api.delete(`/listings/${id}`).then(r => r.data),
}

export const matchingService = {
  getMatches:   (listingId) => api.get(`/matching/${listingId}`).then(r => r.data),
  createOffer:  (data) => api.post('/matching/offers', data).then(r => r.data),
  updateOffer:  (id, data) => api.put(`/matching/offers/${id}`, data).then(r => r.data),
}

export const storageService = {
  getAdvice: (data) => api.post('/storage/advice', data).then(r => r.data),
}

export const qualityService = {
  assess: (formData) => api.post('/quality/assess', formData, {
    headers: { 'Content-Type': 'multipart/form-data' },
  }).then(r => r.data),
}

export const incomeService = {
  getSummary:      (params) => api.get('/income/summary',      { params }).then(r => r.data),
  getTransactions: (params) => api.get('/income/transactions', { params }).then(r => r.data),
}

export const chatService = {
  sendMessage: (data) => api.post('/chatbot/message', data).then(r => r.data),
  getHistory:  ()     => api.get('/chatbot/history').then(r => r.data),
}

export const notificationService = {
  list:       (params) => api.get('/notifications', { params }).then(r => r.data),
  markRead:   (id)     => api.put(`/notifications/${id}/read`).then(r => r.data),
  markAllRead:()       => api.put('/notifications/read-all').then(r => r.data),
}

export const adminService = {
  getDashboard: () => api.get('/admin/dashboard').then(r => r.data),
  getUsers:     (params) => api.get('/admin/users', { params }).then(r => r.data),
}
