'use client';

import React, { useState, useEffect } from 'react';
import { Header } from '@/components/Header';
import { SearchForm } from '@/components/SearchForm';
import { JobCard } from '@/components/JobCard';
import { JobStats } from '@/components/JobStats';
import { Features } from '@/components/Features';
import { QuickStart } from '@/components/QuickStart';
import { LoadingSpinner } from '@/components/ui/LoadingSpinner';
import { Notification } from '@/components/ui/Notification';
import { JobService } from '@/services/jobService';
import { Job, JobSearchParams } from '@/types/job';

export default function Home() {
  const [jobs, setJobs] = useState<Job[]>([]);
  const [isLoading, setIsLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [searchParams, setSearchParams] = useState<JobSearchParams | null>(null);
  const [loadingProgress, setLoadingProgress] = useState(0);
  const [showMockDataNotice, setShowMockDataNotice] = useState(false);
  const [hasSearched, setHasSearched] = useState(false);
  const [apiResponse, setApiResponse] = useState<any>(null);
  const [searchStartTime, setSearchStartTime] = useState<number>(0);

  useEffect(() => {
    if (isLoading) {
      setLoadingProgress(0);
      const interval = setInterval(() => {
        setLoadingProgress(prev => {
          if (prev >= 95) {
            clearInterval(interval);
            return 95;
          }
          // Slower progress for longer API calls
          return prev + Math.random() * 8;
        });
      }, 1000); // Slower updates for long calls

      return () => clearInterval(interval);
    }
  }, [isLoading]);

  const handleSearch = async (params: JobSearchParams) => {
    setIsLoading(true);
    setError(null);
    setSearchParams(params);
    setJobs([]);
    setShowMockDataNotice(false);
    setHasSearched(true);
    setSearchStartTime(Date.now());

    try {
      const response = await JobService.searchJobs(params);
      setLoadingProgress(100);
      setApiResponse(response);
      
      setTimeout(() => {
        if (response.success) {
          const sortedJobs = sortJobsByTime(response.jobs || []);
          setJobs(sortedJobs);
          // Check if it's demo/mock data
          if (response.message?.includes('Demo:')) {
            setShowMockDataNotice(true);
          }
        } else {
          setError(response.message || 'Failed to fetch jobs');
        }
        setIsLoading(false);
      }, 500);
      
    } catch (err) {
      setError(err instanceof Error ? err.message : 'An error occurred while searching for jobs');
      setIsLoading(false);
    }
  };

  const getLoadingMessage = () => {
    const elapsed = Date.now() - searchStartTime;
    if (elapsed > 40000) return 'Still searching... This is taking longer than usual';
    if (elapsed > 20000) return 'Processing a large number of job listings...';
    if (loadingProgress < 30) return 'Connecting to LinkedIn...';
    if (loadingProgress < 60) return 'Searching for jobs...';
    if (loadingProgress < 90) return 'Processing results...';
    return 'Almost done...';
  };

  const getEstimatedTime = () => {
    return 60; // 60 seconds estimated for API calls
  };

  const sortJobsByTime = (jobs: Job[]) => {
    return [...jobs].sort((a, b) => {
      const dateA = new Date(a.posted_date.datetime).getTime();
      const dateB = new Date(b.posted_date.datetime).getTime();
      return dateB - dateA; // Most recent first (descending order)
    });
  };

  return (
    <div className="min-h-screen bg-gray-50">
      <Header />
      
      <section className="bg-gradient-to-b from-green-50 to-white py-12">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="text-center mb-8">
            <h1 className="text-4xl md:text-5xl font-bold text-gray-900 mb-4">
              FIND A <span className="text-green-600">JOB</span> FOR YOU
            </h1>
            <p className="text-xl text-gray-700 max-w-2xl mx-auto font-medium">
              Discover the latest LinkedIn job opportunities tailored to your skills and location
            </p>
          </div>
          
          <SearchForm onSearch={handleSearch} isLoading={isLoading} />
        </div>
      </section>

      <main className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
        {showMockDataNotice && (
          <Notification
            type="info"
            message="Demo mode: Showing sample job data. Connect to your LinkedIn API for live results."
            onClose={() => setShowMockDataNotice(false)}
          />
        )}

        {isLoading && (
          <div className="text-center py-12">
            <LoadingSpinner 
              progress={Math.round(loadingProgress)} 
              message={getLoadingMessage()}
              estimatedTime={getEstimatedTime()}
            />
          </div>
        )}

        {error && (
          <Notification
            type="error"
            message={error}
            onClose={() => setError(null)}
          />
        )}

        {!isLoading && !hasSearched && (
          <div className="text-center py-16">
            <div className="max-w-md mx-auto">
              <div className="bg-white p-8 rounded-lg shadow-sm border">
                <svg className="w-16 h-16 text-green-500 mx-auto mb-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={1} d="M21 21l-6-6m2-5a7 7 0 11-14 0 7 7 0 0114 0z" />
                </svg>
                <h3 className="text-xl font-semibold text-gray-900 mb-2">Ready to Find Your Next Job?</h3>
                <p className="text-gray-600 mb-4">Start by entering your desired job keywords and location above.</p>
                <div className="text-sm text-gray-500">
                  <p>💡 Try searching for "Full Stack Developer" in "Pakistan"</p>
                </div>
              </div>
            </div>
          </div>
        )}

        {!isLoading && searchParams && apiResponse && (
          <JobStats 
            totalJobs={jobs.length} 
            searchKeywords={searchParams.keywords}
            searchLocation={searchParams.location}
            message={apiResponse.message}
            fallbackUsed={apiResponse.search_params?.fallback_used}
          />
        )}

        {!isLoading && jobs.length > 0 && (
          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6 fade-in">
            {jobs.map((job, index) => (
              <JobCard key={`${job.job_link}-${index}`} job={job} />
            ))}
          </div>
        )}

        {!isLoading && searchParams && jobs.length === 0 && !error && (
          <div className="text-center py-12">
            <svg className="w-16 h-16 text-gray-400 mx-auto mb-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={1} d="M21 21l-6-6m2-5a7 7 0 11-14 0 7 7 0 0114 0z" />
            </svg>
            <h3 className="text-xl font-medium text-gray-900 mb-2">No jobs found</h3>
            <p className="text-gray-600 mb-4">Try adjusting your search criteria or search terms.</p>
            <div className="bg-blue-50 border border-blue-200 rounded-lg p-4 max-w-md mx-auto">
              <p className="text-blue-700 text-sm">
                <strong>Tips:</strong> Try broader keywords, check spelling, or expand your location search.
              </p>
            </div>
          </div>
        )}
      </main>

      {!hasSearched && <Features />}
      {!hasSearched && <QuickStart />}

      <footer className="bg-gray-800 text-white py-8 mt-16">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="text-center">
            <p className="text-gray-400">
              © 2025 Nokz Portal. Powered by LinkedIn Job Search API.
            </p>
          </div>
        </div>
      </footer>
    </div>
  );
}