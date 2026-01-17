import { create } from 'zustand';
import { persist } from 'zustand/middleware';

interface User {
  id: number;
  email: string;
  full_name: string;
  role: string;
  is_active: boolean;
}

interface StudentProfile {
  id: number;
  curriculum_id: number | null;
  grade_id: number | null;
  language_preference: string;
  onboarding_completed: boolean;
}

interface AuthState {
  user: User | null;
  studentProfile: StudentProfile | null;
  isAuthenticated: boolean;
  setUser: (user: User | null) => void;
  setStudentProfile: (profile: StudentProfile | null) => void;
  logout: () => void;
}

export const useAuthStore = create<AuthState>()(
  persist(
    (set) => ({
      user: null,
      studentProfile: null,
      isAuthenticated: false,

      setUser: (user) =>
        set({
          user,
          isAuthenticated: !!user,
        }),

      setStudentProfile: (studentProfile) =>
        set({ studentProfile }),

      logout: () => {
        localStorage.removeItem('access_token');
        localStorage.removeItem('refresh_token');
        set({
          user: null,
          studentProfile: null,
          isAuthenticated: false,
        });
      },
    }),
    {
      name: 'auth-storage',
      partialize: (state) => ({
        user: state.user,
        studentProfile: state.studentProfile,
        isAuthenticated: state.isAuthenticated,
      }),
    }
  )
);

interface LearningState {
  currentSubjectId: number | null;
  currentAssessmentId: number | null;
  setCurrentSubject: (subjectId: number | null) => void;
  setCurrentAssessment: (assessmentId: number | null) => void;
}

export const useLearningStore = create<LearningState>((set) => ({
  currentSubjectId: null,
  currentAssessmentId: null,

  setCurrentSubject: (subjectId) => set({ currentSubjectId: subjectId }),
  setCurrentAssessment: (assessmentId) => set({ currentAssessmentId: assessmentId }),
}));
