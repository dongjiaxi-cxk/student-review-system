import axios from 'axios'
import { ElMessage } from 'element-plus'
import router from '../router'

const request = axios.create({
  baseURL: 'http://localhost:8000/api',
  timeout: 15000
})

// Request interceptor - add token
request.interceptors.request.use(
  config => {
    const token = localStorage.getItem('token')
    if (token) {
      config.headers.Authorization = `Bearer ${token}`
    }
    return config
  },
  error => Promise.reject(error)
)

// Response interceptor - handle errors
request.interceptors.response.use(
  response => response.data,
  error => {
    if (error.response) {
      const { status, data } = error.response
      if (status === 401) {
        // 登录接口返回 401 = 用户名或密码错误，不是 token 过期
        const isLoginRequest = error.config?.url?.includes('/auth/login')
        if (isLoginRequest) {
          ElMessage.error(data.detail || '用户名或密码错误')
        } else {
          localStorage.removeItem('token')
          localStorage.removeItem('user')
          router.push('/login')
          ElMessage.error('登录已过期，请重新登录')
        }
      } else if (status === 403) {
        ElMessage.error(data.detail || '没有权限')
      } else {
        ElMessage.error(data.detail || '请求失败')
      }
    } else if (error.code === 'ECONNABORTED') {
      ElMessage.error('请求超时，请检查网络连接')
    } else if (error.message && error.message.includes('Network Error')) {
      ElMessage.error('网络连接失败，请确认后端服务已启动（地址：http://localhost:8000）')
    } else {
      ElMessage.error('网络连接失败，请检查后端服务是否正常运行')
    }
    return Promise.reject(error)
  }
)

export default request
