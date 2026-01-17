import axios from 'axios';

const API_URL = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000/api/v1';

export const api = axios.create({
  baseURL: API_URL,
  headers: {
    'Content-Type': 'application/json',
  },
});

// Request interceptor to add auth token
api.interceptors.request.use((config) => {
  if (typeof window !== 'undefined') {
    const token = localStorage.getItem('access_token');
    if (token) {
      config.headers.Authorization = `Bearer ${token}`;
    }
  }
  return config;
});

// Response interceptor for token refresh
api.interceptors.response.use(
  (response) => response,
  async (error) => {
    const originalRequest = error.config;

    if (error.response?.status === 401 && !originalRequest._retry) {
      originalRequest._retry = true;

      try {
        const refreshToken = localStorage.getItem('refresh_token');
        if (refreshToken) {
          const response = await axios.post(`${API_URL}/auth/refresh`, null, {
            params: { refresh_token: refreshToken },
          });

          const { access_token, refresh_token } = response.data;
          localStorage.setItem('access_token', access_token);
          localStorage.setItem('refresh_token', refresh_token);

          originalRequest.headers.Authorization = `Bearer ${access_token}`;
          return api(originalRequest);
        }
      } catch (refreshError) {
        localStorage.removeItem('access_token');
        localStorage.removeItem('refresh_token');
        window.location.href = '/login';
      }
    }

    return Promise.reject(error);
  }
);

// Auth API
export const authApi = {
  login: (email: string, password: string) =>
    api.post('/auth/login', { email, password }),

  register: (email: string, password: string, fullName: string, role: string) =>
    api.post('/auth/register', {
      email,
      password,
      full_name: fullName,
      role,
    }),

  getCurrentUser: () => api.get('/users/me'),

  getStudentProfile: () => api.get('/users/me/student-profile'),

  updateStudentProfile: (data: any) => api.put('/users/me/student-profile', data),
};

// Curriculum API
export const curriculumApi = {
  getCurricula: () => api.get('/curriculum/curricula'),
  getSubjects: (curriculumId?: number) =>
    api.get('/curriculum/subjects', { params: { curriculum_id: curriculumId } }),
  getGrades: (curriculumId?: number) =>
    api.get('/curriculum/grades', { params: { curriculum_id: curriculumId } }),
  getConcepts: (substrandId?: number) =>
    api.get('/curriculum/concepts', { params: { substrand_id: substrandId } }),
};

// Learning API
export const learningApi = {
  startDiagnostic: (subjectId: number) =>
    api.post(`/learning/diagnostic/start?subject_id=${subjectId}`),

  getNextQuestion: (assessmentId: number) =>
    api.get(`/learning/diagnostic/${assessmentId}/next-question`),

  submitAnswer: (data: {
    question_id: number;
    assessment_id?: number;
    response?: string;
    is_skip?: boolean;
    time_taken_seconds?: number;
  }) => api.post('/learning/submit-answer', data),

  getWeaknessMap: (subjectId: number) =>
    api.get(`/learning/weakness-map/${subjectId}`),

  getLearningPath: (subjectId: number) =>
    api.get(`/learning/learning-path/${subjectId}`),

  getLesson: (conceptId: number) =>
    api.get(`/learning/lesson/${conceptId}`),

  startPractice: (conceptId: number) =>
    api.post(`/learning/practice/start?concept_id=${conceptId}`),

  getNextPracticeQuestion: (assessmentId: number) =>
    api.get(`/learning/practice/${assessmentId}/next-question`),

  startRetest: (conceptId: number) =>
    api.post(`/learning/retest/start?concept_id=${conceptId}`),

  getNextActivity: (subjectId: number) =>
    api.get(`/learning/next-activity/${subjectId}`),

  getMastery: (subjectId?: number) =>
    api.get('/learning/mastery', { params: { subject_id: subjectId } }),
};

// Analytics API
export const analyticsApi = {
  getStudentProgress: (subjectId: number) =>
    api.get(`/analytics/student/progress/${subjectId}`),

  getStudentHistory: (subjectId?: number, limit?: number) =>
    api.get('/analytics/student/history', { params: { subject_id: subjectId, limit } }),

  getDailyStreak: () => api.get('/analytics/student/daily-streak'),
};

// Classes API
export const classesApi = {
  joinClass: (code: string) =>
    api.post('/classes/join', null, { params: { code } }),

  getMyClasses: () => api.get('/classes/my-classes'),

  leaveClass: (classId: number) => api.delete(`/classes/leave/${classId}`),

  // Teacher endpoints
  createClass: (name: string, subjectId?: number, gradeId?: number) =>
    api.post('/classes/', null, { params: { name, subject_id: subjectId, grade_id: gradeId } }),

  getTeacherClasses: () => api.get('/classes/'),

  getClassDetails: (classId: number) => api.get(`/classes/${classId}`),

  getClassWeaknessHeatmap: (classId: number) =>
    api.get(`/classes/${classId}/weakness-heatmap`),
};

export default api;
