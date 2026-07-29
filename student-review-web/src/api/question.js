import request from './request'

export function getQuestions(params) {
  return request.get('/questions/', { params })
}

export function getQuestion(id) {
  return request.get(`/questions/${id}`)
}

export function getChapters(courseId) {
  return request.get('/questions/chapters', { params: { course_id: courseId } })
}

export function getPracticeQuestions(courseId, chapter) {
  const params = { course_id: courseId }
  if (chapter) params.chapter = chapter
  return request.get('/questions/practice', { params })
}

export function createQuestion(data) {
  return request.post('/questions/', data)
}

export function updateQuestion(id, data) {
  return request.put(`/questions/${id}`, data)
}

export function deleteQuestion(id) {
  return request.delete(`/questions/${id}`)
}

export function batchCreateQuestions(questions) {
  return request.post('/questions/batch', { questions })
}

export function submitAnswer(data) {
  return request.post('/answers/submit', data)
}

export function getAnswerRecords(courseId) {
  const params = {}
  if (courseId) params.course_id = courseId
  return request.get('/answers/records', { params })
}

export function getFavorites() {
  return request.get('/favorites/')
}

export function addFavorite(questionId) {
  return request.post(`/favorites/${questionId}`)
}

export function removeFavorite(questionId) {
  return request.delete(`/favorites/${questionId}`)
}

export function checkFavorite(questionId) {
  return request.get(`/favorites/check/${questionId}`)
}

export function getWrongQuestions(courseId) {
  const params = {}
  if (courseId) params.course_id = courseId
  return request.get('/wrong-questions/', { params })
}

export function retryWrongQuestion(questionId, userAnswer) {
  return request.post(`/wrong-questions/retry/${questionId}`, null, {
    params: { user_answer: userAnswer }
  })
}

export function removeWrongQuestion(questionId) {
  return request.delete(`/wrong-questions/${questionId}`)
}
