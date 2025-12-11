import { Job } from '@/types/job';

export const mockJobs: Job[] = [
  {
    title: 'MERN Stack Engineer',
    company: {
      name: 'StartupHub UK',
      url: 'https://linkedin.com/company/startuphub',
    },
    location: 'Birmingham, United Kingdom',
    description_snippet: 'Exciting opportunity for a MERN Stack Engineer to work on cutting-edge projects in a fast-paced startup environment. We value innovation and creative problem-solving.',
    employment_type: 'Full-time',
    experience_level: 'Entry level',
    id: '3',
    job_link: 'https://linkedin.com/jobs/3',
    posted_date: {
      datetime: new Date(Date.now() - 30 * 60 * 1000).toISOString(), // 30 minutes ago
      friendly: '30 minutes ago',
    },
    scraped_at: new Date().toISOString(),
  },
  {
    title: 'Full Stack Developer (MERN)',
    company: {
      name: 'Digital Innovations Ltd',
      url: 'https://linkedin.com/company/digital-innovations',
      industry: 'Software Development',
    },
    location: 'Manchester, United Kingdom',
    description_snippet: 'Join our growing team as a Full Stack Developer working with the latest technologies in the MERN stack. We offer flexible working arrangements and excellent career growth opportunities.',
    employment_type: 'Full-time',
    experience_level: 'Mid-Senior level',
    id: '2',
    job_link: 'https://linkedin.com/jobs/2',
    posted_date: {
      datetime: new Date(Date.now() - 2 * 60 * 60 * 1000).toISOString(), // 2 hours ago
      friendly: '2 hours ago',
    },
    scraped_at: new Date().toISOString(),
    // Legacy data for backward compatibility
    job_details: {
      salary: '£45,000 - £65,000',
      job_functions: ['Engineering and Information Technology'],
    },
  },
  {
    title: 'Senior MERN Stack Developer',
    company: {
      name: 'TechCorp Solutions',
      url: 'https://linkedin.com/company/techcorp',
      industry: 'Technology',
    },
    location: 'London, United Kingdom',
    description_snippet: 'We are looking for an experienced MERN Stack Developer to join our dynamic team. You will be responsible for developing and maintaining web applications using MongoDB, Express.js, React, and Node.js.',
    employment_type: 'Full-time',
    experience_level: 'Senior level',
    id: '1',
    job_link: 'https://linkedin.com/jobs/1',
    posted_date: {
      datetime: new Date(Date.now() - 8 * 60 * 60 * 1000).toISOString(), // 8 hours ago
      friendly: '8 hours ago',
    },
    scraped_at: new Date().toISOString(),
    // Legacy data for backward compatibility
    job_details: {
      salary: '£60,000 - £80,000',
      job_functions: ['Engineering and Information Technology'],
    },
  },
];

export const getMockJobs = (keywords: string, location: string): Job[] => {
  return mockJobs.filter(job => {
    const description = job.description_snippet || job.job_details?.description || '';
    const matchesKeywords = job.title.toLowerCase().includes(keywords.toLowerCase()) ||
                           description.toLowerCase().includes(keywords.toLowerCase());
    
    const matchesLocation = job.location.toLowerCase().includes(location.toLowerCase());
    
    return matchesKeywords && matchesLocation;
  });
};