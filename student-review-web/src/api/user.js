import request from './request'

export function getUsers(params) {
  return request.get('/users/', { params })
}

export function updateUser(id, data) {
  return request.put(`/users/${id}`, data)
}

export function deleteUser(id) {
  return request.delete(`/users/${id}`)
}

export function toggleUserStatus(id) {
  return request.put(`/users/${id}/toggle-status`)
}
