'use client';

import { useEffect, useState, useCallback } from 'react';
import { useRouter, useSearchParams } from 'next/navigation';
import { learningApi } from '@/lib/api';
import type { Question, AttemptResponse } from '@/types';

interface QuestionState {
  question: Question;
  progress: { answered: number; total: number };
}

export default function DiagnosticPage() {
  const router = useRouter();
  const searchParams = useSearchParams();
  const assessmentId = searchParams.get('id');

  const [questionState, setQuestionState] = useState<QuestionState | null>(null);
  const [selectedAnswer, setSelectedAnswer] = useState<string | null>(null);
  const [showFeedback, setShowFeedback] = useState(false);
  const [feedback, setFeedback] = useState<AttemptResponse | null>(null);
  const [loading, setLoading] = useState(true);
  const [submitting, setSubmitting] = useState(false);
  const [completed, setCompleted] = useState(false);
  const [results, setResults] = useState<{ score: number; correct: number; total: number } | null>(null);
  const [startTime, setStartTime] = useState<number>(Date.now());

  const loadNextQuestion = useCallback(async () => {
    if (!assessmentId) return;

    try {
      const res = await learningApi.getNextQuestion(parseInt(assessmentId));

      if (res.data.completed) {
        setCompleted(true);
        setResults({
          score: res.data.score,
          correct: res.data.correct,
          total: res.data.total,
        });
      } else {
        setQuestionState({
          question: res.data.question,
          progress: res.data.progress,
        });
        setStartTime(Date.now());
      }
    } catch (error) {
      console.error('Failed to load question:', error);
    } finally {
      setLoading(false);
    }
  }, [assessmentId]);

  useEffect(() => {
    if (!assessmentId) {
      router.push('/student/dashboard');
      return;
    }

    loadNextQuestion();
  }, [assessmentId, loadNextQuestion, router]);

  const handleSubmit = async (isSkip: boolean = false) => {
    if (!questionState || submitting) return;
    if (!isSkip && !selectedAnswer) return;

    setSubmitting(true);
    const timeTaken = Math.floor((Date.now() - startTime) / 1000);

    try {
      const res = await learningApi.submitAnswer({
        question_id: questionState.question.id,
        assessment_id: parseInt(assessmentId!),
        response: isSkip ? null : selectedAnswer,
        is_skip: isSkip,
        time_taken_seconds: timeTaken,
      });

      setFeedback(res.data);
      setShowFeedback(true);
    } catch (error) {
      console.error('Failed to submit answer:', error);
    } finally {
      setSubmitting(false);
    }
  };

  const handleNext = () => {
    setSelectedAnswer(null);
    setShowFeedback(false);
    setFeedback(null);
    setLoading(true);
    loadNextQuestion();
  };

  const handleFinish = () => {
    router.push('/student/dashboard');
  };

  if (loading) {
    return (
      <div className="min-h-screen flex items-center justify-center bg-gray-50">
        <div className="text-center">
          <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-primary-600 mx-auto"></div>
          <p className="mt-4 text-gray-600">Loading question...</p>
        </div>
      </div>
    );
  }

  if (completed && results) {
    return (
      <div className="min-h-screen flex items-center justify-center bg-gray-50 p-4">
        <div className="bg-white rounded-2xl shadow-xl p-8 max-w-md w-full text-center">
          <div className="text-6xl mb-4">
            {results.score >= 70 ? '🎉' : results.score >= 40 ? '👍' : '💪'}
          </div>
          <h1 className="text-2xl font-bold text-gray-800 mb-2">Diagnostic Complete!</h1>
          <p className="text-gray-600 mb-6">
            You scored {results.correct} out of {results.total} ({Math.round(results.score)}%)
          </p>

          <div className="bg-gray-100 rounded-lg p-4 mb-6">
            <div className="relative pt-1">
              <div className="flex mb-2 items-center justify-between">
                <span className="text-sm font-semibold text-gray-700">Score</span>
                <span className="text-sm font-semibold text-gray-700">{Math.round(results.score)}%</span>
              </div>
              <div className="overflow-hidden h-3 text-xs flex rounded-full bg-gray-200">
                <div
                  style={{ width: `${results.score}%` }}
                  className={`shadow-none flex flex-col text-center whitespace-nowrap text-white justify-center ${
                    results.score >= 70
                      ? 'bg-green-500'
                      : results.score >= 40
                      ? 'bg-yellow-500'
                      : 'bg-red-500'
                  }`}
                ></div>
              </div>
            </div>
          </div>

          <p className="text-gray-600 mb-6">
            {results.score >= 70
              ? "Great job! You have a strong foundation."
              : "We've identified areas to focus on. Let's build a learning path for you!"}
          </p>

          <button
            onClick={handleFinish}
            className="w-full bg-primary-600 text-white py-3 rounded-lg font-medium hover:bg-primary-700 transition"
          >
            View Learning Path
          </button>
        </div>
      </div>
    );
  }

  if (!questionState) {
    return null;
  }

  return (
    <div className="min-h-screen bg-gray-50">
      {/* Progress Header */}
      <div className="bg-white shadow-sm">
        <div className="max-w-3xl mx-auto px-4 py-4">
          <div className="flex justify-between items-center mb-2">
            <span className="text-sm text-gray-500">Diagnostic Test</span>
            <span className="text-sm text-gray-500">
              {questionState.progress.answered + 1} of {questionState.progress.total}
            </span>
          </div>
          <div className="w-full bg-gray-200 rounded-full h-2">
            <div
              className="bg-primary-600 h-2 rounded-full transition-all"
              style={{
                width: `${((questionState.progress.answered + 1) / questionState.progress.total) * 100}%`,
              }}
            ></div>
          </div>
        </div>
      </div>

      {/* Question Content */}
      <main className="max-w-3xl mx-auto px-4 py-8">
        <div className="bg-white rounded-xl shadow-sm p-6 mb-6">
          <div className="flex items-center gap-2 mb-4">
            <span className="px-2 py-1 bg-gray-100 rounded text-xs text-gray-600">
              Difficulty: {questionState.question.difficulty}/10
            </span>
          </div>

          <h2 className="text-xl font-medium text-gray-800 mb-6">
            {questionState.question.stem}
          </h2>

          {/* Answer Options */}
          {questionState.question.options && (
            <div className="space-y-3">
              {questionState.question.options.map((option, index) => {
                const isSelected = selectedAnswer === option;
                const isCorrect = showFeedback && feedback?.correct_answer === option;
                const isWrong = showFeedback && isSelected && !feedback?.is_correct;

                let bgColor = 'bg-white border-gray-200 hover:border-primary-300';
                if (showFeedback) {
                  if (isCorrect) bgColor = 'bg-green-50 border-green-500';
                  else if (isWrong) bgColor = 'bg-red-50 border-red-500';
                } else if (isSelected) {
                  bgColor = 'bg-primary-50 border-primary-500';
                }

                return (
                  <button
                    key={index}
                    onClick={() => !showFeedback && setSelectedAnswer(option)}
                    disabled={showFeedback}
                    className={`w-full p-4 rounded-lg border-2 text-left transition ${bgColor}`}
                  >
                    <span className="font-medium">{String.fromCharCode(65 + index)}.</span>{' '}
                    {option}
                  </button>
                );
              })}
            </div>
          )}
        </div>

        {/* Feedback */}
        {showFeedback && feedback && (
          <div
            className={`rounded-xl p-6 mb-6 ${
              feedback.is_correct ? 'bg-green-50' : 'bg-red-50'
            }`}
          >
            <div className="flex items-center gap-2 mb-2">
              <span className="text-2xl">{feedback.is_correct ? '✓' : '✗'}</span>
              <span className="font-semibold">
                {feedback.is_correct ? 'Correct!' : 'Incorrect'}
              </span>
            </div>
            {!feedback.is_correct && (
              <p className="text-gray-700">
                The correct answer is: <strong>{feedback.correct_answer}</strong>
              </p>
            )}
            {feedback.solution_explanation && (
              <p className="text-gray-600 mt-2">{feedback.solution_explanation}</p>
            )}
          </div>
        )}

        {/* Actions */}
        <div className="flex gap-4">
          {!showFeedback ? (
            <>
              <button
                onClick={() => handleSubmit(true)}
                disabled={submitting}
                className="px-6 py-3 border border-gray-300 rounded-lg text-gray-700 hover:bg-gray-50 transition"
              >
                I don't know
              </button>
              <button
                onClick={() => handleSubmit(false)}
                disabled={!selectedAnswer || submitting}
                className="flex-1 bg-primary-600 text-white py-3 rounded-lg font-medium hover:bg-primary-700 transition disabled:opacity-50 disabled:cursor-not-allowed"
              >
                {submitting ? 'Submitting...' : 'Submit Answer'}
              </button>
            </>
          ) : (
            <button
              onClick={handleNext}
              className="flex-1 bg-primary-600 text-white py-3 rounded-lg font-medium hover:bg-primary-700 transition"
            >
              Next Question
            </button>
          )}
        </div>
      </main>
    </div>
  );
}
