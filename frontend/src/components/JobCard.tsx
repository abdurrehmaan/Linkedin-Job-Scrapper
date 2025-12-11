import React, { useState } from 'react';
import { Job } from '@/types/job';

interface JobCardProps {
  job: Job;
}

export const JobCard: React.FC<JobCardProps> = ({ job }) => {
  const [showFullDescription, setShowFullDescription] = useState(false);

  const formatDate = (dateString: string) => {
    try {
      return new Date(dateString).toLocaleDateString('en-GB');
    } catch {
      return dateString;
    }
  };

  const getTimeDifference = (friendlyTime: string) => {
    return friendlyTime || 'Recently posted';
  };

  const truncateDescription = (description: string, maxLength: number = 200) => {
    if (description.length <= maxLength) return description;
    return description.substring(0, maxLength) + '...';
  };

  const cleanDescription = (description: string) => {
    // Remove HTML-like content and extra whitespace
    return description
      .replace(/\n\n\n\n\s+/g, ' ')
      .replace(/Show more|Show less/g, '')
      .replace(/\s+/g, ' ')
      .trim();
  };

  // Handle both new API structure (description_snippet) and legacy structure (job_details.description)
  const getDescription = () => {
    if (job.description_snippet) {
      return job.description_snippet;
    }
    if (job.job_details?.description) {
      return job.job_details.description;
    }
    return 'No description available';
  };

  const displayDescription = cleanDescription(getDescription());

  return (
    <div className="bg-white rounded-lg shadow-md hover:shadow-lg transition-shadow duration-300 p-6 border border-gray-200">
      <div className="flex flex-col space-y-3">
        {/* Job Title and Company */}
        <div className="flex flex-col space-y-1">
          <h3 className="text-xl font-semibold text-gray-900 hover:text-green-600 transition-colors">
            {job.title}
          </h3>
          <p className="text-lg text-gray-800 font-medium">{job.company.name}</p>
        </div>

        {/* Location and Time */}
        <div className="flex flex-wrap items-center gap-4 text-sm text-gray-700">
          <div className="flex items-center space-x-1">
            <svg className="w-4 h-4" fill="currentColor" viewBox="0 0 20 20">
              <path fillRule="evenodd" d="M5.05 4.05a7 7 0 119.9 9.9L10 18.9l-4.95-4.95a7 7 0 010-9.9zM10 11a2 2 0 100-4 2 2 0 000 4z" clipRule="evenodd" />
            </svg>
            <span className="font-medium">{job.location}</span>
          </div>
          <div className="flex items-center space-x-1">
            <svg className="w-4 h-4" fill="currentColor" viewBox="0 0 20 20">
              <path fillRule="evenodd" d="M10 18a8 8 0 100-16 8 8 0 000 16zm1-12a1 1 0 10-2 0v4a1 1 0 00.293.707l2.828 2.829a1 1 0 101.415-1.415L11 9.586V6z" clipRule="evenodd" />
            </svg>
            <span className="font-medium">{getTimeDifference(job.posted_date.friendly)}</span>
          </div>
        </div>

        {/* Job Details */}
        <div className="flex flex-wrap gap-2">
          {(job.employment_type || job.job_details?.employment_type) && (
            <span className="px-2 py-1 bg-blue-100 text-blue-800 text-xs rounded-full">
              {job.employment_type || job.job_details?.employment_type}
            </span>
          )}
          {(job.experience_level || job.job_details?.seniority) && (
            <span className="px-2 py-1 bg-purple-100 text-purple-800 text-xs rounded-full">
              {job.experience_level || job.job_details?.seniority}
            </span>
          )}
          {job.job_details?.salary && (
            <span className="px-2 py-1 bg-green-100 text-green-800 text-xs rounded-full">
              {job.job_details.salary}
            </span>
          )}
        </div>

        {/* Description */}
        <div className="text-gray-700 text-sm">
          <p className={showFullDescription ? '' : 'line-clamp-3'}>
            {showFullDescription ? displayDescription : truncateDescription(displayDescription)}
          </p>
          {displayDescription.length > 200 && (
            <button
              onClick={() => setShowFullDescription(!showFullDescription)}
              className="text-green-600 hover:text-green-700 text-xs mt-2 font-semibold"
            >
              {showFullDescription ? 'Show less' : 'Show more'}
            </button>
          )}
        </div>

        {/* Job Functions/Skills */}
        {job.job_details?.job_functions && job.job_details.job_functions.length > 0 && (
          <div className="flex flex-wrap gap-1">
            {job.job_details.job_functions.slice(0, 3).map((func, index) => (
              <span 
                key={index}
                className="px-2 py-1 bg-gray-100 text-gray-700 text-xs rounded"
              >
                {func}
              </span>
            ))}
          </div>
        )}

        {/* Contact Info */}
        {job.job_details?.contact_info?.email && (
          <div className="text-xs text-gray-600 font-medium">
            <span>Contact: {job.job_details.contact_info.email}</span>
          </div>
        )}

        {/* Actions */}
        <div className="flex justify-between items-center pt-3">
          <span className="text-xs text-gray-600 font-medium">
            Posted: {formatDate(job.posted_date.datetime)}
          </span>
          <a
            href={job.job_link}
            target="_blank"
            rel="noopener noreferrer"
            className="bg-green-600 hover:bg-green-700 text-white px-4 py-2 rounded-lg text-sm font-semibold transition-colors duration-200 shadow-sm hover:shadow-md"
          >
            View Job
          </a>
        </div>
      </div>
    </div>
  );
};