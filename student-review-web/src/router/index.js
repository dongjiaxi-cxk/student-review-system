import { createRouter, createWebHistory } from 'vue-router'

const routes = [
  {
    path: '/login',
    name: 'Login',
    component: () => import('../views/Login.vue')
  },
  {
    path: '/register',
    name: 'Register',
    component: () => import('../views/Register.vue')
  },
  {
    path: '/',
    component: () => import('../views/Layout.vue'),
    redirect: '/home',
    children: [
      { path: 'home', name: 'Home', component: () => import('../views/Home.vue') },
      { path: 'courses', name: 'Courses', component: () => import('../views/CourseList.vue') },
      { path: 'practice', name: 'Practice', component: () => import('../views/QuestionPractice.vue') },
      { path: 'practice/:courseId', name: 'PracticeCourse', component: () => import('../views/QuestionPractice.vue'), props: true },
      { path: 'exams', name: 'Exams', component: () => import('../views/ExamList.vue') },
      { path: 'exam/:examId/take', name: 'ExamTake', component: () => import('../views/ExamTake.vue'), props: true },
      { path: 'exam/:examId/result', name: 'ExamResult', component: () => import('../views/ExamResult.vue'), props: true },
      { path: 'wrong-questions', name: 'WrongQuestions', component: () => import('../views/WrongQuestions.vue') },
      { path: 'favorites', name: 'Favorites', component: () => import('../views/Favorites.vue') },
      { path: 'learning-record', name: 'LearningRecord', component: () => import('../views/LearningRecord.vue') },
      { path: 'profile', name: 'Profile', component: () => import('../views/Profile.vue') },
      // Admin routes
      { path: 'admin', name: 'AdminDashboard', component: () => import('../views/admin/AdminDashboard.vue'), meta: { requireAdmin: true } },
      { path: 'admin/users', name: 'UserManage', component: () => import('../views/admin/UserManage.vue'), meta: { requireAdmin: true } },
      { path: 'admin/courses', name: 'CourseManage', component: () => import('../views/admin/CourseManage.vue'), meta: { requireAdmin: true } },
      { path: 'admin/questions', name: 'QuestionManage', component: () => import('../views/admin/QuestionManage.vue'), meta: { requireAdmin: true } },
      { path: 'admin/exams', name: 'ExamManage', component: () => import('../views/admin/ExamManage.vue'), meta: { requireAdmin: true } },
      { path: 'admin/statistics', name: 'Statistics', component: () => import('../views/admin/Statistics.vue'), meta: { requireAdmin: true } },
    ]
  }
]

const router = createRouter({
  history: createWebHistory(),
  routes
})

// Navigation guard
router.beforeEach((to, from, next) => {
  const token = localStorage.getItem('token')
  const user = JSON.parse(localStorage.getItem('user') || 'null')

  if (to.path === '/login' || to.path === '/register') {
    return next()
  }

  if (!token) {
    return next('/login')
  }

  if (to.meta.requireAdmin && user && user.role !== 'admin') {
    return next('/home')
  }

  next()
})

export default router
