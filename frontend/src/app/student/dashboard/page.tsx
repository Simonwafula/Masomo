'use client';

import { useEffect, useState } from 'react';
import { useRouter } from 'next/navigation';
import Link from 'next/link';
import { useAuthStore } from '@/lib/store';
import { learningApi, analyticsApi, curriculumApi } from '@/lib/api';
import type { MasteryItem, NextActivity, Subject } from '@/types';

export default function StudentDashboard() {
  const router = useRouter();
  const { user, studentProfile, isAuthenticated, logout } = useAuthStore();
  const [subjects, setSubjects] = useState<Subject[]>([]);
  const [selectedSubject, setSelectedSubject] = useState<Subject | null>(null);
  const [mastery, setMastery] = useState<MasteryItem[]>([]);
  const [nextActivity, setNextActivity] = useState<NextActivity | null>(null);
  const [streak, setStreak] = useState<{ current_streak: number; active_days_last_30: number } | null>(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    if (!isAuthenticated) {
      router.push('/login');
      return;
    }

    loadData();
  }, [isAuthenticated, router]);

  const loadData = async () => {
    try {
      // Get subjects for curriculum
      if (studentProfile?.curriculum_id) {
        const subjectsRes = await curriculumApi.getSubjects(studentProfile.curriculum_id);
        setSubjects(subjectsRes.data);

        if (subjectsRes.data.length > 0) {
          const firstSubject = subjectsRes.data[0];
          setSelectedSubject(firstSubject);

          // Load mastery and next activity for first subject
          const [masteryRes, nextActivityRes] = await Promise.all([
            learningApi.getMastery(firstSubject.id),
            learningApi.getNextActivity(firstSubject.id),
          ]);

          setMastery(masteryRes.data);
          setNextActivity(nextActivityRes.data);
        }
      }

      // Get streak
      const streakRes = await analyticsApi.getDailyStreak();
      setStreak(streakRes.data);
    } catch (error) {
      console.error('Failed to load dashboard data:', error);
    } finally {
      setLoading(false);
    }
  };

  const handleStartDiagnostic = async () => {
    if (!selectedSubject) return;

    try {
      const res = await learningApi.startDiagnostic(selectedSubject.id);
      router.push(`/student/diagnostic?id=${res.data.id}`);
    } catch (error) {
      console.error('Failed to start diagnostic:', error);
    }
  };

  const handleNextActivity = () => {
    if (!nextActivity || !selectedSubject) return;

    switch (nextActivity.activity_type) {
      case 'lesson':
        router.push(`/student/lesson?concept_id=${nextActivity.concept_id}`);
        break;
      case 'practice':
        router.push(`/student/practice?concept_id=${nextActivity.concept_id}`);
        break;
      case 'retest':
        router.push(`/student/practice?concept_id=${nextActivity.concept_id}&retest=true`);
        break;
      default:
        break;
    }
  };

  const getMasteryColor = (score: number) => {
    if (score >= 0.7) return 'bg-green-500';
    if (score >= 0.4) return 'bg-yellow-500';
    return 'bg-red-500';
  };

  if (loading) {
    return (
      <div className="min-h-screen flex items-center justify-center">
        <div className="text-center">
          <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-primary-600 mx-auto"></div>
          <p className="mt-4 text-gray-600">Loading...</p>
        </div>
      </div>
    );
  }

  return (
    <div className="min-h-screen bg-gray-50">
      {/* Header */}
      <header className="bg-white shadow-sm">
        <div className="max-w-7xl mx-auto px-4 py-4 flex justify-between items-center">
          <h1 className="text-2xl font-bold text-primary-700">Masomo</h1>
          <div className="flex items-center gap-4">
            <span className="text-gray-600">Hi, {user?.full_name}</span>
            <button
              onClick={logout}
              className="text-sm text-gray-500 hover:text-gray-700"
            >
              Logout
            </button>
          </div>
        </div>
      </header>

      <main className="max-w-7xl mx-auto px-4 py-8">
        {/* Streak Card */}
        {streak && (
          <div className="bg-gradient-to-r from-primary-500 to-primary-600 rounded-2xl p-6 text-white mb-8">
            <div className="flex items-center justify-between">
              <div>
                <p className="text-primary-100">Current Streak</p>
                <p className="text-4xl font-bold">{streak.current_streak} days</p>
              </div>
              <div className="text-right">
                <p className="text-primary-100">Active Days (30d)</p>
                <p className="text-2xl font-semibold">{streak.active_days_last_30}</p>
              </div>
            </div>
          </div>
        )}

        {/* Subject Selection */}
        {subjects.length > 0 && (
          <div className="mb-6">
            <label className="block text-sm font-medium text-gray-700 mb-2">Subject</label>
            <select
              value={selectedSubject?.id || ''}
              onChange={(e) => {
                const subj = subjects.find((s) => s.id === parseInt(e.target.value));
                setSelectedSubject(subj || null);
              }}
              className="w-full max-w-xs px-4 py-2 border border-gray-300 rounded-lg"
            >
              {subjects.map((subject) => (
                <option key={subject.id} value={subject.id}>
                  {subject.name}
                </option>
              ))}
            </select>
          </div>
        )}

        <div className="grid grid-cols-1 lg:grid-cols-3 gap-8">
          {/* Main Content */}
          <div className="lg:col-span-2 space-y-6">
            {/* Next Activity Card */}
            <div className="bg-white rounded-xl shadow-sm p-6">
              <h2 className="text-lg font-semibold text-gray-800 mb-4">Continue Learning</h2>

              {nextActivity ? (
                <div>
                  <p className="text-gray-600 mb-4">{nextActivity.message}</p>

                  {nextActivity.activity_type === 'completed' ? (
                    <div className="bg-green-50 p-4 rounded-lg">
                      <p className="text-green-700 font-medium">
                        Great job! You've mastered all concepts.
                      </p>
                    </div>
                  ) : (
                    <button
                      onClick={handleNextActivity}
                      className="bg-primary-600 text-white px-6 py-3 rounded-lg font-medium hover:bg-primary-700 transition"
                    >
                      {nextActivity.activity_type === 'lesson'
                        ? 'Start Lesson'
                        : nextActivity.activity_type === 'practice'
                        ? 'Start Practice'
                        : 'Continue'}
                    </button>
                  )}
                </div>
              ) : (
                <div>
                  <p className="text-gray-600 mb-4">
                    Take a diagnostic test to discover your learning path.
                  </p>
                  <button
                    onClick={handleStartDiagnostic}
                    className="bg-primary-600 text-white px-6 py-3 rounded-lg font-medium hover:bg-primary-700 transition"
                  >
                    Start Diagnostic Test
                  </button>
                </div>
              )}
            </div>

            {/* Quick Actions */}
            <div className="bg-white rounded-xl shadow-sm p-6">
              <h2 className="text-lg font-semibold text-gray-800 mb-4">Quick Actions</h2>
              <div className="grid grid-cols-2 gap-4">
                <button
                  onClick={handleStartDiagnostic}
                  className="p-4 border border-gray-200 rounded-lg hover:bg-gray-50 transition text-left"
                >
                  <span className="block text-2xl mb-2">📝</span>
                  <span className="font-medium">Diagnostic Test</span>
                  <span className="block text-sm text-gray-500">Find your gaps</span>
                </button>
                <Link
                  href="/student/progress"
                  className="p-4 border border-gray-200 rounded-lg hover:bg-gray-50 transition text-left"
                >
                  <span className="block text-2xl mb-2">📊</span>
                  <span className="font-medium">View Progress</span>
                  <span className="block text-sm text-gray-500">See your mastery</span>
                </Link>
              </div>
            </div>
          </div>

          {/* Sidebar - Mastery Overview */}
          <div className="lg:col-span-1">
            <div className="bg-white rounded-xl shadow-sm p-6">
              <h2 className="text-lg font-semibold text-gray-800 mb-4">Mastery Overview</h2>

              {mastery.length > 0 ? (
                <div className="space-y-3">
                  {mastery.slice(0, 8).map((item) => (
                    <div key={item.concept_id} className="flex items-center gap-3">
                      <div className="flex-1">
                        <p className="text-sm font-medium text-gray-700 truncate">
                          {item.concept_name}
                        </p>
                        <div className="w-full bg-gray-200 rounded-full h-2 mt-1">
                          <div
                            className={`h-2 rounded-full ${getMasteryColor(item.mastery_score)}`}
                            style={{ width: `${item.mastery_score * 100}%` }}
                          ></div>
                        </div>
                      </div>
                      <span className="text-sm text-gray-500">
                        {Math.round(item.mastery_score * 100)}%
                      </span>
                    </div>
                  ))}

                  {mastery.length > 8 && (
                    <Link
                      href="/student/progress"
                      className="block text-center text-primary-600 text-sm font-medium mt-4"
                    >
                      View all →
                    </Link>
                  )}
                </div>
              ) : (
                <p className="text-gray-500 text-sm">
                  Complete a diagnostic test to see your mastery levels.
                </p>
              )}
            </div>
          </div>
        </div>
      </main>
    </div>
  );
}
