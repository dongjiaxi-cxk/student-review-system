import request from './request'

export function getExams() {
  return request.get('/exams/')
}

export function getExamDetail(id) {
  return request.get(`/exams/${id}`)
}

export function createExam(data) {
  return request.post('/exams/', data)
}

export function updateExam(id, data) {
  return request.put(`/exams/${id}`, data)
}

export function deleteExam(id) {
  return request.delete(`/exams/${id}`)
}

export function startExam(examId) {
  return request.post(`/exams/${examId}/start`)
}

export function submitExam(examId, data) {
  return request.post(`/exams/${examId}/submit`, data)
}

export function getExamRecords() {
  return request.get('/exams/records')
}
