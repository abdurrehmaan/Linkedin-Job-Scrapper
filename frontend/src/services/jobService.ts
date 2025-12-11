import { JobSearchParams, JobSearchResponse } from '@/types/job';
import { getMockJobs } from '@/data/mockJobs';

const API_BASE_URL = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:5001';

export class JobService {
  static async searchJobs(params: JobSearchParams): Promise<JobSearchResponse> {
    try {
      const response = await fetch(`${API_BASE_URL}/api/jobs`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify(params),
      });

      if (!response.ok) {
        throw new Error(`HTTP error! status: ${response.status}`);
      }

      const data = await response.json();
      
      // Return the data as received from your API
      if (data.success) {
        // Sort jobs by posting time (most recent first)
        if (data.jobs && Array.isArray(data.jobs)) {
          data.jobs.sort((a: any, b: any) => {
            const dateA = new Date(a.posted_date.datetime).getTime();
            const dateB = new Date(b.posted_date.datetime).getTime();
            return dateB - dateA; // Most recent first
          });
        }
        return data;
      } else {
        throw new Error(data.message || 'Failed to fetch jobs');
      }
      
    } catch (error) {
      console.warn('API not available, using mock data:', error);
      
      // Fallback to mock data when API is not available
      const mockJobs = getMockJobs(params.keywords, params.location);
      
      // Convert mock data to match the expected API structure
      const sortedMockJobs = mockJobs.sort((a, b) => {
        const dateA = new Date(a.posted_date.datetime).getTime();
        const dateB = new Date(b.posted_date.datetime).getTime();
        return dateB - dateA; // Most recent first
      });
      
      return {
        success: true,
        jobs: sortedMockJobs,
        jobs_count: sortedMockJobs.length,
        message: `Demo: Found ${sortedMockJobs.length} sample jobs`,
        scraped_at: new Date().toISOString(),
        search_params: {
          keywords: params.keywords,
          location: params.location,
          actual_keywords_used: params.keywords,
          fallback_used: false,
          time_period_readable: 'demo',
          time_period_seconds: params.time_period,
        },
        time_filter: {
          actual_time_used: params.time_period,
          description: 'Demo mode',
          readable: 'demo',
          seconds: params.time_period,
        },
      };
    }
  }
}