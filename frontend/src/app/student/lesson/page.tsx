'use client';

import { useEffect, useState } from 'react';
import { useRouter, useSearchParams } from 'next/navigation';
import ReactMarkdown from 'react-markdown';
import { learningApi } from '@/lib/api';
import type { Lesson } from '@/types';

export default function LessonPage() {
  const router = useRouter();
  const searchParams = useSearchParams();
  const conceptId = searchParams.get('concept_id');

  const [lesson, setLesson] = useState<Lesson | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    if (!conceptId) {
      router.push('/student/dashboard');
      return;
    }

    loadLesson();
  }, [conceptId, router]);

  const loadLesson = async () => {
    try {
      const res = await learningApi.getLesson(parseInt(conceptId!));
      setLesson(res.data);
    } catch (err: any) {
      setError(err.response?.data?.detail || 'Failed to load lesson');
    } finally {
      setLoading(false);
    }
  };

  const handleStartPractice = async () => {
    if (!conceptId) return;

    try {
      const res = await learningApi.startPractice(parseInt(conceptId));
      router.push(`/student/practice?id=${res.data.assessment_id}`);
    } catch (error) {
      console.error('Failed to start practice:', error);
    }
  };

  if (loading) {
    return (
      <div className="min-h-screen flex items-center justify-center bg-gray-50">
        <div className="text-center">
          <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-primary-600 mx-auto"></div>
          <p className="mt-4 text-gray-600">Loading lesson...</p>
        </div>
      </div>
    );
  }

  if (error) {
    return (
      <div className="min-h-screen flex items-center justify-center bg-gray-50 p-4">
        <div className="bg-white rounded-xl shadow-sm p-6 max-w-md text-center">
          <p className="text-red-600 mb-4">{error}</p>
          <button
            onClick={() => router.push('/student/dashboard')}
            className="text-primary-600 font-medium"
          >
            Back to Dashboard
          </button>
        </div>
      </div>
    );
  }

  if (!lesson) return null;

  return (
    <div className="min-h-screen bg-gray-50">
      {/* Header */}
      <header className="bg-white shadow-sm sticky top-0 z-10">
        <div className="max-w-4xl mx-auto px-4 py-4 flex justify-between items-center">
          <button
            onClick={() => router.back()}
            className="text-gray-600 hover:text-gray-800"
          >
            ← Back
          </button>
          <h1 className="font-semibold text-gray-800 truncate">{lesson.concept_name}</h1>
          <div className="w-16"></div>
        </div>
      </header>

      {/* Lesson Content */}
      <main className="max-w-4xl mx-auto px-4 py-8">
        <div className="bg-white rounded-xl shadow-sm p-8">
          <h1 className="text-2xl font-bold text-gray-800 mb-6">{lesson.title}</h1>

          <div className="prose max-w-none">
            <ReactMarkdown>{lesson.markdown_body}</ReactMarkdown>
          </div>
        </div>

        {/* Actions */}
        <div className="mt-6 flex gap-4">
          <button
            onClick={() => router.push('/student/dashboard')}
            className="px-6 py-3 border border-gray-300 rounded-lg text-gray-700 hover:bg-gray-50 transition"
          >
            Back to Dashboard
          </button>
          <button
            onClick={handleStartPractice}
            className="flex-1 bg-primary-600 text-white py-3 rounded-lg font-medium hover:bg-primary-700 transition"
          >
            Start Practice
          </button>
        </div>
      </main>
    </div>
  );
}
