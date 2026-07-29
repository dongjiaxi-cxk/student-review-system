<template>
  <div>
    <h3 style="margin-bottom: 20px;">📚 课程中心</h3>
    <el-row :gutter="20">
      <el-col :span="6" v-for="course in courses" :key="course.id" style="margin-bottom: 20px;">
        <el-card shadow="hover" class="course-card" @click="goToPractice(course.id)">
          <div class="course-icon">📘</div>
          <h4>{{ course.name }}</h4>
          <p class="course-desc">{{ course.description || '暂无简介' }}</p>
          <el-button type="primary" size="small" style="margin-top: 10px;">开始刷题</el-button>
        </el-card>
      </el-col>
    </el-row>
    <el-empty v-if="courses.length === 0" description="暂无课程" />
  </div>
</template>

<script>
import { ref, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { getCourses } from '../api/course'

export default {
  name: 'CourseList',
  setup() {
    const router = useRouter()
    const courses = ref([])

    onMounted(async () => {
      try { courses.value = await getCourses() } catch (e) {}
    })

    const goToPractice = (courseId) => {
      router.push(`/practice/${courseId}`)
    }

    return { courses, goToPractice }
  }
}
</script>

<style scoped>
.course-card { cursor: pointer; text-align: center; transition: transform 0.2s; }
.course-card:hover { transform: translateY(-4px); }
.course-icon { font-size: 40px; margin-bottom: 8px; }
.course-desc { font-size: 13px; color: #909399; margin-top: 6px; }
</style>
