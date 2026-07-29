import request from './request'

export function getStudentDashboard() {
  return request.get('/statistics/dashboard')
}

export function getLearningTrend(days) {
  return request.get('/statistics/learning-trend', { params: { days: days || 7 } })
}

export function getAdminStatistics() {
  return request.get('/statistics/admin')
}
