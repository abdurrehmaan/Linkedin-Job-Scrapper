export interface Job {
  title: string;
  company: {
    name: string;
    url?: string;
    company_size?: string;
    company_type?: string;
    founded?: string;
    headquarters?: string;
    industry?: string;
    website?: string;
  };
  location: string;
  description_snippet: string;
  employment_type?: string;
  experience_level?: string;
  id?: string;
  job_link: string;
  posted_date: {
    datetime: string;
    friendly: string;
  };
  scraped_at?: string;
  // Legacy fields for backward compatibility
  job_details?: {
    description?: string;
    employment_type?: string;
    industry?: string;
    job_functions?: string[];
    salary?: string | null;
    seniority?: string;
    contact_info?: {
      contact_person?: string | null;
      email?: string | null;
      phone?: string | null;
    };
  };
}

export interface JobSearchParams {
  keywords: string;
  location: string;
  time_period: number;
}

export interface JobSearchResponse {
  success: boolean;
  jobs: Job[];
  jobs_count: number;
  message: string;
  scraped_at: string;
  search_params: {
    keywords: string;
    location: string;
    actual_keywords_used: string;
    fallback_used: boolean;
    time_period_readable: string;
    time_period_seconds: number;
  };
  time_filter: {
    actual_time_used: number;
    description: string;
    readable: string;
    seconds: number;
  };
}